# Student Management API

基于 FastAPI 和 SQLite 开发的学生管理后端项目，支持学生信息的增删改查、分页查询、条件筛选、异常处理和自动化测试。

## 技术栈

- Python
- FastAPI
- Pydantic / Pydantic Settings
- SQLite
- pytest
- Uvicorn

## 已实现功能

- 学生信息 CRUD
- 按姓名进行模糊查询
- 按最小年龄筛选
- `limit` / `offset` 分页
- 包含 `total`、`limit`、`offset` 和 `items` 的分页响应
- 请求日志及接口耗时统计
- 统一业务异常处理
- 依赖注入及临时数据库测试

## 安装和运行

### 1. 创建虚拟环境

```powershell
python -m venv .venv
```

### 2. 激活虚拟环境

Windows PowerShell：

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. 安装依赖

```powershell
python -m pip install -r requirements.txt
```

### 4. 配置环境变量

复制 `.env.example` 为 `.env`，根据需要修改配置。

### 5. 启动服务

```powershell
python -m uvicorn main:app --reload
```

启动后访问：

- Swagger UI：http://127.0.0.1:8000/docs
- ReDoc：http://127.0.0.1:8000/redoc
- OpenAPI：http://127.0.0.1:8000/openapi.json

## API 接口

| 方法 | 路径 | 功能 |
|---|---|---|
| GET | `/students` | 分页及条件筛选 |
| GET | `/students/{student_id}` | 查询单个学生 |
| POST | `/students` | 创建学生 |
| PUT | `/students/{student_id}` | 更新学生 |
| DELETE | `/students/{student_id}` | 删除学生 |

### 分页查询示例

```http
GET /students?limit=10&offset=0&name=Tom&min_age=20
```

响应示例：

```json
{
  "total": 1,
  "limit": 10,
  "offset": 0,
  "items": [
    {
      "id": 1,
      "name": "Tom",
      "age": 20
    }
  ]
}
```

## 自动化测试

运行：

```powershell
python -m pytest -v
```

项目使用 pytest、FastAPI TestClient 和临时 SQLite 数据库进行测试，避免影响正式开发数据库。

## 项目状态

目前为学习和实践项目，后续计划继续完善数据库设计、工程配置、测试覆盖率，并逐步扩展至 AI 应用开发。
