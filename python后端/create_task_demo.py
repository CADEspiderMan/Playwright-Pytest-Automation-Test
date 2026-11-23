
import asyncio


async def worker():
    print("③ worker 开始")

    await asyncio.sleep(1)

    print("⑤ worker 结束")

    return "任务完成"


async def main():
    print("① main 开始")

    task = asyncio.create_task(worker())        #将协程安排到事件循环中运行，立即返回 Task 对象

    print("② create_task 已返回")          #直接执行该worker()

    result = await task

    print("⑥ 收到结果：", result)


asyncio.run(main())

# 六、          create_task   与                       gather 的区别
# 对比	    asyncio.create_task()	                asyncio.gather()
# 主要作用	创建并安排单个异步任务	                并发运行多个可等待对象并汇总结果
# 返回什么    	Task 对象	                            等待完成后得到结果列表
# 适合什么情况	需要先启动任务，稍后再等待	            希望一起等待多个任务完成