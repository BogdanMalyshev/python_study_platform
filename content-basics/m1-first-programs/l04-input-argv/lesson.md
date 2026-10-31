---
id: m1-l04
module: m1-first-programs
title: "Ввід: input і sys.argv"
summary: "Учень пише скрипт, який бере дані з аргументів командного рядка і з клавіатури, перетворює рядки на числа і перевіряє його в терміналі, подаючи ввід через пайп."
duration_min: 45
prerequisites: [m1-l03]
---

## input: програма питає, людина відповідає

Досі програми лише друкували. `input("prompt")` друкує підказку без переходу на новий рядок, чекає, поки людина набере текст і натисне Enter, і повертає набране як рядок, без `\n` у кінці. На платформі `input()` не працює: він одразу падає з `EOFError`, бо клавіатури в браузерного Python немає, і `sys.argv` нижче там теж нічого корисного не містить. Тому файли цього уроку створюйте локально в папці `practice-basics/m1-l04/` у корені курсу і запускайте з кореня, а живі блоки в уроці працюють зі змінними, які вдають ввід.

`practice-basics/m1-l04/name.py`:

```python
name = input("Your name: ")
print(f"Hi, {name}. Your name has {len(name)} letters.")
```

Запуск, ви набираєте `Ada` і Enter:

```text
$ .venv/bin/python practice-basics/m1-l04/name.py
Your name: Ada
Hi, Ada. Your name has 3 letters.
```

Що ви маєте побачити: курсор зупиняється одразу після `Your name: `, і програма стоїть, поки ви не натиснете Enter. `len(name)` дає 3, а не 4, бо Enter у рядок не потрапляє. Приберіть пробіл після двокрапки в підказці й подивіться, як ваша відповідь прилипне до неї.

## Ввід без клавіатури: пайп

Набирати відповідь руками на кожен запуск набридає, тому перевірки завдань цього уроку подають текст на стандартний ввід (stdin) через пайп. `input()` читає зі stdin один рядок, і йому байдуже, звідки той прийшов: з клавіатури чи з `printf`.

Через пайп, потім з порожнім stdin (шлях у traceback скорочено):

```text
$ printf 'Ada\n' | .venv/bin/python practice-basics/m1-l04/name.py
Your name: Hi, Ada. Your name has 3 letters.
$ .venv/bin/python practice-basics/m1-l04/name.py < /dev/null
Your name: Traceback (most recent call last):
  File ".../practice-basics/m1-l04/name.py", line 1, in <module>
    name = input("Your name: ")
           ^^^^^^^^^^^^^^^^^^^^
EOFError: EOF when reading a line
```

> **Пастка.** Через пайп ваш Enter ніхто не друкує на екран, тому відповідь програми опиняється на одному рядку з підказкою: `Your name: Hi, Ada...`. Це не баг у коді. А коли stdin порожній, `input()` не чекає, а кидає `EOFError` (End Of File, кінець вводу): рядка, який можна прочитати, просто немає.

## Рядок у число: int і float

`practice-basics/m1-l04/age.py` додає до відповіді число:

```python
age = input("Age: ")
print(age + 10)
```

```text
$ printf '7\n' | .venv/bin/python practice-basics/m1-l04/age.py
Age: Traceback (most recent call last):
  File ".../practice-basics/m1-l04/age.py", line 2, in <module>
    print(age + 10)
          ~~~~^~~~
TypeError: can only concatenate str (not "int") to str
```

> **JS-аналог.** Як і `prompt()` у браузері, `input()` завжди повертає рядок, навіть коли людина набрала `7`. Але `"7" + 10` у JS мовчки дає `"710"`, а Python не перетворює типи сам і падає з `TypeError`, тож помилку видно одразу. Число з вводу отримують явно функціями `int()` і `float()` з уроку m1-l02: `age = int(input("Age: "))`.

```python live
raw = "42"          # те, що повернув би input()
print(raw * 2)
print(int(raw) * 2)
print(float("1.5") + 1)
print(int(" 7\n") + 1)
```

```text
4242
84
2.5
8
```

Що ви маєте побачити: рядок, помножений на 2, повторюється, а число подвоюється; пробіли й `\n` по краях `int()` відкидає сам. Замініть `"42"` на `"4 2"` і отримаєте `ValueError`.

```python live
print(int(float("3.5")))
print(int("3.5"))
```

Вивід, з traceback показано останній рядок:

```text
3
ValueError: invalid literal for int() with base 10: '3.5'
```

> **Пастка.** `int("3.5")` не відкидає дробову частину, як `parseInt("3.5")` у JS, а падає з `ValueError`; так само падають `int("abc")` і `int("")`, коли людина просто натиснула Enter. Обробляти такі помилки через `try/except` навчимось в уроці m3-l12, а поки неправильний ввід зупиняє програму з traceback, і це нормально.

<!-- task: t1 -->

## sys.argv: аргументи командного рядка

Другий спосіб отримати дані: аргументи при запуску, як у `node script.js Ada`. Вони лежать у `sys.argv`, а модуль `sys` спершу підключають рядком `import sys` (про імпорт детально в уроці m4-l13). `sys.argv` це список (list) рядків: квадратні дужки й індекси з нуля, як масив у JS; списки детально в уроці m3-l09.

