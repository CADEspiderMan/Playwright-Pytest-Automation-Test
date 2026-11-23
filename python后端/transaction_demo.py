import sqlite3

def show_balances(conn , title):
    rows = conn.execute("SELECT name , balance FROM accounts ORDER BY name").fetchall()
    print(f"\n{title}")
    for name , balance in rows:
        print(f"{name}:{balance}元")

def main():
    conn = sqlite3.connect(":memory:")          #创建一个内存数据库
    try:
        cursor = conn.cursor()
        cursor.execute("""
         CREATE TABLE accounts (
                name TEXT PRIMARY KEY,
                balance INTEGER NOT NULL
            )
        """)

        conn.executemany(
            "INSERT INTO accounts(name , balance) VALUES (? , ?)",
            [
                ("Tom" , 1000),
                ("Jack" , 500)
            ]
        )
        conn.commit()
        show_balances(conn,"初始余额")

        # 实验 1：正常转账
        try:
            conn.execute("BEGIN")       #下面的 SQL 操作属于同一个事务

            conn.execute(
                "UPDATE accounts SET balance = balance - ? WHERE name = ?",
                (200, "Tom")
            )

            conn.execute(
                "UPDATE accounts SET balance = balance + ? WHERE name = ?",
                (200, "Jack")
            )

            conn.commit()
            print("\n实验 1：事务提交成功")

        except Exception:
            conn.rollback()
            raise

        show_balances(conn, "正常转账后的余额")

        # 先恢复原始余额，用于实验 2
        conn.execute(
            "UPDATE accounts SET balance = 1000 WHERE name = 'Tom'"
        )
        conn.execute(
            "UPDATE accounts SET balance = 500 WHERE name = 'Jack'"
        )
        conn.commit()

        # 实验 2：模拟转账失败
        try:
            conn.execute("BEGIN")

            conn.execute(
                "UPDATE accounts SET balance = balance - ? WHERE name = ?",
                (200, "Tom")
            )

            raise ValueError("模拟 Jack 收款失败")

            conn.execute(
                "UPDATE accounts SET balance = balance + ? WHERE name = ?",
                (200, "Jack")
            )

            conn.commit()

        except ValueError as e:
            print("\n实验 2：捕获异常：", e)
            conn.rollback()
            print("事务已回滚")

        show_balances(conn, "失败回滚后的余额")

    finally:
        conn.close()


if __name__ == "__main__":
    main()