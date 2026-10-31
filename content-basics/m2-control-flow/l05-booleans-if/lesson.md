---
id: m2-l05
module: m2-control-flow
title: "Булеві значення та if/elif/else"
summary: "Учень пише умови з if/elif/else, двокрапкою і відступом, комбінує їх через and/or/not, спирається на truthiness і перевіряє None через is."
duration_min: 45
prerequisites: [m1-l04]
---

## `True`, `False` і порівняння

Булевий тип у Python називається `bool`, і в нього два значення: `True` і `False`, обидва з великої літери. Оператори порівняння знайомі: `== != < <= > >=`. Оператора `===` немає, бо він не потрібен: `==` у Python не приводить типи, тож рядок `"17"` ніколи не дорівнює числу `17`.

```python live
is_admin = True
age = 17

print(age >= 18)
print(age == 17, age != 17)
print("17" == 17)
print(1 == 1.0)
print("apple" < "banana")
print(type(is_admin))
```

```text
False
True False
False
True
True
<class 'bool'>
```

Спробуйте дописати `print(age < "18")`: JS тихо перетворив би рядок на число, а Python зупиняється з `TypeError: '<' not supported between instances of 'int' and 'str'`.

## `if`, `elif`, `else`: двокрапка і відступ

Умова пишеться без дужок, рядок з умовою закінчується двокрапкою, а тіло блоку це рядки під ним з відступом. Фігурних дужок у Python немає взагалі: відступ і є синтаксис, блок закінчується там, де відступ повертається на попередній рівень. Стандарт це 4 пробіли на рівень; редактор вставляє їх замість Tab.

```python live
temperature = 31

if temperature > 30:
    print("hot")
    print("drink water")
elif temperature > 15:
    print("warm")
else:
    print("cold")

print("done")
```

```text
hot
drink water
done
```

`elif` це скорочення від `else if`, яке в Python писати не можна. Гілки перевіряються згори вниз, виконується лише перша істинна, решта пропускається, тому `"warm"` не друкується, хоча `31 > 15` теж правда. `print("done")` стоїть без відступу, тож він уже поза `if` і виконується завжди.

Поставте `temperature = 20`, потім `5` і подивіться, яка гілка спрацює; потім приберіть 4 пробіли перед `print("hot")`, і Python відмовиться запускати файл:

```text
    print("hot")
    ^^^^^
IndentationError: expected an indented block after 'if' statement on line 3
```

<!-- task: t1 -->

<!-- task: t2 -->

## `and`, `or`, `not`

> **JS-аналог.** `&&`, `||` і `!` у Python пишуться словами: `and`, `or`, `not`. Рядок `if a > 0 && b > 0:` дає `SyntaxError: invalid syntax`. Заперечення з `in` пишеться як `not in`: `"@" not in email`.

```python live
age = 25
has_ticket = True
is_banned = False
email = "ann@example.com"

print(age >= 18 and has_ticket)
print(not is_banned)
print(age < 18 or is_banned)
print("@" not in email)
```

```text
True
True
False
False
```

Як і в JS, `and` і `or` ліниві й повертають не обов'язково `True` чи `False`, а один з операндів: `or` дає перше істинне значення (або останнє, якщо істинних немає), `and` дає перше хибне (або останнє). Звідси ідіома значення за замовчуванням `x or "default"`.

```python live
nickname = ""

display = nickname or "Guest"
print(display)
print("ann" or "Guest")
print(0 or 10)
print(3 and 5)
print(0 and 5)
```

```text
Guest
ann
10
5
0
```

Поставте `nickname = "ann"`, і перший рядок виводу стане `ann`.

> **Пастка.** `or` це аналог JS `||`, а не `??`. Він замінює будь-яке хибне значення, зокрема `0` і порожній рядок: `0 or 10` дає `10`. Якщо `0` це валідне значення (кількість, знижка), потрібна явна перевірка на `None`, про неї нижче.

<!-- task: q1 -->

## Truthiness: що `if` вважає хибним

Після `if` може стояти будь-яке значення, не лише `bool`. Як воно перетворюється на істину чи хибність, називають truthiness (жаргон спільноти; документація Python каже truth value testing). Хибні значення: `False`, `None`, `0`, `0.0`, порожній рядок `""` і порожні колекції на кшталт списку `[]` (списки детально в m3-l09). Усе інше істинне. Функція `bool()` показує, як `if` побачить значення.

```python live
print(bool(0), bool(0.0), bool(""), bool(None), bool([]))
print(bool(42), bool("0"), bool(" "), bool("False"), bool([0]))

name = ""
if name:
    print(f"Hello, {name}")
else:
    print("name is empty")
```

