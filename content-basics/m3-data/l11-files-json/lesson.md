---
id: m3-l11
module: m3-data
title: "Файли та JSON"
summary: "Читати й писати текстові файли через with open, перетворювати словники в JSON і назад, збирати шляхи через pathlib.Path."
duration_min: 45
prerequisites: [m3-l10]
---

## Відкрити файл: open і with

Файл відкривають вбудованою функцією `open`, вона повертає файловий об'єкт (file object, офіційна назва з документації). Почнімо одразу з повного циклу: записати рядок у файл і прочитати його назад.

```python live
with open("hello.txt", "w", encoding="utf-8") as f:
    f.write("Привіт, файл\n")

with open("hello.txt", encoding="utf-8") as f:
    text = f.read()

print(repr(text))
print(f.closed)
```

Що ви маєте побачити:

```text
'Привіт, файл\n'
True
```

Другий аргумент `open` це режим: `"w"` для запису, а без нього файл відкривається на читання (`"r"`). `encoding="utf-8"` пишіть завжди: без нього Python бере кодування з налаштувань ОС, і на Windows кирилиця перетворюється на сміття. `repr` показує рядок разом зі спецсимволами, тому видно `\n` у кінці. Конструкція `with` називається менеджером контексту (context manager, офіційний термін): на виході з блоку вона сама закриває файл, навіть якщо всередині сталася помилка, тому `f.closed` після блоку дорівнює `True`. Спробуйте дописати `f.read()` після останнього `print`: отримаєте `ValueError: I/O operation on closed file.`

> **JS-аналог.** `fs.readFileSync(path, "utf8")` відкриває, читає і закриває файл одним викликом. У Python `with open(...)` дає те саме закриття, але між відкриттям і закриттям ви самі вирішуєте, що робити з файлом. Без `with` довелося б писати `f.close()` вручну і не забути його при помилці.

## Читання: read, readlines і цикл по рядках

Файл з трьох рядків, прочитаний двома способами:

```python live
with open("todo.txt", "w", encoding="utf-8") as f:
    f.write("купити каву\nнаписати урок\nвідпочити\n")

with open("todo.txt", encoding="utf-8") as f:
    lines = f.readlines()
print(lines)

with open("todo.txt", encoding="utf-8") as f:
    for line in f:
        print(line.strip())
```

Що ви маєте побачити:

```text
['купити каву\n', 'написати урок\n', 'відпочити\n']
купити каву
написати урок
відпочити
```

`f.read()` повертає весь файл одним рядком, `f.readlines()` повертає список рядків, а `for line in f` читає по одному рядку за раз і не тримає весь файл у пам'яті, тому для великих файлів це основний спосіб. У всіх трьох випадках кожен рядок закінчується на `\n`, звідси `strip()`. Приберіть `.strip()` у циклі: між рядками з'являться порожні, бо `print` додає свій `\n` до того, що вже є в рядку.

<!-- task: t1 -->

## Запис: режими w і a

Для запису є два основні режими: `"w"` (write) і `"a"` (append).

```python live
with open("log.txt", "w", encoding="utf-8") as f:
    f.write("start\n")

with open("log.txt", "a", encoding="utf-8") as f:
    f.write("step 1\n")
    f.write("step 2\n")

with open("log.txt", encoding="utf-8") as f:
    print(f.read())
```

Що ви маєте побачити:

```text
start
step 1
step 2

```

`"w"` створює файл, якщо його немає, і повністю очищає, якщо є. `"a"` теж створює відсутній файл, але дописує в кінець, не чіпаючи вмісту. На відміну від `print`, метод `write` не додає `\n` сам, тому переніс рядка пишіть явно. Замініть `"a"` на `"w"` у другому блоці: `start` зникне, бо файл очиститься.

> **Пастка.** `open(path, "w")` очищає файл у момент відкриття, а не при першому `write`. Якщо відкрити на запис файл, який ви ще збиралися прочитати, дані вже втрачено. Щоб змінити файл, спершу прочитайте його повністю в окремому `with`, а потім відкривайте на `"w"`.

<!-- task: t2 -->

## JSON у рядку: dumps і loads

JSON обробляє модуль `json` зі стандартної бібліотеки; рядок `import json` підключає його (імпорт детально в уроці m4-l13). `json.dumps` перетворює значення Python на JSON-рядок, `json.loads` робить зворотне. Літера `s` у назвах означає string.

```python live
import json

user = {"name": "Олена", "age": 31, "admin": False, "manager": None}
print(json.dumps(user))
print(json.dumps(user, ensure_ascii=False, indent=2))
```

Що ви маєте побачити:

```text
{"name": "\u041e\u043b\u0435\u043d\u0430", "age": 31, "admin": false, "manager": null}
{
  "name": "Олена",
  "age": 31,
  "admin": false,
  "manager": null
}
```

Результат `dumps` це звичайний `str`. `False` став `false`, `None` став `null`. За замовчуванням усе не-ASCII екранується в `\u...`, тому для кирилиці додавайте `ensure_ascii=False`; `indent=2` робить вивід читабельним. Додайте до словника `"roles": {"dev"}`: отримаєте `TypeError: Object of type set is not JSON serializable`, бо в JSON немає множин.

> **JS-аналог.** `json.dumps(obj, indent=2)` це `JSON.stringify(obj, null, 2)`, а `json.loads(text)` це `JSON.parse(text)`. Різниця в тому, що Python за замовчуванням екранує кирилицю і падає на типах, яких JSON не знає, а не мовчки перетворює на `{}` чи пропускає, як `JSON.stringify` робить з `Set` і `undefined`.

