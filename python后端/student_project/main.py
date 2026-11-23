from manager import *
from models import *
from database import *
from exceptions import (
    InvalidAgeError,
    StudentAlreadyExistsError
)
from schemas import *
from pydantic import *

init_db()
manager = StudentManager()

try:
    student_data = StudentCreate(
        name = "A",
        age = -5
    )
    print("添加成功")

    student = Student(
        None,
        student_data.name,
        student_data.age,
    )
    result =manager.add_student(student)
except ValidationError as e:
    print("数据验证失败")
    print(e)

except StudentAlreadyExistsError as e:
    print("业务验证失败：", e)

except InvalidAgeError as e:
    print("年龄错误" , e)

except StudentAlreadyExistsError as e:
    print("学生重复" , e)

student = manager.find_student("Cade")
print(type(student))
print(student)
print(student)

student.age = 23
manager.update_student(student)
print(student)

manager.delete_student(student)
print(manager.find_student("Cade"))