                     #Git 的基本工作流程
# 1. 检查是否已经初始化 Git
#                 如果你打算把 fastapi_day22 作为一个独立项目，
#                 并确认它不属于已有的父级 Git 仓库，可以在这个目录执行：
#                 git init  然后重新检查： git status
#                 如果已经是 Git 仓库，就不需要再执行 git init。
#
# 2. 检查哪些文件会被提交 (important)
# git status --short --untracked-files=all
# 注意检查输出中是否有 .env、student.db、app.log 或 .venv/
#
# 3.学习如何保存一个版本
#     1. git add:             git add README.md requirements.txt .env.example .gitignore
#             注意：git add 不等于提交，只是告诉 Git 哪些修改准备提交
#     2. git diff --cached:       git diff --cached
#             用于检查已经暂存、准备提交的变化。
#     3. git commit:              git commit -m "docs: add project setup documentation"
#             确认暂存内容无误,这会创建一个本地版本记录
#     4. git log:                 git log --oneline -5        (查看最近五次提交)
#
# 4.为什么要先检查敏感文件
#                         假设 .env 之前已经被 Git 跟踪了。
#                         即使你后来在 .gitignore 中添加：
#                         .env
#                         Git 也不会自动停止跟踪这个文件。
#                         你可以用：
#                         git ls-files .env student.db app.log
#                         查看这些文件是否已经被 Git 跟踪。
#
#                 不要认为添加 .gitignore 就等于删除了历史中所有敏感信息。
#
# 5.项目可复现性检查
#     1.流程:
#                     (1)阅读 README，了解项目功能和技术栈。
#
#                     (2)创建虚拟环境，并根据 requirements.txt 安装依赖。
#
#                     (3)根据 .env.example 创建本地 .env。
#
#                     (4)启动 Uvicorn，自动初始化所需数据库表。
#
#                     (5)打开 Swagger UI，测试学生 CRUD 与分页接口。
#
#                     (6)运行 pytest，确认自动化测试通过。
#
# 6.
#                     .gitignore：决定哪些尚未跟踪的文件通常不进入 Git。
#
#                     git add：把准备提交的修改加入暂存区。
#
#                     git commit：把暂存内容保存为本地版本。
#
#                     git push：将本地提交上传到远程仓库。