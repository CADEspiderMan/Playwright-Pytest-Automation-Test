import os

from sqlalchemy import URL , String , create_engine
from sqlalchemy.orm import DeclarativeBase , Mapped , mapped_column
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().with_name(".env"))

class LaberBase(DeclarativeBase):
    pass

class Day43Student(LaberBase):
    __tablename__ = "day43_student"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50) , nullable=False)
    age: Mapped[int] = mapped_column()

password = os.getenv("PG_DB_PASSWORD")
if not password:
    raise RuntimeError("请先设置 PG_DB_PASSWORD 环境变量")

url = URL.create(
    drivername="postgresql+psycopg",
    username=os.getenv("PG_DB_USER", "day43_app"),
    password=os.getenv("PG_DB_PASSWORD"),
    host=os.getenv("PG_DB_HOST", "localhost"),
    port=int(os.getenv("PG_DB_PORT", "5432")),
    database=os.getenv("PG_DB_NAME", "day43_lab"),
)

engine = create_engine(
    url , echo = True , pool_pre_ping = True
)

try:
    LaberBase.metadata.create_all(engine)
    print("ORM学生实验表已就绪")
finally:
    engine.dispose()