```python live
import json

text = '{"id": 7, "price": 9.5, "ok": true, "tags": ["a"], "note": null, "meta": {"v": 1}}'
data = json.loads(text)
for key, value in data.items():
    print(key, type(value))
```

Що ви маєте побачити:

```text
id <class 'int'>
price <class 'float'>
ok <class 'bool'>
tags <class 'list'>
note <class 'NoneType'>
meta <class 'dict'>
```

| JSON | Python |
|---|---|
| object | `dict` |
| array | `list` |
| string | `str` |
| number без крапки / з крапкою | `int` / `float` |
| `true` / `false` | `True` / `False` |
| `null` | `None` |

`loads` повертає звичайні `dict` і `list`, з якими працюєте як в уроці m3-l10: `data["meta"]["v"]`, `data.get("note")`. Ключі JSON-об'єкта завжди рядки, тож і ключі отриманого словника завжди `str`. Змініть `"id": 7` на `"id": "7"` і подивіться, як зміниться тип.

<!-- task: q1 -->

## JSON у файлі: dump і load

Без `s` функції працюють з відкритим файлом: `json.dump(value, f)` пише у файл, `json.load(f)` читає з нього.

```python live
import json

settings = {"theme": "dark", "font_size": 14}
with open("settings.json", "w", encoding="utf-8") as f:
    json.dump(settings, f, ensure_ascii=False, indent=2)

with open("settings.json", encoding="utf-8") as f:
    loaded = json.load(f)

print(loaded)
print(loaded == settings)
```

Що ви маєте побачити:

```text
{'theme': 'dark', 'font_size': 14}
True
```

`json.dump(settings, f)` робить те саме, що `f.write(json.dumps(settings))`, тільки коротше, а параметри `ensure_ascii` і `indent` у них однакові. Спробуйте замінити `"settings.json"` у другому `open` на `"todo.txt"`: отримаєте `json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)`, бо там не JSON.

<!-- task: t3 -->

## Шляхи: pathlib.Path

Шлях до файлу можна тримати рядком, але зручніше об'єктом `Path` з модуля `pathlib`.

```python live
from pathlib import Path

folder = Path("data")
folder.mkdir(exist_ok=True)
config = folder / "config.json"

print(config)
print(config.name, config.suffix, config.parent)
print((folder / "missing.json").exists())
config.write_text('{"debug": false}', encoding="utf-8")
print(config.exists())
print(config.read_text(encoding="utf-8"))
```

Що ви маєте побачити:

```text
data/config.json
config.json .json data
False
True
{"debug": false}
```

Оператор `/` склеює частини шляху з правильним для ОС роздільником, тому рядки вручну не конкатенуйте. `exists()` перевіряє, чи файл є, `mkdir(exist_ok=True)` створює папку і не скаржиться, якщо вона вже є. `open` приймає `Path` так само, як рядок, а `read_text` і `write_text` це `open` + `with` + `read`/`write` одним викликом для невеликих файлів. Приберіть `exist_ok=True` і запустіть двічі: другий запуск впаде з `FileExistsError`.

Тепер усе разом: прочитати JSON-конфіг, якщо він є, змінити значення і записати назад.

```python live
import json
from pathlib import Path

folder = Path("data")
folder.mkdir(exist_ok=True)
path = folder / "app.json"

if path.exists():
    with open(path, encoding="utf-8") as f:
        config = json.load(f)
else:
    config = {"runs": 0}

config["runs"] = config["runs"] + 1

with open(path, "w", encoding="utf-8") as f:
    json.dump(config, f, indent=2)

print(config)
```

Що ви маєте побачити при першому запуску:

```text
{'runs': 1}
```

Кожен наступний запуск збільшує `runs` на одиницю, бо файл переживає програму. Зверніть увагу на порядок: спершу файл прочитано й закрито, і тільки потім він відкривається на `"w"`. Видаліть файл через `path.unlink()` перед `if` і перевірте, що лічильник щоразу починається з 1.

<!-- task: t4 -->

## Дослідницькі вправи

- Викличте `f.read()` двічі в одному блоці `with`. Другий виклик поверне `''`. Знайдіть у документації `io` метод `seek` і поясніть, чому так.
- Відкрийте на читання файл `missing.txt`, якого немає. Прочитайте назву винятку: ловити його навчимося в наступному уроці.
- Викличте `help(json.dumps)` і знайдіть параметр `sort_keys`. Додайте його до прикладу з `settings` і подивіться на файл.
- Замість `f.write("start\n")` напишіть `print("start", file=f)`. Що змінилось у файлі і чому `\n` більше не потрібен.
- У документації функції `open` знайдіть режим `"x"`. Чим він відрізняється від `"w"`, і коли він кращий.

## Підсумок

- Файл відкривають через `with open(path, mode, encoding="utf-8") as f`; `with` закриває його сам.
- `f.read()` дає весь текст, `f.readlines()` список рядків, `for line in f` рядки по одному; кожен рядок зберігає `\n`.
- `"w"` очищає файл у момент відкриття, `"a"` дописує в кінець; `write` не додає `\n`.
- `json.dumps`/`json.loads` працюють з рядком, `json.dump`/`json.load` з відкритим файлом.
- JSON стає `dict`, `list`, `str`, `int`, `float`, `bool` або `None`, а ключі об'єкта завжди рядки.
- Для кирилиці в JSON потрібен `ensure_ascii=False`, для читабельності `indent=2`.
- `Path("a") / "b.json"` збирає шлях, `.exists()` перевіряє файл, `open` приймає `Path` напряму.

## Що далі

Наступний урок, m3-l12, про помилки й винятки. `FileNotFoundError` і `JSONDecodeError`, які ви бачили тут, там навчимося перехоплювати через `try/except`.