```text
False False False False False
True True True True True
name is empty
```

Тому в Python пишуть `if name:`, а не `if name != "":` чи `if len(name) > 0:`. Спробуйте `name = " "`: рядок з одного пробілу непорожній, і скрипт привітає порожнечу, тож ввід користувача спершу чистять через `strip()`.

> **Пастка.** У JS порожній масив `[]` істинний, у Python хибний, тому `if items:` означає "список непорожній". Рядки `"0"`, `" "` і `"False"` істинні в обох мовах: перевіряється порожнеча рядка, а не його зміст.

<!-- task: q2 -->

`None` це Python-аналог `null`, окремого `undefined` немає. Перевіряють його через `is`: цей оператор питає, чи це той самий об'єкт, а `None` у програмі існує в одному екземплярі. Правило на цей курс просте: `is` і `is not` лише для `None`, усе інше порівнюється через `==`. Саме `is not None` рятує від пастки з `or`, бо відрізняє `0` від "значення немає".

```python live
discount = None
if discount is None:
    print("no discount")

discount = 0
if discount is not None:
    print(f"discount: {discount}")
if not discount:
    print("not discount is True for 0 too")
```

```text
no discount
discount: 0
not discount is True for 0 too
```

Спробуйте дописати `print(discount is 0)`: Python виконає рядок, але попередить `SyntaxWarning: "is" with 'int' literal. Did you mean "=="?`.

<!-- task: t3 -->

## Ланцюжкові порівняння і вкладені умови

Порівняння можна з'єднувати в ланцюжок, як у математиці: `13 <= age < 18` означає `13 <= age and age < 18`, причому `age` обчислюється один раз. Дужки навколо умови теж не потрібні: `if (age >= 18):` працює, але в Python це шум.

```python live
age = 15
if 13 <= age < 18:
    print("teen")

x = 5
print(1 < x < 10, 10 < x < 20)
```

```text
teen
True False
```

Вкладений `if` це ще один рівень відступу, тобто ще 4 пробіли. Читати такий код важче з кожним рівнем, тому вкладеність зазвичай сплющують через `elif` і `and`.

```python live
age = 16
has_consent = True

if age >= 18:
    print("access granted")
else:
    if has_consent:
        print("access granted with consent")
    else:
        print("access denied")
```

```text
access granted with consent
```

Перепишіть внутрішній `if` як `elif has_consent:` з одним `else` нижче: вивід той самий, а відступ на рівень менший.

<!-- task: t4 -->

## Дослідницькі вправи

- Напишіть `print(true)` з малої літери і прочитайте підказку в `NameError`. Потім напишіть `if x = 5:` і подивіться, що пропонує `SyntaxError`.
- Надрукуйте `True + True` і `True == 1`. Поясніть результат, знаючи, що `bool` у Python це підтип `int`.
- Напишіть `if` з порожнім тілом і подивіться на помилку. Знайдіть у документації (розділ "pass Statements" туторіалу, https://docs.python.org/3/tutorial/controlflow.html) слово, яке ставлять замість тіла.
- Локально (на платформі `input()` не працює) напишіть скрипт, який питає вік через `int(input("Age: "))` і друкує `"child"`, `"teen"` або `"adult"` через ланцюжкові порівняння. Введіть `-5` і вирішіть, яка гілка має це ловити.
- Відкрийте розділ Truth Value Testing (https://docs.python.org/3/library/stdtypes.html#truth-value-testing) і знайдіть, які ще значення хибні, крім перелічених в уроці.

## Підсумок

- `True` і `False` пишуться з великої літери; `==` не приводить типи, тому `===` немає.
- Рядок з `if`, `elif`, `else` закінчується двокрапкою, тіло блоку визначає відступ у 4 пробіли.
- Логічні оператори це слова `and`, `or`, `not`; вони ліниві й повертають один з операндів.
- `x or "default"` замінює будь-яке хибне значення, включно з `0` і `""`.
- Хибні: `False`, `None`, `0`, `0.0`, `""`, порожні колекції; `if items:` це норма.
- `is` лише для `None`: `if value is None:` / `if value is not None:`.
- `0 < x < 10` працює як у математиці; дужки навколо умови не пишуть.

## Що далі

Урок m2-l06 про цикли `for` і `while`: їхні рядки теж закінчуються двокрапкою, а тіло тримається на відступі. Умови з цього уроку там стануть фільтрами всередині циклу і умовами зупинки `while`.
