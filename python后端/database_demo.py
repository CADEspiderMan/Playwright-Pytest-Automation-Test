import sqlite3

conn = sqlite3.connect("student.db")        #Python 程序与数据库之间的一条连接。
cursor = conn.cursor()                      #连接SQL
cursor.execute("""                             
    CREATE TABLE IF NOT EXISTS students(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER NOT NULL
)
""")

cursor.execute("""
INSERT INTO students(name , age) VALUES ("Cade" , 20)
""")
cursor.execute("SELECT * FROM students")
students = cursor.fetchall()        #把剩余的所有查询结果取出来
print(students)

# 如果 age 是一个 Python 变量，你觉得怎么把它传给 SQL
                    #           参数化 SQL
age = 22

cursor.execute(
    "SELECT * FROM students WHERE age = ?",             #? 可以理解成一个占位符
    (age,)                                       #把 Python 变量 age 的值放到 ? 的位置  ","表示只有一个元素的元组
)

students = cursor.fetchall()
print(students)
conn.commit()       #确认并且提交修改
conn.close()