from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent


class Settings(BaseSettings):
    app_env: str = "development"
    database_name: str = "student.db"
    debug: bool = False

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",      #        logger.warning("学生不存在：%s", exc)
        extra="ignore"
    )

    @property
    def database_path(self) -> Path:
        return BASE_DIR / self.database_name


settings = Settings()
DATABASE_PATH = settings.database_path
