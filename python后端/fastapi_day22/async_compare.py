
import asyncio
import time


async def worker(name, seconds):
    print(f"{name} 开始")
    await asyncio.sleep(seconds)
    print(f"{name} 结束")
    return name


async def sequential():
    print("\n=== 顺序 await ===")
    start = time.perf_counter()

    await worker("A", 3)
    await worker("B", 1)
    await worker("C", 2)

    print(f"耗时：{time.perf_counter() - start:.2f} 秒")


async def using_tasks():
    print("\n=== create_task ===")
    start = time.perf_counter()

    t1 = asyncio.create_task(worker("A", 3))
    t2 = asyncio.create_task(worker("B", 1))
    t3 = asyncio.create_task(worker("C", 2))

    r1 = await t1
    r2 = await t2
    r3 = await t3

    print("结果：", [r1, r2, r3])
    print(f"耗时：{time.perf_counter() - start:.2f} 秒")

#gather() 按传入顺序整理结果
async def using_gather():
    print("\n=== gather ===")
    start = time.perf_counter()

    results = await asyncio.gather(
        worker("A", 3),
        worker("B", 1),
        worker("C", 2)
    )

    print("结果：", results)
    print(f"耗时：{time.perf_counter() - start:.2f} 秒")


async def main():
    await sequential()
    await using_tasks()
    await using_gather()


asyncio.run(main())
