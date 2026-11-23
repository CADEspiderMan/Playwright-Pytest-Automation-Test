from pathlib import Path
from pydantic_settings import BaseSettings , SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent

class Settings(BaseSettings):
    app_env: str = "development"
    database_name : str = "student.db"
    debug : bool = False

    model_config = SettingsConfigDict(
        env_file = BASE_DIR / ".env",       #指定 .env 文件位置       BASE_DIR / ".env" 可以避免因为终端工作目录不同而找不到 .env 文件。
        env_file_encoding = "utf-8",        #指定文件编码
        extra = "ignore"                    #忽略 .env 中没有在 Settings 类中定义的额外字段
    )

settings = Settings()
print("当前环境：", settings.app_env)
print("数据库名称：", settings.database_name)
print("是否开启调试：", settings.debug)
print("debug 的类型：", type(settings.debug))