---
id: m3-l12
module: m3-data
title: "Помилки та винятки"
summary: "Учень читає traceback знизу вгору, ловить конкретні винятки через try/except з else і finally, кидає власний ValueError через raise і пише перевірку вводу, яка не падає на неправильному числі."
duration_min: 45
prerequisites: [m3-l11]
---

## Traceback читається знизу вгору

Там, де JS повертає `undefined`, `NaN` чи `Infinity` і йде далі, Python зупиняється в тому самому рядку і кидає виняток (exception, офіційна назва в документації). Якщо його ніхто не перехопив, програма завершується і друкує traceback (теж офіційний термін, так і кажуть на співбесідах): звіт про те, що сталося і де. Наберіть і запустіть:

```python live
def average(numbers):
    return sum(numbers) / len(numbers)


def report(data):
    return f"average: {average(data['scores'])}"


print(report({"scores": [4, 5, 3]}))
print(report({"scores": []}))
```

Що ви маєте побачити (на платформі замість `main.py` буде інша назва файлу):

```text
average: 4.0
Traceback (most recent call last):
  File "main.py", line 10, in <module>
    print(report({"scores": []}))
          ^^^^^^^^^^^^^^^^^^^^^^
  File "main.py", line 6, in report
    return f"average: {average(data['scores'])}"
                       ^^^^^^^^^^^^^^^^^^^^^^^
  File "main.py", line 2, in average
    return sum(numbers) / len(numbers)
           ~~~~~~~~~~~~~^~~~~~~~~~~~~~
ZeroDivisionError: division by zero
```

Замініть `[]` на `[1]` у другому виклику, і traceback зникне.

Читайте з останнього рядка. `ZeroDivisionError: division by zero` це тип винятку і повідомлення: тип називає категорію проблеми, повідомлення уточнює, що саме. Над ним кадр, де виняток виник: файл, номер рядка, функція (`in average`) і сам рядок коду, під яким `^` позначає операцію, що впала. Ще вище кадр, що викликав `average` (`in report`), а на самому верху `<module>`, тобто код верхнього рівня файлу. Зазвичай причину видно з останніх трьох рядків.

> **JS-аналог.** V8 друкує стек навпаки: `Error: message` першим рядком, під ним `at average (main.js:2)`, найсвіжіший виклик зверху. Python пише "most recent call last": найсвіжіший кадр і повідомлення внизу. Звичка читати перший рядок тут покаже вам лише точку входу програми.

## Шість винятків, які ви побачите найчастіше

Запускайте по одному: закоментуйте рядок, що вже впав, і розкоментуйте наступний.

```python live
print(int("abc"))
# print("age: " + 30)
# print({"name": "Ann"}["email"])
# print([10, 20, 30][3])
# print(open("missing.txt"))
# print(10 / 0)
```

```text
Traceback (most recent call last):
  File "main.py", line 1, in <module>
    print(int("abc"))
          ^^^^^^^^^^
ValueError: invalid literal for int() with base 10: 'abc'
```

Пройдіть так усі шість рядків і звірте останній рядок кожного traceback з таблицею.

| Виняток | Коли виникає | Останній рядок traceback | Що було б у JS |
|---|---|---|---|
| `ValueError` | тип правильний, значення ні | `ValueError: invalid literal for int() with base 10: 'abc'` | `Number("abc")` дає `NaN` |
| `TypeError` | операція не підходить для типу | `TypeError: can only concatenate str (not "int") to str` | `"age: " + 30` дає `"age: 30"` |
| `KeyError` | у словнику немає ключа | `KeyError: 'email'` | `undefined` |
| `IndexError` | індекс поза списком | `IndexError: list index out of range` | `undefined` |
| `FileNotFoundError` | файлу за шляхом немає | `FileNotFoundError: [Errno 2] No such file or directory: 'missing.txt'` | `ENOENT` у Node, теж виняток |
| `ZeroDivisionError` | ділення на нуль: `/`, `//`, `%` | `ZeroDivisionError: division by zero` | `Infinity` або `NaN` |

Повідомлення `KeyError` складається лише з ключа, тому `KeyError: 'email'` читається як "ключа 'email' немає". Якщо відсутній ключ для вас нормальна ситуація, а не помилка, виняток ловити не треба: `d.get("email")` з уроку m3-l10 поверне `None`.

## try/except: ловимо конкретний тип

Код, що може впасти, кладеться в `try`, а реакція на виняток в `except` з назвою типу. Якщо в `try` виникає виняток цього типу, решта `try` пропускається, виконується `except`, і програма йде далі.

```python live
text = "42x"
try:
    age = int(text)
    print("age:", age)
except ValueError:
    print("not a number:", text)
print("program goes on")
```

```text
not a number: 42x
program goes on
```

Замініть `"42x"` на `"42"`: надрукується `age: 42`, а `except` не виконається.

