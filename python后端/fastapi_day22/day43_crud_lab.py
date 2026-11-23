from sqlalchemy import select
from sqlalchemy.orm import Session

from day43_orm_lab import Day43Student, engine

with Session(engine) as session:
    student = Day43Student(
        name = "Day43Tom",
        age = 21
    )
    try:
        session.add(student)
        session.commit()
        print("新增学生ID：" , student.id)
    except Exception:
        session.rollback()
        raise

with Session(engine) as session:
    try:
        stmt = select(Day43Student).where(Day43Student.name == "Day43Tom")
        student = session.scalar(stmt)

        if student is not None:
            print("查询学生：")
            print(student.id , student.name , student.age)
    except Exception:
        session.rollback()
        raise