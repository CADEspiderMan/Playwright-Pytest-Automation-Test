import pytest
import sqlite3

@pytest.fixture
def conn():
    connection = sqlite3.connect(":memory:")
    connection.execute("""
    CREATE TABLE accounts(
        name TEXT PRIMARY KEY,
        balance INTEGER NOT NULL
    )
    """)

    connection.executemany(
        "INSERT INTO accounts(name , balance) VALUES (? , ? )",
        [
            ("Tom" , 1000),
            ("Jack" , 500)
        ]
    )           #多组参数重复执行同一条 SQL

    connection.commit()
    yield connection        #已经初始化好的数据库连接交给测试函数使用
    connection.close()

def test_transaction_success(conn):
    conn.execute("BEGIN")

    conn.execute(
        "UPDATE accounts SET balance = balance - ? WHERE name =  ?",
        (200 , "Tom")
    )
    conn.execute(
        "UPDATE accounts SET balance = balance + ? WHERE name =  ?",
        (200 , "Jack")
    )
    conn.commit()

    tom_balance = conn.execute(
        "SELECT balance FROM accounts WHERE name = ? ",
        ("Tom" , )
    ).fetchone()[0]
    jack_balance = conn.execute(
        "SELECT balance FROM accounts WHERE name = ? ",
        ("Jack" , )
    ).fetchone()[0]

    assert tom_balance == 800
    assert jack_balance == 700

def test_transaction_rollback(conn):
    with pytest.raises(ValueError):
        try:
            conn.execute("BEGIN")
            conn.execute(
                "UPDATE accounts SET balance = balance - ? WHERE name =  ?",
                (200 , "Tom")
            )
            raise ValueError("模拟转账失败")

        except ValueError:
            conn.rollback()
            raise       #既需要回滚事务，也希望把原来的异常继续传递出去

        tom_balance = conn.execute(
            "SELECT balance FROM accounts WHERE name = ? ",
            ("Tom" , )
        )
        jack_balance = conn.execute(
            "SELECT balance FROM accounts WHERE name = ? ",
            ("Jack" , )
        )

        assert tom_balance == 1000
        assert jack_balance == 500