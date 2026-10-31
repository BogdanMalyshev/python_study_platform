---
id: m4-l13
module: m4-structure
title: "Модулі та імпорт"
summary: "Імпортуєте `math`, `random` і `datetime` трьома формами, виносите функції у власний файл і захищаєте запуск через `if __name__ == \"__main__\":`."
duration_min: 45
prerequisites: [m3-l12]
---

Модуль (module, офіційний термін) у Python це звичайний файл `.py`. Ви вже імпортували два: `sys` в уроці m1-l04 і `json` в уроці m3-l11. Тут розберемо, які бувають форми імпорту, що відбувається в момент імпорту і як розкласти власну програму на кілька файлів.

## Три форми import

```python live
import math

print(math.sqrt(16))                    # -> 4.0
print(math.pi)                          # -> 3.141592653589793
print(math.floor(3.7), math.ceil(3.2))  # -> 3 4
print(type(math))                       # -> <class 'module'>
```

`import math` створює рівно одну змінну, `math`, і це об'єкт модуля; усе, що в ньому є, ви дістаєте через крапку. Замініть `math.sqrt(16)` на `sqrt(16)` і отримаєте `NameError: name 'sqrt' is not defined`: імпорт не висипає вміст модуля у ваш простір імен (namespace, офіційний термін).

```python live
from math import sqrt, pi
import datetime as dt

print(sqrt(2))                # -> 1.4142135623730951
print(round(pi, 3))           # -> 3.142
print(dt.date(2026, 10, 30))  # -> 2026-10-30
```

`from math import sqrt, pi` бере з модуля конкретні імена, і далі вони доступні без префікса, але самої змінної `math` тепер немає. `import datetime as dt` імпортує модуль під іншим ім'ям; додайте рядок `print(datetime)` і побачите `NameError: name 'datetime' is not defined`, бо після `as` існує лише `dt`.

> **JS-аналог.** `import math` це `import * as math from "math"`, `from math import sqrt` це `import { sqrt } from "math"`, `as` працює так само. Дві різниці: пишеться ім'я модуля, а не шлях (без `./` і без `.py`), і ключового слова `export` немає. Усе, що визначено на верхньому рівні файла, можна імпортувати.

<!-- task: t1 -->

## datetime і random

```python live
from datetime import date, timedelta

start = date(2026, 10, 30)
deadline = date(2026, 12, 25)

print(deadline - start)                    # -> 56 days, 0:00:00
print((deadline - start).days)             # -> 56
print(start + timedelta(days=7))           # -> 2026-11-06
print(start.year, start.month, start.day)  # -> 2026 10 30
```

Різниця двох дат це об'єкт `timedelta`, а його атрибут `.days` дає звичайне ціле число. Дату можна зсунути, додавши `timedelta`; замініть `timedelta(days=7)` на `timedelta(weeks=2)` і отримаєте `2026-11-13`.

```python live
import datetime

print(datetime.date(2026, 1, 1))             # -> 2026-01-01
print(datetime.datetime(2026, 1, 1, 9, 30))  # -> 2026-01-01 09:30:00
```

> **Пастка.** Модуль `datetime` містить клас, який теж зветься `datetime`. Після `import datetime` виклик `datetime.now()` падає з `AttributeError: module 'datetime' has no attribute 'now'`, бо `now` є в класі, а не в модулі. Пишіть або `datetime.datetime.now()`, або `from datetime import datetime` і тоді `datetime.now()`. Поточний час щоразу інший, тому в завданнях дата завжди приходить параметром.

<!-- task: t2 -->

```python live
import random

random.seed(42)
print(random.randint(1, 6))                   # -> 6
print(random.choice(["red", "green", "blue"]))  # -> red

cards = [1, 2, 3, 4, 5]
random.shuffle(cards)
print(cards)                                  # -> [2, 4, 5, 3, 1]
```

`randint(a, b)` включає обидві межі, `choice` бере один елемент, `shuffle` перемішує список на місці й повертає `None`. `random.seed(42)` фіксує стартову точку генератора, тому з тим самим seed ви щоразу отримаєте ті самі числа; приберіть рядок із `seed`, запустіть кілька разів, і вивід почне мінятися.

<!-- task: t3 -->

## dir() і help()

```python live
import math

names = [name for name in dir(math) if not name.startswith("_")]
print(len(names))   # -> 61
print(names[:8])    # -> ['acos', 'acosh', 'asin', 'asinh', 'atan', 'atan2', 'atanh', 'cbrt']
print("sqrt" in dir(math))  # -> True
```

`dir(module)` повертає список усіх імен у модулі. Імена з подвійним підкресленням на початку й наприкінці, як `__name__`, службові; у спільноті їх звуть dunder (жаргон, від "double underscore"), тому фільтр їх відкидає. Приберіть `if not name.startswith("_")` і подивіться, скільки їх.

```python
import math

help(math.sqrt)
```

```text
Help on built-in function sqrt in module math:

sqrt(x, /)
    Return the square root of x.
```

`help` друкує docstring, так само як для ваших функцій в уроці m2-l07. У REPL довгу довідку відкриває пейджер, вихід з нього клавішею `q`. Спробуйте `help(random.shuffle)`, а для повної картини по модулю `help(datetime)`.

## Власний модуль у сусідньому файлі

Створіть у корені курсу папку `practice-basics/m4-l13/demo/` і наберіть два файли.

```python
# file: practice-basics/m4-l13/demo/units.py
print("units.py виконується, __name__ =", __name__)


def km_to_miles(km):
    return round(km * 0.621371, 2)
```

