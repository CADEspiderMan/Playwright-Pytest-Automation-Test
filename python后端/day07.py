# 一、异常
# try：尝试执行
# except：处理异常
# else：成功后执行
# finally：最后收尾
# TypeError	操作对象的类型不合适	"10" + 10
# ValueError	类型合适，但值不符合要求	int("abc")

# 二、raise 主动抛出异常

# def withdraw(balance , amount):
#     if amount <= 0:
#         raise ValueError("取款余额必须大于0")
#     if amount > balance:
#         raise ValueError("余额不足")
#     return balance - amount
#
# print(withdraw(1000, 300))  # 700
# print(withdraw(1000, 1500))  # 抛出异常

# 三、文件操作与 with
# 1、打开与读取文本：
# file = open("test.txt", "r", encoding="utf-8")
# content = file.read()
# print(content)
# file.close()

# 参数	    文件不存在时                作用
# r	          报错                   只读模式
# w	        创建文件           写入模式，原有内容会被覆盖
# a	        创建文件           追加模式，在文件末尾添加内容
# x         创建文件                报错，不覆盖
# encoding="utf-8"	指定文本编码

# file.read()       # 读取全部内容
# file.readline()   # 读取一行
# file.readlines()  # 读取所有行，返回列表
# 注意：使用 open() 打开文件后，应该及时关闭，否则可能造成资源未释放的问题。

# 对于普通文件读写，优先使用 with open(...) as file，而不是手动调用 open() 和 close()。
#读取文件
# with open("test.txt", "r", encoding="utf-8") as file:
#     content = file.read()
#     print(content)
#写入文件
# with open("test.txt", "w", encoding="utf-8") as file:
#     file.write("Hello World\n")
#     file.write("Python")
#文件追加
# with open("test.txt" , "a" , encoding = "utf-8") as file:
#     file.write("\n新加内容")

def divide(a, b):
    # 你的代码
    if b == 0:
        raise ZeroDivisionError('b不能为0')
    # raise 是我们主动制造 / 抛出异常
    return a / b


# 自动捕获并处理(别人已经抛异常了，我负责处理)
try:
    result = divide(10, 0)
    print("结果：", result)

except ZeroDivisionError as e:
    print("发生错误：", e)

    with open("error.log", "a", encoding="utf-8") as f:
        f.write(f"发生错误:{e}\n")
        # 把异常信息写入文件