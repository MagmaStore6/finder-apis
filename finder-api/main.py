from fastapi import FastAPI, HTTPException
import sqlite3, time

app = FastAPI()
API_KEY = "lornzzz22"  # <-- PON AQUÍ TU CLAVE
DB = "reports.db"

def init_db():
    conn = sqlite3.connect(DB)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            server_id TEXT NOT NULL,
            object_name TEXT NOT NULL,
            base_owner TEXT,
            place_id INTEGER NOT NULL,
            created_at REAL NOT NULL
        )
    """)
    conn.commit()
    conn.close()

@app.on_event("startup")
def startup():
    init_db()

@app.post("/report")
def report(api_key: str, server_id: str, object_name: str, base_owner: str = "", place_id: int = 0):
    if api_key != API_KEY:
        raise HTTPException(403, "No autorizado")
    conn = sqlite3.connect(DB)
    conn.execute("INSERT INTO reports (server_id, object_name, base_owner, place_id, created_at) VALUES (?,?,?,?,?)",
                 (server_id, object_name, base_owner, place_id, time.time()))
    conn.commit()
    conn.close()
    return {"status": "ok"}

@app.get("/query")
def query(api_key: str, object_name: str, place_id: int):
    if api_key != API_KEY:
        raise HTTPException(403, "No autorizado")
    conn = sqlite3.connect(DB)
    cursor = conn.execute("""
        SELECT server_id, base_owner, created_at FROM reports
        WHERE place_id = ? AND object_name = ? AND created_at > ?
        ORDER BY created_at DESC LIMIT 1
    """, (place_id, object_name, time.time() - 120))  # reportes de hasta 2 min
    row = cursor.fetchone()
    conn.close()
    if row:
        return {"found": True, "server_id": row[0], "base_owner": row[1]}
    return {"found": False}