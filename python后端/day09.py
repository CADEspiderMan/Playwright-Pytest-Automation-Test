# 2. 使用 os 管理路径
# os 是 Python 内置模块，常用于操作系统交互和文件系统操作。
# 常见方法：
#     方法	                                          作用
# os.getcwd()	                              获取当前工作目录
# os.listdir(path)	                        查看目录中的文件和文件夹
# os.mkdir(path)	                          创建单个目录
# os.makedirs(path, exist_ok=True)	        创建多级目录
# os.path.exists(path)	                    判断路径是否存在
# os.path.isfile(path)	                     判断是否为文件
# os.path.isdir(path)	                     判断是否为目录
# os.path.join(a, b)                         	拼接路径

# os：操作系统交互，功能比较广。
# pathlib：面向对象地处理路径，推荐在新项目中使用。
# open()：真正打开文件并读写内容。路径工具和文件读写是不同的事情。

# 一、pathlib模块

# from pathlib import Path
# current = Path.cwd()
# print(current)
# logs_dir = current / "logs"
# logs_dir.mkdir(parents=True, exist_ok=True)
# file_path = logs_dir / "app.log"
# if file_path.exists():
#     print("日志文件已存在")
# else:
#     file_path.touch()
#     print("日志文件创建成功")

# if not file_path.exists():
#     file_path.touch()
# with open(file_path , "a" , encoding="utf-8") as f:
#     f.write("Python Day 9\n")

# 二、os模块    【os 可以帮助 Python 程序与操作系统交互。】

# import os
#
# # 获取当前工作目录
# print(os.getcwd())
#
# # 列出当前目录内容
# print(os.listdir("."))        #os.listdir(".") 只列出当前目录下的直接内容，不会自动进入子目录
#
# # 判断文件是否存在
# print(os.path.exists("app.log"))

# 三、sys模块   【主要用于访问 Python 解释器和运行环境相关的信息】
#
# import sys
#
# # Python 版本
# print(sys.version)
#
# # Python 可执行文件的位置
# print(sys.executable)
#
# # 模块搜索路径
# print(sys.path)

# 四、虚拟环境与 pip
# 1、创建虚拟环境
# python -m venc .venv
# 2、在电脑powershell中执行
# cd E:\study\python\pycharm\PythonProject
# .\.venv\Scripts\Activate.ps1            #运行当前项目目录下面 .venv\Scripts\Activate.ps1 这个文件

# 3.确认自己进入虚拟环境
# python -c "import sys; print(sys.executable)"
# pip list

# 4.将之前安装好的.venv环境打印成.txt
# pip freeze > requirements.txt         #把我当前环境的依赖导出成清单

# 5.以后别人拿到你的项目，只需要创建自己的虚拟环境，然后：
# pip install -r requirements.txt      #根据别人提供的清单安装依赖

