import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import URL , create_engine
from sqlalchemy.orm import sessionmaker

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# 读取数据库配置
DB_HOST = os.getenv("PG_DB_HOST", "localhost")
DB_PORT = int(os.getenv("PG_DB_PORT", "5432"))
DB_NAME = os.getenv("PG_DB_NAME", "day43_lab")
DB_USER = os.getenv("PG_DB_USER", "day43_app")
DB_PASSWORD = os.getenv("PG_DB_PASSWORD")

if not DB_PASSWORD:
    raise RuntimeError("缺少 PG_DB_PASSWORD")

# 构造连接地址
DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
)

# 统一创建 Engine
engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True,     #连接池取连接时检查连接是否仍然可用
)

# 统一创建 Session 工厂
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False, #提交事务后，不自动将 Session 中对象的属性标记为过期
)

