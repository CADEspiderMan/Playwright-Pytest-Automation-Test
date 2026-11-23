
import asyncio
import time


async def task(name):
    print(f"{name} 开始")

    await asyncio.sleep(2)

    print(f"{name} 结束")


async def main():       #async : 协程函数
    start = time.perf_counter()

    await asyncio.gather(       #   并发运行这三个协程 使这些任务的等待时间能够重叠
        task("A"),
        task("B"),
        task("C")
    )

    duration = time.perf_counter() - start

    print(f"总耗时：{duration:.2f} 秒")


asyncio.run(main())
