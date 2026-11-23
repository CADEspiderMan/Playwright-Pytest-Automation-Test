            #           数据校验 + 自定义异常 + 让 Service 层更专业
#一、自定义异常
#详见exceptions.py

# 二、为什么 Service 和 main.py 都要写异常相关的代码？是不是重复了？
# 它们不是在做相同的异常判断，而是在完成两件不同的事情       ：    Service 负责发现异常，main.py 负责处理异常

# 1. Service 检测到年龄不合法。
# 2. 执行 raise InvalidAgeError(...)。
# 3. add_student() 后面的 INSERT 不再执行。
# 4. 异常传递给调用它的 main.py。
# 5. main.py 找到匹配的 except InvalidAgeError。
# 6. 执行异常处理代码，然后继续执行整个 try/except 结构之后的代码。

# 注意最后一点：不是 Service 后面的代码永远不运行，而是这一次调用中，raise 之后的正常执行流程被中断了。

