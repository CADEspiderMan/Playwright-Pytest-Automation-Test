
import time

from fastapi import FastAPI, Request

app = FastAPI()


@app.middleware("http")
async def request_logger(request: Request, call_next):

    print("① 中间件：请求开始")

    start = time.perf_counter()

    response = await call_next(request)

    duration_ms = (
        time.perf_counter() - start
    ) * 1000

    print(
        f"③ 中间件：请求结束 "
        f"{request.method} "
        f"{request.url.path} "
        f"状态码={response.status_code} "
        f"耗时={duration_ms:.2f}ms"
    )

    return response


@app.get("/hello")
def hello():
    print("② 路由：执行 hello")
    return {"message": "Hello FastAPI"}


# 代码	                            作用
# request.method	        获取 HTTP 方法，例如 GET
# request.url.path	    获取请求路径，例如 /hello
# response.status_code	    获取响应状态码
# duration_ms:.2f	            将耗时保留两位小数
# await call_next(request)	执行后续请求处理流程