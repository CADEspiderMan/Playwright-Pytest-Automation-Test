# 一、今天掌握的五个核心知识点
# 知识点	                                主要作用
# Depends	                        让 FastAPI 为路由提供 Manager
# dependency_overrides	        在测试时替换依赖       使用指定的test_manager
# 构造函数注入	                    让 Manager 使用指定的 Repository
# session_factory	                让 Repository 使用指定的数据库连接
# create_app() + lifespan	        创建独立应用，并管理启动时的数据库初始化
#
#                         pytest
#                             ↓
#                 create_app(test_session)
#                             ↓
#                 lifespan 初始化临时数据库
#                             ↓
#                 TestClient 发送 HTTP 请求
#                             ↓
#                 Depends(get_manager)
#                              ↓
#                 dependency_overrides
#                             ↓
#                         test_manager
#                              ↓
#                         test_repo
#                             ↓
#                         test_session
#                             ↓
#                     临时 SQLite 数据库