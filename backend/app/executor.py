import re
import pandas as pd
import sqlparse
from sqlalchemy import text

class SQLExecutor:
    def is_sql(self, text_input: str) -> bool:
        """Simple heuristic to check if input is SQL"""
        text_input = text_input.strip().upper()
        
        # Unambiguous SQL commands
        if text_input.startswith(("INSERT", "UPDATE", "DELETE", "CREATE", "ALTER", "DROP", "TRUNCATE")):
            return True
            
        # Ambiguous commands (SELECT, SHOW, DESCRIBE) - treat as SQL only if they look technical
        # Heuristic: If it contains backticks ` or * or underscores, assume SQL.
        # Otherwise, let the AI validate/fix it.
        if text_input.startswith(("SELECT", "SHOW", "DESCRIBE")):
            if any(char in text_input for char in ["`", "*", "_", "(", ")", "="]):
                return True
            # Also check for "SELECT " followed by column commas
            if "SELECT" in text_input and "FROM" in text_input:
                # If it has FROM but looks like "Select students from department" (NL), pass to AI
                pass 
                
        return False

    def validate_safety(self, sql: str) -> dict:
        """
        Checks for potentially destructive operations.
        Returns dict with is_safe (bool) and warnings (list of str).
        """
        sql_upper = sql.upper()
        warnings = []
        is_safe = True
        
        destructive_keywords = ["DELETE", "UPDATE", "DROP", "TRUNCATE", "ALTER"]
        
        # Check for destructive commands
        if any(keyword in sql_upper for keyword in destructive_keywords):
            # If destructive, check for WHERE clause
            if "WHERE" not in sql_upper and ("DELETE" in sql_upper or "UPDATE" in sql_upper):
                warnings.append("Destructive query (DELETE/UPDATE) without WHERE clause detected!")
                is_safe = False
            else:
                warnings.append("This query modifies data. Please review carefully.")
                is_safe = False # Still flag as unsafe to require user confirmation
        
        return {
            "is_safe": is_safe,
            "warnings": warnings,
            "requires_confirmation": not is_safe
        }

    def execute(self, sql: str, engine):
        """Executes SQL and returns results as dict"""
        # Validate that there is actual SQL to run (not just comments)
        clean_sql = sqlparse.format(sql, strip_comments=True).strip()
        if not clean_sql:
            # Debug: show what was actually passed
            preview = sql[:200] if sql else "EMPTY"
            return {
                "success": False,
                "error": f"No executable SQL found. Input was: '{preview}'"
            }

        try:
            with engine.connect() as conn:
                # Use pandas for easy dataframe handling
                df = pd.read_sql(sql, conn)
                
                # Convert NaNs to None for JSON serialization
                df = df.where(pd.notnull(df), None)
                
                return {
                    "success": True,
                    "columns": list(df.columns),
                    "rows": df.to_dict(orient="records"),
                    "row_count": len(df)
                }
        except Exception as e:
            # If it's a non-returning query (UPDATE/DELETE etc) that pandas read_sql might fail on if no result
            # Try direct execution
            try:
                with engine.connect() as conn:
                    result = conn.execute(text(sql))
                    conn.commit()
                    return {
                        "success": True,
                        "columns": [],
                        "rows": [],
                        "row_count": result.rowcount,
                        "message": f"Query executed successfully. Rows affected: {result.rowcount}"
                    }
            except Exception as e2:
                return {
                    "success": False,
                    "error": str(e2)
                }

sql_executor = SQLExecutor()
