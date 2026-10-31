---
id: m4-l14
module: m4-structure
title: "Класи: __init__, self і методи"
summary: "Учень визначає клас з __init__, атрибутами, методами й __str__, розуміє явний self, відрізняє атрибут класу від атрибута екземпляра і знає, коли словник варто замінити класом."
duration_min: 45
prerequisites: [m4-l13]
---

## Клас і `__init__`

`class` створює новий тип, а екземпляр з'являється, коли ви викликаєте клас як функцію: `User("Ann", 30)`, без `new`. Python створює порожній об'єкт і одразу викликає на ньому `__init__`, передаючи цей об'єкт першим аргументом, а ваші аргументи слідом. Методи з подвійними підкресленнями документація називає спеціальними методами (special methods), а спільнота каже "dunder" (від double underscore), це жаргон, але на співбесіді його зрозуміють.

```python live
class User:
    def __init__(self, name, age):
        self.name = name
        self.age = age


ann = User("Ann", 30)
print(ann.name, ann.age)
print(type(ann))
```

Що ви маєте побачити:

```text
Ann 30
<class '__main__.User'>
```

Додайте в `__init__` третій параметр `email` і подивіться, яку помилку тепер дає старий виклик `User("Ann", 30)`.

<!-- task: t1 -->

## Методи і явний `self`

Метод це звичайна функція всередині тіла класу. Перший параметр отримує сам об'єкт, і за домовленістю він називається `self`. Запис `ann.greet()` Python перетворює на `User.greet(ann)`: останній рядок прикладу робить це вручну і дає той самий результат.

```python live
class User:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def greet(self):
        return f"Hi, I'm {self.name}"

    def birthday(self):
        self.age += 1


ann = User("Ann", 30)
print(ann.greet())
ann.birthday()
print(ann.age)
print(User.greet(ann))
```

Що ви маєте побачити:

```text
Hi, I'm Ann
31
Hi, I'm Ann
```

Приберіть `self.` перед `age` у `birthday` і запустіть: побачите `UnboundLocalError`, бо без `self.` це локальна змінна функції, а не атрибут.

> **JS-аналог.** `self` це `this`, тільки явний. У JS `this` визначається тим, як функцію викликали, і губиться, коли передаєте `obj.method` як callback. У Python `self` звичайний параметр, і `ann.greet` вже пам'ятає свій об'єкт: `say_hi = ann.greet; say_hi()` поверне `"Hi, I'm Ann"` без жодного `bind`. Ціна за це одна: `self` треба писати першим параметром кожного методу і перед кожним атрибутом.

```python live
class User:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def greet():
        return "Hi"


ann = User("Ann", 30)
print(ann.greet())
```

```text
TypeError: User.greet() takes 0 positional arguments but 1 was given
```

> **Пастка.** Забутий `self` у `def` дає помилку, яка на перший погляд бреше: ви ж нічого не передавали. Передав Python, бо `ann.greet()` це `User.greet(ann)`. Друга форма тієї самої помилки тихіша: `name = name` замість `self.name = name` у `__init__` створює локальну змінну, і падіння станеться пізніше, з `AttributeError: 'User' object has no attribute 'name'` у зовсім іншому методі.

<!-- task: t2 -->

## Атрибути живуть в об'єкті

Атрибут це ім'я, прив'язане до конкретного об'єкта. Його можна читати, перезаписувати і навіть додати новий поза `__init__`: Python не перевіряє набір полів, як це робив би TypeScript. Але такий атрибут з'явиться лише в одному об'єкті, тому всі поля заводять в `__init__`.

```python live
class User:
    def __init__(self, name, age):
        self.name = name
        self.age = age


ann = User("Ann", 30)
ann.age = 31
ann.email = "ann@example.com"
print(ann.age, ann.email)

bob = User("Bob", 25)
print(bob.email)
```

Що ви маєте побачити:

```text
31 ann@example.com
Traceback (most recent call last):
  ...
AttributeError: 'User' object has no attribute 'email'
```

Замініть останній рядок на `print(ann.emial)` з одруківкою: помилка тепер закінчується підказкою `Did you mean: 'email'?`, бо в `ann` такий атрибут є.

## `__str__`: що друкує `print`

Без підготовки `print(ann)` показує тип і адресу в пам'яті, з якої нічого не зрозуміло. Метод `__str__` повертає рядок, який Python бере щоразу, коли об'єкт перетворюють на текст: у `print`, у `str()` і всередині f-рядка.

```python live
class User:
    def __init__(self, name, age):
        self.name = name
        self.age = age


ann = User("Ann", 30)
print(ann)
```

```text
<__main__.User object at 0x10310f2c0>
```

Адреса у вас буде інша. Тепер з `__str__`:

```python live
class User:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def __str__(self):
        return f"{self.name} ({self.age})"


ann = User("Ann", 30)
print(ann)
print(f"User: {ann}")
print(str(ann))
```

Що ви маєте побачити:

```text
Ann (30)
User: Ann (30)
Ann (30)
```

Поверніть з `__str__` просто `self.age` і отримаєте `TypeError: __str__ returned non-string (type int)`: метод зобов'язаний повертати рядок.

