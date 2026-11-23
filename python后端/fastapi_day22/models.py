class Student():
    # Student：代表系统内部使用的学生对象
    def __init__(self, student_id , name , age):
        if age < 0:
            raise ValueError("年龄不能小于0")
        self.id = student_id
        self.name = name
        self.age = age
    def __str__(self):
        return f"{self.id} - {self.name} - {self.age}"

