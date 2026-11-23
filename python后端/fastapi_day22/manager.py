from models import Student
import json
from database import *      #使用database的全部函数
from exceptions import (
    InvalidAgeError,
    StudentAlreadyExistsError, StudentNotFoundError
)

class StudentManager:
    def __init__(self , repo = None):
        #我们可以主动指定一个测试专用 Repository。         这就叫作构造函数注入
        self.repo = (repo if repo is not None
                    else StudentRepository()     #当前这个 StudentManager 自己使用的数据库访问对象
        #           测试时能够指定一个 Repository    从外部传入它需要的依赖
        )
        self.students = []

    def get_students_page(
            self ,
            limit : int ,
            offset : int,
            name: str | None = None,
            min_age : int | None = None
    ):
        total = self.repo.count_students(
            name = name,
            min_age = min_age
        )       #学生总数
        items = self.repo.get_students_page(
            limit = limit,
            offset = offset,
            name = name,
            min_age = min_age
        )       #前页的数据
        return {
            "total": total,
            "limit": limit,
            "offset":offset,
            "items": items
        }
    #Manager 负责把 Router 接收到的筛选条件继续传递给 Repository
    def add_student(self , student):
        try:
        # student = Student(name , age)
        # if student in self.students:
        #     print("学生已经存在，不能添加")
        #     return False
        # self.students.append(student)
        # return True
            if student.age <= 0:
                raise InvalidAgeError("年龄不能小于0")
            existing_student = self.repo.find_by_name(student.name)
            if existing_student is not None:
                raise StudentAlreadyExistsError("学生已经存在，不能添加")
            self.repo.add_student(student)
            return student
        except sqlite3.Error as e:
            print("数据库操作失败" , e)
            raise
    def show_students(self):
        # for student in self.students:
        #     print(student)
        rows = self.repo.get_all_students()
        if not rows:        #not: 把当前真假值取反
            print("暂无学生")
            return
        for row in rows:
            student = Student (
                row[0],
                row[1],
                row[2]
            )
            print(student)
    def find_student(self , name):
        # for student in self.students:
        #     if student.name == name:
        #         return student
        # return None
        row = self.repo.find_by_name(name)
        if row is None:
            print("学生不存在")
            return None
        student = Student (
            row[0],
            row[1],
            row[2]
        )
        return student
    def delete_student(self ,student_id):
        # for student in self.students:
        #     if student.name == name:
        #         self.students.remove(student)
        #         return True
        # return False
        existing = self.repo.find_by_id(student_id)
        if existing is None:
            raise StudentNotFoundError("学生不存在")
        deleted_count = self.repo.delete_by_id(student_id)
        if deleted_count is None:
            print("数据库操作失败")
        elif deleted_count == 0:
            raise StudentNotFoundError("学生不存在")
        else:   print("删除成功")

    def update_student(self, student):
        if student.age < 0:
            raise InvalidAgeError("学生年龄不能小于0")

        existing = self.repo.find_by_id(student.id)
        print("准备修改的ID：", student.id)
        print("查询到的学生：", existing)

        if existing is None:
            raise StudentNotFoundError("学生不存在")

        self.repo.update_student(student)
        print("学生更新成功")
        return student


    def get_all_students(self):
        return self.repo.get_all_students()

    def get_student_by_id(self, student_id):
        row = self.repo.find_by_id(student_id)

        if row is None:
            raise StudentNotFoundError("学生不存在")

        if hasattr(row, "id"):
            return Student(row.id, row.name, row.age)

        return Student(row[0], row[1], row[2])


    def save_to_file(self):
        data = []
        for student in self.students:
            dict_student = {
                "name": student.name,
                "age": student.age,
            }
            data.append(dict_student)
        with open('student.json', 'w', encoding='utf-8') as f:
            json.dump(data , f , ensure_ascii=False , indent=4)

    def load_from_file(self):
        try:
            with open('student.json', 'r', encoding='utf-8') as f:
#       name 和 age 在字典 student_data 里面，所以要通过键取值
                data = json.load(f)
                for student_data in data:
                    student = Student(
                        student_id = student_data['student_id'],
                        name=student_data['name'],
                        age=student_data['age'],
                    )
                    self.students.append(student)
        except FileNotFoundError:
            print("文件不存在")
                #把刚刚创建的这个 Student 对象，添加到当前 StudentManager 对象管理的学生列表里

                # 名称                         是什么
                # self                  当前StudentManager对象
                # self.students         当前管理器里的学生列表
                # student               当前创建出来的一个Student对象
                # student_data          从JSON中读取出来的一个字典
                # data                  JSON读取出来的整个列表

            # row = find_student_from_db(age) : 让数据库的id消失 让main更好输出

            # find_student_from_db(name)                  →           只需要name
            # find_student_by_id_from_db(student_id)      →           只需要student_id
            # delete_student_from_db(student_id)          →           只需要student_id
            # add_student_to_db(student)                  →           需要name + age
            # update_student_in_db(student)               →           需要id + name + age

