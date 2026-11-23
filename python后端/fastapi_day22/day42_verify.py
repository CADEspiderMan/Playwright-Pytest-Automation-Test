import sqlite3
from pathlib import Path

db_path = Path(__file__).resolve().with_name("day42_alembic_lab.db")
conn = sqlite3.connect(db_path)
try:
    print("数据库路径：", db_path)

    cursor = conn.execute(
        "UPDATE students SET email = ? WHERE name = ?",
        ("tom@example.com", "Day42Tom")
    )

    print("更新行数：", cursor.rowcount)
    conn.commit
    # 查看迁移后的学生记录
    students = conn.execute(
        "SELECT id, name, age, email FROM students"
    ).fetchall()

    print("STUDENTS:", students)

finally:
    conn.close()