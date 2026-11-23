
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, text

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

password = os.getenv("PG_DB_PASSWORD")

if not password:
    raise RuntimeError("缺少 PG_DB_PASSWORD")


# 2. 构造 PostgreSQL 连接地址
url = URL.create(
    drivername="postgresql+psycopg",
    username=os.getenv("PG_DB_USER" , "postgres"),
    password=password,
    host=os.getenv("PG_DB_HOST", "localhost"),
    port=int(os.getenv("PG_DB_PORT", 5432)),
    database=os.getenv("PG_DB_NAME", "day43_lab")
)

# 3. 创建 SQLAlchemy Engine
engine = create_engine(
    url,
    echo=True,
    pool_pre_ping=True,
)

# 4. 连接数据库并执行查询
try:
    with engine.connect() as conn:
        result = conn.execute(
            text(
                "SELECT current_user , current_database()"
            )
        ).one()

        print("CURRENT USER:", result[0])
        print("DATABASE:", result[1])

finally:
    engine.dispose()
