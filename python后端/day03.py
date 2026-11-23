# from functools import wraps
# def logger(func):          # func是被装饰的函数，也就是 add
#
#     @wraps(func)            #把原来 func 的一些重要信息复制/设置到 wrapper 身上。
#                             # 你虽然负责干活，但你的身份信息要保留原来那个函数的信息
#     def wrapper(*args, **kwargs):
#         print("开始执行")
#         result = func(*args, **kwargs)      #func...作用：把 wrapper 收到的参数，原封不动地转交给原来的函数
#         print("执行结束")
#         return result
#     return wrapper
# @logger
# def add(a, b):
#     """计算两个数的和"""
#     return a + b
# print(add(10, 20))
# print(add.__name__)
# print(add.__doc__)
# 二、时间参数
# import time
# from functools import wraps
# def timer(func):
#     @wraps(func)
#     def wrapper(*args, **kwargs):
#         start = time.perf_counter()
#         print("开始时间 = %.6f" , start)
#         result = func(*args , **kwargs)
#         end = time.perf_counter()
#         print("结束时间 = %.6f ", end)
#         elapsed = end - start
#         print("耗时 = %.6f" , elapsed)
#         return result
#     return wrapper
# @timer
# def test():
#     time.sleep(1)       #暂停1秒
#     print("测试中...")
# test()

# 三、失败自动启动
# from functools import wraps
# def retry(times):
#     def decorator(func):
#         @wraps(func)
#         def wrapper(*args, **kwargs):
#             for i in range(times):
#           try:...  except Exception:...     捕获原函数抛出的异常，让 retry 有机会处理这个失败，然后再次调用原函数。
#                 try:
#                     result = func(*args, **kwargs)
#                     return result
#                 except Exception:
#                     print(f"第{i + 1}次运行失败")
#             print("运行失败")
#         return wrapper
#     return decorator
# @retry(3)
# def make_test():
#     count = 0
#     def test():
#         nonlocal count
#         count += 1
#         print(f"第{count}次运行")
#         if count < 2:
#             print("运行失败")
#         else: return "成功"
#     return test
#
# test = make_test()
# result = test()
# print(result)
# 四、retry模型
from functools import wraps
def retry(times):
    def decorator(func):
        @wraps(func)
        def wrapper(*args , **kwargs):
            for i in range(times):
                try:
                    result = func(*args , **kwargs)
                    return result
                except Exception:
                    print(f"第{i + 1 }次运行失败")
            print("最终失败")
        return wrapper
    return decorator

def make_test():
    count = 0
    @retry(3)
    def test():
        nonlocal count

        count += 1
        print(f"执行第{count}次")

        if count < 2:
            raise Exception("运行失败")
        return "成功"
    return test

test = make_test()
result = test()
print("最终结果：" , result)
