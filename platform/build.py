"""Collect every course from courses.yaml into platform/dist/.

Run from anywhere:  .venv/bin/python platform/build.py

courses.yaml (project root) lists the courses: id, title, subtitle, content_dir.
For each course the build reads <content_dir>/course.yaml (module order, titles,
lesson order), every <content_dir>/<module>/<lesson>/lesson.md (YAML frontmatter +
Markdown) and tasks.yaml, and writes platform/dist/<id>/course.json. The registry
with per-course counts goes to platform/dist/courses.json.

Markdown is NOT rendered here: the browser renders it. The build only validates
and packs. A course fails with a list of all its problems if a tasks.yaml does not
parse, a `<!-- task: id -->` marker points to an unknown id, or a task id is never
placed. A failed course does not stop the others; the exit code is 1 if any failed.
A course whose content_dir does not exist yet builds as an empty course.
"""

from __future__ import annotations

import json
import re
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import yaml

PLATFORM = Path(__file__).resolve().parent
ROOT = PLATFORM.parent
REGISTRY = ROOT / "courses.yaml"
CONTENT = ROOT / "content"  # content dir of the default course (used when courses.yaml is absent)
DIST = PLATFORM / "dist"
COURSES_OUT = DIST / "courses.json"
DEFAULT_COURSE = "senior"
COURSE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")

MARKER_RE = re.compile(r"^\s*<!--\s*task:\s*([A-Za-z0-9_-]+)\s*-->\s*$")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|\Z)", re.DOTALL)

TASK_TYPES = {"code", "quiz", "project"}
REQUIRED = {
    "code": ("title", "prompt", "starter", "solution"),
    "quiz": ("question", "options", "answer"),
    "project": ("title", "prompt", "checklist"),
}
BROWSER_PACKAGES = {"pydantic", "httpx"}


class BuildError(Exception):
    pass


def rel(p: Path) -> str:
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return str(p)


def scan_markers(body: str) -> list[tuple[str, int]]:
    """Return (task_id, line_no) for task markers outside fenced code blocks."""
    found: list[tuple[str, int]] = []
    fence: str | None = None
    for no, line in enumerate(body.splitlines(), start=1):
        m = FENCE_RE.match(line)
        if m:
            tok = m.group(1)
            if fence is None:
                fence = tok
            elif (
                tok[0] == fence[0]
                and len(tok) >= len(fence)
                and not line.strip()[len(tok) :].strip()
            ):
                fence = None
            continue
        if fence is None:
            mm = MARKER_RE.match(line)
            if mm:
                found.append((mm.group(1), no))
    return found


