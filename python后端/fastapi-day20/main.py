from fastapi import FastAPI, HTTPException
from models import Student
from manager import StudentManager
from database import init_db
from schemas import StudentCreate , StudentUpdate
from exceptions import StudentAlreadyExistsError , StudentNotFoundError


#启动网址 ： python -m uvicorn main:app --reload --port 8002
app = FastAPI()

init_db()
manager = StudentManager()

@app.post("/students" , status_code = 201)          #创建
def create_student(student_data: StudentCreate):
    student = Student (
        None,
        student_data.name,
        student_data.age
    )
    try:
        result = manager.add_student(student)
    except StudentAlreadyExistsError:
        raise HTTPException(status_code=409, detail="学生已存在")        #409 Conflict（资源冲突）

    return {
        "id": result.id,
        "name": result.name,
    }

@app.get("/students")                   #得到
def get_students():
    students = manager.get_all_students()

    result = []

    for student in students:
        result.append({
            "id": student.id,
            "name": student.name,
            "age": student.age
        })

    return result

@app.get("/students/{student_id}")              #获取
def get_student(student_id: int):
    try:
        student = manager.get_student_by_id(student_id)

    except StudentNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="学生不存在"
        )

    return {
        "id": student.id,
        "name": student.name,
        "age": student.age
    }

@app.put("/students/{student_id}")                  #更新
def update_student(student_id: int, student_data: StudentUpdate):

    student = Student(
        student_id,
        student_data.name,
        student_data.age
    )

    try:
        result = manager.update_student(student)

    except StudentNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="学生不存在"
        )

    return {
        "id": result.id,
        "name": result.name,
        "age": result.age
    }

@app.delete("/students/{student_id}" , status_code = 204)           #删除
def delete_student(student_id: int):
    try:
        manager.delete_student(student_id)

    except StudentNotFoundError:
        raise HTTPException(
            status_code = 404,
            detail = "学生不存在"
        )
