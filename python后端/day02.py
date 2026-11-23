#任务一：高阶函数
# def outer():
#     x = 10
#     def inner():
#         print(x)
#
#     return inner
# func = outer()
# func()
# def add(a , b):
#     return a + b
# def mul(a , b):
#     return a * b
# def calculator(func , a , b):
#     return func(a, b)
# print(calculator(add , 10 , 5))
# print(calculator(mul, 10 , 5))

# 任务二：闭包
# def make_multiplier(n):
#     def multiplier(x):
#         return x * n
#     return multiplier
# double = make_multiplier(2)       #返回的是multipliter()函数
# triple = make_multiplier(3)
# print(double(10))
# print(triple(10))

#任务三：装饰器
# def logger(func):
#     def wrapper():
#         print("开始执行")
#         func()
#         print("执行结束")
#     return wrapper
# @logger
# def hello():
#     print("hello")
# hello()

# 任务四：nonlocal          我要使用并修改外层函数里的那个 count。
# def make_id_generator():
#     id = 0
#     def id_generator():
#         nonlocal id
#         id += 1
#         return id
#     return id_generator
# generator1 = make_id_generator()
# generator2 = make_id_generator()
# print(generator1())
# print(generator1())
# print(generator2())
# print(generator1())
# print(generator2())

#任务五：(*args , **kwargs)
                        # *args     → 接收位置参数     (10 , 20)
                        # **kwargs  → 接收关键字参数       { "name" : "tom" , "age" : 10}

# def logger(func):
#     def wrapper(*args , **kwargs):
#         print("开始执行")
#         result = func(*args , **kwargs)
#         print("执行结束")
#         return result
#     return wrapper
# @logger
# def hello():
#     print("hello")
# hello()
# @logger
# def add(a , b):
#     return a + b
# result = add(10 , 20)
# print(result)