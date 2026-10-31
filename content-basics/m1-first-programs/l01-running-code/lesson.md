---
id: m1-l01
module: m1-first-programs
title: "Запуск коду: REPL, файл, uv"
summary: "Учень запускає Python у REPL, з файлу і в браузері, знає, чому python3 і uv run python дають різні версії, пише коментарі й виправляє SyntaxError за номером рядка."
duration_min: 45
prerequisites: []
---

## Який Python у вас запускається

Python-програма це звичайний текстовий файл, а виконує її інтерпретатор (interpreter): програма `python`, яка читає код і одразу його виконує, без кроку збірки. Як `node` для JS. Питання лише в тому, який саме інтерпретатор запуститься. Відкрийте термінал у корені курсу і наберіть дві команди:

```bash
python3 --version
uv run python --version
```

```text
Python 3.9.6
Python 3.12.12
```

Дві команди, дві версії. `python3` знаходить системний Python з `/usr/bin`, який macOS ставить разом з Command Line Tools: старий 3.9, і чіпати його не треба, на ньому працюють інструменти системи. `uv run python` бере інтерпретатор з папки `.venv` у корені курсу, а там Python 3.12, який uv завантажив і зберігає окремо від системи. Курс розрахований на 3.12, тому далі всюди `uv run python`.

> **JS-аналог.** `uv run python` це `node` під `nvm` з `.nvmrc`: версію визначає папка проєкту, а не те, що першим знайшлось у `PATH`. `.venv/bin/python` це прямий шлях до того самого інтерпретатора, як `node_modules/.bin/...`; ним користуються команди перевірки в завданнях. Якщо `.venv` у корені курсу ще немає, її створює `uv venv --python 3.12`.

```bash
.venv/bin/python --version
```

```text
Python 3.12.12
```

## REPL: рядок за рядком

`uv run python` без аргументів відкриває REPL (Read-Eval-Print Loop; у документації Python це "interactive mode", а "REPL" кажуть і там, і в спільноті). `>>>` означає "чекаю на команду". Наберіть те, що після `>>>`:

```bash
uv run python
```

```text
Python 3.12.12 (main, Jan 27 2026, 23:41:44) [Clang 21.1.4 ] on darwin
Type "help", "copyright", "credits" or "license" for more information.
>>> 2 + 3
5
>>> "Hello"
'Hello'
>>> print("Hello")
Hello
>>> exit()
```

REPL сам друкує значення кожного виразу, тому `2 + 3` показує `5` без жодного `print`. Рядок він показує в лапках, як його записують у коді, а `print` друкує сам текст. Вийти можна через `exit()` або Ctrl-D. Перший рядок банера завжди каже, яка версія перед вами: запустіть просто `python3`, і там буде `Python 3.9.6`.

Тепер зламайте: наберіть `2 +` і Enter.

```text
>>> 2 +
  File "<stdin>", line 1
    2 +
       ^
SyntaxError: invalid syntax
>>>
```

Помилка, і ви знову в `>>>`: REPL нічого не втратив, можна набирати далі. Саме тому REPL зручний, щоб швидко перевірити одну ідею.

## Перший файл hello.py

REPL забуває все після виходу, тож справжня програма живе у файлі. Створіть папку для практики цього уроку і в ній файл `hello.py` (у будь-якому редакторі):

```bash
mkdir -p practice-basics/m1-l01
```

```python
print("Hello, Python")
print("I am a file, not the REPL")
2 + 3
```

```bash
uv run python practice-basics/m1-l01/hello.py
```

```text
Hello, Python
I am a file, not the REPL
```

Файл виконується згори донизу, рядок за рядком, і програма завершується після останнього. `2 + 3` теж обчислилось, але у файлі значення виразів ніхто не друкує, це робить лише REPL. Замініть останній рядок на `print(2 + 3)` і запустіть ще раз: з'явиться третій рядок `5`.

Блоки з підписом "живий приклад" виконуються прямо в браузері, без терміналу. Змініть текст у лапках і натисніть "Запустити":

```python live
print("Hello, Python")
print("This one runs in the browser")
```

```text
Hello, Python
This one runs in the browser
```

<!-- task: q1 -->

## Коментарі

Усе від `#` до кінця рядка це коментар (comment): інтерпретатор його пропускає. Блокових коментарів `/* ... */` у Python немає, кожен рядок коментаря починається з власного `#`.

```python live
# This line is ignored
print("Comments are ignored")  # and this part too
# print("This line will not run")
```

```text
Comments are ignored
```

Приберіть `#` перед останнім `print` і запустіть: з'явиться другий рядок. Так тимчасово вимикають код, у VS Code це Cmd+/ на виділених рядках.

<!-- task: t1 -->

<!-- task: p1 -->

## SyntaxError: прочитати й виправити

Помилки будуть у кожному уроці, і читати їх треба знизу вгору: останній рядок каже, що сталося, вище стоять файл, номер рядка і сам рядок зі стрілкою `^`. Створіть `practice-basics/m1-l01/oops.py` з навмисним одруком у рядку 2:

