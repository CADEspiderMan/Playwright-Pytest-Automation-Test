from Student.Manager import Manager_student
if __name__ == '__main__':
    manager = Manager_student()
    manager.add("张三" , 20)
    manager.add("李四" , 21)
    manager.add("王五" , 18)
    manager.show()