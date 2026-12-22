import os, sys
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()
engine = create_engine(os.environ["DATABASE_URL"])

def run_sql_file(path):
    with engine.begin() as conn:
        conn.exec_driver_sql(Path(path).read_text(encoding ="utf-8"))

if __name__ == "__main__":
    run_sql_file(sys.argv[1])