```python
print("Line one")
print("Line two"
print("Line three")
```

```bash
uv run python practice-basics/m1-l01/oops.py
```

```text
  File ".../python-course/practice-basics/m1-l01/oops.py", line 2
    print("Line two"
         ^
SyntaxError: '(' was never closed
```

Зверніть увагу: `Line one` не надрукувався, хоча перший рядок правильний. Перед виконанням Python читає весь файл і перевіряє синтаксис, і якщо щось не так, не виконується жоден рядок. Шлях у виводі скорочено, у вас він буде повний. Поки не виправили, запустіть той самий файл системним Python:

```bash
python3 practice-basics/m1-l01/oops.py
```

```text
  File ".../python-course/practice-basics/m1-l01/oops.py", line 3
    print("Line three")
    ^
SyntaxError: invalid syntax
```

Python 3.9 каже лише "invalid syntax" і показує на рядок 3, хоча проблема в рядку 2. Повідомлення про помилки сильно покращили у версіях 3.10–3.12, і це ще одна причина запускати курс через uv. Допишіть `)` у рядку 2, запустіть ще раз через `uv run python`, і надрукуються всі три рядки.

Тепер інший одрук: замініть рядок 2 на `prnt("Line two")`.

```text
Line one
Traceback (most recent call last):
  File ".../python-course/practice-basics/m1-l01/oops.py", line 2, in <module>
    prnt("Line two")
    ^^^^
NameError: name 'prnt' is not defined. Did you mean: 'print'?
```

Синтаксично рядок правильний, тому файл почав виконуватись: `Line one` надрукувався, а падіння сталося саме на рядку 2. Такий вивід зветься traceback, детально його розберемо в уроці m3-l12, а поки досить останнього рядка і номера рядка.

> **Пастка.** Відступ на початку рядка в Python це синтаксис, а не форматування. У JS зайві пробіли нічого не значать, тут рядок `    print("Line two")` після звичайного `print("Line one")` дає `IndentationError: unexpected indent` ще до запуску. Копіюючи код з чату чи документації, стежте, щоб рядки верхнього рівня починались з першої колонки.

```text
  File ".../python-course/practice-basics/m1-l01/oops.py", line 2
    print("Line two")
IndentationError: unexpected indent
```

<!-- task: q2 -->

<!-- task: p2 -->

## Три команди на кожен урок

Усе, що потрібно в терміналі до кінця курсу, вміщується в три команди, всі з кореня курсу:

- `uv run python practice-basics/<урок>/<файл>.py` запустити файл;
- `uv run python` відкрити REPL;
- `help(...)` у REPL: документація прямо в терміналі.

```text
>>> help(print)
Help on built-in function print in module builtins:

print(*args, sep=' ', end='\n', file=None, flush=False)
    Prints the values to a stream, or to sys.stdout by default.

    sep
      string inserted between values, default a space.
    end
      string appended after the last value, default a newline.
    file
      a file-like object (stream); defaults to the current sys.stdout.
    flush
      whether to forcibly flush the stream.
```

Довідка відкривається в пейджері, як `man` чи `git log`: стрілки гортають, `q` повертає в `>>>`. `help()` без аргументу запускає інтерактивну довідку із запрошенням `help>`, вихід з неї теж `q`.

## Дослідницькі вправи

1. У REPL наберіть `print` без дужок. Що надрукувалось і чим це відрізняється від `print()`?
2. Зламайте `hello.py` трьома способами: приберіть закривальну лапку, приберіть закривальну дужку, додайте пробіл на початку рядка. Для кожного запишіть останній рядок помилки й номер рядка.
3. Запустіть зламаний `hello.py` через `python3` і через `uv run python`. Яке з повідомлень допомагає швидше?
4. У REPL наберіть `help()`, потім `keywords`. Знайдіть у списку слова, яких немає в JS, і вийдіть через `q`.
5. Прочитайте розділ 2.1 "Invoking the Interpreter" офіційного туторіалу: https://docs.python.org/3.12/tutorial/interpreter.html

## Підсумок

- Python-код виконує інтерпретатор, окремого кроку збірки немає.
- `python3` на Mac це системний 3.9; `uv run python` бере 3.12 з `.venv` курсу. У курсі завжди `uv run python`.
- REPL друкує значення кожного виразу сам; у файлі друкує лише `print`.
- Файл виконується згори донизу, але спершу Python перевіряє синтаксис усього файлу: при `SyntaxError` не виконується жоден рядок.
- Помилку читають знизу вгору: тип і повідомлення, потім номер рядка і стрілка `^`.
- `#` починає коментар до кінця рядка, блокових коментарів немає.
- Відступ на початку рядка це синтаксис: зайвий пробіл дає `IndentationError`.

## Що далі

Наступний урок m1-l02 про числа: `int` і `float`, оператори `/`, `//`, `%`, `**` і чому `7 / 2` дає `3.5`. Половину прикладів зручно перевіряти в REPL, тож тримайте `uv run python` відкритим.
