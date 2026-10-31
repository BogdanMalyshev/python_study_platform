---
id: m1-l03
module: m1-first-programs
title: "Рядки, змінні, print"
summary: "Учень заводить змінні в snake_case, пише рядки в будь-яких лапках, збирає текст через f-рядки з форматом, обробляє його методами рядка і керує виводом print через sep і end."
duration_min: 45
prerequisites: [m1-l02]
---

## Змінна з'являється при присвоєнні

Оголошення змінної в Python це просто присвоєння: без `let`, `const` і без анотації типу. Тип має значення, а не ім'я, тому ту саму змінну можна переприсвоїти значенням іншого типу. Імена пишуть у snake_case, як радить PEP 8 (офіційний стильовий гайд Python), а константи великими літерами: `MAX_RETRIES`. Справжніх констант у мові немає, великі літери це лише домовленість.

```python live
user_name = "Ada"
max_retries = 3
price = 9.99
print(user_name, max_retries, price)

max_retries = "three"
print(max_retries)
```

```text
Ada 3 9.99
three
```

Допишіть `print(username)` без підкреслення: `NameError: name 'username' is not defined`, бо змінна, якій нічого не присвоїли, не існує, і `undefined` у Python немає.

## Лапки: одинарні, подвійні, потрійні

Як і в JS, одинарні й подвійні лапки рівноцінні: беріть ті, яких немає всередині тексту. Обернених лапок (backticks) немає. Багаторядковий рядок пишуть у потрійних лапках, `"""..."""` або `'''...'''`, і переноси всередині зберігаються як є.

```python live
title = 'Contact form'
quote = "It's fine"
html = '<input type="email">'
both = "It's \"quoted\""
message = """Thanks!
We will reply within a day."""
print(title)
print(quote)
print(html)
print(both)
print(message)
```

```text
Contact form
It's fine
<input type="email">
It's "quoted"
Thanks!
We will reply within a day.
```

Перепишіть `quote` як `'It's fine'`, і Python відмовиться запускати файл: `SyntaxError: unterminated string literal`, бо апостроф закрив рядок.

Зворотний слеш у рядку починає escape-послідовність: `\n` це перенос рядка, `\t` табуляція, `\"` і `\'` лапка, `\\` сам слеш. Через це ламаються шляхи Windows: `\n` у `C:\new` стає переносом. Raw-рядок (raw string, офіційна назва) з префіксом `r` вимикає escape-послідовності, тому шляхи й регулярні вирази пишуть саме так.

```python live
print("name:\tAda\nrole:\tadmin")
print("C:\new\table")
print(r"C:\new\table")
```

```text
name:	Ada
role:	admin
C:
ew	able
C:\new\table
```

Подвойте слеші, `"C:\\new\\table"`, і отримаєте той самий результат, що з `r`, тільки читати важче.

<!-- task: t1 -->

## Склеювання і f-рядки

`+` склеює рядки, `*` повторює рядок задану кількість разів. Рядок з числом через `+` не склеїти (чому, розібрано в m1-l02), тож число спершу перетворюють на рядок через `str()`.

```python live
first_name = "Ada"
last_name = "Lovelace"
full_name = first_name + " " + last_name
print(full_name)
print("=" * 20)
print("Age: " + str(36))
```

```text
Ada Lovelace
====================
Age: 36
```

Приберіть `str()` навколо `36` і прочитайте останній рядок traceback: `TypeError: can only concatenate str (not "int") to str`.

Для всього, що складніше за два шматки, є f-рядок (formatted string literal в документації, f-string у розмові): префікс `f` перед лапками і будь-який вираз у фігурних дужках. Після двокрапки в дужках іде специфікатор формату: `.2f` це два знаки після коми, `<10` вирівнювання ліворуч у полі з 10 символів, `>8` праворуч у полі з 8. Знак `=` після виразу друкує і сам вираз, це зручно для налагодження.

```python live
item = "Notebook"
price = 4.5
qty = 3
print(f"{item}: {qty} x {price:.2f} = {qty * price:.2f} UAH")
print(f"|{item:<10}|{price:>8.2f}|")
print(f"{qty * price = }")
```

```text
Notebook: 3 x 4.50 = 13.50 UAH
|Notebook  |    4.50|
qty * price = 13.5
```

> **JS-аналог.** f-рядок це template literal: `` `${item}: ${qty}` `` стає `f"{item}: {qty}"`. Різниці дві. Без префікса `f` фігурні дужки лишаються в тексті буквально, і помилки не буде. А формат пишуть прямо в дужках: замість `price.toFixed(2)` маємо `{price:.2f}`.

Приберіть `f` перед першим рядком і подивіться, що надрукується замість чисел.

<!-- task: t2 -->

## Методи рядків і незмінність

