import sqlite3
from contextlib import contextmanager
from models import Student
from sqlalchemy.engine import row

from config import DATABASE_PATH

def get_connection():  # 接受参数时才需要self
    return sqlite3.connect(DATABASE_PATH)

#明确执行自动调用 close() 且支持统一管理连接生命周期
#       为了使用统一的数据库连接管理方式。
@contextmanager
#提供管理 with 代码块进入和退出的机制
def db_session():
#重复工作全部由 db_session() 管理
    conn = get_connection()
    try:
        yield conn          #数据库连接交给conn    并且停止当前函数 直到全部运行完
        #yield 前面负责准备资源，yield 把资源交出去，恢复执行后负责收尾；finally 保证清理。
        conn.commit()
    except Exception:
        conn.rollback()     #先尝试回滚事务，再将原来的异常继续向外传递
        #rollback() 只能撤销当前事务中尚未提交的修改，不能撤销之前已经提交的事务
        raise
    finally:                #不管执行成功还是发生异常，都会尝试关闭连接。
        conn.close()

def init_db(session_factory = None):         #   self        → 当前这个 StudentRepository 对象
    factory = session_factory if session_factory is not None else db_session
    with factory() as conn:
        # cursor = conn.cursor()
        conn.execute("""
            CREATE TABLE IF NOT EXISTS students(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            NAME TEXT NOT NULL,
            age INTEGER NOT NULL
            )
        """)
        # conn.commit()

class StudentRepository:
    def __init__(self , session_factory = None):        #可以连接不同的数据库
        self.session_factory = (
            session_factory if session_factory is not None
            else db_session
        )
    #项目重构
    @staticmethod
    #将用户输入中的特殊字符转义
    def _escape_like(value: str) -> str:
        return (
            value
            .replace("\\", "\\\\")
            .replace("%", "\\%")
            .replace("_", "\\_")
        )

    def _build_filter(          #“  _ ” : 这是供内部使用的辅助方法，属于命名约定
            self,
            name : str | None = None,
            min_age : int | None = None
    ):
        conditions = []
        params = []
        if name is not None:
            conditions.append("name LIKE ? ESCAPE '\\'")       #\\ 表示一个实际的反斜杠字符
            escaped_name = self._escape_like(name)
            params.append(f"%{escaped_name}%")
        if min_age is not None:
            conditions.append("age >= ?")
            params.append(min_age)

        if conditions:
            where_clause = " WHERE " + " AND ".join(conditions)
        else:
            where_clause = ""
        return where_clause, params

    def get_students_page(
            self,
            limit: int,
            offset: int,
            name: str | None = None,       #用户没有启用这些条件
            min_age: int | None = None
    ):
        where_clause, params = self._build_filter(
            name=name,
            min_age=min_age
        )

        sql = (
                "SELECT id, name, age FROM students"
                + where_clause
                + " ORDER BY id LIMIT ? OFFSET ?"
        )

        query_params = [*params, limit, offset]     #会将列表中的元素展开

        with self.session_factory() as conn:
            cursor = conn.cursor()
            cursor.execute(sql, query_params)

            rows = cursor.fetchall()

            return [
                {
                    "id": row[0],
                    "name": row[1],
                    "age": row[2]
                }
                for row in rows
            ]

    def count_students(
            self,
            name: str | None = None,
            min_age: int | None = None
    ):
        where_clause, params = self._build_filter(
            name=name,
            min_age=min_age
        )

        sql = "SELECT COUNT(*) FROM students" + where_clause

        with self.session_factory() as conn:
            cursor = conn.cursor()
            cursor.execute(sql, params)

            return cursor.fetchone()[0]

    def add_student(self , student):
            with self.session_factory() as conn:
                # conn = sqlite3.connect("student.db")
                cursor = conn.cursor()
                cursor.execute("""INSERT INTO students(NAME, AGE) VALUES (?, ?)""" , (student.name, student.age)
                )
    #插入数据库之后，SQLite 已经自动生成了 id，那我们怎么把这个 id 拿回来？ ->      cursor.lastrowid
                #conn.close()
                # conn.commit()

                student.id = cursor.lastrowid       #这样子添加的学生就自动生成了id  取得 SQLite 生成的主键
            return student

    def find_by_name(self , student):   #形参名字只是一个局部变量名 传入的可以是student的任何一个属性
            with self.session_factory() as conn:
                cursor = conn.cursor()
            # conn = sqlite3.connect("student.db")
            # cursor = conn.cursor()
                cursor.execute("""SELECT * FROM students WHERE name = ?""", (student,))
                # conn.commit()
                row = cursor.fetchone()
            # conn.close()
            return row              #None 本身可能就是一种正常业务结果

    def find_by_id(self, student_id):
        with self.session_factory() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, age FROM students WHERE id = ?",(student_id,))
            # conn.commit()
            row = cursor.fetchone()

        return row

    def delete_by_id(self ,  student_id):
            with self.session_factory() as conn:
                cursor = conn.cursor()
        #   conn = sqlite3.connect("student.db")
                cursor.execute("""DELETE FROM students WHERE id = ?""", (student_id,))
    # 怎么判断究竟删除了几条数据 : cursor.rowcount
            #conn.close()
                # conn.commit()
                deleted_count = cursor.rowcount

            return deleted_count

    def update_student(self , student):
            with self.session_factory() as conn:
            # conn = sqlite3.connect("student.db")
                cursor = conn.cursor()
                cursor.execute("UPDATE students SET name = ? , age = ? WHERE id = ?" ,
                               (student.name , student.age, student.id))
                # conn.close()
                # conn.commit()

                updated_count = cursor.rowcount
            return updated_count

    def get_all_students(self):
        with self.session_factory() as conn:
            cursor = conn.cursor()

            cursor.execute(
                "SELECT id, name, age FROM students"
            )

            rows = cursor.fetchall()

            students = []

            for row in rows:
                students.append({
                    "id": row[0],
                    "name": row[1],
                    "age": row[2]
                })

            return students