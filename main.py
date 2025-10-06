from fastapi import FastAPI, HTTPException
from run_sqls import read_sql_content, execute_sql_command, store_result_to_status, get_db_connection
import json

app = FastAPI(title="runSQLS Service", description="Execute and monitor SQL statements via API.")

# --- Helper to retrieve a status record (used by GET /status and POST /stop) ---
def retrieve_status_record(execute_id: int):
    """Retrieves the execution status record from SQLStoreStatus."""
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database connection failed.")
        
    query = "SELECT execute_id, sql_store_id, status, output FROM SQLStoreStatus WHERE execute_id = %s"
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, (execute_id,))
        record = cursor.fetchone()
        conn.close()
        
        if not record:
            raise HTTPException(status_code=404, detail=f"Execution ID {execute_id} not found.")
            
        # Attempt to parse output string back into a JSON object for clean display
        try:
            summary_output = json.loads(record["output"])
        except:
            summary_output = record["output"]
            
        return {
            "execute_id": record["execute_id"],
            "sql_store_id": record["sql_store_id"],
            "status": record["status"],
            "summary_output": summary_output
        }
        
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=500, detail=f"Error reading status: {str(e)}")

# ----------------------------------------
# 1. POST /start/{sql_store_id}
# ----------------------------------------
@app.post("/start/{sql_store_id}", summary="Start SQL execution and store result")
def post_start_id(sql_store_id: int):
    """
    Reads SQL from SQLStore, executes it, and stores the result into SQLStoreStatus.
    """
    # 1. Read content (Function 2)
    sql_statement = read_sql_content(sql_store_id)
    if not sql_statement:
        raise HTTPException(status_code=404, detail=f"SQL ID {sql_store_id} not found.")

    # 2. Execute SQL (Function 3)
    execution_result = execute_sql_command(sql_statement)
    status = execution_result["status"]
    output = execution_result["output"]
    
    # 3. Store result (Function 4)
    execute_id = store_result_to_status(
        sql_store_id=sql_store_id,
        source=f"Start ID {sql_store_id}",
        status=status,
        output=output
    )
    
    if not execute_id:
        raise HTTPException(status_code=500, detail="Failed to store execution result.")

    # 4. Return result to user
    return {
        "message": "SQL command execution complete.",
        "execute_id": execute_id,
        "sql_store_id": sql_store_id,
        "status": status,
        "output_preview": output[:200] + "..." if len(output) > 200 else output
    }

# ----------------------------------------
# 2. POST /stop/{execute_id}
# ----------------------------------------
@app.post("/stop/{execute_id}", summary="Check status of a previously executed job (using execute_id)")
def post_stop_id(execute_id: int):
    """
    This endpoint checks the status and output of a previous execution ID.
    """
    return retrieve_status_record(execute_id)


# ----------------------------------------
# 3. GET /status/{execute_id}
# ----------------------------------------
@app.get("/status/{execute_id}", summary="Get status and output for a specific execution ID")
def get_status_id(execute_id: int):
    """
    Retrieves the execution status record from SQLStoreStatus.
    """
    return retrieve_status_record(execute_id)