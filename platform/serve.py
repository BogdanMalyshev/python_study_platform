"""Build all courses and serve platform/ on http://localhost:8765/.

    .venv/bin/python platform/serve.py [--port 8765] [--host 127.0.0.1]

Before serving dist/courses.json or dist/<id>/course.json the server checks
courses.yaml and every course's content dir for changes and rebuilds all
courses, so editing a lesson only needs a page reload. A course whose rebuild
failed is returned as HTTP 500 with the error text, and the page shows it;
the other courses keep working.

POST /api/chat answers questions about the open lesson through the Claude Code
CLI (`claude -p`, the user's Claude subscription), with tools disabled.
GET /api/chat/health says whether the claude binary was found. See README.md.
"""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from urllib.parse import urlsplit

PLATFORM = Path(__file__).resolve().parent
sys.path.insert(0, str(PLATFORM))

import build

_lock = threading.Lock()
_built_sig: tuple | None = None
_errors: dict[str, str] = {}  # course id -> build error; "*" for a broken courses.yaml

COURSE_JSON_RE = re.compile(r"^/dist/([a-z0-9][a-z0-9-]*)/course\.json$")


def rebuild_if_needed() -> dict[str, str]:
    """Rebuild every course if any source changed. Returns {course id: error text}."""
    global _built_sig, _errors
    with _lock:
        sig = build.sources_signature()
        if sig == _built_sig and build.COURSES_OUT.exists():
            return _errors
        try:
            _errors = build.build_all(log=False)
        except build.BuildError as e:
            _errors = {"*": f"build.py: реєстр курсів не прочитано:\n{e}"}
        if _built_sig is not None:
            print("serve.py: контент змінився, курси перезібрано", flush=True)
        for text in _errors.values():
            print(text, file=sys.stderr, flush=True)
        _built_sig = sig
        return _errors


# ---------------------------------------------------------------------------
# Lesson chat: POST /api/chat -> `claude -p` (Claude Code CLI, no tools)
# ---------------------------------------------------------------------------
CHAT_MODEL = os.environ.get("PYCOURSE_CHAT_MODEL", "sonnet")
CHAT_TIMEOUT_S = 120
CHAT_MAX_MESSAGE = 8000
CHAT_MAX_BODY = 64 * 1024
# Fixed working directory outside the project: sessions are stored per cwd, so
# --resume needs the same one every time, and no project CLAUDE.md gets picked up.
CHAT_CWD = Path(tempfile.gettempdir()) / "pycourse-chat"
LESSON_ID_RE = re.compile(r"^m\d+-l\d+$")
SESSION_ID_RE = re.compile(r"^[0-9a-fA-F-]{8,64}$")


def find_claude() -> str | None:
    """PYCOURSE_CLAUDE_BIN, else `claude` on PATH, else ~/.local/bin/claude."""
    env = os.environ.get("PYCOURSE_CLAUDE_BIN")
    candidates = [env] if env else ["claude", str(Path.home() / ".local" / "bin" / "claude")]
    for c in candidates:
        found = shutil.which(c)
        if found:
            return found
    return None


class ChatError(Exception):
    def __init__(self, message: str, status: int = 400, code: str = "bad_request"):
        super().__init__(message)
        self.status = status
        self.code = code


def find_lesson(course_id: str, lesson_id: str) -> tuple[build.CourseEntry, dict]:
    """Load one lesson straight from the course's content dir with build.py's loader."""
    try:
        entries = build.load_registry()
    except build.BuildError as e:
        raise ChatError(f"courses.yaml не прочитано: {e}", 500, "registry") from e
    entry = next((c for c in entries if c.id == course_id), None)
    if entry is None:
        raise ChatError(f"Немає курсу '{course_id}'", 404, "not_found")
    for md in sorted(entry.content_dir.glob("m*/l*/lesson.md")):
        mnum = re.match(r"m(\d+)", md.parent.parent.name)
        lnum = re.match(r"l(\d+)", md.parent.name)
        if not (mnum and lnum) or f"m{mnum.group(1)}-l{lnum.group(1)}" != lesson_id:
            continue
        errors: list[str] = []
        lesson = build.load_lesson(md.parent.parent.name, md.parent.name, md.parent, errors)
        return entry, lesson
    raise ChatError(f"Немає уроку '{lesson_id}' у курсі '{course_id}'", 404, "not_found")


def task_brief(task: dict) -> str:
    """Title and prompt of a task. Never solutions, hints, harness, asserts or quiz answers."""
    tid = task.get("id", "?")
    if task.get("type") == "quiz":
        opts = "\n".join(
            f"  {chr(65 + i)}. {o}" for i, o in enumerate(task.get("options") or [])
        )
        title = task.get("title") or "Тест"
        return f"### {tid} (тест): {title}\n{str(task.get('question', '')).strip()}\n{opts}"
    kind = "проєкт" if task.get("type") == "project" else "завдання з кодом"
    if task.get("type") == "code" and task.get("runtime") == "local":
        kind += ", виконується локально"
    text = f"### {tid} ({kind}): {task.get('title', '')}\n{str(task.get('prompt', '')).strip()}"
    if task.get("type") == "project" and task.get("checklist"):
        text += "\nКритерії готовності:\n" + "\n".join(f"- {c}" for c in task["checklist"])
    return text


