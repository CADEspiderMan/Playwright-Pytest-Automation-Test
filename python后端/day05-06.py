# 生成器会记住自己的迭代位置，已经取走的元素不会自动重新产生
# def count():
#     print("开始")
#     yield 10
#
#     print("继续")
#     yield 20
#
#     print("结束")
#     yield 30
#
# g = count()
# print("A")
# print(next(g))
# print("B")
# print(next(g))
# print("C")
from python自动化.第一阶段.第一天学习内容.多表合并与分组 import data


# nums = (x ** 2 for x in range(1, 5))
#
# print(next(nums))
# print(next(nums))
#
# for num in nums:
#     print(num)

# def even_number(n):
#     for i in range(0 , n + 1 , 2):
#         yield i
#
# m = even_number(10)
# for i in m:
#     print(i)
def batch_data(data , size):
    for i in range(0 , len(data) , size):
        yield data[i : i + size]

use_id = [101 , 102 , 103 , 104 , 105 , 106 , 107 , 108]
for i in batch_data(use_id, 3) :
    print(i)