def load_lesson(module_id: str, slug: str, folder: Path, errors: list[str]) -> dict:
    md_path = folder / "lesson.md"
    tasks_path = folder / "tasks.yaml"
    where = rel(folder)
    text = md_path.read_text(encoding="utf-8")
    m = FRONTMATTER_RE.match(text)
    if not m:
        errors.append(f"{rel(md_path)}: немає YAML-frontmatter між рядками ---")
        meta, body, fm_lines = {}, text, 0
    else:
        try:
            meta = yaml.safe_load(m.group(1)) or {}
        except yaml.YAMLError as e:
            errors.append(f"{rel(md_path)}: frontmatter не парситься: {e}")
            meta = {}
        body = text[m.end() :]
        fm_lines = text[: m.end()].count("\n")

    num = re.match(r"m(\d+)", module_id)
    lnum = re.match(r"l(\d+)", slug)
    expected_id = f"m{num.group(1)}-l{lnum.group(1)}" if num and lnum else None
    lesson_id = meta.get("id") or expected_id
    if expected_id and lesson_id != expected_id:
        errors.append(
            f"{rel(md_path)}: id у frontmatter '{lesson_id}', а з папки виходить '{expected_id}'"
        )
    if not meta.get("title"):
        errors.append(f"{rel(md_path)}: у frontmatter немає title")

    tasks: list[dict] = []
    tasks_ok = True
    if tasks_path.exists():
        try:
            raw = yaml.safe_load(tasks_path.read_text(encoding="utf-8"))
        except yaml.YAMLError as e:
            errors.append(
                f"{rel(tasks_path)}: YAML не парситься:\n    {str(e).replace(chr(10), chr(10) + '    ')}"
            )
            raw, tasks_ok = [], False
        if raw is None:
            raw = []
        if not isinstance(raw, list):
            errors.append(
                f"{rel(tasks_path)}: очікується список завдань на верхньому рівні"
            )
            raw, tasks_ok = [], False
        seen: set[str] = set()
        for i, t in enumerate(raw):
            if not isinstance(t, dict) or "id" not in t:
                errors.append(f"{rel(tasks_path)}: елемент #{i + 1} не має id")
                continue
            tid = str(t["id"])
            if tid in seen:
                errors.append(f"{rel(tasks_path)}: id '{tid}' повторюється")
            seen.add(tid)
            ttype = t.get("type")
            if ttype not in TASK_TYPES:
                errors.append(f"{rel(tasks_path)}: {tid}: невідомий type '{ttype}'")
                continue
            for key in REQUIRED[ttype]:
                if key not in t:
                    errors.append(f"{rel(tasks_path)}: {tid}: немає поля '{key}'")
            if ttype == "code":
                runtime = t.get("runtime", "browser")
                if runtime not in ("browser", "local"):
                    errors.append(
                        f"{rel(tasks_path)}: {tid}: runtime має бути browser або local"
                    )
                if runtime == "browser" and "expected" not in t and "asserts" not in t:
                    errors.append(
                        f"{rel(tasks_path)}: {tid}: потрібне expected або asserts"
                    )
                req = t.get("requires") or []
                if runtime == "browser" and set(req) - BROWSER_PACKAGES:
                    errors.append(
                        f"{rel(tasks_path)}: {tid}: у браузері немає {sorted(set(req) - BROWSER_PACKAGES)}, потрібен runtime: local"
                    )
                for key in ("starter", "harness", "expected", "asserts", "solution"):
                    if key in t and t[key] is not None and not isinstance(t[key], str):
                        errors.append(
                            f"{rel(tasks_path)}: {tid}: '{key}' має бути рядком"
                        )
                t.setdefault("hints", [])
                t.setdefault("requires", [])
                t["runtime"] = runtime
            if ttype == "quiz":
                opts = t.get("options") or []
                ans = t.get("answer")
                if not isinstance(opts, list) or not (2 <= len(opts) <= 6):
                    errors.append(
                        f"{rel(tasks_path)}: {tid}: options має бути списком із 2–6 варіантів"
                    )
                elif not isinstance(ans, int) or not (0 <= ans < len(opts)):
                    errors.append(
                        f"{rel(tasks_path)}: {tid}: answer має бути індексом 0..{len(opts) - 1}"
                    )
                t["options"] = [str(o) for o in opts]
            if ttype == "project" and not isinstance(t.get("checklist", []), list):
                errors.append(f"{rel(tasks_path)}: {tid}: checklist має бути списком")
            t["id"] = tid
            tasks.append(t)
    else:
        errors.append(f"{where}: немає tasks.yaml")
        tasks_ok = False

    ids = {t["id"] for t in tasks}
    markers = scan_markers(body)
    placed: dict[str, int] = {}
    for tid, line in markers:
        if tasks_ok and tid not in ids:
            errors.append(
                f"{rel(md_path)}:{line + fm_lines}: маркер <!-- task: {tid} --> посилається на id, якого немає в tasks.yaml"
            )
        placed[tid] = placed.get(tid, 0) + 1
    for t in tasks:
        n = placed.get(t["id"], 0)
        if n == 0:
            errors.append(
                f"{rel(md_path)}: завдання '{t['id']}' з tasks.yaml не вставлене в урок (<!-- task: {t['id']} -->)"
            )
        elif n > 1:
            errors.append(
                f"{rel(md_path)}: завдання '{t['id']}' вставлене {n} рази, має бути один"
            )

    order = {tid: i for i, (tid, _) in enumerate(markers)}
    tasks.sort(key=lambda t: order.get(t["id"], 10_000))

    return {
        "id": lesson_id,
        "slug": slug,
        "module": module_id,
        "written": True,
        "title": str(meta.get("title", slug)),
        "summary": str(meta.get("summary", "") or ""),
        "duration_min": meta.get("duration_min"),
        "prerequisites": meta.get("prerequisites") or [],
        "body": body,
        "tasks": tasks,
    }


