import os
from getpass import getpass

from alembic import context
from sqlalchemy import URL, create_engine, text
from sqlalchemy.pool import NullPool

from day44_models import Day44Base


config = context.config

target_metadata = Day44Base.metadata

VERSION_TABLE = "day44_alembic_version"


def include_name(name, type_, parent_names):
    if type_ == "table":
        return name == "day44_notes"
    return True


def run_migrations_online():
    password = getpass("PostgreSQL 管理员密码: ")

    url = URL.create(
        drivername="postgresql+psycopg",
        username="postgres",
        password=password,
        host="localhost",
        port=5432,
        database="day44_lab",
    )

    engine = create_engine(
        url,
        poolclass=NullPool,
    )

    try:
        with engine.connect() as connection:
            database = connection.execute(
                text("SELECT current_database()")
            ).scalar_one()

            if database != "day44_lab":
                raise RuntimeError(
                    "数据库不是 day44_lab，已停止迁移"
                )

            connection.commit()
            connection
            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                include_name=include_name,
                include_schemas=False,
                compare_type=True,
                version_table="day44_alembic_version",
            )

            print("DEBUG: 准备进入迁移")

            with context.begin_transaction():
                context.run_migrations()

            print("DEBUG: 迁移执行结束")

    finally:
        engine.dispose()

if context.is_offline_mode():
    raise RuntimeError(
        "Day 44 实验不支持离线迁移"
    )
else:
    run_migrations_online()
