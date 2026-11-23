                #           response_model：规范返回数据
                #                   接口
from fastapi import APIRouter ,HTTPException , Depends
from manager import StudentManager
from models import Student
from schemas import StudentPageResponse , StudentCreate , StudentUpdate , StudentResponse
from dependencies import get_manager
from exceptions import StudentAlreadyExistsError , StudentNotFoundError
from fastapi import Query
from database import StudentRepository
from dependencies import get_student_writer
from collections.abc import Callable
from dependencies import get_student_updater , get_student_deleter
router = APIRouter()

manager = StudentManager()

@router.get(
    "/students",
    response_model = StudentPageResponse,          #这个接口返回的是 StudentResponse 对象组成的列表
    #   规范接口返回的数据
    summary = "分页查询学生",     #描述接口的主要用途
    description = "支持按照姓名和最小年龄筛选学生，并返回符合条件的总数及当前页数据。",      #更详细的使用说明
    tags = ["学生管理"]         #多个相关接口归为同一个类别
)
def get_students(
        manager: StudentManager = Depends(get_manager),      #   FastAPI 提供路由函数
        limit: int = Query(default = 10 , ge = 1 , le = 100 , description = "每页返回数量(范围1~100)") ,
        offset: int = Query(default = 0 , ge = 0 , description = "跳过的记录数量"),
        name: str | None = Query(default=None , description= "姓名(包含匹配)"),         #姓名是可选的字符串参数
        min_age: int | None = Query(default=None, ge=0 , description= "筛选不小于该年龄的学生") ,
):
        return manager.get_students_page(
            limit = limit,
            offset = offset,
            name = name,
            min_age = min_age
        )

    # result = []
    #
    # for student in students:
    #     result.append({
    #         "id": student.id,
    #         "name": student.name,
    #         "age": student.age
    #     })
    # return result             #因为schemas.py自动生成字典

@router.post("/students",
             status_code=201,
             response_model=StudentResponse,
             summary = "增添一名学生",
             description = "增加一名学生，输入姓名和年龄后放在末尾处",
             tags = ["学生管理"]
             )
def create_student(
    student_data: StudentCreate,
    writer: Callable = Depends(get_student_writer)
):
    student = Student(
        None,
        student_data.name,
        student_data.age
    )

    result = writer(student)

    return result

@router.get(""
            "/students/{student_id}",
            response_model=StudentResponse,          #为了把下面的字典去除
            summary = "查询一名学生",
            description = "输入学生的学号，来查看学生的信息(姓名、年龄)",
            tags = ["学生管理"]
            )              #获取
def get_student(
        student_id: int,
        manager: StudentManager = Depends(get_manager)):
        return manager.get_student_by_id(student_id)
    # return {
    #     "id": student.id,
    #     "name": student.name,
    #     "age": student.age
    # }

@router.put(
    "/students/{student_id}",
    response_model=StudentResponse,
    summary = "更新学生信息",
    description = "学生信息错误时输入学生id，修改信息(姓名、年龄)",
    tags = ["学生管理"]
)                  #更新
def update_student(
        student_id: int,
        student_data: StudentUpdate,
        updater: Callable = Depends(get_student_updater)
):

    student = Student(
        student_id,
        student_data.name,
        student_data.age
    )
    result = updater(student)
    return result
    # {
    #     "id": result.id,
    #     "name": result.name,
    #     "age": result.age
    # }

@router.delete("/students/{student_id}" ,
               status_code = 204,
               summary = "删除学生信息",
               description = "输入学生的id，之后删除学生的所有信息(姓名、年龄)",
               tags = ["学生管理"]
               )           #删除
def delete_student(
        student_id: int,
        deleter: Callable = Depends(get_student_deleter)
):
    result = deleter(student_id)
    return result