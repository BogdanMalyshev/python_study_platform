---
id: m4-l16
module: m4-structure
title: "Проєкт і що далі"
summary: "Учень створює uv-проєкт з власним оточенням, ставить пакет через uv add, розкладає код на main.py, модуль логіки і tests/, пише перший тест на pytest і обирає наступний крок: туторіал Django або повний курс з модуля 3."
duration_min: 45
prerequisites: [m4-l15]
---

## Оточення і залежності: `uv init`, `uv venv`, `uv add`

Досі ви запускали окремі файли через `uv run`. Справжній проєкт починається з `uv init`: команда створює папку з `pyproject.toml` (опис проєкту і його залежностей), `.python-version` (яку версію Python брати) і заготовкою `main.py`. Наберіть у будь-якій тимчасовій папці:

```bash
uv init wordcount --python 3.12
cd wordcount
ls -A
cat pyproject.toml
```

```text
Initialized project `wordcount` at `…/wordcount`
.git
.gitignore
.python-version
README.md
main.py
pyproject.toml
[project]
name = "wordcount"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
requires-python = ">=3.12"
dependencies = []
```

Ви маєте побачити `pyproject.toml` з порожнім `dependencies = []`. Папку `.git` uv створює лише тоді, коли ви ще не всередині git-репозиторію; у папці курсу її не буде. Запустіть `uv init` у цій самій папці ще раз: uv відмовить з `error: Project is already initialized`, бо `pyproject.toml` уже є.

```bash
uv venv
uv run python -c "import sys; print(sys.prefix)"
```

```text
Using CPython 3.12.12
Creating virtual environment at: .venv
Activate with: source .venv/bin/activate
…/wordcount/.venv
```

Віртуальне оточення (virtual environment, офіційна назва; скорочено venv) це папка `.venv` зі своїм каталогом для пакетів `site-packages`. `sys.prefix` показує, що `uv run` запустив Python саме з неї. Активувати оточення руками не треба: `uv run` сам знаходить `.venv` проєкту, а якщо його немає, створює, тому `uv venv` окремо потрібен рідко. Видаліть `.venv` (`rm -rf .venv`) і запустіть `uv run main.py`: першими рядками буде `Creating virtual environment at: .venv`.

Навіщо все це замість глобального `pip install`. У Python пакети належать інтерпретатору, а не проєкту: без venv на машині один `site-packages`, ніби `npm install` завжди працював з `-g`. Два проєкти з різними версіями Django на такому інтерпретаторі не уживуться, а Python від uv глобальний `pip install` узагалі блокує помилкою `externally-managed-environment` (детально в m0-l02 повного курсу). Пакет у проєкт ставить `uv add`; першим поставте pytest, він знадобиться для тестів нижче:

```bash
uv add --dev pytest
```

```text
Resolved 7 packages in 434ms
Prepared 1 package in 222ms
Installed 5 packages in 20ms
 + iniconfig==2.3.1
 + packaging==26.3
 + pluggy==1.7.0
 + pygments==2.21.0
 + pytest==9.2.0
```

Ви маєте побачити pytest і чотири його залежності. Прапорець `--dev` каже, що пакет потрібен лише для розробки; те, без чого програма не працює (наприклад, Django), ставлять без нього: `uv add django`. Подивіться, що змінилось у файлах:

```bash
tail -4 pyproject.toml
uv tree
```

```text
[dependency-groups]
dev = [
    "pytest>=9.2.0",
]
Resolved 7 packages in 5ms
wordcount v0.1.0
└── pytest v9.2.0 (group: dev)
    ├── iniconfig v2.3.1
    ├── packaging v26.3
    ├── pluggy v1.7.0
    └── pygments v2.21.0
```

У `pyproject.toml` записано лише те, що ви просили, з діапазоном версій, а точні версії всіх семи пакетів лягли в `uv.lock`. Видаліть `.venv` і запустіть `uv sync`: оточення відновиться з `uv.lock` з тими самими п'ятьма пакетами.

> **JS-аналог.** `pyproject.toml` це `package.json`, `uv.lock` це `package-lock.json`, група `dev` це `devDependencies`, `uv add` це `npm install <pkg>`, `uv sync` після `git clone` це `npm ci`, `uv run pytest` це `npx jest`. `.venv` в `.gitignore`, як `node_modules`.

