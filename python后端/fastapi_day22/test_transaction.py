import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import contextmanager


@contextmanager
def test_session(db_path):
    conn = sqlite3.connect(db_path)

    try:
        yield conn
        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


with TemporaryDirectory() as temp_dir:
    db_path = Path(temp_dir) / "test_student.db"

    # 1. 初始化测试表
    with test_session(db_path) as conn:
        conn.execute("""
            CREATE TABLE students (
                id INTEGER PRIMARY KEY,
                name TEXT,
                age INTEGER
            )
        """)

    # 2. 故意让第二条 SQL 出错
    try:
        with test_session(db_path) as conn:
            conn.execute(
                "INSERT INTO students (name, age) VALUES (?, ?)",
                ("RollbackTest", 20)
            )

            conn.execute(
                "INSERT INTO not_existing_table VALUES (1)"
            )

    except sqlite3.Error as e:
        print("捕获到数据库异常：", e)

    # 3. 检查第一条 INSERT 是否回滚
    with test_session(db_path) as conn:
        rows = conn.execute(
            "SELECT id, name, age FROM students"
        ).fetchall()

    print("最终数据库内容：", rows)