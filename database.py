import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().parent/"school.db"

def get_database():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def create_cursor(conn):
    """get cursor connection"""
    cursor = conn.cursor()
    return cursor

"""student table"""
def student_table():
    """Student table"""
    cursor = create_cursor(conn)
    try:
        cursor.execute(
            """CREATE TABLE IF NOT EXISTS students(
                student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER NOT NULL,
                course TEXT NOT NULL,
                department TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                level INTEGER NOT NULL,
                year INTEGER NOT NULL)"""
        )
    finally:
        conn.commit()

"""Creating courses table"""
def courses_table(conn):
    """Depart table"""
    cursor = create_cursor(conn)
    
    try:
        cursor.execute(
            """CREATE TABLE IF NOT EXISTS courses(
                course_id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_name TEXT NOT NULL,
                course_fee REAL NOT NULL,
                course_durations INTEGER NOT NULL,
                course_code TEXT NOT NULL
                )"""
        )
    finally:
        conn.commit()



conn = get_database()
cursor = create_cursor(conn)

conn.close()