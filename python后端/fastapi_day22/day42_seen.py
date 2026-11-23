import sqlite3

conn = sqlite3.connect("day42_alembic_lab.db")

try:
    conn.execute(
        "INSERT INTO students (name, age) VALUES (?, ?)",
        ("Day42Tom", 20)
    )
    conn.commit()
finally:
    conn.close()