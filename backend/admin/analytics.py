import sqlite3
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List
from config import DATABASE_URL

async def log_query(username: str, role: str, query: str, timestamp: datetime):
    """Log user query for analytics"""
    conn = sqlite3.connect("query_logs.db")
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO query_logs (username, role, query, timestamp)
        VALUES (?, ?, ?, ?)
    """, (username, role, query, timestamp))
    
    conn.commit()
    conn.close()

async def get_usage_stats() -> Dict:
    """Get usage statistics"""
    conn = sqlite3.connect("query_logs.db")
    
    # Total queries
    total_queries = pd.read_sql_query("SELECT COUNT(*) as count FROM query_logs", conn)
    
    # Queries by role
    queries_by_role = pd.read_sql_query("""
        SELECT role, COUNT(*) as count 
        FROM query_logs 
        GROUP BY role
    """, conn)
    
    # Recent queries (last 24 hours)
    recent_queries = pd.read_sql_query(f"""
        SELECT COUNT(*) as count 
        FROM query_logs 
        WHERE timestamp >= datetime('now', '-1 day')
    """, conn)
    
    conn.close()
    
    stats = {
        "total_queries": total_queries.iloc[0]['count'],
        "queries_by_role": queries_by_role.to_dict('records'),
        "recent_queries": recent_queries.iloc[0]['count'],
        "timestamp": datetime.now().isoformat()
    }
    
    return stats

def init_db():
    """Initialize database tables"""
    conn = sqlite3.connect("query_logs.db")
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS query_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            role TEXT NOT NULL,
            query TEXT NOT NULL,
            timestamp DATETIME NOT NULL
        )
    """)
    
    conn.commit()
    conn.close()

# Initialize database
init_db()