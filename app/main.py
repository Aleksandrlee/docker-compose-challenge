import os
import time
from datetime import datetime, timezone

import psycopg2
from fastapi import FastAPI

app = FastAPI()

DB_HOST = os.getenv("DB_HOST", "db")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("POSTGRES_DB")
DB_USER = os.getenv("POSTGRES_USER")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD")


def get_conn_with_retry(retries=30, delay=1):
    for _ in range(retries):
        try:
            return psycopg2.connect(
                host=DB_HOST,
                port=DB_PORT,
                dbname=DB_NAME,
                user=DB_USER,
                password=DB_PASSWORD,
            )
        except:
            time.sleep(delay)
    raise Exception("DB not available")


@app.get("/")
def root():
    conn = get_conn_with_retry()
    with conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS visits (
                    id SERIAL PRIMARY KEY,
                    visited_at TIMESTAMPTZ NOT NULL
                );
            """)
            cur.execute(
                "INSERT INTO visits (visited_at) VALUES (%s);",
                (datetime.now(timezone.utc),)
            )
            cur.execute("SELECT COUNT(*) FROM visits;")
            count = cur.fetchone()[0]
    conn.close()
    return f"Hello! I have been visited {count} times"
