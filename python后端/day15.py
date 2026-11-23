            #把数据库连接逻辑抽出来复用，并理解 Repository / Service 分层思路
#  Repository:      都是在直接和数据库打交道        专门负责“数据怎么取、怎么存”的一层
#   例子：add_student()、find_student()
#  Service:         业务规则   if student_already_exists:
                            #     print("学生已存在，不能重复添加")
        #碰数据库、写 SQL         →            Repository     database.py

        #判断业务规则、决定能不能做           →            Service   manager.py

# 为了让各层职责清晰，通常让 main/API 层调用 Service，再由 Service 调 Repository

    # repo = database.py的类 ， 然后在manager.py中使用self.repo.add_atudent()