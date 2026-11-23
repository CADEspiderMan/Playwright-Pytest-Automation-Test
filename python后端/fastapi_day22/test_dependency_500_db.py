from fastapi import FastAPI
from fastapi.testclient import TestClient

from exception_handlers import register_exception_handlers


def test_internal_error_response():
    app = FastAPI()

    register_exception_handlers(app)

    @app.get("/simulate-error")
    def simulate_error():
        raise RuntimeError("内部数据库路径和敏感信息")

    with TestClient(
        app,
        raise_server_exceptions=False
    ) as test_client:           #测试时不要直接把服务器异常重新抛给测试函数，让我们检查生成的 HTTP 响应

        response = test_client.get("/simulate-error")

    assert response.status_code == 500

    data = response.json()

    assert data["error"]["code"] == "INTERNAL_SERVER_ERROR"
    assert data["error"]["message"] == "服务器内部错误"

    assert "内部数据库路径和敏感信息" not in response.text