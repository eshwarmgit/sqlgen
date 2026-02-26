from app.db import db_manager
from sqlalchemy import text

def inspect_tables():
    db_manager.connect()
    with db_manager.engine.connect() as conn:
        s_ids = conn.execute(text("SELECT student_id FROM students")).fetchall()
        c_ids = conn.execute(text("SELECT course_id FROM courses")).fetchall()
        print(f"Student IDs: {[r[0] for r in s_ids]}")
        print(f"Course IDs: {[r[0] for r in c_ids]}")

if __name__ == "__main__":
    inspect_tables()
