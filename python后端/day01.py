# a = 0
# b = a
# a = 20
# print(a)       #a重新指向了另外一个值
# print(b)
# print("********")
# list1 = [1, 2 , 3]
# list2 = list1
# list2.append(4)
# print(list1)       #list1和list2都是指向一个列表 变化后这个列表就整体变化了
# print(list2)
# print("********")
# def calculate(a , b):
#         result =  {
#             "add": a + b,
#             "sub": a - b,
#             "mul": a * b,
#             "div" : None
#         }
#         if b != 0:
#             result["div"] = a / b
#         return result
# print(calculate(a,b))
# print("********")
# def add(lst):
#     lst.append(1)
# a = []
# add(a)
# print(a)
# print("********")
# def add(x):
#     x = x + 1
# a = 10
# add(a)
# print(a)
# print("********")
# from calculator import calculate
# result = calculate(10 , 5)
# print(result)
# print("********")
def hello():
    print("hello")
a = hello
a()

# Day1总结笔记（建议你保存）
# 今天你应该记住一句话：
# Python中变量保存的是对象引用，函数传递的是对象引用；修改对象会影响外部，重新绑定变量不会影响外部。
#
# 如果以后面试问：
# “Python是值传递还是引用传递？”
# 不要简单回答：
# 引用传递
#
# 更好的回答：
# Python采用对象引用传递（pass by object reference）。函数接收的是对象引用的副本，对于不可变对象重新赋值不会影响外部，对于可变对象修改对象内容会影响外部。
#
# 这个回答就是面试级别。