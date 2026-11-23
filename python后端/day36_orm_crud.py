from sqlalchemy.orm import Session
from day35_orm_demo import (
    Student,
    engine,
    Base
)

#   Create——创建学生
def create_student(session : Session ,
                   name : str ,
                   age : int
):

    student = Student(name=name, age=age)

    session.add(student)
    session.flush()

    return student.id

#   Read——按照 ID 查询学生
def get_student(
        session : Session ,
        student_id: int
):
    student = session.get(Student, student_id)

    if student is None:
        return None

    return {
        "id": student.id,
        "name": student.name,
        "age": student.age
    }

#   Update——修改学生信息
def update_student(session : Session ,
                   student_id: int,
                   new_age: int
):
    student = session.get(Student, student_id)

    if student is None:
        return False

    student.age= new_age

    return True

#   Delete——删除学生
def delete_student(
        session : Session,
        student_id: int
):
    student = session.get(Student, student_id)
    if student is None:
        return False
    session.delete(student)     #会标记这个 ORM 对象需要删除。

    return True

def main():
    # 1. 创建学生
    student_id = create_student("Alice", 21)
    print("创建学生 ID：", student_id)

    # 2. 查询学生
    student = get_student(student_id)
    print("创建后查询：", student)

    # 3. 修改学生年龄
    updated = update_student(student_id, 22)
    print("修改是否成功：", updated)

    # 4. 再次查询
    student = get_student(student_id)
    print("修改后查询：", student)

    # 5. 删除学生
    deleted = delete_student(student_id)
    print("删除是否成功：", deleted)

    # 6. 再次查询
    student = get_student(student_id)
    print("删除后查询：", student)


if __name__ == "__main__":
    main()

#方法	        核心作用	                        常见 SQL	                            是否提交事务
# add()	      把对象加入 Session	            通常暂不执行	                                否
# flush()	将待处理修改同步到数据库	         INSERT、UPDATE、DELETE	                    否
# refresh()	从数据库重新读取对象字段	            SELECT	                                否
# commit()	        提交事务	                必要时先 flush，再 COMMIT	                    是
# rollback()	撤销当前事务尚未提交的修改	             ROLLBACK	                        否

#flush()和refresh()的区别：前面是改变信息 后面是读取保存的数据库信息