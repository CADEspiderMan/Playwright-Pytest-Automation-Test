from contextlib import asynccontextmanager
from fastapi import FastAPI
from config import settings
from database import init_db
from students_routers import router
from exception_handlers import register_exception_handlers
from logging_config import setup_logging
import logging
from middleware import register_middleware
from databases import engine
from orm_models import ORMBase
from sqlalchemy.engine import Engine


#启动网址 ： python -m uvicorn main:app --reload --port 8004

def create_app(
        session_factory = None ,
        db_engine = None
):     #创建应用时，可以选择提供数据库会话工厂
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        setup_logging()

        logger = logging.getLogger("student_app.main")
        logger.info("学生管理系统启动")

        target_engine = (
            db_engine if db_engine is not None else engine
        )

        # ORM 建表：不存在时创建，已存在时不会清空数据
        ORMBase.metadata.create_all(bind=target_engine)

        try:
            yield
        finally:
            logger.info("学生管理系统关闭")

    app = FastAPI(
        title = "学生管理系统 API",       #名称
        description = "基于FastAPI、SQLite和Pydantic开发的学生管理后端窗口。",  #介绍
        version = "1.0.0",      #版本
        debug = settings.debug,
        lifespan = lifespan
    )
    app.include_router(router)          #           注册路由
    register_exception_handlers(app)    #        注册异常处理器
    register_middleware(app)            #       注册请求日志 Middleware
    return app

app = create_app()