def chat_system_prompt(entry: build.CourseEntry, lesson: dict) -> str:
    titles = {t["id"]: t.get("title") or t.get("type") for t in lesson["tasks"]}

    def marker(m: re.Match) -> str:
        tid = m.group(1)
        return f"[Тут в уроці завдання {tid}: {titles.get(tid, '')}]"

    body = "\n".join(
        build.MARKER_RE.sub(marker, line) for line in lesson["body"].splitlines()
    ).strip()
    tasks = "\n\n".join(task_brief(t) for t in lesson["tasks"]) or "(завдань немає)"
    course = entry.title + (f" ({entry.subtitle})" if entry.subtitle else "")
    return f"""Ти тьютор курсу «{course}» на локальній навчальній платформі. Учень зараз читає урок {lesson['id']} «{lesson['title']}» і ставить запитання в чаті поруч з уроком.

Хто учень: senior JS/TS-розробник, який тільки вчить Python. Базове програмування пояснювати не треба; корисні короткі порівняння з JavaScript/TypeScript, коли вони щось прояснюють.

Як відповідати:
- Завжди українською. Стисло й по суті: кілька абзаців або короткий список, без вступів і повторення запитання.
- Пояснюй у контексті цього уроку: спирайся на його приклади, терміни й порядок викладу. Не забігай далеко вперед курсу без потреби; якщо тема з наступних уроків, скажи про це одним реченням.
- Завдання цього уроку (список нижче) учень розв'язує сам. На запитання про них давай підказки, навідні запитання, пояснення помилки чи потрібного механізму, маленькі приклади на іншому матеріалі, але не готовий розв'язок. Повне рішення давай лише тоді, коли учень прямо каже, що здається («здаюсь», «покажи рішення»). Для тестів не називай правильний варіант, поки учень не відповів сам або не здався; пояснюй, як міркувати.
- Якщо учень присилає свій код, вкажи, що саме не так і чому, а виправлення залиш йому.
- Формат: звичайний Markdown, код у блоках ```python (або ```ts для порівнянь). Без HTML.
- Інструментів у тебе немає: ти не запускаєш код і не бачиш файлів. Якщо треба перевірити, попроси учня запустити код у редакторі уроку (кнопки «Запустити»/«Перевірити») і показати вивід.
- Питання не про Python і не про курс: відповідай коротко і повертай до уроку.

Урок {lesson['id']}: {lesson['title']}
Короткий зміст: {lesson.get('summary') or '-'}

<lesson>
{body}
</lesson>

<tasks>
{tasks}
</tasks>"""


def run_claude(message: str, session_id: str | None, system_prompt: str | None) -> dict:
    exe = find_claude()
    if not exe:
        raise ChatError(
            "Не знайдено claude (Claude Code CLI). Встановіть його і залогіньтесь (`claude` у терміналі), "
            "або вкажіть шлях у PYCOURSE_CLAUDE_BIN.",
            503,
            "no_claude",
        )
    CHAT_CWD.mkdir(parents=True, exist_ok=True)
    cmd = [
        exe, "-p",
        "--output-format", "json",
        "--model", CHAT_MODEL,
        "--tools", "",               # no built-in tools: no Bash, no file access, no web
        "--strict-mcp-config",       # and no MCP servers from the user's config
        "--disable-slash-commands",  # no skills
    ]
    if session_id:
        # The system prompt (with the lesson) is recorded in the session and reused on resume.
        cmd += ["--resume", session_id]
    else:
        cmd += ["--system-prompt", system_prompt or ""]
    try:
        proc = subprocess.run(
            cmd,
            check=False,
            input=message,  # via stdin, so a message starting with "-" is never read as a flag
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=CHAT_TIMEOUT_S,
            cwd=CHAT_CWD,
        )
    except subprocess.TimeoutExpired as e:
        raise ChatError(f"claude не відповів за {CHAT_TIMEOUT_S} с", 504, "timeout") from e
    except OSError as e:
        raise ChatError(f"Не вдалося запустити {exe}: {e}", 503, "no_claude") from e
    out = proc.stdout.strip()
    data = None
    if out:
        try:
            data = json.loads(out)
        except json.JSONDecodeError:
            data = None
    if proc.returncode != 0 or not isinstance(data, dict) or data.get("is_error"):
        detail = ""
        if isinstance(data, dict):
            detail = str(data.get("result") or data.get("subtype") or "")
        detail = detail or proc.stderr.strip() or out or f"код виходу {proc.returncode}"
        if session_id and "No conversation found" in detail:
            raise ChatError(detail, 410, "session_not_found")
        raise ChatError(f"claude повернув помилку: {detail[:2000]}", 502, "claude_error")
    return {"reply": str(data.get("result") or ""), "session_id": data.get("session_id")}


