            #装routers的异常处理
            #统一转换业务异常为 HTTP 响应
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import logging

logger = logging.getLogger("student_app.exceptions")

from exceptions import (
    StudentAlreadyExistsError,
    StudentNotFoundError
)

def error_response(
    status_code: int,
    code: str,
    message: str
):
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message
            }
        }
    )

def register_exception_handlers(app: FastAPI):
    logger = logging.getLogger(__name__)        #. 使用当前模块名称作为 Logger 名称
    @app.exception_handler(StudentAlreadyExistsError)       #出现未被其他代码捕获的 StudentNotFoundError 时，交给这个处理器处理
    async def student_exists_handler(
        request: Request,
        exc: StudentAlreadyExistsError
    ):
        print("DEBUG：进入 StudentAlreadyExistsError 异常处理器")
        logging.warning(
            "学生重复: %s %s",
            request.method,
            request.url.path
        )
        return error_response(
            status_code = 409,
            code = "STUDENT_ALREADY_EXISTS",
            message = "学生已存在"
        )

    @app.exception_handler(StudentNotFoundError)
    async def student_not_found_handler(
            request: Request,
            exc : StudentNotFoundError
    ):
        print("DEBUG：进入 StudentNotFoundError 异常处理器")
        logger.warning("学生不存在：%s", exc)

        logging.warning(
            "学生不存在： %s %ss",
            request.method,
            request.url.path
        )
        return error_response(
            status_code = 404,
            code = "STUDENT_NOT_FOUND",
            message = "学生不存在"
        )

    @app.exception_handler(Exception)
    async def internal_error_handler(
            request: Request,
            exc: Exception
    ):
        logger.error(
            "未处理异常：%s %s",
            request.method,
            request.url.path,
            #会将捕获到的异常及其 traceback 交给 Python 日志系统记录
            exc_info=(
                type(exc),
                exc,
                exc.__traceback__
            )
        )

        return error_response(
            status_code=500,
            code="INTERNAL_SERVER_ERROR",
            message="服务器内部错误"
        )