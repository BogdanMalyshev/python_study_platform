---
id: m4-l15
module: m4-structure
title: "Наслідування і композиція"
summary: "Учень створює підклас, перевизначає методи через super(), перевіряє тип через isinstance і вибирає між \"є різновидом\" та \"має\"."
duration_min: 40
prerequisites: [m4-l14]
---

## Підклас: `class Dog(Animal)`

Батьківський клас пишеться в дужках після імені. Підклас без жодного рядка власного коду вже вміє все, що вміє батько: той самий `__init__`, ті самі методи.

```python live
class Animal:
    def __init__(self, name):
        self.name = name

    def speak(self):
        return "..."

    def introduce(self):
        return f"{self.name} says {self.speak()}"


class Dog(Animal):
    pass


rex = Dog("Rex")
print(rex.name)
print(rex.introduce())
```

Що ви маєте побачити:

```text
Rex
Rex says ...
```

`Dog` не має власного `__init__`, тому `Dog("Rex")` виконав `Animal.__init__`. Атрибут чи метод Python шукає спершу в самому об'єкті, потім у його класі, потім у батьківському класі. Спробуйте `Dog()` без імені: `TypeError` про пропущений аргумент `name` прийде з `Animal.__init__`, бо іншого конструктора немає.

## Перевірка типу: `isinstance`

`isinstance(obj, Class)` відповідає на питання "чи obj екземпляр цього класу або його нащадка". Собака є твариною, але тварина не обов'язково собака. З вбудованими типами це теж працює.

```python live
class Animal:
    def __init__(self, name):
        self.name = name


class Dog(Animal):
    pass


rex = Dog("Rex")
generic = Animal("Generic")

print(isinstance(rex, Dog), isinstance(rex, Animal))
print(isinstance(generic, Dog))
print(type(rex) == Animal)
print(isinstance("hello", str), isinstance(42, str))
```

Що ви маєте побачити:

```text
True True
False
False
True False
```

`isinstance` це прямий аналог `instanceof` з JS, а `type(rex) == Animal` ближче до `rex.constructor === Animal`: точний клас без урахування батьків. Для перевірок "чи це тварина" беріть `isinstance`, тоді майбутній `Cat(Animal)` пройде її без змін у коді. Додайте рядок `print(isinstance(True, int))`: вийде `True`, бо `bool` у Python сам є підкласом `int`.

## Перевизначення методу

Метод з тим самим ім'ям у підкласі перекриває батьківський (override). Батьківські методи, які звертаються до `self.speak()`, теж отримають нову версію: `self` тут собака, і пошук починається з класу собаки.

```python live
class Animal:
    def __init__(self, name):
        self.name = name

    def speak(self):
        return "..."

    def introduce(self):
        return f"{self.name} says {self.speak()}"


class Dog(Animal):
    def speak(self):
        return "Woof"


class Cat(Animal):
    def speak(self):
        return "Meow"


pets = [Dog("Rex"), Cat("Tom"), Animal("Generic")]
for pet in pets:
    print(pet.introduce())
```

Що ви маєте побачити:

```text
Rex says Woof
Tom says Meow
Generic says ...
```

Видаліть `speak` з `Cat`, і Том скаже `...`: метод знайдеться в `Animal`.

> **Пастка.** Ключового слова `override`, як у TS, у Python немає. Помилка в імені (`def speek(self)`) нічого не перевизначає, а тихо додає новий метод, і `introduce` далі кличе батьківський `speak`. Якщо перевизначення "не працює", спершу звірте ім'я з батьківським.

<!-- task: t1 -->

## `super()`: розширити, а не замінити

Часто підклас хоче не замінити батьківський метод, а дописати до нього. `super()` дає доступ до методів батька для поточного об'єкта. Найчастіше так розширюють `__init__`: батько записує свої атрибути, підклас додає свої.

```python live
class Animal:
    def __init__(self, name):
        self.name = name

    def describe(self):
        return self.name


class Dog(Animal):
    def __init__(self, name, breed):
        super().__init__(name)
        self.breed = breed

    def describe(self):
        return f"{super().describe()} ({self.breed})"


rex = Dog("Rex", "labrador")
print(rex.name, rex.breed)
print(rex.describe())
```

Що ви маєте побачити:

```text
Rex labrador
Rex (labrador)
```

Python не викликає батьківський `__init__` сам: якщо підклас визначив власний `__init__`, батьківський виконається лише через явний `super().__init__(...)`. Що буде, якщо цей рядок забути? Спершу дайте відповідь у тесті, потім закоментуйте рядок у прикладі вище і перевірте.

<!-- task: q1 -->

> **JS-аналог.** `class Dog(Animal)` це `class Dog extends Animal`, `super().__init__(name)` це `super(name)` у конструкторі, `super().describe()` це `super.describe()`. Різниця в тому, що JS не дасть звернутися до `this` до виклику `super`, а Python нічого не перевіряє, і забутий виклик проявиться лише при читанні атрибута.

