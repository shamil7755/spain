"""Сверка и импорт словаря курса «Полиглот. Испанский за 16 часов» (polyglotmobile.ru).

Запуск из корня проекта:
    python tools/import_polyglot.py            # только показать, чего не хватает (ничего не меняет)
    python tools/import_polyglot.py --apply    # дописать недостающие слова в words.json уроков

Берёт со страниц уроков блок «Словарь к уроку» (группы <h3> и таблицы «испанский | русский»).
Слова, которые уже есть в уроке, не трогает (сверка без учёта регистра, ударений и ¡¿!?).
Лишние слова в приложении тоже не трогает. Новые слова дописываются в группу с тем же
названием, что на сайте (или в новую группу в конце урока). Страницы кешируются в
tools/.polyglot-cache/, чтобы повторный запуск не ходил в интернет.
"""
import argparse
import html
import json
import re
import sys
import unicodedata
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LESSONS = ROOT / "src" / "section1" / "lessons"
CACHE = ROOT / "tools" / ".polyglot-cache"
URL = "https://polyglotmobile.ru/polylot-spanish/lesson-{n}/"


def normalize_word(s: str) -> str:
    """Копия normalizeWord из src/shared/wordKey.ts — ключ прогресса и сверки."""
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"^[!¡¿?]+", "", s)
    s = re.sub(r"[!?.,…]+$", "", s)
    return s.strip()


def page(n: int) -> str:
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f"lesson-{n}.html"
    if not f.exists():
        req = urllib.request.Request(URL.format(n=n), headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            f.write_bytes(r.read())
    return f.read_text("utf-8")


def text(fragment: str) -> str:
    t = re.sub(r"<br\s*/?>", " ", fragment)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


ARTICLES = {"el", "la", "los", "las", "un", "una", "unos", "unas", "lo"}


def vocabulary(n: int):
    """[(название группы, [(es, ru), ...]), ...] из всех словарных таблиц урока.

    Словарная таблица: в строке испанская ячейка и русская (<span class="rus">), иногда
    перед ними артикль в объединённой ячейке на несколько строк (rowspan) — тогда слово
    собирается с артиклем: «la casa». Таблицы спряжений (4 колонки) пропускаются.
    Группа — ближайший заголовок <h3>/<h4> перед таблицей.
    """
    s = page(n)
    start = s.find('class="entry-content')
    end = s.find('class="store_buttons"', s.rfind("</table>", start) if start >= 0 else 0)
    content = s[start:] if start >= 0 else s
    content = content[: content.rfind("</table>") + 8]

    groups = []
    label = "Слова"
    for m in re.finditer(r"<h[34][^>]*>(.*?)</h[34]>|<table[^>]*>(.*?)</table>", content, re.S):
        if m.group(1) is not None:
            label = text(m.group(1)) or label
            continue
        rows = re.findall(r"<tr[^>]*>(.*?)</tr>", m.group(2), re.S)
        parsed = []
        if any(len(re.findall(r"<td", r)) >= 4 for r in rows):
            continue  # таблица спряжения
        article, article_left = "", 0
        for r in rows:
            cells = re.findall(r"<td([^>]*)>(.*?)</td>", r, re.S)
            es_cells = [(a, c) for a, c in cells if 'class="rus"' not in c]
            ru_cells = [c for a, c in cells if 'class="rus"' in c]
            if not ru_cells or not es_cells:
                continue
            if len(es_cells) == 2:  # артикль + слово
                span = re.search(r'rowspan="(\d+)"', es_cells[0][0])
                article = text(es_cells[0][1])
                article_left = int(span.group(1)) if span else 1
                es_text = text(es_cells[1][1])
            else:
                es_text = text(es_cells[0][1])
            if article_left > 0:
                if article.lower() in ARTICLES:
                    es_text = f"{article} {es_text}"
                article_left -= 1
            es_text = es_text.replace("*", "").strip()  # сноски на сайте
            ru_text = text(ru_cells[0])
            if es_text and ru_text:
                parsed.append((es_text, ru_text))
        if parsed:
            # Урок 5: таблица профессий стоит под заголовком объяснения про aquí/ahí/allí.
            if label.startswith("Разница между aquí"):
                label = "Профессии"
            if groups and groups[-1][0] == label:
                groups[-1][1].extend(parsed)
            else:
                groups.append((label, parsed))
    return groups


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--lessons", help="номера уроков через запятую")
    args = ap.parse_args()
    only = {int(x) for x in args.lessons.split(",")} if args.lessons else set(range(1, 17))

    total_new = 0
    for n in sorted(only):
        path = LESSONS / f"lesson-{n:02d}" / "words.json"
        data = json.loads(path.read_text("utf-8")) if path.exists() else {"lessonNumber": n, "groups": []}
        data.setdefault("groups", [])
        have = {normalize_word(e["es"]) for g in data["groups"] for e in g.get("entries", [])}
        have_ru = {normalize_word(e["ru"]) for g in data["groups"] for e in g.get("entries", [])}
        site = vocabulary(n)
        site_count = sum(len(w) for _, w in site)
        added = []
        for label, words in site:
            target = next((g for g in data["groups"] if g.get("label") == label), None)
            for es, ru in words:
                key = normalize_word(es)
                if key in have:
                    continue
                # Строки из правил чтения: в «испанской» колонке русский текст.
                if re.search(r"[а-яё]", es, re.I) or not re.search(r"[a-zñáéíóú]", es, re.I):
                    continue
                # На сайте «Yo conozco — быть знакомым», а в уроке уже есть «conocer» с тем же
                # переводом: это одно слово в другой форме, второй раз не добавляем.
                if es.lower().startswith("yo ") and normalize_word(ru) in have_ru:
                    continue
                if target is None:
                    target = {"label": label, "entries": []}
                    data["groups"].append(target)
                entry = {"es": es, "ru": ru}
                # «/» нельзя в имени файла картинки и звука — задаём имя явно.
                if "/" in es:
                    entry["asset"] = re.sub(r"\s*/\s*", "-", es)
                target["entries"].append(entry)
                have.add(key)
                added.append(es)
        total_new += len(added)
        print(f"Урок {n:>2}: на сайте {site_count}, добавить {len(added)}"
              + (f": {', '.join(added[:12])}{' …' if len(added) > 12 else ''}" if added else ""))
        if args.apply and added:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", "utf-8")
    print(f"Всего новых слов: {total_new}" + ("" if args.apply else "  (ничего не изменено; --apply чтобы добавить)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
