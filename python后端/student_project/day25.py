        #                   配置管理
        #PowerShell 中使用 $env: 设置的变量通常只对当前终端会话及其启动的子进程有效，不会自动永久保存到 Windows 系统中
        #.env 是普通文本文件，不是 Python 文件，也不会被 Python 自动读取。

# 为什么需要 Pydantic Settings

#database.py的调用方式：
# .env
#  ↓
# Settings()
#  ↓
# settings.database_path
#  ↓
# DATABASE_PATH
#  ↓
# get_connection()
#  ↓
# sqlite3.connect(DATABASE_PATH)

                #settings_demo.py：之前的练习文件，用来学习配置读取。
                #config.py：正式项目的配置模块，给 main.py 和 database.py 使用。
                #.env：保存开发环境配置值。

    # .env 以后可能包含密码、API Key。
    # student.db 可能包含本地测试或业务数据。
    # __pycache__ 是 Python 自动生成的缓存。
    # .venv 是本地虚拟环境，通常不应该提交。