#!/usr/bin/env python3

import os
import sys
import pandas as pd
from sqlalchemy import create_engine, text

CSV_URL = "https://people.sc.fsu.edu/~jburkardt/data/csv/hw_200.csv"

DB_CONFIG = {
    "username": os.getenv("PGUSER", "postgres"),         
    "password": os.getenv("PGPASSWORD", "admin"),  
    "host": os.getenv("PGHOST", "localhost"),              
    "port": int(os.getenv("PGPORT", "5432")),              
    "database": os.getenv("PGDATABASE", "etl_course"), 
}

def main() -> int:
    print(f"Reading CSV from: {CSV_URL}")
    df = pd.read_csv(CSV_URL)

    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(r"[^a-z0-9]+", "_", regex=True)
        .str.strip("_")
    )

    if "index" in df.columns:
        df = df.rename(columns={"index": "row_id"})

    for col in df.columns:
        if df[col].dtype == "object":
            df[col] = pd.to_numeric(df[col], errors="ignore")

    username = DB_CONFIG["username"]
    password = DB_CONFIG["password"]
    host = DB_CONFIG["host"]
    port = DB_CONFIG["port"]
    database = DB_CONFIG["database"]

    if any(x in ("your_password", "your_database") for x in (password, database)):
        print("Please edit DB_CONFIG with your real 'password' and 'database' (or set PG* env vars).", file=sys.stderr)
        return 2

    conn_str = f"postgresql+psycopg2://{username}:{password}@{host}:{port}/{database}"
    print(f"Connecting to PostgreSQL at {host}:{port}/{database} as {username} ...")

    engine = create_engine(conn_str, pool_pre_ping=True, future=True)

    with engine.begin() as conn:
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS raw_data;"))
        df.to_sql(
            "students_data",
            con=conn,
            schema="raw_data",
            if_exists="replace",
            index=False,
        )

    print(f"Success! Loaded {len(df)} rows into raw_data.students_data")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