<!-- task: q1 -->

## Структура: `main.py`, логіка, `tests/`

Маленький проєкт розкладають на три частини: модуль з логікою (функції й класи, які нічого не друкують і не читають з терміналу), `main.py` як тонку точку входу і папку `tests/`. Логіку відокремлюють, щоб її можна було імпортувати і перевірити, не запускаючи програму; це той самий прийом, що `if __name__ == "__main__":` з m4-l13.

```text
wordcount/
├── .python-version
├── main.py
├── logic.py
├── pyproject.toml
├── uv.lock
└── tests/
    └── test_logic.py
```

`logic.py`:

```python
def count_words(text):
    """Повертає словник {слово: кількість}, без урахування регістру."""
    counts = {}
    for word in text.lower().split():
        counts[word] = counts.get(word, 0) + 1
    return counts
```

`main.py` (замініть заготовку від `uv init`):

```python
import sys

from logic import count_words


def main():
    text = " ".join(sys.argv[1:])
    for word, n in count_words(text).items():
        print(f"{word}: {n}")


if __name__ == "__main__":
    main()
```

```bash
uv run main.py Hello hello world
```

```text
hello: 2
world: 1
```

Ви маєте побачити `hello: 2`, бо `count_words` зводить слова до нижнього регістру. Приберіть `.lower()` у `logic.py` і запустіть знову: `Hello` і `hello` порахуються окремо, по одному.

## Перший тест на pytest

pytest це стандартний інструмент тестування в Python, як Jest у JS. Тест це звичайна функція з назвою на `test_` у файлі `test_*.py`, а перевірка це голий `assert` замість `expect(...).toBe(...)`: якщо вираз хибний, тест падає.

`tests/test_logic.py`:

```python
from logic import count_words


def test_counts_repeated_words():
    assert count_words("to be or not to be") == {"to": 2, "be": 2, "or": 1, "not": 1}


def test_ignores_case():
    assert count_words("Python python PYTHON") == {"python": 3}


def test_empty_text():
    assert count_words("") == {}
```

```bash
uv run pytest -q
```

```text
==================================== ERRORS ====================================
_____________________ ERROR collecting tests/test_logic.py _____________________
ImportError while importing test module '…/wordcount/tests/test_logic.py'.
...
tests/test_logic.py:1: in <module>
    from logic import count_words
E   ModuleNotFoundError: No module named 'logic'
=========================== short test summary info ============================
ERROR tests/test_logic.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.05s
```

> **Пастка.** Перший запуск падає з `ModuleNotFoundError: No module named 'logic'`, хоча `logic.py` лежить у проєкті. Команда `pytest` не додає корінь проєкту до місць, де Python шукає модулі (`sys.path` з m4-l13), а тестовий файл лежить у `tests/`. Виправлення: один рядок налаштувань pytest у `pyproject.toml`.

Допишіть у кінець `pyproject.toml`:

```toml
[tool.pytest.ini_options]
pythonpath = ["."]
```

```bash
uv run pytest -q
```

```text
...                                                                      [100%]
3 passed in 0.00s
```

Ви маєте побачити три крапки, по одній на тест, і `3 passed`. Тепер зламайте тест: у `test_ignores_case` замініть очікуване `{"python": 3}` на `{"Python": 3}`.

```text
.F.                                                                      [100%]
=================================== FAILURES ===================================
______________________________ test_ignores_case _______________________________

    def test_ignores_case():
>       assert count_words("Python python PYTHON") == {"Python": 3}
E       AssertionError: assert {'python': 3} == {'Python': 3}
E         
E         Left contains 1 more item:
E         {'python': 3}
E         Right contains 1 more item:
E         {'Python': 3}
E         Use -v to get more diff

tests/test_logic.py:9: AssertionError
=========================== short test summary info ============================
FAILED tests/test_logic.py::test_ignores_case - AssertionError: assert {'pyth...
1 failed, 2 passed in 0.02s
```

