import re
import pandas as pd
import sqlparse
from sqlalchemy import text

class SQLExecutor:
    def is_sql(self, text_input: str) -> bool:
        """
        Heuristic to check if input is SQL or Natural Language.
        Returns True if it looks like executable SQL.
        """
        text = text_input.strip().upper()
        
        # Regex for strict SQL patterns
        # CREATE TABLE/VIEW...
        if re.match(r"^CREATE\s+(OR\s+REPLACE\s+)?(TABLE|VIEW|DATABASE|SCHEMA|INDEX|TRIGGER|PROCEDURE|FUNCTION|EVENT)\b", text):
            return True
            
        # DROP TABLE/VIEW...
        if re.match(r"^DROP\s+(TABLE|VIEW|DATABASE|SCHEMA|INDEX|TRIGGER|PROCEDURE|FUNCTION|EVENT)\b", text):
            return True
        
        # ALTER TABLE...
        if re.match(r"^ALTER\s+(TABLE|VIEW|DATABASE|SCHEMA)\b", text):
            return True
            
        # DELETE FROM ...
        if re.match(r"^DELETE\s+FROM\b", text):
            return True
            
        # UPDATE table SET ...
        # e.g. UPDATE users SET ...
        if re.match(r"^UPDATE\s+\w+\s+SET\b", text):
             return True
             
        # INSERT INTO ...
        if re.match(r"^INSERT\s+INTO\b", text):
            return True
            
        # TRUNCATE TABLE ...
        if re.match(r"^TRUNCATE\s+(TABLE\s+)?\w+", text):
            return True
            
        # Ambiguous commands (SELECT, SHOW, DESCRIBE)
        # Treated as SQL only if they contain symbols or structural keywords
        if text.startswith(("SELECT", "SHOW", "DESCRIBE")):
            # If it contains backticks, parens, or equals, it's likely SQL
            if any(char in text for char in ["`", "(", ")", "=", "*", "_"]):
                return True
            # SELECT ... FROM ... matches typical SQL
            if "SELECT" in text and "FROM" in text:
                 # But "Select students from department" is NL. 
                 # Check if "FROM" is followed by a clean table name, not a long sentence? 
                 # Using the symbol check above is safer.
                 # Let's assume if it has no symbols, potential NL.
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
