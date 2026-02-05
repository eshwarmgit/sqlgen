import os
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

        # Safety check
        if self._detect_dangerous_query(clean_sql):
            return "WARNING: Potentially destructive SQL detected."

        # Retry logic if SQL looks invalid
        if not any(keyword in clean_sql.lower() for keyword in ["select", "update", "insert", "delete"]):
            logger.warning("Retrying SQL generation due to invalid output.")
            response = await self._query_model(prompt + "\nOnly output SQL.", temperature=0.05)
            clean_sql = self._validate_sql(response)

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
# Singleton Instance
# -------------------------------------------
_url = os.getenv("LLM_BASE_URL", "http://localhost:11434")
_model = os.getenv("LLM_MODEL", "mistral")

ai_engine = AIEngine(base_url=_url, model=_model)