@dataclass
class CourseEntry:
    id: str
    title: str
    subtitle: str
    content_dir: Path

    @property
    def out(self) -> Path:
        return DIST / self.id / "course.json"


def load_registry() -> list[CourseEntry]:
    """Read courses.yaml. Without it the platform has one course: senior from content/."""
    if not REGISTRY.exists():
        return [
            CourseEntry(DEFAULT_COURSE, "Курс Python", "", CONTENT),
        ]
    try:
        raw = yaml.safe_load(REGISTRY.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as e:
        raise BuildError(f"{rel(REGISTRY)} не парситься: {e}") from e
    items = raw.get("courses") if isinstance(raw, dict) else None
    if not isinstance(items, list) or not items:
        raise BuildError(f"{rel(REGISTRY)}: очікується непорожній список courses")
    errors: list[str] = []
    out: list[CourseEntry] = []
    seen: set[str] = set()
    for i, c in enumerate(items):
        where = f"{rel(REGISTRY)}: курс #{i + 1}"
        if not isinstance(c, dict):
            errors.append(f"{where}: має бути словником")
            continue
        cid = str(c.get("id") or "")
        if not COURSE_ID_RE.match(cid):
            errors.append(
                f"{where}: id '{cid}' має складатися з малих латинських літер, цифр і дефісів"
            )
            continue
        if cid in seen:
            errors.append(f"{where}: id '{cid}' повторюється")
        seen.add(cid)
        if not c.get("content_dir"):
            errors.append(f"{where} ({cid}): немає content_dir")
            continue
        out.append(
            CourseEntry(
                id=cid,
                title=str(c.get("title") or cid),
                subtitle=str(c.get("subtitle") or ""),
                content_dir=(ROOT / str(c["content_dir"])).resolve(),
            )
        )
    if errors:
        raise BuildError("\n".join(f"  - {e}" for e in errors))
    return out


def build(content: Path = CONTENT) -> dict:
    """Build one course from its content dir. Raises BuildError with all problems."""
    errors: list[str] = []
    if not content.is_dir():
        print(
            f"warning: {rel(content)} ще не існує, курс зібрано порожнім",
            file=sys.stderr,
        )
        return {
            "title": "",
            "built_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "modules": [],
        }
    manifest_path = content / "course.yaml"
    mf = rel(manifest_path)
    if not manifest_path.exists():
        raise BuildError(f"Немає {mf}")
    try:
        manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as e:
        raise BuildError(f"{mf} не парситься: {e}") from e

    modules_out = []
    listed: set[Path] = set()
    for mi, mod in enumerate(manifest.get("modules") or []):
        mid = mod.get("id")
        if not mid:
            errors.append(f"{mf}: модуль #{mi + 1} без id")
            continue
        mnum = re.match(r"m(\d+)", mid)
        lessons_out = []
        for entry in mod.get("lessons") or []:
            if isinstance(entry, str):
                slug, title = entry, None
            elif isinstance(entry, dict) and entry.get("slug"):
                slug, title = str(entry["slug"]), entry.get("title")
            else:
                errors.append(
                    f"{mf}: {mid}: урок має бути рядком або {{slug, title}}: {entry!r}"
                )
                continue
            folder = content / mid / slug
            listed.add(folder)
            if (folder / "lesson.md").exists():
                lessons_out.append(load_lesson(mid, slug, folder, errors))
            else:
                lnum = re.match(r"l(\d+)", slug)
                lessons_out.append(
                    {
                        "id": f"m{mnum.group(1)}-l{lnum.group(1)}"
                        if mnum and lnum
                        else f"{mid}-{slug}",
                        "slug": slug,
                        "module": mid,
                        "written": False,
                        "title": str(title or slug),
                        "tasks": [],
                    }
                )
        modules_out.append(
            {"id": mid, "title": str(mod.get("title", mid)), "lessons": lessons_out}
        )

    for md in sorted(content.glob("*/*/lesson.md")):
        if md.parent not in listed:
            print(
                f"warning: {rel(md.parent)} є в {rel(content)}/, але не вказаний у course.yaml",
                file=sys.stderr,
            )

    seen_ids: dict[str, str] = {}
    for mod in modules_out:
        for les in mod["lessons"]:
            if les["id"] in seen_ids:
                errors.append(
                    f"{mf}: id уроку {les['id']} повторюється ({seen_ids[les['id']]} і {mod['id']}/{les['slug']})"
                )
            seen_ids[les["id"]] = f"{mod['id']}/{les['slug']}"

    if errors:
        raise BuildError("\n".join(f"  - {e}" for e in errors))

    return {
        "title": str(manifest.get("title", "Курс Python")),
        "built_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "modules": modules_out,
    }


def counts(course: dict) -> dict:
    lessons = [les for m in course["modules"] for les in m["lessons"]]
    written = [les for les in lessons if les["written"]]
    return {
        "modules": len(course["modules"]),
        "lessons": len(lessons),
        "written": len(written),
        "tasks": sum(len(les["tasks"]) for les in written),
    }


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(
        json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    tmp.replace(path)


def build_all(log: bool = True) -> dict[str, str]:
    """Build every registered course and dist/courses.json.

    Returns {course id: error text} for courses that failed (their stale
    course.json is removed). Raises BuildError if courses.yaml itself is broken.
    """
    entries = load_registry()
    errors: dict[str, str] = {}
    listing = []
    for c in entries:
        item = {
            "id": c.id,
            "title": c.title,
            "subtitle": c.subtitle,
            "content_dir": rel(c.content_dir),
        }
        try:
            course = build(c.content_dir)
        except BuildError as e:
            errors[c.id] = f"build.py: курс {c.id} ({rel(c.content_dir)}) не зібрано:\n{e}"
            c.out.unlink(missing_ok=True)
            item["error"] = errors[c.id]
            listing.append(item)
            continue
        course = {
            "id": c.id,
            "title": c.title,
            "subtitle": c.subtitle,
            **{k: v for k, v in course.items() if k != "title"},
        }
        write_json(c.out, course)
        n = counts(course)
        item.update(n)
        listing.append(item)
        if log:
            print(
                f"build.py: {rel(c.out)}: {n['modules']} модулів, {n['written']}/{n['lessons']} уроків написано, {n['tasks']} завдань"
            )
    ids = [c.id for c in entries]
    write_json(
        COURSES_OUT,
        {
            "built_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "default": DEFAULT_COURSE if DEFAULT_COURSE in ids else ids[0],
            "courses": listing,
        },
    )
    return errors


def sources_signature() -> tuple:
    """Fingerprint of courses.yaml and every content dir (used by serve.py to rebuild on change).

    Includes file counts, so deleting a lesson also triggers a rebuild.
    """
    sig: list = [REGISTRY.stat().st_mtime if REGISTRY.exists() else 0.0]
    try:
        entries = load_registry()
    except BuildError:
        return tuple(sig)
    for c in entries:
        newest, n = 0.0, 0
        if c.content_dir.is_dir():
            for p in c.content_dir.rglob("*"):
                if p.suffix in (".md", ".yaml", ".yml"):
                    newest = max(newest, p.stat().st_mtime)
                    n += 1
        sig.append((c.id, str(c.content_dir), newest, n))
    return tuple(sig)


def main() -> int:
    try:
        errors = build_all()
    except BuildError as e:
        print(f"build.py: реєстр курсів не прочитано:\n{e}", file=sys.stderr)
        return 1
    print(f"build.py: {rel(COURSES_OUT)}: реєстр курсів записано")
    for text in errors.values():
        print(text, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
