from pydantic import BaseModel, Field , ConfigDict

class StudentCreate(BaseModel):             #   POST请求体
    name: str = Field(min_length=3, max_length=15)
    age: int = Field(ge=6, le=60)

class StudentUpdate(BaseModel):             #   PUT请求体
    name: str = Field(min_length=3, max_length=15)
    age: int = Field(ge=6, le=60)
                        #       统一异常处理：避免重复代码
class StudentResponse(BaseModel):           #   HTTP响应
    id : int
    name : str
    age : int

    model_config = ConfigDict(from_attributes= True)            #不再需要手动构造字典
            #上面代码作用是    允许Pydantic 从普通 Python 对象的属性中读取数据
class StudentPageResponse(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[StudentResponse]


#response_model=StudentResponse的作用：
# 1、规定接口成功响应的数据结构。
# 2、验证接口返回的数据。
# 3、将支持的对象转换为符合响应模型的 JSON。
# 4、在 Swagger 中生成明确的响应结构说明。