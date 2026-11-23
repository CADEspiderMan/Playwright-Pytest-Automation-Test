import sqlite3

conn = sqlite3.connect("day42_downgrade_lab.db")

try:
    print(conn.execute(
        "PRAGMA table_info(students)"
    ).fetchall()
    )

    print(conn.execute(
        "SELECT id, name, age FROM students"
    ).fetchall()
    )

finally:
    conn.close()