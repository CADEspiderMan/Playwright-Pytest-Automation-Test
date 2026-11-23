from pydantic import BaseModel, Field, ValidationError


class StudentCreate(BaseModel):
    name: str = Field(min_length=3, max_length=15)
    age: int = Field(ge=6, le=60)


test_cases = [
    {"name": "Alice", "age": 20},
    {"name": "A", "age": -5}
]

for data in test_cases:
    try:
        student = StudentCreate(**data)
        print("验证成功：", student.model_dump())

    except ValidationError as e:
        print("验证失败：")
        for error in e.errors():
            print(error["loc"], error["msg"])