<!-- task: t3 -->

## Атрибут класу проти атрибута екземпляра

Ім'я, присвоєне прямо в тілі класу, а не через `self`, належить класу і спільне для всіх екземплярів. Коли ви читаєте `ann.role`, Python шукає спершу в самому об'єкті, а якщо там немає, то в класі. Присвоєння `ann.role = ...` завжди пише в об'єкт і закриває собою значення класу лише для `ann`.

```python live
class User:
    role = "member"

    def __init__(self, name):
        self.name = name


ann = User("Ann")
bob = User("Bob")
print(ann.role, bob.role)

ann.role = "admin"
print(ann.role, bob.role, User.role)

User.role = "guest"
print(ann.role, bob.role)
```

Що ви маєте побачити:

```text
member member
admin member member
admin guest
```

Зміна `User.role` дійшла до `bob`, бо в `bob` власного `role` немає, а `ann` уже має свій. Приберіть рядок `ann.role = "admin"` і передбачте вивід до запуску.

<!-- task: q1 -->

> **Пастка.** Список чи словник в тілі класу один на всі екземпляри. `self.items.append(...)` нічого не присвоює, тож нового атрибута в об'єкті не з'являється: метод знаходить список класу і змінює його для всіх. Усе, що має бути своїм у кожного об'єкта, створюйте в `__init__` через `self.items = []`. Атрибут класу лишайте для констант на кшталт `role = "member"`.

```python live
class Cart:
    def __init__(self):
        self.items = []

    def add(self, item):
        self.items.append(item)


a = Cart()
b = Cart()
a.add("apple")
print(a.items, b.items)
```

```text
['apple'] []
```

## Клас чи словник

У m3-l10 запис був словником, а логіка жила в окремих функціях, які приймають цей словник першим аргументом. Це працює, і для даних без поведінки так і треба. Але коли функцій навколо одного словника стає кілька, у вас уже є клас, просто розібраний на частини: словник стає атрибутами, а перший аргумент стає `self`.

```python live
order = {"id": 17, "items": [("tea", 80), ("cake", 120)]}


def order_total(order):
    total = 0
    for name, price in order["items"]:
        total += price
    return total


print(order_total(order))
```

```text
200
```

Те саме як клас:

```python live
class Order:
    def __init__(self, order_id):
        self.order_id = order_id
        self.items = []

    def add(self, name, price):
        self.items.append((name, price))

    def total(self):
        total = 0
        for name, price in self.items:
            total += price
        return total

    def __str__(self):
        return f"Order #{self.order_id}: {self.total()} UAH"


order = Order(17)
order.add("tea", 80)
order.add("cake", 120)
print(order)
print(Order(18))
```

Що ви маєте побачити:

```text
Order #17: 200 UAH
Order #18: 0 UAH
```

Клас дає дві речі, яких словник не дає. Набір полів зафіксований в `__init__`: якщо забути аргумент, помилка буде одразу при створенні, `User("Ann")` дає `TypeError: User.__init__() missing 1 required positional argument: 'age'`, а не через три функції. І поведінка лежить поруч з даними: `order.total()` не треба шукати по модулях.

Словника досить, коли дані просто переносяться: прочитали JSON через `json.load`, змінили поле, записали назад. Так само для ключів, які заздалегідь невідомі, як у підрахунку частот. Правило просте: з'явилась друга функція, яка приймає той самий словник першим аргументом, час писати клас.

<!-- task: t4 -->

## Дослідницькі вправи

- Покладіть два об'єкти `User` з `__str__` у список і надрукуйте список. `__str__` не спрацює. Знайдіть у документації Python (розділ Data model), який метод використовує список для своїх елементів.
- Перейменуйте `self` на `me` в усіх методах класу `User`. Код працює? Що це каже про те, чи є `self` ключовим словом.
- Допишіть у `User` атрибут класу `count = 0` і в `__init__` рядок `User.count += 1`. Створіть три об'єкти і надрукуйте `User.count`. Потім замініть рядок на `self.count += 1` і поясніть, чому `User.count` лишився `0`.
- Візьміть будь-який словник-запис із ваших вправ m3-l10 і перепишіть у клас з одним методом і `__str__`.
- Викличте `print(dir(ann))` і знайдіть у списку свої атрибути й методи серед вбудованих.

## Підсумок

- `class Name:` створює тип, а `Name(...)` створює екземпляр, без `new`.
- `__init__` заповнює щойно створений об'єкт; усі атрибути екземпляра заводять саме тут.
- `self` це явний перший параметр кожного методу; `obj.method()` означає `Class.method(obj)`.
- Без `self.` присвоєння в методі створює локальну змінну, а не атрибут.
- `__str__` повертає рядок для `print`, `str()` і f-рядків.
- Атрибут класу спільний для всіх екземплярів; змінюваний список чи словник там стає спільним станом.
- Клас замість словника, коли до даних додається поведінка; словник для даних, які просто переносяться.

## Що далі

Наступний урок m4-l15 про наслідування і композицію: `class Dog(Animal)`, перевизначення методів і `super()`. Там знадобиться все звідси: `__init__`, `self`, методи і `__str__`, які підклас буде перевизначати.
