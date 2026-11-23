from sqlalchemy.orm import Session
from orm_models import StudentORM
from sqlalchemy import select , func , and_

class ORMStudentRepository:
    def __init__(self, db: Session):
        self.session = db

    def _build_conditions(
            self,
            name: str | None = None,
            min_age: int | None = None
    ):
        conditions = []

        if name is not None:
            conditions.append(
                StudentORM.name.contains(
                    name,
                    autoescape=True         #以生成包含匹配条件，并处理 %、_ 等 LIKE 特殊字符
                )
            )

        if min_age is not None:
            conditions.append(
                StudentORM.age >= min_age
            )

        return conditions

    def get_students_page(
            self,
            limit: int,
            offset: int,
            name: str | None = None,
            min_age: int | None = None
    ):
        conditions = self._build_conditions(
            name=name,
            min_age=min_age
        )

        stmt = select(StudentORM)

        if conditions:
            stmt = stmt.where(
                and_(*conditions)
            )

        stmt = (
            stmt
            .order_by(StudentORM.id)
            .limit(limit)
            .offset(offset)
        )

        students = self.session.scalars(stmt).all()

        return [
            {
                "id": student.id,
                "name": student.name,
                "age": student.age
            }
            for student in students
        ]

    def count_students(self,
                      name: str | None = None,
                    min_age: int | None = None
    ):
        conditions = self._build_conditions(
            name=name,
            min_age=min_age
        )
        stmt = select(func.count()).select_from(StudentORM)
        if conditions:
            stmt = stmt.where(
                and_(*conditions)
            )

        total = self.session.scalar(stmt)
        return total
    #查询限制年龄的
    def get_students(self , min_age : int | None = None):
        stmt = select(StudentORM)
        if min_age is not None:
            stmt = stmt.where(
                StudentORM.age >= min_age
            )

        stmt = stmt.order_by(StudentORM.id)
        students = self.session.scalars(stmt).all()     #执行查询，并获得 ORM 对象序列。
        return [
            {
                "id" : student.id,
                "name" : student.name,
                "age" : student.age
            }
            for student in students
        ]

    def get_all_students(self):
        return self.get_students()

    def get_student(self , student_id: int):
        student = self.session.get(
            StudentORM,
            student_id
        )
        if student is None:
            return None

        return {
            "id": student.id,
            "name": student.name,
            "age": student.age
        }


    def find_by_name(self, name: str):
        stmt = select(StudentORM).where(
            StudentORM.name == name
        )

        student = self.session.scalar(stmt)

        if student is None:
            return None

        return {
            "id": student.id,
            "name": student.name,
            "age": student.age
        }

    def add_student(self, student):
        orm_student = StudentORM(
            name=student.name,
            age=student.age
        )

        self.session.add(orm_student)
        self.session.flush()

        # 将数据库生成的 ID 回填到原来的业务对象
        student.id = orm_student.id

        return orm_student.id

    def update_student_age(
            self,
            student_id: int,
            new_age: int
    ) -> bool:
        student = self.session.get(
            StudentORM,
            student_id
        )

        if student is None:
            return False

        student.age = new_age

        self.session.flush()

        return True

    def delete_student_by_id(self,
                       student_id : int,
                       ):
        student = self.session.get(
            StudentORM,
            student_id
        )
        if student is None:
            return False

        self.session.delete(student)
        self.session.flush()
        return True
#转接到旧的manager中
    def find_by_id(self, student_id: int):
        """根据 ID 查询学生，不存在时返回 None。"""
        return self.session.get(StudentORM, student_id)

    def update_student(self, student) -> int:
        """更新学生信息，返回受影响的记录数。"""
        existing = self.session.get(StudentORM, student.id)

        if existing is None:
            return 0

        existing.name = student.name
        existing.age = student.age

        self.session.flush()
        return 1

    def delete_by_id(self, student_id: int) -> int:
        """根据 ID 删除学生，返回受影响的记录数。"""
        student = self.session.get(StudentORM, student_id)

        if student is None:
            return 0

        self.session.delete(student)
        self.session.flush()

        return 1