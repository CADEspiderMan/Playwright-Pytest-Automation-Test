import logging
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

LOG_PATH = BASE_DIR / "app.log"     #避免你之前遇到的运行目录不同，找不到目标文件
logging.basicConfig(
    level=logging.INFO,         #这表示只有 INFO 以及更高级别的日志才会输出。
    # filemode	    作用
    # "a"	追加日志，保留已有内容
    # "w"	覆盖旧日志，重新写入
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",    #   %(...)s 是 logging 使用的格式语法
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers = [
        logging.StreamHandler(),
        logging.FileHandler (
            LOG_PATH,
            mode = "a",
            encoding = "utf-8"
        ),
    ]
    # 它创建了两个 Handler。
    # StreamHandler() 负责输出到终端，默认使用标准错误流。
    # FileHandler() 负责把日志追加写入 app.log。
)

logger = logging.getLogger("student_manager")       #负责获取一个指定名称的 Logger     logging 会把日志写入文件
logger.info("学生添加成功")
logger.warning("检测到需要关注的情况")
logger.error("模拟数据库异常")