def handle_chat(payload: object) -> dict:
    if not isinstance(payload, dict):
        raise ChatError("Очікується JSON-об'єкт")
    course = str(payload.get("course") or "")
    lesson_id = str(payload.get("lesson") or "")
    message = str(payload.get("message") or "").strip()
    session_id = payload.get("session_id") or None
    if not build.COURSE_ID_RE.match(course):
        raise ChatError("Некоректний course")
    if not LESSON_ID_RE.match(lesson_id):
        raise ChatError("Некоректний lesson")
    if not message:
        raise ChatError("Порожнє повідомлення")
    if len(message) > CHAT_MAX_MESSAGE:
        raise ChatError(f"Повідомлення задовге: {len(message)} символів, максимум {CHAT_MAX_MESSAGE}")
    if session_id is not None and not (
        isinstance(session_id, str) and SESSION_ID_RE.match(session_id)
    ):
        raise ChatError("Некоректний session_id")
    entry, lesson = find_lesson(course, lesson_id)
    if session_id:
        try:
            return run_claude(message, session_id, None)
        except ChatError as e:
            if e.code != "session_not_found":
                raise
        # The CLI no longer has that session (deleted or another machine): start over.
        result = run_claude(message, None, chat_system_prompt(entry, lesson))
        result["new_session"] = True
        return result
    return run_claude(message, None, chat_system_prompt(entry, lesson))


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {  # noqa: RUF012 (overrides the stdlib class attribute)
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".wasm": "application/wasm",
        ".js": "text/javascript",
        ".mjs": "text/javascript",
        ".json": "application/json",
        ".woff2": "font/woff2",
        ".zip": "application/zip",
        ".whl": "application/zip",
    }

    def send_json(self, status: int, data: dict) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def local_origin_ok(self) -> bool:
        """Reject requests from other sites (CSRF) and DNS-rebinding hosts: the API spends the subscription."""
        local = {"localhost", "127.0.0.1", "::1"}
        host = urlsplit(f"//{self.headers.get('Host', '')}").hostname
        if host not in local:
            return False
        origin = self.headers.get("Origin")
        return not origin or urlsplit(origin).hostname in local

    def do_POST(self) -> None:
        path = self.path.split("?")[0]
        if path != "/api/chat":
            self.send_json(404, {"error": "Not found"})
            return
        if not self.local_origin_ok():
            self.send_json(403, {"error": "Дозволено лише з localhost"})
            return
        if "application/json" not in self.headers.get("Content-Type", ""):
            self.send_json(415, {"error": "Потрібен Content-Type: application/json"})
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = -1
        if not 0 < length <= CHAT_MAX_BODY:
            self.send_json(413, {"error": "Некоректний розмір запиту"})
            return
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            self.send_json(200, handle_chat(payload))
        except (json.JSONDecodeError, UnicodeDecodeError):
            self.send_json(400, {"error": "Тіло запиту не є JSON"})
        except ChatError as e:
            self.send_json(e.status, {"error": str(e), "code": e.code})

    def do_GET(self) -> None:
        path = self.path.split("?")[0]
        if path == "/api/chat/health":
            exe = find_claude()
            self.send_json(200, {"ok": bool(exe), "bin": exe, "model": CHAT_MODEL})
            return
        m = COURSE_JSON_RE.match(path)
        if m or path == "/dist/courses.json":
            errors = rebuild_if_needed()
            err = errors.get("*") or (errors.get(m.group(1)) if m else None)
            if err:
                body = err.encode("utf-8")
                self.send_response(500)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
        super().do_GET()

    def end_headers(self) -> None:
        path = self.path.split("?")[0]
        if not path.startswith("/vendor/"):
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, fmt: str, *args) -> None:
        if args and str(args[1]).startswith(("4", "5")):
            super().log_message(fmt, *args)


def main() -> int:
    ap = argparse.ArgumentParser(description="Build and serve the course platform")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--host", default="127.0.0.1")
    args = ap.parse_args()

    errors = rebuild_if_needed()
    if "*" in errors:
        return 1
    print(f"serve.py: {build.rel(build.DIST)} зібрано", flush=True)
    if not (PLATFORM / "vendor" / "pyodide" / "pyodide.js").exists():
        print(
            "serve.py: увага, немає platform/vendor/: запустіть .venv/bin/python platform/fetch_vendor.py",
            file=sys.stderr,
        )

    handler = functools.partial(Handler, directory=str(PLATFORM))
    http.server.ThreadingHTTPServer.allow_reuse_address = True
    with http.server.ThreadingHTTPServer((args.host, args.port), handler) as httpd:
        print(
            f"serve.py: http://localhost:{args.port}/  (Ctrl+C, щоб зупинити)",
            flush=True,
        )
        exe = find_claude()
        print(
            f"serve.py: чат уроку: {exe} --model {CHAT_MODEL}"
            if exe
            else "serve.py: чат уроку вимкнено: не знайдено claude (PYCOURSE_CLAUDE_BIN)",
            flush=True,
        )
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
