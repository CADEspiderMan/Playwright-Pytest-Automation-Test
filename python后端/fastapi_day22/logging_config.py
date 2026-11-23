                    #       将项目日志配置集中管理。
import logging
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent      #   .parent 用于获得路径的父目录。
LOG_PATH = BASE_DIR / "app.log"     #相当于 E:\study\python\pycharm\PythonProject\python后端\fastapi_day22\app.log


def setup_logging():
    logger = logging.getLogger("student_app")

    logger.setLevel(logging.INFO)

    # 防止重复启动时反复添加 Handler
    if logger.handlers:
        return

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    console_handler = logging.StreamHandler()

    file_handler = logging.FileHandler(
        LOG_PATH,
        mode="a",
        encoding="utf-8"
    )

    console_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)

    # 向 Logger 添加日志处理器
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    # 不把同一条日志继续传给父 Logger，避免重复输出
    logger.propagate = False
