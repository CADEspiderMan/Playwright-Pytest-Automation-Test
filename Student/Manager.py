from Student.Model import Student
class Manager_student():
    def __init__(self):
        self.student = []
    def add(self, name, age):
        student = Student(name , age)
        self.student.append(student)
    def show(self):
        for student in self.student:
            print(student)