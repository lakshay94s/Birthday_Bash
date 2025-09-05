import os
import pyodbc
from dotenv import load_dotenv
import pandas as pd

load_dotenv()

def get_connection():
    conn = pyodbc.connect(
        f"DRIVER={{{os.getenv('AZURE_SQL_DRIVER')}}};"
        f"SERVER={os.getenv('AZURE_SQL_SERVER')};"
        f"DATABASE={os.getenv('AZURE_SQL_DB')};"
        f"UID={os.getenv('AZURE_SQL_USER')};"
        f"PWD={os.getenv('AZURE_SQL_PASSWORD')}"
    )
    return conn

def insert_user(unique_id, name, nickname, ans1, ans2, ans3, ans4, ans5, ans6, score):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO dbo.users 
            ([unique_id], [name], [nickname], [ans1], [ans2], [ans3], [ans4], [ans5], [score], [ans6], [created_at])
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, GETDATE())
        """, (unique_id, name, nickname, ans1, ans2, ans3, ans4, ans5, score, ans6))
        conn.commit()
    except Exception as e:
        print(f"❌ Error inserting user {unique_id}: {e}")
        raise
    finally:
        cursor.close()
        conn.close()

def get_leaderboard():
    """
    Get latest highest score per user.
    """
    conn = get_connection()
    query = """
        SELECT name, nickname, score
        FROM (
            SELECT 
                unique_id,
                name, 
                nickname, 
                score,
                ROW_NUMBER() OVER (
                    PARTITION BY unique_id 
                    ORDER BY score DESC, created_at DESC
                ) AS rn
            FROM dbo.users
        ) t
        WHERE rn = 1
        ORDER BY score DESC, name;
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df
