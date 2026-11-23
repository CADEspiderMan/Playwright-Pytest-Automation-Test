        #               Pydantic 数据校验入门
    #new question: 用户提交的数据，怎样才能自动检查是否合法，而不是每次都自己写一堆 if？
#目标：
# 1、理解 Pydantic 和 BaseModel。
# 2、学会使用类型注解检查输入数据。
# 3、学习 Field()，限制年龄、姓名等字段。
# 4、把 Pydantic 引入学生管理项目，为 FastAPI 做准备。

# Pydantic 不只是检查类型，还能在允许的情况下自动转换类型
        #               认识 BaseModel

# class Student:
#     def __init__(self, name, age):
#         self.name = name
#         self.age = age
# 变为：
# from pydantic import BaseModel
#
# class StudentCreate(BaseModel):
#     name: str             类型注解，并不是赋值
#     age: int
        #               Field 字段约束

# age : int = Field(ge=0)
# 参数	含义	        示例
# gt	大于	        gt=0
# ge	大于等于	    ge=0
# lt	小于	        lt=100
# le	小于等于	    le=100

# name : str = Field(min_length=2, max_length=20)

        #           Pydantic 对象和 Python 字典的区别
# 将 Pydantic 模型中的数据转换成 Python 字典 : data = student.model_dump()      dict
# StudentCreate 对象
#        ↓
#    model_dump()
#        ↓
#     Python dict
#   将 Pydantic 模型中的数据转换成 Json字符串 : student.model_dump_json()        str
        #                   Pydantic 的错误处理 : ValidationError

# except ValidationError as e:
#     print("数据验证失败")
#     print(e)

        #                   查看具体的验证错误  : e.errors()
# except ValidationError as e:
#     for error in e.errors():
#         print(error["loc"], error["msg"])       error["loc"]：哪个字段出了问题。
                                                # error["msg"]：为什么验证失败。

        #                   整合学生管理项目

            # BaseModel：定义数据校验模型。

            # Field()：规定字段长度和数值范围。

            # model_dump()：将 Pydantic 对象转成字典。

            # model_dump_json()：将模型数据序列化为 JSON 字符串。

            # ValidationError：  处理数据验证失败。

            # schemas.py：       专门存放输入、输出数据模型。