<!-- task: t1 -->

Один `try` може мати кілька `except` під різні типи. `as e` кладе об'єкт винятку в змінну, і `print(e)` дає його повідомлення. Функція, що не дійшла до `return`, повертає `None`, тому після кожного повідомлення друкується `None`.

```python live
def to_int(value):
    try:
        return int(value)
    except ValueError as e:
        print("ValueError:", e)
    except TypeError as e:
        print("TypeError:", e)


print(to_int("7"))
print(to_int("seven"))
print(to_int(None))
```

```text
7
ValueError: invalid literal for int() with base 10: 'seven'
None
TypeError: int() argument must be a string, a bytes-like object or a real number, not 'NoneType'
None
```

Видаліть блок `except TypeError`: тепер `to_int(None)` ніхто не ловить, і програма завершується traceback-ом з `TypeError`.

Якщо реакція на кілька типів однакова, їх перелічують кортежем:

```python
def to_int(value):
    try:
        return int(value)
    except (ValueError, TypeError):
        return None


print(to_int("7"), to_int("seven"), to_int(None))  # -> 7 None None
```

Python перевіряє `except` згори вниз і виконує перший, чий тип збігся. Виняток, тип якого не названо в жодному `except`, летить далі, ніби `try` не було. У цьому головна відмінність від JS: там `catch (e)` ловить усе підряд, і тип доводиться перевіряти вручну через `instanceof`, а тут ви одразу кажете, які помилки очікуєте, і решта лишається видимою.

<!-- task: t2 -->

> **Пастка.** Голий `except:` без типу ловить усе, включно з вашими власними багами (і майже так само поводиться `except Exception:`). Це звичка з JS, де `catch` інакше не вміє. Опечатка в імені змінної дає `NameError`, а голий `except:` перетворює її на тихе "неправильне значення".

```python live
def parse(text):
    try:
        return int(txt)
    except:
        return 0


print(parse("42"))
```

```text
0
```

Замініть `except:` на `except ValueError:`, і замість мовчазного `0` побачите справжню причину: `NameError: name 'txt' is not defined. Did you mean: 'text'?`.

Крім багів, голий `except:` ловить `KeyboardInterrupt`, тобто Ctrl+C: цикл з таким `except` не зупинити звичайним способом (перевірите в дослідницьких вправах). Правило просте: у `except` пишіть лише той тип, який ви очікуєте і знаєте, що з ним робити.

## else і finally

Блок `else` після всіх `except` виконується, лише якщо в `try` винятку не було. `finally` виконується завжди: після успіху, після `except` і навіть тоді, коли виняток ніхто не перехопив.

```python live
def load(text):
    try:
        number = int(text)
    except ValueError:
        print("  except: bad input")
    else:
        print("  else: got", number)
    finally:
        print("  finally: always")


print("load('5')")
load("5")
print("load('x')")
load("x")
```

```text
load('5')
  else: got 5
  finally: always
load('x')
  except: bad input
  finally: always
```

Додайте `print("  try: started")` першим рядком у `try` і подивіться, що він друкується в обох випадках.

Навіщо `else`, якщо той самий код можна дописати в кінець `try`? Щоб `try` охоплював лише рядок, від якого ви чекаєте винятку. Код в `else` теж може впасти, але його `ValueError` уже не потрапить у ваш `except` і не буде помилково прийнятий за "поганий ввід". `finally` потрібен для прибирання, що має статися за будь-якого результату; закривати файли так не треба, це вже робить `with` з уроку m3-l11.

`finally` спрацьовує навіть тоді, коли виняток вилітає з функції:

```python live
def ratio(a, b):
    try:
        return a / b
    finally:
        print("finally runs before the error leaves the function")


print(ratio(1, 4))
print(ratio(1, 0))
```

```text
finally runs before the error leaves the function
0.25
finally runs before the error leaves the function
Traceback (most recent call last):
  File "main.py", line 9, in <module>
    print(ratio(1, 0))
          ^^^^^^^^^^^
  File "main.py", line 3, in ratio
    return a / b
           ~~^~~
ZeroDivisionError: division by zero
```

Замініть `ratio(1, 0)` на `ratio(1, 2)`: traceback зникне, а рядок з `finally` так само надрукується перед кожним результатом.

<!-- task: q1 -->

## raise: кидаємо власний виняток

Ваша функція повідомляє про неправильні дані так само, як вбудовані: `raise ValueError("повідомлення")`. Виконання функції обривається на `raise`, і виняток летить до того, хто її викликав.

```python live
def set_age(value):
    if value < 0:
        raise ValueError(f"age must be >= 0, got {value}")
    return value


print(set_age(30))
print(set_age(-1))
```

