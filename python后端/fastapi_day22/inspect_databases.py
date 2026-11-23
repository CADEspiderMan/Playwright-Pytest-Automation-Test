import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

databases = {
    "OLD": BASE_DIR / "student.db",
    "ORM": BASE_DIR / "day37_students.db",
}

for label, path in databases.items():
    print(f"\n===== {label} =====")
    print("PATH:", path)

    if not path.is_file():
        print("数据库文件不存在")
        continue

    # 只读连接，不会自动创建数据库
    with sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True) as conn:
        tables = conn.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' ORDER BY name"
        ).fetchall()

        print("TABLES:", tables)

        if ("students",) not in tables:
            print("没有 students 表")
            continue

        columns = conn.execute(
            "PRAGMA table_info(students)"
        ).fetchall()

        total = conn.execute(
            "SELECT COUNT(*) FROM students"
        ).fetchone()[0]

        samples = conn.execute(
            "SELECT id, name, age FROM students "
            "ORDER BY id LIMIT 5"
        ).fetchall()

        print("COLUMNS:", columns)
        print("TOTAL:", total)
        print("SAMPLES:", samples)