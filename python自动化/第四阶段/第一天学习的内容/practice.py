from fastapi import FastAPI
from pydantic import BaseModel
app = FastAPI()
class TestCaseItem(BaseModel):
    case_id: int
    title: str
    steps: str
    expected_result: str
@app.get("/testcases/")
def get_testcases():
    return{"module": "login" , "testcases" : ["case1" , "case2"]}

@app.post("/testcases/")
def create_testcase(item: TestCaseItem):
    return {"status": "已创建" , "item_data": item.model_dump()}
