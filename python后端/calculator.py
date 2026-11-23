def calculate(a , b):
        result =  {
            "add": a + b,
            "sub": a - b,
            "mul": a * b,
            "div" : None
        }
        if b != 0:
            result["div"] = a / b
        return result

def add(a, b):
    return a + b

def sub(a, b):
    return a - b

def mul(a, b):
    return a * b

def div(a, b):
    return a / b

PI = 3.14159
# def modify(lst):
#     lst.append(100)
# a = [1,2, 3]
# modify(a)
# print(a)
#
# def modify(lst):
#     lst = lst + [100]
# a = [1,2, 3]
# modify(a)
# print(a)