```python
# file: practice-basics/m4-l13/demo/main.py
import units
import units  # другий імпорт нічого не виконує

print(units.km_to_miles(10))
print(units.__name__)
```

```text
$ .venv/bin/python practice-basics/m4-l13/demo/main.py
units.py виконується, __name__ = units
6.21
units
$ .venv/bin/python practice-basics/m4-l13/demo/units.py
units.py виконується, __name__ = __main__
```

Ім'я модуля це ім'я файла без `.py`. Під час першого імпорту Python виконує весь файл згори донизу і запам'ятовує готовий модуль, тому другий `import units` нічого не друкує. Ось чому модуль з функціями не повинен на верхньому рівні нічого друкувати, питати `input()` чи читати файли: усе це станеться в кожного, хто його імпортує.

Зверніть увагу на `__name__`. При імпорті це ім'я модуля, `units`, а коли файл запускають напряму, Python ставить у `__name__` рядок `"__main__"`. На цьому побудований наступний прийом.

## Перевірка `if __name__ == "__main__"`

```python
# file: practice-basics/m4-l13/demo/units.py
def km_to_miles(km):
    return round(km * 0.621371, 2)


if __name__ == "__main__":
    print("Самоперевірка:", km_to_miles(42.195))
```

```python
# file: practice-basics/m4-l13/demo/main.py
from units import km_to_miles

print(km_to_miles(10))
```

```text
$ .venv/bin/python practice-basics/m4-l13/demo/units.py
Самоперевірка: 26.22
$ .venv/bin/python practice-basics/m4-l13/demo/main.py
6.21
```

Блок під `if __name__ == "__main__":` виконується лише тоді, коли файл запущено як програму, а при імпорті пропускається. Так один файл служить і бібліотекою, і скриптом. Приберіть рядок з `if` (і відступ під ним) та запустіть `main.py`: самоперевірка знову з'явиться у виводі чужої програми.

<!-- task: q1 -->

## Де Python шукає модулі

```python
# file: practice-basics/m4-l13/demo/where.py
import sys

print(sys.path[0])
```

```text
$ .venv/bin/python practice-basics/m4-l13/demo/where.py
/Users/you/python-course/practice-basics/m4-l13/demo
```

`sys.path` це список папок, які Python перебирає по черзі, коли бачить `import`. Перша з них це папка запущеного скрипта (не поточна папка термінала), далі стандартна бібліотека і пакети з віртуального оточення. Перший знайдений файл з потрібним іменем перемагає.

Перевірте це на собі: наберіть у `demo/` ще два файли і запустіть `dice.py`.

```python
# file: practice-basics/m4-l13/demo/random.py
print("це мій random.py")
```

```python
# file: practice-basics/m4-l13/demo/dice.py
import random

print(random.__file__)
print(random.randint(1, 6))
```

```text
$ .venv/bin/python practice-basics/m4-l13/demo/dice.py
це мій random.py
/Users/you/python-course/practice-basics/m4-l13/demo/random.py
Traceback (most recent call last):
  File "/Users/you/python-course/practice-basics/m4-l13/demo/dice.py", line 4, in <module>
    print(random.randint(1, 6))
          ^^^^^^^^^^^^^^
AttributeError: module 'random' has no attribute 'randint'
```

> **Пастка.** Файл `random.py` у папці скрипта закриває стандартний модуль: `import random` знаходить ваш файл першим, виконує його і більше нічого не шукає. Коли модуль "раптом" не має очевидного атрибута, друкуйте `module.__file__` і дивіться, звідки він насправді прийшов. Лікування одне: перейменувати свій файл. Не називайте файли `random.py`, `json.py`, `datetime.py` і загалом іменами модулів стандартної бібліотеки.

Видаліть `demo/random.py`, після цього `dice.py` знову друкує шлях до стандартного `random.py` і число від 1 до 6.

<!-- task: p1 -->

## Дослідницькі вправи

1. Додайте в `units.py` на верхньому рівні `print("loading")` і імпортуйте `units` з двох різних місць `main.py`: на початку і всередині функції, яку викликаєте двічі. Скільки разів надрукується `loading`?
2. Запустіть `import this` у REPL. Це теж модуль, і весь його ефект це код верхнього рівня, виконаний при імпорті.
3. Відкрийте документацію модуля `random` (https://docs.python.org/3/library/random.html), знайдіть `random.sample` і порівняйте його з `shuffle`: що повертає кожен і що змінює.
4. Створіть у `demo/` файл `sys.py` і запустіть `where.py`. Чи зламався `import sys`, як у випадку з `random`? Порівняйте з `print(sys.builtin_module_names)` і поясніть результат.
5. Напишіть `from math import *` і подивіться, що з'явилось у `dir()` без аргументів. Чому в реальному коді так не пишуть?

## Підсумок

- Модуль це файл `.py`; ім'я модуля це ім'я файла без розширення.
- `import m` дає одну змінну `m`, `from m import x` дає лише `x`, `import m as alias` перейменовує модуль.
- Код модуля виконується один раз, при першому імпорті; повторний `import` бере готовий модуль.
- `__name__` дорівнює `"__main__"` у запущеному файлі й імені модуля в імпортованому; під `if __name__ == "__main__":` кладіть код запуску.
- `dir()` показує імена в модулі, `help()` друкує документацію.
- Python шукає модулі за `sys.path`, і папка скрипта йде першою, тому свій `random.py` закриває стандартний.
- `random.seed` робить випадкові числа відтворюваними, різниця дат дає `timedelta` з атрибутом `.days`.

## Що далі

Наступний урок m4-l14 про класи: `class`, `__init__`, `self` і методи. Класи живуть у модулях так само, як функції, і імпортуються тим самим `from shapes import Circle`.
