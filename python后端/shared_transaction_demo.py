import sqlite3
from contextlib import contextmanager

@contextmanager
def db_session(conn):
    try:
        conn.execute("BEGIN")

        yield conn
        conn.commit()

    except Exception:
        conn.rollback()
        raise

class AccountRepository:

    def deduct(self, conn, name, amount):
        conn.execute(
            """
            UPDATE accounts
            SET balance = balance - ?
            WHERE name = ?
            """,
            (amount, name)
        )

    def deposit(self, conn, name, amount):
        conn.execute(
            """
            UPDATE accounts
            SET balance = balance + ?
            WHERE name = ?
            """,
            (amount, name)
        )

class TransferService:

    def __init__(self, repo):
        self.repo = repo

    def transfer(self, conn, from_name, to_name, amount , simulate_failure = False):
        self.repo.deduct(conn, from_name, amount)
        if simulate_failure:
            raise ValueError("模拟转账失败")

        self.repo.deposit(conn, to_name, amount)

def get_balances(conn):
        return dict(        #dict() 是 Python 内置的字典构造函数，用于创建字典
            conn.execute(
                "SELECT name , balance FROM accounts"
            ).fetchall()
        )

def main():
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute("""
            CREATE TABLE accounts (
                name TEXT PRIMARY KEY,
                balance INTEGER NOT NULL
            )
        """)
        conn.executemany(
            "INSERT INTO accounts(name , balance) VALUES (? , ?)",
            [
                ("Tom", 1000),
                ("Jack" , 500)
            ]
        )
        conn.commit()

        repo = AccountRepository()
        service = TransferService(repo)

        print("初始金额为：" , get_balances(conn))

        try:
            with db_session(conn) as session:
                service.transfer(
                    session,
                    "Tom",
                    "Jack",
                    200,
                    simulate_failure = True
                )
        except ValueError as e:
            print("捕获异常：" , e)

        print("失败回滚后：" , get_balances(conn))

        with db_session(conn) as session:
            service.transfer(
                session,
                "Tom",
                "Jack",
                200
            )

            print("成功提交后：" , get_balances(conn))

    finally:
        conn.close()

if __name__ == "__main__":
    main()


