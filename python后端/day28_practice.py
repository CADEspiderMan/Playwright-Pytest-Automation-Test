import asyncio
import time

async def query_student(name):
    try:
        print(f"开始查询：{name}")
        await asyncio.sleep(10)
        if name == "Jack":
            raise ValueError("Jack的数据查询失败")

    except asyncio.CancelledError:
        print(f"{name}的查询任务取消")
        raise

    finally:
        print(f"{name} 执行清理操作")


async def main():
    start = time.perf_counter()
    results = await asyncio.gather(
        query_student("Tom" ),
        query_student("Jack"),
        # query_student("Lucy" , 3),
        return_exceptions = True
    )
    print("\n最终结果为：")
    for result in results:
        if isinstance(result, Exception):
            print("查询失败" , result)
        else:
            print("查询成功" , result)
    duration = time.perf_counter() - start
    print(f"总耗时为{duration:.2f}秒")

    task = asyncio.create_task(
        query_student("Lucy")
    )
    await asyncio.sleep(1)
    print("用户取消查询")
    task.cancel()       #它会向任务发出取消请求。

    try:
        await task
    except asyncio.CancelledError:
        print("main 已确认取消结果")

if __name__ == "__main__":      #控制开关
        asyncio.run(main())     #启动和管理事件循环

    #   asyncio.run(main())同步与异步、协程、事件循环。
    #   async def 与 await 的运行机制
    #   asyncio.gather()的并发执行与结果顺序。
    #   asyncio.create_task()的任务调度。
    #   异步异常处理与return_exceptions = True。
    #   task.cancel()与任务取消。
    #   FastAPI同步路由和异步路由的适用场景。

# FastAPI
#  ├── Router：HTTP 路由与参数校验
#  ├── Pydantic：输入输出数据模型
#  ├── Dependencies：依赖注入
#  ├── Manager：业务逻辑
#  ├── Repository：SQLite 数据访问
#  ├── Middleware：日志与耗时统计
#  ├── Config：环境配置
#  └── Tests：pytest 自动化验证
