from fastapi import FastAPI
app = FastAPI()
@app.get("/")
def read_root():
    return {"message": "Hello , UTest大神"}
# 如何运行？
# 在终端输入：        uvicorn main:app --reload

            # 如果你要查询一个特定的 Bug，通常需要传 ID。
# 路径参数 (Path Parameter): 写在 URL 路径里
@app.get("/bugs/{bug_id}")
def get_bug(bug_id: int):
    return {"bug_id": bug_id , "status" : "Open"}
# 查询参数 (Query Parameter): 写在 ? 后面，比如 /bugs/?limit=10
@app.get("/bugs/")
def list_bugs(limit: int = 10 , skip: int = 0):
    return {"limit": limit, "skip": skip , "message": "返回bug列表"}

# 我们要提交一个新的 Bug 报告，通常用 POST 请求传递一段 JSON 数据。
# FastAPI 利用 Pydantic 模型来定义和验证数据结构，这是它最强大的特性之一。
from pydantic import BaseModel
class BugItem(BaseModel):
    title: str
    describtion: str
    is_critical: bool = False
# POST 请求接收数据
@app.post("/bugs/")
def create_bug(bug: BugItem):
# 此时参数 bug 已经是一个经过严格校验的对象了
# 如果客户端漏传了 title，或者 is_critical 传了字符串，FastAPI 会直接拦截并返回错误信息，不用你手写 if/else 校验！
    return {"message": "bug修复完成" , "bug_data": bug.model_dump()}
# "bug.model_dump()" 把 Pydantic 的“模型对象”转换回普通的 Python“字典 (Dictionary)

# 访问神器 Swagger UI（测试页面）：这是 FastAPI 最爽的地方！请在浏览器输入 [http://127.0.0.1:8000/docs]
# 在这个页面里，你可以直观地看到你写的 GET 和 POST 接口，并直接在网页上进行测试！