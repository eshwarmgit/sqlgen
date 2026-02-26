import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.dialects import mysql

load_dotenv()

class DatabaseManager:
    def __init__(self):
        self.engine = None
        self.is_connected = False
        self.schema_cache = None

    def connect(self):
        # Reload env vars in case user changed .env without restarting
        load_dotenv(override=True)
        
        host = os.getenv("DB_HOST", "localhost")
        port = os.getenv("DB_PORT", "3306")
        user = os.getenv("DB_USER", "root")
        password = os.getenv("DB_PASSWORD", "")
        database = os.getenv("DB_NAME", "test")

        # MySQL connection string
        uri = f"mysql+mysqlconnector://{user}:{password}@{host}:{port}/{database}"
        
        try:
            self.engine = create_engine(uri)
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            self.is_connected = True
            print(f"Connected to MySQL database: {database}")
            return True, None
        except Exception as e:
            self.is_connected = False
            error_msg = str(e)
            print(f"Failed to connect to MySQL: {error_msg}")
            return False, error_msg

    def get_schema(self):
        if not self.is_connected:
            return {}
        
        inspector = inspect(self.engine)
        schema = {}
        
        for table_name in inspector.get_table_names():
            columns = inspector.get_columns(table_name)
            pk = inspector.get_pk_constraint(table_name)
            fks = inspector.get_foreign_keys(table_name)
            
            schema[table_name] = {
                "columns": [
                    {
                        "name": col["name"], 
                        "type": str(col["type"].compile(dialect=mysql.dialect()))
                    } 
                    for col in columns
                ],
                "primary_key": pk.get("constrained_columns", []),
                "foreign_keys": fks
            }
        self.schema_cache = schema
        return schema

    def get_schema_string(self):
        """Returns a simplified string representation for LLM context"""
        schema = self.get_schema() or {}
        lines = []
        for table, details in schema.items():
            cols = ", ".join([f"{c['name']} ({c['type']})" for c in details['columns']])
            lines.append(f"Table: {table}\nColumns: {cols}")
        return "\n\n".join(lines)

db_manager = DatabaseManager()
