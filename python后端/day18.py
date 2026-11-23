            #                   HTTP 与 REST API 入门
# 客户端：提出需求，比如浏览器、手机 App。
#
# 服务器：接收请求，执行相应的程序。
#
# HTTP：双方约定的通信规则。
#
# API：服务器对外提供的功能入口。

# 四个最常见的 HTTP 方法

# HTTP 方法	        常见用途	            学生管理示例
# GET	                查询数据	            查询学生              find_student                        SELECT
# POST	            创建数据	                添加学生                  create_student/add_student          INSERT
# PUT	             整体更新或替换资源	  修改学生信息          update_student                      UPDATE
# PATCH             部分更新资源
# DELETE	            删除数据	            删除学生                  delete_student                      DELETE

# 一、GET
#     GET / students / 1
# 二、POST            POST 不等于只能新增，但在我们这个 REST API 项目中，先把它用于创建学生
#     POST / students

    #/students 称为资源路径

            #                      HTTP 状态码

# 200：
# OK — 请求成功
# 例如查询学生成功：
# GET /students/1
# 返回学生的信息。

# 201：
# Created — 创建成功
# 例如：
# POST /students
# 成功向数据库添加一个新学生。

# 404：
# Not Found — 资源不存在
# 例如查询 id=999 的学生，但数据库里没有这条记录。

# 422：
# Unprocessable Content — 内容无法按要求处理
# 例如 FastAPI 收到请求数据，但 Pydantic 校验发现 age=-5 不满足字段约束。

# 500：
# Internal Server Error — 服务器内部错误
# 例如后端发生未处理的程序异常，导致请求无法正常完成。

                            # 2xx → 成功
                            # 4xx → 客户端请求存在问题
                            # 5xx → 服务器处理请求时发生错误

            #           路径参数、查询参数与请求体
# GET /student /3     3:路径参数   传给student_id
# GET /students?age=20     查询参数： ?age=20        多个查询参数用 & 连接。
# 请求体	{"name":"Cade","age":22}	提交学生数据          通常放在客户端发送的 JSON 学生信息

            #           HTTP 请求与响应的完整结构

#请求行：
    # POST /students HTTP/1.1

#请求头Header：
# Host: 127.0.0.1:8000
# Content-Type: application/json

#请求体body:
# {
#   "name": "Cade",
#   "age": 22
# }

# 将来 FastAPI 后端的执行过程就是：
#                                 客户端
#                     POST /students + JSON 请求体
#
#                             FastAPI 路由层
#                     接收 HTTP 请求，组织 HTTP 响应
#
#                             Pydantic
#                     验证 name、age 的字段规则
#
#                         StudentManager（Service）
#                     检查学生是否重复等业务规则
# 
#                         StudentRepository
#                     执行 INSERT SQL
#
#                             SQLite
#                     存储数据并生成学生 id
#
#                     201 Created + 学生 JSON 数据