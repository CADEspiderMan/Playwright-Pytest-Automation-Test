from dataclasses import Field

# StudentCreate：负责验证新增学生时提交的数据。
from pydantic import BaseModel
class StudentCreate(BaseModel):
    name : str = Field(min_length = 3 , max_length = 15)
    age : int = Field(ge = 6 , le = 60)

student = StudentCreate(
    name = "Cade",
    age = 21
)
print(student)
print(type(student))
print(student.age)