<!-- task: t2 -->

## Композиція: "має", а не "є"

Перед `class B(A)` вимовте речення "B є різновидом A". Собака є твариною, тож наслідування. Машина не є двигуном, вона має двигун: тоді двигун стає атрибутом машини, а машина доручає йому роботу. Це композиція (composition), загальний термін ООП, а не щось специфічне для Python.

```python live
class Engine:
    def __init__(self, power):
        self.power = power

    def start(self):
        return f"engine {self.power} hp: vroom"


class ElectricMotor:
    def start(self):
        return "motor: silent hum"


class Car:
    def __init__(self, model, engine):
        self.model = model
        self.engine = engine

    def start(self):
        return f"{self.model} -> {self.engine.start()}"


golf = Car("Golf", Engine(150))
tesla = Car("Model 3", ElectricMotor())
print(golf.start())
print(tesla.start())
print(isinstance(golf, Engine))
```

Що ви маєте побачити:

```text
Golf -> engine 150 hp: vroom
Model 3 -> motor: silent hum
False
```

`Car` не знає, який двигун у нього всередині, йому досить, що в об'єкта є метод `start`. Тому двигун можна замінити навіть на ходу: допишіть `golf.engine = ElectricMotor()` і ще раз `print(golf.start())`. З `class Car(Engine)` машина отримала б `power` і `start` як власні, і пересадити її на електромотор без нового класу не вийшло б.

## Один рівень наслідування досить

```python
class Animal: ...
class Mammal(Animal): ...
class Dog(Mammal): ...
class ServiceDog(Dog): ...
```

Така ієрархія акуратно виглядає на діаграмі, але щоб зрозуміти один метод `ServiceDog`, доведеться відкрити чотири класи, а зміна в `Mammal` зачепить усіх нащадків. У Python-коді типова форма плоска: один базовий клас і кілька підкласів поруч, усе інше через композицію. Так влаштовані й моделі Django: `class Question(models.Model)`, один рівень. Python дозволяє і кількох батьків одразу (`class C(A, B)`), але це тема повного курсу.

Найчастіша причина завести батьківський клас: два класи з однаковим кодом. Спільне переїжджає в батька, у підкласах лишається тільки те, що відрізняється.

```python live
class Notification:
    def __init__(self, recipient, text):
        self.recipient = recipient
        self.text = text

    def channel(self):
        return "?"

    def send(self):
        return f"[{self.channel()}] to {self.recipient}: {self.text}"


class EmailNotification(Notification):
    def channel(self):
        return "email"


class SmsNotification(Notification):
    def channel(self):
        return "sms"


print(EmailNotification("olena@example.com", "Hi").send())
print(SmsNotification("+380501234567", "Code 1234").send())
```

Що ви маєте побачити:

```text
[email] to olena@example.com: Hi
[sms] to +380501234567: Code 1234
```

Додайте `PushNotification` з каналом `"push"`: це три рядки, а `send` писати не треба.

<!-- task: t3 -->

<!-- task: t4 -->

## Дослідницькі вправи

1. Додайте в `Animal` метод `__str__`, який повертає `self.name`, і зробіть `print(Dog("Rex"))`. Підклас успадковує і dunder-методи (жаргон спільноти від "double underscore": методи з подвійними підкресленнями).
2. Виконайте `help(Dog)` у REPL і знайдіть розділ "Methods inherited from Animal": так Python сам показує, звідки взявся кожен метод.
3. Зламайте композицію: `Car("Golf", "V8").start()`. Прочитайте traceback і поясніть, чому помилка `AttributeError` про `str`, а не про `Car`.
4. Побудуйте ланцюжок `Animal → Dog → Puppy`, де кожен рівень перевизначає `speak` через `super().speak()`. Порахуйте, скільки класів треба прочитати, щоб передбачити `Puppy("Bim").introduce()`.
5. Прочитайте розділ 9.5 "Inheritance" в офіційному туторіалі: https://docs.python.org/3/tutorial/classes.html#inheritance

## Підсумок

- `class B(A)` створює підклас, який має всі атрибути й методи `A`.
- Метод з тим самим ім'ям у підкласі перекриває батьківський, навіть коли його викликає код батька через `self`.
- `super().method(...)` викликає батьківську версію; власний `__init__` підкласу мусить сам викликати `super().__init__(...)`.
- Python не перевіряє, що `super().__init__` викликано, і немає `override`: помилки проявляються пізніше, при читанні атрибута.
- `isinstance(obj, A)` враховує нащадків, `type(obj) == A` ні.
- "Є різновидом" означає наслідування, "має" означає композицію: об'єкт в атрибуті.
- Один рівень наслідування плюс композиція покривають майже все.

## Що далі

Останній урок курсу, m4-l16, розкладає код на модулі маленького проєкту з оточенням і першим тестом. Класи з базовим батьком там з'являться знову, а в туторіалі Django ви зустрінете їх у кожній моделі й view.
