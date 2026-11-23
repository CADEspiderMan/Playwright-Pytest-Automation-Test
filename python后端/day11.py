                #   SQL
#一、查找
# select * from students where name = "Cade" and/or age = 20
# 二、添加
# INSERT INTO students (name, age) VALUES ('Alice', 21);
# 三、修改
# UPDATE students SET age = 24 WHERE name = 'Jack';
# 四、删除
# DELETE FROM students WHERE id = 3;

                #   SQLite
#   conn    → Python 与数据库的连接
#   cursor  → 通过连接执行 SQL 的工具

# conn.commit()      → 把 INSERT / UPDATE / DELETE 的修改提交
# cursor.fetchall()  → 把 SELECT 查询到的数据取出来

# execute() → 执行数据库操作

#           execute(
#               SQL字符串,             "INSERT INTO students VALUES(name)",
#               Python参数             (name,)
#           )
# commit()  → 确认并提交修改
#     student = cursor.fetchone() → 一条
#     student = cursor.fetchall() → 全部

#   fetchone()  # 查不到 → None
#   fetchall()  # 查不到 → []

                #     数据库基本概念
                #         ↓
                # 表 / 行 / 列 / 主键
                #         ↓
                #     SQL CRUD
                #         ├─ INSERT
                #         ├─ SELECT
                #         ├─ UPDATE
                #         └─ DELETE
                #         ↓
                #     Python sqlite3
                #         ↓
                #     conn / cursor
                #         ↓
                #     参数化 SQL：?
                #         ↓
                #     commit()
                #         ↓
                #     fetchone() / fetchall()         一条/全部

# INSERT / UPDATE / DELETE → 修改数据 → commit()
# SELECT → 查询数据 → fetchone() / fetchall()
# conn   → 数据库连接
# cursor → 执行 SQL

# 详细看“database_demo.py”