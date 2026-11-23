    #继承了Exception
class InvalidAgeError(Exception):   #Exception是 Python 内置的异常基类 就是父类
    pass

class StudentAlreadyExistsError(Exception):
    pass

class StudentNotFoundError(Exception):
    pass
