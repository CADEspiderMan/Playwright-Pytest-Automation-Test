import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import URL , create_engine
from sqlalchemy.orm import sessionmaker

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

DB_NAME = os.getenv("DAY44_DB_NAME", "day44_lab")
DB_USER = os.getenv("DAY44_DB_USER", "day44_app")
DB_PASSWORD = os.getenv("DAY44_DB_PASSWORD")

if not DB_PASSWORD:
    raise RuntimeError("缺少 DAY44_DB_PASSWORD")

DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=DB_USER,
    password=DB_PASSWORD,
    host = "localhost",
    port = 5432,
    database=DB_NAME,

)

test_engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    expire_on_commit=False,
)

