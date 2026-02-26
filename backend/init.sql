-- Optional: Create sample tables for testing
-- This file will be executed when MySQL container starts for the first time

-- Example: Create a students table
CREATE TABLE IF NOT EXISTS students (
    student_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    age INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Example: Insert sample data
INSERT INTO students (name, email, age) VALUES
    ('Alice Johnson', 'alice@example.com', 20),
    ('Bob Smith', 'bob@example.com', 22),
    ('Charlie Brown', 'charlie@example.com', 21)
ON DUPLICATE KEY UPDATE name=name;
