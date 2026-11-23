# 一、模块
# 使用 import calculator 后，需要通过 calculator.add() 访问模块中的函数。
# 可以把 calculator 理解为一个命名空间，避免不同模块中同名函数互相冲突
# import calculator
# print(calculator.calculate(10, 20))
# print(calculator.calculate(10, 5))
# print(calculator.PI)

# 这种方式可以直接使用导入的函数名，不需要每次都写 calculator.
# from calculator import add , sub
# print(add(10, 20))
# print(sub(10, 5))

# 起别名：as
# import calculator as cal
# print(cal.add(10, 20))

# 二、if __name__ == "__main__"  作用：：只有直接运行当前文件时，才执行其中的代码块
# import tool
# tool.hello()        #因为"tools" != "hello"

# 三、包(package)

#1、导入
from python后端.calculator import add
print(add(2 , 3))

# 导入方式	                                         调用方式
# import math_tools.basic 	                math_tools.basic.multiply()
# import math_tools.basic as basic        	    basic.multiply()
# from math_tools.basic import multiply       	    multiply()