Тут видно, чому голому `assert` не потрібні матчери: pytest переписує `assert` у тестових файлах і при падінні сам показує обидва значення та різницю між ними. Поверніть `"python"`, і знову буде `3 passed`; `parametrize`, fixtures і моки чекають у m3-l03 і m3-l04 повного курсу.

<!-- task: q2 -->

<!-- task: p1 -->

<!-- task: p2 -->

## Що ви вже вмієте

За 16 уроків ви пройшли розділи 2–9 і 12 офіційного туторіалу Python. Цього досить, щоб писати власні скрипти і читати чужий код; по модулю на рядок:

- **Модуль 1. Перші програми:** запуск коду в REPL, з файлу і через `uv run`, числа, рядки й f-рядки, `input()` і `sys.argv`.
- **Модуль 2. Керування потоком:** `if/elif/else` і truthiness, `for` і `while`, функції з параметрами за замовчуванням та іменованими аргументами.
- **Модуль 3. Дані:** списки й зрізи, словники, кортежі, множини, comprehension, файли через `with open`, JSON, `try/except` і `raise`.
- **Модуль 4. Структура програми:** модулі й `__name__`, класи з `__init__` і `__str__`, наслідування й `super()`, а тепер проєкт з оточенням, залежностями і тестами.

## Шлях 1: туторіал Django

