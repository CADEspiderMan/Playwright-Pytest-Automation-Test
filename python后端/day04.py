# 类(Student) = 模板 / 蓝图
# 对象(student1) = 根据这个模板创建出来的具体东西
# (student.name):这个对象添加属性  每个对象可以拥有属于自己的数据。
# self → student1 这个对象      self 就是“当前正在调用这个方法的对象”。
# self.name : 对象自己的属性           可以创建很多不同的对象
# super()：子类调用父类        super().__init__(name)  ：调用父类 Animal 的 __init__()。
#self和super区别：普通 self.xxx()：优先找当前对象对应的类；super().xxx()：去找父类的方法。


# Person                    类
# │
# ├── name                  ← 父类初始化
# ├── introduce()           ← 父类方法
# │
# └── Student(Person)
#     │
#     ├── school            ← 类属性
#     ├── age               ← 实例属性
#     ├── __init__()        ← 子类初始化
#     │      └── super()    ← 调用父类初始化
#     │
#     └── introduce()       ← 方法重写

# __XX__函数：自动调用对象
# __init__():确认基础属性  __str__():输出内容 __repr__():一般对象是列表时先打印
# __str__：给人看的，比较友好。 __repr__：给开发者看的，比较详细、明确。
# __str__ 更偏向“展示给用户看”，__repr__ 更偏向“展示对象本身的信息，方便开发和调试
# __eq__():两个 Student 对象在什么情况下算“相等”
class Animal:       #类
    school = "XX小学"     #类属性

    # __str__  → 对象怎么“展示”
    #     # __repr__ → 对象怎么“描述”
    #     # __eq__   → 两个对象怎么“比较相等”


    # def __init__(self , name , age):
    #     self.name = name      #实例对象
    #     self.age = age

    # def __str__(self):
    #     return f"我是{self.name}，今年{self.age}岁"
    
    # def __repr__(self):
    #     return f"Student(name='{self.name}', age={self.age})"

    # def __eq__(self , other):
    #     return self.school == other.school

    # def __len__(self):
    #     print(len(self.school))
    # __len__必须返回非负整数。

    #def __iter__(self):
    #         self.count = 0
    #     return iter(self.school)
    # 列表可以被迭代，但列表本身不是迭代器。iter(list)才会返回列表对应的迭代器。__iter__()应返回迭代器，而不是仅仅返回可迭代对象。
    # #def shelf(self):
    # self.count += 1
    # if count > 3:
    #     raise StopIteration    StopIteration:告诉 Python 迭代已经结束
    # return self.count

    # len(obj)       → obj.__len__()
    # obj == other   → obj.__eq__(other)
    # print(obj)     → obj.__str__()

    def eat(self):  #实例方法
        print("动物吃东西")

class Dog(Animal):      #继承
    def eat(self):  #方法重写
        print("狗吃狗粮")

class Cat(Animal):
    def eat(self):
        print("猫吃猫粮")

animals = [Dog() , Cat()]       #创建一个列表，只不过列表里面放的是对象。
for animal in animals:          #多态
    animal.eat()
