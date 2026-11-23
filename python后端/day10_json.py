                        # 配置管理 + JSON 数据 + 项目分层
# 一、json          Python dict 是 Python 中的数据结构。JSON 是一种数据交换格式。(json与字典类似)

# 方法	                                作用
# json.dumps()	            Python对象 → JSON字符串
# json.loads()	            JSON字符串 → Python对象
# json.dump()	                Python对象 → JSON文件
# json.load()	                JSON文件 → Python对象

# 有 s → string（字符串）     dumps()、loads()  处理字符串
# 无s                        dump() load() 处理文件
#             dumps / loads  → 字符串     查不到： student is None
#             dump  / load   → 文件              not student

import json

# 将字典写入json字符串中
# student = {
#     "name": "Cade",
#     "age": 22,
#     "Skill" : ["Python" , "SQL"]
# }
# json_data = json.dumps(student , ensure_ascii=False)
# student ensure_ascii=False :主要是为了让中文直接显示出来，而不是显示成 Unicode 转义形式
# print(json_data)

#从json字符串中转换为字典

# json_data2 = '{"name" : "Zhowah" , "age" : 20, "Skill" : ["Python" , "C++"]}'
# student2 = json.loads(json_data2)
# print(student2)

# json.dump() 是把 Python 对象直接写进 JSON 文件里
student = {
    "name": "张三",
    "age": 20
}

with open("student.json", "w", encoding="utf-8") as f:
    json.dump(student, f, ensure_ascii=False, indent=4)
    # student：要保存的Python字典
    # f：打开的文件对象
    # ensure_ascii = False：中文正常显示
    # indent = 4：让JSON文件格式更整齐

# 如果要把 student.json 重新读成 Python 字典
with open("student.json", "r", encoding="utf-8") as f:
    student = json.load(f)