Туторіал Django (https://docs.djangoproject.com/en/stable/intro/tutorial01/) це 8 частин, у яких ви будуєте застосунок-опитування; курс покриває все потрібне для частин 1–5 і 7. Туторіал ставить Django через `pip`, а ви почніть з uv-проєкту, як у цьому уроці:

```bash
uv init django-start --python 3.12
cd django-start
uv add django
uv run python -m django --version
uv run django-admin startproject mysite djangotutorial
```

```text
Initialized project `django-start` at `…/django-start`
Using CPython 3.12.12
Creating virtual environment at: .venv
Resolved 5 packages in 253ms
Downloading django (8.0MiB)
 Downloaded django
Prepared 3 packages in 892ms
Installed 3 packages in 69ms
 + asgiref==3.13.0
 + django==6.1.2
 + sqlparse==0.6.0
6.1.2
```

Ви маєте побачити версію Django і папку `djangotutorial/` з `manage.py` і пакетом `mysite/`. Кожну команду туторіалу виду `python manage.py ...` запускайте як `uv run python manage.py ...` з папки `djangotutorial`: uv знайде `pyproject.toml` на рівень вище.

```bash
cd djangotutorial
uv run python manage.py check
```

```text
System check identified no issues (0 silenced).
```

Що з курсу знадобиться в кожній частині:

- **Частина 1** (проєкт, застосунок, перший view): view це звичайна функція (m2-l07), `urlpatterns` це список (m3-l09), код розкладено по модулях (m4-l13), запуск через `uv run` (цей урок).
- **Частина 2** (моделі, база, адмінка): модель це клас-нащадок `models.Model` з `__str__` (m4-l14, m4-l15), `settings.py` це модуль зі списками й словниками (m3-l10), дата публікації через `datetime` (m4-l13).
- **Частина 3** (views і шаблони): дані в шаблон передаються словником (m3-l10), відсутній запис дає `Http404` через `try/except` і `raise` (m3-l12).
- **Частина 4** (форми, generic views): `request.POST["choice"]` і `except KeyError` (m3-l10, m3-l12), generic views це наслідування класів з перевизначенням атрибутів і методів (m4-l15).
- **Частина 5** (тести): тест-класи успадковують `TestCase` (m4-l15), ідея та сама, що в pytest з цього уроку, але запуск через `uv run python manage.py test polls` і перевірки методами `self.assertIs(...)`.
- **Частина 7** (налаштування адмінки): клас-нащадок `admin.ModelAdmin` з атрибутами-списками `list_display`, `list_filter` (m4-l14, m3-l09).

> **Пастка.** У туторіалі трапляться дві речі, яких у курсі не було: `from . import views` (відносний імпорт, крапка означає "з цього ж пакета", детально в m3-l01 повного курсу) і `@admin.display(...)` над методом у частині 7 (декоратор, детально в m5-l04). Поки що переписуйте їх як рецепт.

## Шлях 2: повний курс з модуля 3

Повний курс (`docs/roadmap.md`) розрахований на вас самого, але йде глибше: кожна тема через механізм і порівняння з TypeScript, наскрізний капстоун це бекенд FormBuilder на FastAPI. Модулі 0–2 здебільшого повторюють цей курс, тож заходьте з модуля 3; лише спершу пройдіть m0-l06 (там створюється репозиторій `capstone/`) і m2-l05…m2-l09 (dataclass, typing, Pydantic), бо завдання модулів 3–7 продовжують саме їх.

```bash
grep -n "### Модуль" docs/roadmap.md
```

```text
26:### Модуль 0. Старт і інструменти (0.5 тижня)
36:### Модуль 1. Синтаксис через призму JS (1 тиждень)
51:### Модуль 2. Структури даних і типізація (1 тиждень)
64:### Модуль 3. Модулі, пакети, тести (1 тиждень)
74:### Модуль 4. ООП і протоколи по-пайтонівськи (1 тиждень)
86:### Модуль 5. Ітератори, генератори, декоратори, asyncio (2 тижні)
103:### Модуль 6. Стандартна бібліотека і CLI (1 тиждень)
115:### Модуль 7. FastAPI і капстоун (3 тижні)
```

Теми, які цей курс пропустив свідомо: для перших скриптів і туторіалу Django вони не обов'язкові, а в повному курсі мають власні уроки.

| Тема | Що це | Де в повному курсі |
|---|---|---|
| typing | анотації типів `list[str]`, `-> int` і перевірка mypy | m2-l06, m2-l07, m2-l08 |
| dataclass | клас-запис без ручного `__init__` | m2-l05 |
| Pydantic | валідація даних за схемою, аналог Zod | m2-l09 |
| `match` | зіставлення зі зразком, `switch` з деструктуризацією | m1-l05 |
| pytest глибше | `parametrize`, fixtures, моки, coverage | m3-l03, m3-l04 |
| генератори | `yield`, ліниві послідовності | m5-l02 |
| декоратори | `@` над функцією, обгортка поведінки | m5-l04 |
| asyncio | `async`/`await`, event loop, `TaskGroup` | m5-l05, m5-l06 |

## Дослідницькі вправи

1. Запустіть `uv remove --dev pytest` і подивіться, що зникло з `pyproject.toml` і `.venv/lib/python3.12/site-packages`. Поверніть через `uv add --dev pytest`.
2. Запустіть тести з `-v` замість `-q` і без прапорців узагалі. Порівняйте, скільки інформації дає кожен режим.
3. Додайте в `logic.py` функцію `top_word(text)`, що повертає найчастіше слово. Спершу напишіть тест, переконайтесь, що він падає, і лише потім функцію.
4. Перейменуйте `tests/test_logic.py` на `tests/logic_checks.py` і запустіть `uv run pytest -q`. Скільки тестів знайдено? Поверніть назву.
5. Відкрийте документацію uv (https://docs.astral.sh/uv/), розділ "Working on projects", і знайдіть, що робить `uv lock --upgrade`.

## Підсумок

- `uv init` створює проєкт: `pyproject.toml`, `.python-version`, `main.py`.
- `.venv` це власний `site-packages` проєкту; `uv run` знаходить або створює його сам, активувати не треба.
- `uv add pkg` ставить пакет і записує його в `pyproject.toml` та `uv.lock`; `--dev` для інструментів розробки; `uv sync` відновлює оточення з lockfile.
- Логіка живе в окремому модулі, `main.py` лише запускає, тести в `tests/test_*.py`.
- Тест pytest це функція `test_…` з голим `assert`; при падінні pytest сам показує обидва значення.
- `pythonpath = ["."]` у `[tool.pytest.ini_options]`, щоб тести з `tests/` імпортували модулі з кореня.
- Далі: туторіал Django через `uv add django` або повний курс з модуля 3 (після m0-l06 і m2-l05…m2-l09).

## Що далі

Це останній урок курсу: оберіть шлях і почніть сьогодні, поки синтаксис свіжий. Для Django відкрийте частину 1 туторіалу у своєму uv-проєкті, для повного курсу пройдіть m0-l06 і m2-l05…m2-l09, а потім модуль 3 про модулі, пакети і pytest.
