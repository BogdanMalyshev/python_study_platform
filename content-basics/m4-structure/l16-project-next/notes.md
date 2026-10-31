# m4-l16 Проєкт і що далі: нотатки автора

## Що запускалось

Усе в окремій scratch-підпапці `basics-m4-l16` (після роботи видалена), uv 0.9.28 (`/Users/mac/.local/bin/uv`),
CPython 3.12.12 від uv. Нічого глобально не встановлювалось.

- `uv init wordcount --python 3.12`, `ls -A`, `cat pyproject.toml`; повторний `uv init` (помилка `Project is already initialized`).
- `uv venv`, `uv run python -c "import sys; print(sys.prefix)"`; `rm -rf .venv && uv run main.py ...` (створює `.venv` сам).
- `uv add --dev pytest` (pytest 9.2.0 + 4 залежності), `tail -4 pyproject.toml`, `uv tree`, `rm -rf .venv && uv sync`.
- `uv run main.py Hello hello world` з `.lower()` і без нього.
- `uv run pytest -q`: без `pythonpath` (ModuleNotFoundError), з `pythonpath = ["."]` (3 passed), зі зламаним
  очікуванням (`1 failed, 2 passed`, вивід у уроці дослівний, шлях скорочено до `…`).
- q2: файл з `check_total`, `test_total`, `total_test` дає `1 passed`; перейменування тестового файлу на
  `logic_checks.py` дає `no tests ran`, код 5 (дослідницька вправа 4).
- Шлях Django: `uv init django-start`, `uv add django` (6.1.2), `uv run python -m django --version`,
  `uv run django-admin startproject mysite djangotutorial`, `uv run python manage.py check` з `djangotutorial/`.
- `grep -n "### Модуль" docs/roadmap.md`.
- Увесь потік уроку повторно прогнано з нуля в окремій папці: результати збігаються.
- `platform/build.py:load_lesson` на цьому уроці: помилок немає (маркери, поля, quiz-індекси).

### Перевірка verify

Scratch-копія кореня курсу (`git init`, симлінк на `.venv` курсу), файли в `practice-basics/m4-l16/`:

- p1 `cd practice-basics/m4-l16/grades && uv run pytest -q`: порожня папка → код 1 (`cd` падає); лише `uv init` →
  код 2 (pytest не встановлено); pytest без тестів → код 5; тести без `pythonpath`/логіки → помилка збору;
  еталон → `3 passed`, код 0; еталон з багом `score > 90` → `1 failed`.
- p2 `cd practice-basics/m4-l16/cart && uv run pytest -q`: порожня папка → код 1; еталон (`Cart` + 5 тестів) →
  `5 passed`, код 0; `remove` через `pop(name, None)` → тест на `KeyError` падає з повідомленням.
- `uv init` усередині git-репозиторію не створює `.git`, тому в папці курсу проєкти учня без вкладеного репозиторію.

## Завдання і на що спираються

- q1: цей урок (`uv add --dev`, `pyproject.toml`, `uv.lock`, `uv sync`).
- q2: цей урок (правила збору pytest), m2-l07 (`def`), m3-l10 (словники в `assert`).
- p1: цей урок (uv, структура, pytest), m1-l04 (`sys.argv`), m2-l05 (`if/elif`, truthiness порожнього списку),
  m2-l07 (функції), m3-l09 (comprehension для `float(arg)`), m4-l13 (імпорт свого модуля, `__name__`).
- p2: цей урок, m3-l10 (словник товарів, `in`, `.values()`), m3-l12 (`KeyError`, `try/except`),
  m4-l14 (клас, `__init__`, `__str__`), m2-l06 (`for`).

## Рішення

- `duration_min: 45`: 20 абзаців × 2 + 2 тести × 3 = 46 → 45. Проєктні завдання у формулу не включено
  (у формулі лише завдання з кодом); з ними по 12 хвилин було б 70, вище стелі легкого курсу 30–45.
  Обсяг на верхній межі легкої спеки (20 абзаців) через підсумок курсу і два шляхи далі.
- Завдань `type: code` немає: за постановкою це завдання в терміналі (2 project + 2 quiz), спека-lite дозволяє
  project саме в m4-l16.
- `verify` за постановкою `cd practice-basics/m4-l16/<project> && uv run pytest -q`. Для p2 це перевіряє лише
  тести самого учня, тож коректність логіки й кількість тестів лишаються в checklist. Для p1 тести дані в умові,
  і `verify` реально перевіряє логіку.
- `pythonpath = ["."]` у `[tool.pytest.ini_options]` замість `conftest.py` чи src-layout: один рядок,
  а помилка `ModuleNotFoundError` перед ним показана як навчальний момент. src-layout у m0-l06 повного курсу.
- Глобальний `pip install` не запускався (без глобальних дій); твердження про `externally-managed-environment`
  дається одним реченням з посиланням на m0-l02 повного курсу, де цей вивід уже перевірено.
- Шлях 2: постановка каже "повний курс з модуля 3", але завдання модулів 3–7 продовжують `capstone/` з m0-l06
  і Pydantic-моделі з m2-l09. Тому урок радить перед модулем 3 пройти m0-l06 і m2-l05…m2-l09.
- Мапінг частин туторіалу Django на уроки зроблено за поточним змістом туторіалу (Django 6.1): `from . import views`
  і `@admin.display` винесено окремою пасткою як те, чого в курсі не було.
- Callout-блоків три (1 JS-аналог, 2 Пастка), блоку `ts` немає.

## questions.md

Усі шість пунктів закрито.
