
from sqlalchemy.orm import Session

from models import Student


class StudentRepository:

    def __init__(self, session: Session):       #我们让它持有一次请求所用的 Session
        self.session = session

    def create_student(self, name: str, age: int):
        student = Student(
            name=name,
            age=age
        )

        self.session.add(student)
        self.session.flush()

        return student

    def get_student(self, student_id: int):
        return self.session.get(
            Student,
            student_id
        )
