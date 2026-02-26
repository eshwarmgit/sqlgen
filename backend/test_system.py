import re
import asyncio
from app.executor import sql_executor
from app.ai_engine import ai_engine

def test_executor_logic():
    print("\n[1] Testing Intent Detection (executor.is_sql)...")
    
    cases = [
        ("SELECT * FROM students", True, "Raw SQL SELECT"),
        ("Create a table for users", False, "NL Request"),
        ("CREATE TABLE users (id int)", True, "Raw SQL CREATE"),
        ("Delete from users", True, "Raw SQL DELETE"),
        ("Show me all students", False, "NL Request (Ambiguous)"),
    ]
    
    failures = 0
    for input_str, expected, desc in cases:
        result = sql_executor.is_sql(input_str)
        status = "PASS" if result == expected else "FAIL"
        print(f"   {status}: {desc} -> {result}")
        if result != expected: failures += 1
        
    print(f"   Errors: {failures}")

def test_safety_checks():
    print("\n[2] Testing Safety Checks...")
    
    unsafe = "DELETE FROM students"
    check = sql_executor.validate_safety(unsafe)
    if not check['is_safe']:
        print(f"   PASS: Caught unsafe query ({check['warnings'][0]})")
    else:
        print("   FAIL: Allowed unsafe query!")

def test_placeholder_regex():
    print("\n[3] Testing Placeholder Regex...")
    
    bad_sql = "SELECT * FROM students WHERE id = [ID]"
    has_placeholder = bool(re.search(r"\[.*?\]|<.*?>", bad_sql))
    
    if has_placeholder:
         print("   PASS: Detected '[ID]' placeholder")
    else:
         print("   FAIL: Did not detect placeholder")

    clean_sql = "SELECT * FROM students"
    if not re.search(r"\[.*?\]|<.*?>", clean_sql):
        print("   PASS: Correctly ignored clean SQL")

if __name__ == "__main__":
    try:
        test_executor_logic()
        test_safety_checks()
        test_placeholder_regex()
        print("\nAll System Checks Completed.")
    except Exception as e:
        print(f"\nCRITICAL FAIL: {e}")
