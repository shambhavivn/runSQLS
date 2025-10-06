import mysql.connector
import os
import json
from datetime import datetime

# --- DB Configuration using Docker Compose Environment Variables ---
DB_CONFIG = {
    'host': os.getenv('MYSQL_HOST', 'db'), 
    'user': os.getenv('MYSQL_USER', 'user'),
    'password': os.getenv('MYSQL_PASSWORD', 'password'),
    'database': os.getenv('MYSQL_DATABASE', 'runsqls_db')
}

def get_db_connection():
    """Function 1: Connects to the MySQL Database."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except mysql.connector.Error as err:
        return None

def read_sql_content(sql_store_id: int):
    """Function 2: Reads a SQL statement from the SQLStore table by ID."""
    conn = get_db_connection()
    if not conn: return None
    
    query = "SELECT sql_statement FROM SQLStore WHERE id = %s"
    try:
        cursor = conn.cursor()
        cursor.execute(query, (sql_store_id,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None
    except Exception as e:
        conn.close()
        return None

def execute_sql_command(sql_statement: str):
    """Function 3: Executes a given SQL statement against the database."""
    conn = get_db_connection()
    if not conn: return {"status": "Error", "output": "DB Connection Failed"}

    try:
        cursor = conn.cursor(dictionary=True) 
        cursor.execute(sql_statement)
        
        results = cursor.fetchall() if cursor.description else []
        
        conn.close()
        return {"status": "Success", "output": json.dumps(results)}
    except Exception as e:
        conn.close()
        return {"status": "Syntax Error/Failure", "output": str(e)}

def store_result_to_status(sql_store_id: int, source: str, status: str, output: str):
    """Function 4: Stores the execution result into SQLStoreStatus."""
    conn = get_db_connection()
    if not conn: return None
    
    query = """
    INSERT INTO SQLStoreStatus (sql_store_id, source, request_time, status, output) 
    VALUES (%s, %s, %s, %s, %s)
    """
    try:
        cursor = conn.cursor()
        request_time = datetime.now()
        cursor.execute(query, (sql_store_id, source, request_time, status, output))
        conn.commit()
        execute_id = cursor.lastrowid 
        conn.close()
        return execute_id
    except Exception as e:
        conn.rollback()
        conn.close()
        return None