import os
import re
import httpx
import logging
import sqlparse
from typing import Dict, Any

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AIEngine:
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "mistral"):
        # Strip /v1 if present (user might have set it for OpenAI compatibility)
        self.base_url = base_url.rstrip('/').replace("/v1", "")
        self.generate_endpoint = f"{self.base_url}/api/generate"
        self.model = model
        self.timeout = 60.0

        # Schema cache for performance
        self.schema_cache = None

    async def _query_model(self, prompt: str, temperature: float = 0.05) -> str:
        """
        Attempts to query the model using Ollama native API first,
        then fails over to OpenAI-compatible API (e.g. LM Studio, LocalAI).
        """
        try:
            # 1. Try Native Ollama Prompt
            try:
                return await self._query_native_ollama(prompt, temperature)
            except httpx.HTTPStatusError as e:
                # If 404, it means the server is up but doesn't handle /api/generate
                if e.response.status_code == 404:
                    logger.info("Native API 404, attempting OpenAI-compatible fallback...")
                    # Fallback to OpenAI format
                    return await self._query_openai_compat(prompt, temperature)
                raise e # Re-raise other status errors to be caught by outer block
        except Exception as e:
            # Catch ALL errors (Connection, Timeout, Status, Fallback failures)
            logger.error(f"AI Query Error: {e}")
            return f"Error: {str(e)}"

    async def _query_native_ollama(self, prompt: str, temperature: float) -> str:
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "top_p": 0.9
            }
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            logger.info(f"Querying Native Ollama: {self.generate_endpoint}")
            response = await client.post(self.generate_endpoint, json=payload)
            response.raise_for_status()
            return response.json().get("response", "").strip()

    async def _query_openai_compat(self, prompt: str, temperature: float) -> str:
        # Construct OpenAI-style endpoint
        # e.g. http://localhost:11434/api/generate -> http://localhost:11434/v1/chat/completions
        base = self.base_url
        if base.endswith('/api'): 
             base = base[:-4] # Strip trailing /api if present from previous logic
        
        chat_endpoint = f"{base}/v1/chat/completions"
        
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            logger.info(f"Querying OpenAI Compat: {chat_endpoint}")
            response = await client.post(chat_endpoint, json=payload)
            response.raise_for_status()
            data = response.json()
            return data['choices'][0]['message']['content'].strip()

    # -------------------------------------------
    # SQL Validation & Safety
    # -------------------------------------------
    def _validate_sql(self, sql: str) -> str:
        # Strip code blocks
        sql = sql.replace("```sql", "").replace("```", "").strip()
        
        # Strip conversational prefixes
        if sql.lower().startswith("sql:"):
            sql = sql[4:].strip()

        # Ensure semicolon
        if not sql.endswith(";"):
            sql += ";"

        # Format SQL
        sql = sqlparse.format(sql, strip_comments=True)

        return sql

    def _detect_dangerous_query(self, sql: str) -> bool:
        dangerous_keywords = ["drop", "truncate"]
        return any(keyword in sql.lower() for keyword in dangerous_keywords)

    # -------------------------------------------
    # NL → SQL Generation
    # -------------------------------------------
    async def generate_sql(self, user_query: str, schema: str) -> str:

        # Cache schema
        if self.schema_cache is None:
            self.schema_cache = schema

        prompt = f"""
You are an expert MySQL Data Analyst.
Your only task is to generate valid SQL based on the provided Schema.

Rules:
1. Always use the table names provided in the Schema.
2. Do not invent table names or columns.
3. If the user asks for a specific department/category, use a WHERE clause.
4. Output ONLY the SQL. No markdown, no explanations.
5. For Foreign Keys, use the exact Primary Key column name from the referenced table (e.g. REFERENCES students(student_id), NOT students(id)).
6. Use standard MySQL syntax: FOREIGN KEY (col) REFERENCES table(ref_col) ON DELETE CASCADE. Do not put 'RESTRICT' before 'REFERENCES'.
7. Ensure Foreign Key column types match referenced Primary Key types EXACTLY (e.g. if referenced PK is INT UNSIGNED, FK must be INT UNSIGNED).
8. NEVER use placeholders like '[Student ID]' or '?' or '<value>'. If the user does not specify a filter value, return ALL rows (e.g. SELECT * FROM students) or use LIMIT 5.
9. PREVENT AMBIGUITY: When joining tables, ALWAYS use `Table.Column` notation for ALL columns in SELECT, WHERE, and GROUP BY clauses (e.g. `enrollments.student_id`, not just `student_id`).

Schema:
{self.schema_cache}

Examples:
User: Show me all students
SQL: SELECT * FROM students;

User: List users in IT department
SQL: SELECT * FROM users WHERE department = 'IT';

User Request:
{user_query}
"""
        logger.info(f"Generating SQL with prompt length: {len(prompt)}")
        response = await self._query_model(prompt, temperature=0.1)

        clean_sql = self._validate_sql(response)

        # Retry logic loop (max 2 attempts)
        for attempt in range(2):
            if attempt > 0:
                logger.warning("Retrying SQL generation to fix detected issues...")
                prompt += "\n\nCRITICAL FIX: You previously used a placeholder like '[ID]'. REMOVE IT. Use 'LIMIT 5' instead of invalid WHERE clauses."
            
            response = await self._query_model(prompt, temperature=0.1)
            clean_sql = self._validate_sql(response)

            # 1. Validation: Destructive words
            if self._detect_dangerous_query(clean_sql):
                 return "WARNING: Potentially destructive SQL detected."
            
            # 2. Validation: Placeholders (The Fix)
            # Detect [Value], <Value>, or ?
            if re.search(r"\[.*?\]|<.*?>", clean_sql):
                logger.warning(f"Detected placeholder in SQL: {clean_sql}")
                continue # Retry
                
            # If we got here, it's likely clean
            return clean_sql

        # If all retries fail, return a Fail-Safe query
        # We try to extract the table name from the bad SQL to assume a basic SELECT
        match = re.search(r"FROM\s+(\w+)", clean_sql, re.IGNORECASE)
        if match:
             table = match.group(1)
             logger.error("Max retries reached. Returning fail-safe SQL.")
             return f"SELECT * FROM {table} LIMIT 5; -- Placeholder removed by System"
        
        return clean_sql

    # -------------------------------------------
    # Query Explanation
    # -------------------------------------------
    async def explain_query(self, sql_query: str) -> str:

        prompt = f"""
Explain this SQL query in simple, clear steps:

{sql_query}
"""

        return await self._query_model(prompt, temperature=0.3)

    # -------------------------------------------
    # Query Impact Analysis
    # -------------------------------------------
    async def analyze_query_impact(self, sql_query: str) -> str:

        prompt = f"""
Explain what tables and rows this SQL query will affect:

{sql_query}
"""

        return await self._query_model(prompt, temperature=0.2)

    # -------------------------------------------
    # Result Summarization
    # -------------------------------------------
    async def summarize_results(self, query_result: Dict[str, Any]) -> str:

        rows = query_result.get("rows", [])
        columns = query_result.get("columns", [])
        total_rows = query_result.get("row_count", 0)

        preview = rows[:10]

        prompt = f"""
Analyze this database query result and provide insights.

Columns: {columns}
Preview Data: {preview}
Total Rows: {total_rows}

Provide:
1. Key insight
2. Trend or pattern
3. Important observation
"""

        return await self._query_model(prompt, temperature=0.3)


    # -------------------------------------------
    # Error Explanation
    # -------------------------------------------
    async def explain_sql_error(self, sql_query: str, error_message: str) -> str:
        prompt = f"""
You are a helpful Data Analyst Assistant.
The user tried to run this SQL query:
{sql_query}

But the database returned this error:
{error_message}

Please explain what went wrong in simple, non-technical language that a business user can understand. 
Do not use technical jargon like "syntax error near line 1". Instead, say things like "The table 'users' does not exist" or "You are missing a closing parenthesis".
Keep it short (1-2 sentences).
"""
        return await self._query_model(prompt, temperature=0.2)


# -------------------------------------------
# Singleton Instance
# -------------------------------------------
_url = os.getenv("LLM_BASE_URL", "http://localhost:11434")
_model = os.getenv("LLM_MODEL", "mistral")

ai_engine = AIEngine(base_url=_url, model=_model)
