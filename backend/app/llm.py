import os
import json
from openai import AsyncOpenAI

class LLMService:
    def __init__(self):
        self.client = AsyncOpenAI(
            base_url=os.getenv("LLM_BASE_URL", "http://localhost:11434/v1"),
            api_key=os.getenv("LLM_API_KEY", "ollama")
        )
        self.model = os.getenv("LLM_MODEL", "llama3")

    async def generate_sql(self, schema_context: str, user_prompt: str):
        """
        Generates SQL from natural language using the schema.
        Returns (sql_query, explanation)
        """
        system_prompt = f"""You are an expert SQL Developer. 
Given a database schema and a user request, generate a valid MySQL query.
Return the output in JSON format with two keys: "sql" and "explanation".
schema:
{schema_context}

User Request: {user_prompt}
"""
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful SQL assistant. return JSON only."},
                    {"role": "user", "content": system_prompt}
                ],
                response_format={"type": "json_object"}
            )
            content = response.choices[0].message.content
            data = json.loads(content)
            return data.get("sql", ""), data.get("explanation", "")
        except Exception as e:
            # Fallback simple parsing if JSON fails or model doesn't support json mode well
            print(f"LLM Generation Error: {e}")
            return f"-- Error generating SQL: {str(e)}", "LLM call failed."

llm_service = LLMService()