Довжину дає вбудована функція `len()`, а не властивість: `email.length` закінчиться `AttributeError: 'str' object has no attribute 'length'`, а `len(...)` однаково працює для рядка, списку чи словника. Решта операцій це методи через крапку. `strip()` обрізає пробіли й переноси з обох кінців, `lower()` і `upper()` змінюють регістр, `replace(old, new)` замінює всі входження, а не лише перше, як `replace` з рядком у JS. Оператор `in` перевіряє, чи є підрядок, і дає `True` або `False` (булеві значення детально в m2-l05).

```python live
raw = "  Ada@Example.COM \n"
email = raw.strip().lower()
print(len(raw), len(email))
print(email)
print("a-b-c".replace("-", "+"))
print("@" in email, "gmail" in email)
```

```text
19 15
ada@example.com
a+b+c
True False
```

Замініть `strip()` на `rstrip()`, і довжина `email` зросте на два: метод обрізає лише праворуч, і пробіли зліва лишаються.

<!-- task: t3 -->

Рядок незмінний (immutable): жоден метод не змінює його на місці, кожен повертає новий рядок. Якщо результат не присвоїти, він просто зникає.

```python live
name = "ada"
name.upper()
print(name)
name = name.upper()
print(name)
```

```text
ada
ADA
```

Спробуйте `name[0] = "J"`: `TypeError: 'str' object does not support item assignment`. Індекси рядків і списків детально в m3-l09.

<!-- task: q1 -->

## split і join

`split(sep)` ріже рядок за роздільником і повертає список (list, детально в m3-l09). Без аргументу він ріже за будь-якою кількістю пробілів і відкидає порожні шматки. Зворотна операція `join` це метод рядка-роздільника, який отримує список: `", ".join(parts)`.

```python live
tags = "python,fastapi,django"
parts = tags.split(",")
print(parts)
print(" | ".join(parts))
print("  hello    big   world ".split())
```

```text
['python', 'fastapi', 'django']
python | fastapi | django
['hello', 'big', 'world']
```

> **Пастка.** За звичкою з JS пишуть `parts.join(", ")` і отримують `AttributeError: 'list' object has no attribute 'join'`. У Python роздільник стоїть ліворуч: `", ".join(parts)`. `join` приймає будь-яку послідовність рядків, тому живе в `str`, а не в кожному типі колекції.

Замініть `split(",")` на `split(", ")`: такого роздільника в рядку немає, і ви отримаєте список з одного елемента, всього рядка.

<!-- task: t4 -->

## print: кілька значень, sep і end

`print` приймає скільки завгодно аргументів, кожен перетворює на рядок через `str()`, ставить між ними `sep` (за замовчуванням пробіл), а наприкінці `end` (за замовчуванням `"\n"`). Тому `print("Age:", 36)` працює без `str()`, на відміну від `+`. Обидва параметри передають за іменем.

```python live
name = "Ada"
age = 36
print(name, age)
print(name, age, sep=" | ")
print(2026, 10, 30, sep="-")
print("Loading", end="...")
print("done")
```

```text
Ada 36
Ada | 36
2026-10-30
Loading...done
```

Поставте `sep=""` у другому `print`, і пробіли навколо значень зникнуть; приберіть `end="..."`, і `done` переїде на окремий рядок.

<!-- task: q2 -->

<!-- task: t5 -->

## Дослідницькі вправи

- У REPL наберіть `dir("")` і `help(str.title)`. Знайдіть `title`, `startswith`, `count` і спробуйте їх на своєму імені.
- Присвойте `price = "4.5"` (рядок) і надрукуйте `f"{price:.2f}"`. Прочитайте `ValueError` і полагодьте через `float(price)`.
- Що дають `"ab" * 0`, `"ab" * -2` і `"ab" * 2.5`? Яке з трьох падає і чому?
- Відкрийте [Format Specification Mini-Language](https://docs.python.org/3/library/string.html#format-specification-mini-language) і спробуйте `f"{1234567:,}"` та `f"{7:03}"`.
- Порівняйте `print("a", "b", sep="")` з `print("a" "b")`: два рядкові літерали поруч Python склеює ще до запуску.

## Підсумок

- Змінна з'являється при першому присвоєнні; тип належить значенню, імена в snake_case.
- Одинарні й подвійні лапки рівноцінні, потрійні для багаторядкових рядків, `r"..."` вимикає escape-послідовності.
- `+` склеює лише рядки, `*` повторює; число в рядок перетворює `str()` або f-рядок.
- `f"{expr:.2f}"` підставляє і форматує значення; без `f` дужки лишаються буквально.
- `len(s)`, а не `s.length`; `replace` замінює всі входження; `in` перевіряє підрядок.
- Рядок незмінний: метод повертає новий рядок, і результат треба присвоїти.
- `sep.join(parts)` з роздільником ліворуч; `print(a, b, sep=..., end=...)` керує виводом без склеювання.

## Що далі

Урок m1-l04 про ввід: `input()` і `sys.argv` завжди дають рядок. Тому `strip()`, перетворення через `int()` і f-рядки для відповіді знадобляться вже в першому завданні.