`practice-basics/m1-l04/args.py`:

```python
import sys

print(sys.argv)
print("script:", sys.argv[0])
```

```text
$ .venv/bin/python practice-basics/m1-l04/args.py
['practice-basics/m1-l04/args.py']
script: practice-basics/m1-l04/args.py
$ .venv/bin/python practice-basics/m1-l04/args.py Ada 7 "hello world"
['practice-basics/m1-l04/args.py', 'Ada', '7', 'hello world']
script: practice-basics/m1-l04/args.py
```

Що ви маєте побачити: `sys.argv[0]` це шлях до скрипта в тому вигляді, як ви його набрали, а ваші аргументи починаються з індексу 1. У Node `process.argv[0]` це сам `node` і скрипт стоїть лише в `[1]`, тож звичне `process.argv.slice(2)` тут зсувається на одиницю. Число `7` прийшло рядком `'7'`, а `"hello world"` у лапках став одним аргументом; запустіть без лапок і порахуйте елементи.

## Розпакування: script, first, second = sys.argv

Писати `sys.argv[1]`, `sys.argv[2]` незручно, тому в маленьких скриптах список одразу розпаковують у змінні: зліва стільки імен, скільки елементів праворуч. Це схоже на `const [script, first, second] = process.argv.slice(1)` у JS, але суворіше: кількість має збігтися точно.

```python live
argv = ["unpack.py", "10", "20"]   # так виглядав би sys.argv
script, first, second = argv
print(script)
print(int(first) + int(second))
```

```text
unpack.py
30
```

Той самий прийом зі справжнім `sys.argv`, `practice-basics/m1-l04/unpack.py`:

```python
import sys

script, first, second = sys.argv
print(f"script={script} first={first} second={second}")
print(first + second)
```

```text
$ .venv/bin/python practice-basics/m1-l04/unpack.py 10 20
script=practice-basics/m1-l04/unpack.py first=10 second=20
1020
$ .venv/bin/python practice-basics/m1-l04/unpack.py 10
Traceback (most recent call last):
  File ".../practice-basics/m1-l04/unpack.py", line 3, in <module>
    script, first, second = sys.argv
    ^^^^^^^^^^^^^^^^^^^^^
ValueError: not enough values to unpack (expected 3, got 2)
$ .venv/bin/python practice-basics/m1-l04/unpack.py 10 20 30
Traceback (most recent call last):
  File ".../practice-basics/m1-l04/unpack.py", line 3, in <module>
    script, first, second = sys.argv
    ^^^^^^^^^^^^^^^^^^^^^
ValueError: too many values to unpack (expected 3)
```

Що ви маєте побачити: `10` і `20` склеїлись у `1020`, бо це рядки. JS при нестачі елементів тихо підставив би `undefined`, а Python рахує точно: менше аргументів дає `not enough values to unpack`, більше дає `too many values`, і скрипт падає ще до першого `print`. Обгорніть `first` і `second` в `int()` і перевірте, що виходить `30`.

<!-- task: t2 -->

<!-- task: q1 -->

<!-- task: p1 -->

<!-- task: p2 -->

## Дослідницькі вправи

- Запустіть `name.py` і замість імені просто натисніть Enter. Що надрукує `len(name)`? Потім натисніть Ctrl-D замість відповіді й прочитайте traceback.
- У `age.py` напишіть `age = int(input("Age: "))` і по черзі введіть `7.5`, `abc` і порожній рядок. Прочитайте останній рядок кожного traceback: що в лапках після `base 10:`?
- Допишіть у `name.py` другий `input("City: ")` і подайте через пайп лише один рядок: `printf 'Ada\n' | ...`. Яка помилка і на якому рядку? Тепер подайте два: `printf 'Ada\nLviv\n'`.
- Запустіть `.venv/bin/python -c "import sys; print(sys.argv)" x y`. Що тепер лежить в `argv[0]`?
- У REPL наберіть `help(input)` і знайдіть, куди друкується підказка і що відбувається на EOF.

## Підсумок

- `input("prompt")` друкує підказку без `\n`, чекає Enter і повертає `str` без `\n` у кінці.
- Число з вводу отримують явно: `int(input(...))` або `float(input(...))`; `"7" + 10` це `TypeError`, а не `"710"`.
- `int("3.5")`, `int("abc")` і `int("")` падають з `ValueError`; обробка таких помилок в уроці m3-l12.
- `import sys`, і `sys.argv` це список рядків: `argv[0]` шлях до скрипта, ваші аргументи з індексу 1.
- `script, a, b = sys.argv` вимагає точної кількості аргументів, інакше `ValueError: not enough` або `too many values to unpack`.
- Код з `input()` перевіряють у терміналі пайпом: `printf '7\n' | .venv/bin/python script.py Ada`; порожній stdin дає `EOFError`.

## Що далі

Наступний урок m2-l05 про `if/elif/else`: з ним можна перевірити `len(sys.argv)` перед розпакуванням і відповісти на дивний ввід повідомленням замість traceback. `int(input())` і запуск через пайп знадобляться там у кожному прикладі.
