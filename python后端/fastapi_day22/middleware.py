                    #负责处理有请求日志、跨域处理、认证检查

import logging
import time

from fastapi import FastAPI, Request


logger = logging.getLogger("student_app.requests")


def register_middleware(app: FastAPI):

    @app.middleware("http")
    async def log_requests(request: Request, call_next):

        start_time = time.perf_counter()
        status_code = 500

        try:
            response = await call_next(request)     #当前 HTTP 请求交给后面的处理流程，拿到处理结果后，再返回给当前 Middleware
            #等待获得 response 将请求给FastAPI执行 然后把结果返回给response
            status_code = response.status_code

            return response

        except Exception:
            logger.exception(
                "请求发生未处理异常：%s %s ",
                request.method,
                request.url.path
            )
            raise
        finally:

            duration_ms = (
                time.perf_counter() - start_time
            ) * 1000

            logger.info(
                "%s %s | %s | %.2fms",
                #%s：插入字符串表示。
                # %.2f：将浮点数格式化为保留两位小数。
                # ms：毫秒单位。
                request.method,
                request.url.path,
                status_code,
                duration_ms
            )
