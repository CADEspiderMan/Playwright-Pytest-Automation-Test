from pathlib import Path

from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import Session

from orm_models import StudentORM

BASE_DIR = Path(__file__).resolve().parent

# 只读取已经备份好的数据库
DB_PATH = BASE_DIR / "student_backup_day41.db"

# SQLite 只读连接，避免测试期间意外写入
DATABASE_URL = (
    f"sqlite:///file:{DB_PATH.as_posix()}?mode=ro&uri=true"
)

engine = create_engine(DATABASE_URL)

try:
    with engine.connect() as conn:
        integrity = conn.exec_driver_sql(
            "PRAGMA integrity_check"
        ).scalar_one()

        print("INTEGRITY:", integrity)

        assert integrity == "ok"

    with Session(engine) as session:
        total = session.scalar(
            select(func.count()).select_from(StudentORM)
        )

        students = session.scalars(
            select(StudentORM)
            .order_by(StudentORM.id)
            .limit(5)
        ).all()

        print("ORM TOTAL:", total)

        for student in students:
            print(
                student.id,
                student.name,
                student.age
            )

        assert total == 12

finally:
    engine.dispose()