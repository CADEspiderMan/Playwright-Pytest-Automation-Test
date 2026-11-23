from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent
        #__file__ 查看模块位置，不是验证代码正确性。


class Settings(BaseSettings):
    app_env: str = "development"
    database_name: str = "student.db"
    debug: bool = False

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )           #程序能够从 .env 文件中读取配置

    @property
    def database_path(self) -> Path:
        return BASE_DIR / self.database_name


settings = Settings()

DATABASE_PATH = settings.database_path