```text
30
Traceback (most recent call last):
  File "main.py", line 8, in <module>
    print(set_age(-1))
          ^^^^^^^^^^^
  File "main.py", line 3, in set_age
    raise ValueError(f"age must be >= 0, got {value}")
ValueError: age must be >= 0, got -1
```

Замініть `ValueError` на `TypeError` у `raise` і подивіться, що змінилося в останньому рядку traceback.

Той, хто викликає, ловить ваш виняток звичайним `try/except`: для Python це такий самий `ValueError`, як від `int("abc")`. Тип обирайте за змістом: `ValueError`, коли значення неприйнятне (від'ємний вік, порожнє ім'я), `TypeError`, коли передали не той тип. Повідомлення пишіть так, щоб з одного останнього рядка traceback було видно, що прийшло і чого чекали.

```python live
def set_age(value):
    if value < 0:
        raise ValueError(f"age must be >= 0, got {value}")
    return value


try:
    set_age(-1)
except ValueError as e:
    print("rejected:", e)
```

```text
rejected: age must be >= 0, got -1
```

Змініть `-1` на `5`: нічого не надрукується, бо винятку не було, а результат `set_age` ми не друкуємо.

> **JS-аналог.** `throw new Error("...")` у Python пишеться `raise ValueError("...")`: без `new` і з конкретним типом замість загального `Error`. Кинути рядок, як `throw "oops"` у JS, не вийде: `raise "oops"` сам падає з `TypeError: exceptions must derive from BaseException`.

<!-- task: t3 -->

## Перевірка вводу, яка не падає

В уроці m1-l04 `int(input(...))` падав з `ValueError`, щойно користувач вводив не число. Тепер це лагодиться циклом: питаємо, пробуємо перетворити, на `ValueError` пояснюємо і питаємо знову, а в `else` виходимо з циклу.

```python
while True:
    text = input("How old are you? ")
    try:
        age = int(text)
    except ValueError:
        print(f"'{text}' is not a whole number, try again")
    else:
        break

print(f"In ten years you will be {age + 10}")
```

`input()` на платформі не працює, тому збережіть код в `age.py` і запустіть локально, як в уроці m1-l04. Сесія з трьома відповідями `abc`, `12.5`, `30` виглядає так:

```text
How old are you? abc
'abc' is not a whole number, try again
How old are you? 12.5
'12.5' is not a whole number, try again
How old are you? 30
In ten years you will be 40
```

Зверніть увагу: `input` стоїть поза `try`, усередині лише `int(text)`, єдиний рядок, від якого ми чекаємо `ValueError`. На платформі ту саму логіку перевіряє останнє завдання, де замість клавіатури список відповідей.

<!-- task: t4 -->

## Дослідницькі вправи

1. У першому прикладі уроку викличте `report({})`. Який тепер виняток, у якому кадрі він виник і чому повідомлення складається лише з `'scores'`?
2. Відкрийте сторінку [Built-in Exceptions](https://docs.python.org/3/library/exceptions.html), знайдіть унизу дерево "Exception hierarchy" і з'ясуйте, який спільний предок у `KeyError` та `IndexError`. Перепишіть рішення t2 з одним `except` цього типу.
3. Локально перенесіть `input(...)` в `age.py` усередину `try` (`age = int(input("How old are you? "))`), а `except ValueError:` замініть на голий `except:`. Запустіть і натисніть Ctrl+C: програма надрукує повідомлення про неправильне число і спитає знову. Вийти допоможе Ctrl+\ на macOS і Linux. Поверніть `except ValueError:` і переконайтесь, що Ctrl+C знову зупиняє програму traceback-ом з `KeyboardInterrupt`.
4. У REPL спробуйте `10 % 0`, `10 // 0`, `int("  42  ")`, `int("4.0")` і `float("4.0")`. Які з них кидають виняток і чим відрізняються повідомлення?

## Підсумок

- Traceback читається знизу: останній рядок це тип і повідомлення, над ним рядок коду, де виняток виник.
- `try/except ValueError:` ловить лише названий тип; решта винятків летить далі, ніби `try` не було.
- Кілька типів ловлять кількома `except` або кортежем `except (ValueError, TypeError):`; `as e` дає доступ до повідомлення.
- Голий `except:` ховає баги і навіть Ctrl+C; завжди пишіть конкретний тип.
- `else` виконується, коли в `try` винятку не було; `finally` виконується завжди.
- `raise ValueError("...")` кидає ваш виняток; тип обирайте за змістом, повідомлення пишіть для людини.
- Повсякденна шістка: `ValueError`, `TypeError`, `KeyError`, `IndexError`, `FileNotFoundError`, `ZeroDivisionError`.

## Що далі

Наступний урок m4-l13 про модулі та імпорт: код розійдеться по кількох файлах, і traceback почне показувати кадри з різних модулів, тож читання знизу вгору знадобиться одразу. Власні класи винятків потребують класів з m4-l14, детально про них у повному курсі.
