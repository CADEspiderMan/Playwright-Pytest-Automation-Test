
import asyncio
import time


async def task(name, seconds):
    print(f"{name}：开始")

    await asyncio.sleep(seconds)

    print(f"{name}：结束")


async def main():
    start = time.perf_counter()

    print("① main 开始")

    result = await asyncio.gather(
        task("A", 3),
        task("B", 1),
        task("C", 2),
        return_exceptions = True        #一次拿到每个任务的结果，包括出现的异常
    )

    print("⑤ main 结束")

    duration = time.perf_counter() - start
    print(f"总耗时：{duration:.2f} 秒")



asyncio.run(main())
