import sqlite3
from config import DATABASE_PATH

def get_connection():  # 接受参数时才需要self
    return sqlite3.connect(DATABASE_PATH)

def init_db():         #   self        → 当前这个 StudentRepository 对象
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            NAME TEXT NOT NULL,
            age INTEGER NOT NULL
            )
        """)
        conn.commit()

class StudentRepository:
    def add_student(self , student):
        try:
            with get_connection() as conn:
                # conn = sqlite3.connect("student.db")
                cursor = conn.cursor()
                cursor.execute("""INSERT INTO students(NAME, AGE) VALUES (?, ?)""" , (student.name, student.age)
                )
    #插入数据库之后，SQLite 已经自动生成了 id，那我们怎么把这个 id 拿回来？ ->      cursor.lastrowid
                #conn.close()
                conn.commit()

            student.id = cursor.lastrowid       #这样子添加的学生就自动生成了id
        except sqlite3.Error as e:
            print("数据库操作失败" , e)
            return None

    def find_by_name(self , student):   #形参名字只是一个局部变量名 传入的可以是student的任何一个属性
        try:
            with get_connection() as conn:
                cursor = conn.cursor()
            # conn = sqlite3.connect("student.db")
            # cursor = conn.cursor()
                cursor.execute("""SELECT * FROM students WHERE name = ?""", (student,))
                conn.commit()
                row = cursor.fetchone()
            # conn.close()
            return row              #None 本身可能就是一种正常业务结果
        except sqlite3.Error as e:          #   SQLite 数据库操作出了问题，就进入这里
            print("数据库操作失败" , e)
            raise               #：让异常继续抛出去 直接把异常显示出来

    def find_by_id(self, student_id):
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, age FROM students WHERE id = ?",(student_id,))
            conn.commit()
            row = cursor.fetchone()

            return row

    def delete_by_id(self ,  student_id):
        try:
            with get_connection() as conn:
                cursor = conn.cursor()
        #   conn = sqlite3.connect("student.db")
                cursor.execute("""DELETE FROM students WHERE id = ?""", (student_id,))
    # 怎么判断究竟删除了几条数据 : cursor.rowcount
            #conn.close()
            conn.commit()
            deleted_count = cursor.rowcount
            return deleted_count
        except sqlite3.Error as e:
            print("数据库操作失败" , e)
            return None

    def update_student(self , student):
        try:
            with get_connection() as conn:
            # conn = sqlite3.connect("student.db")
                cursor = conn.cursor()
                cursor.execute("UPDATE students SET name = ? , age = ? WHERE id = ?" ,
                               (student.name , student.age, student.id))
                # conn.close()
                conn.commit()

                updated_count = cursor.rowcount
            return updated_count
        except sqlite3.Error as e:
            print("数据库操作失败" , e)
            return None

    def get_all_students(self):
        try:
            with get_connection() as conn:

                # conn = sqlite3.connect("student.db")
                cursor = conn.cursor()
                cursor.execute("""SELECT id , name , age FROM students ORDER BY id""")      #ORDER BY id : 按照 ID 从小到大排列
                conn.commit()
            rows = cursor.fetchall()
            # conn.close()
            return rows
        except sqlite3.Error as e:
            print("数据库操作失败" , e)
            raise