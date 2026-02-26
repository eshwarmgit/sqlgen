import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

from app.db import db_manager
# from app.llm import llm_service # Deprecated
from app.ai_engine import ai_engine
from app.executor import sql_executor

app = FastAPI(title="Offline AI SQL Agent")
# Forced reload to pick up .env changes

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    text: str
    use_llm: bool = True

class ExecuteRequest(BaseModel):
    sql: str

@app.on_event("startup")
async def startup():
    # Attempt to connect to DB (non-blocking if fails, just log)
    try:
        db_manager.connect()
    except Exception as e:
        print(f"Startup DB Connection Warning: {e}")

@app.get("/api/schema")
def get_schema():
    """Returns the database schema (tables, columns)"""
    if not db_manager.is_connected:
        success, error = db_manager.connect()
        if not success:
            return {"error": f"Database Connection Failed: {error}. Check .env configuration."}
    return db_manager.get_schema()

@app.post("/api/analyze")
async def analyze_query(req: QueryRequest):
    """
    Takes NL or SQL. 
    If NL -> converts to SQL via LLM and explains it. 
    Returns generated SQL, explanation, and safety check status.
    """
    if not db_manager.is_connected:
        db_manager.connect()

    schema = db_manager.get_schema_string()
    
    generated_sql = req.text
    explanation = "Raw SQL provided."
    
    if req.use_llm and not sql_executor.is_sql(req.text):
        # input is likely Natural Language
        try:
            # 1. Generate SQL
            generated_sql = await ai_engine.generate_sql(req.text, schema)
            
            # Check if generation returned an error message instead of SQL
            if generated_sql.startswith("Error") or generated_sql.startswith("WARNING"):
                print(f"[AI Error] {generated_sql}")  # Force log to console
                
                # Handle error by returning safe SQL comment and full error in explanation
                explanation = f"AI Generation Issue:\n{generated_sql}"
                generated_sql = f"-- Execution prevented due to AI error: {generated_sql.splitlines()[0]}"
            elif not generated_sql.startswith("Error"):
                # 2. Explain SQL only if it looks valid
                explanation = await ai_engine.explain_query(generated_sql)
            else:
                explanation = "Could not generate SQL."
                
        except Exception as e:
            print(f"[System Error] {str(e)}") # Force log
            return {
                "sql": "-- Error",
                "explanation": f"AI Engine Failed: {str(e)}",
                "safety": {"is_safe": False, "warnings": ["AI Error"], "requires_confirmation": False}
            }
    
    # Safety Check
    safety = sql_executor.validate_safety(generated_sql)
    
    return {
        "sql": generated_sql,
        "explanation": explanation,
        "safety": safety
    }

@app.post("/api/execute")
async def execute_query(req: ExecuteRequest):
    """Executes the SQL and returns results"""
    if not db_manager.is_connected:
         success, error = db_manager.connect()
         if not success:
            raise HTTPException(status_code=400, detail=f"Database Connection Failed: {error}")
    
    result = sql_executor.execute(req.sql, db_manager.engine)
    
    # Check for execution error and enhance with AI explanation
    if not result.get("success"):
        try:
            friendly_error = await ai_engine.explain_sql_error(req.sql, result.get("error", "Unknown error"))
            result["friendly_error"] = friendly_error
        except Exception as e:
            print(f"Error generating explanation: {e}")
            
    return result

@app.get("/health")
def health_check():
    return {"status": "ok", "db": db_manager.is_connected}
