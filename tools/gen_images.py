"""Автогенерация картинок карточек через gstory.ai (Playwright + Chrome).

Промпты: tools/image-prompts.json
    {
      "_style": "общий стиль, дописывается к каждому промпту",
      "6": {"la casa": "описание сцены...", "comer": "описание сцены..."},
      "7": {...}
    }
Ключ — слово так, как оно записано в words.json (поле "es" или "asset").
Как писать промпты: «КАК ПРИДУМЫВАТЬ АССОЦИАЦИИ И ПРОМПТЫ.md».

Картинки: src/assets/cards/lesson-XX/<assetKey>.webp, всегда квадрат SIZE x SIZE
(старая картинка этого слова заменяется). Если слово повторяется в другом уроке
и своего промпта там нет, картинка копируется из урока, где промпт есть.
Продолжает с места остановки (tools/.image-done.json), отчёт — tools/image-report.md.

Первый запуск:   python tools/gen_images.py --login     (войти в gstory в открывшемся окне)
Генерация:       python tools/gen_images.py --all
                 python tools/gen_images.py --lessons 6 7 [--limit 10]
Проба вариантов: python tools/gen_images.py --test design/association-test-prompts.json
                 (картинки и галерея index.html — в design/image-test/)
                 то же с ключом --pick best: у каждого слова одна картинка
                 (самая удачная ассоциация в обычной силе); --pick 1.1 2.3: только эти номера
                 то же с ключом --sheet: ничего не генерировать, собрать лист готовых промптов
                 для чтения (.md рядом с файлом пробы)
Ключи:           --hidden      без окна браузера (в фоне)
                 --dry-run     ничего не генерировать, показать список и промпты

Работает строго в одной вкладке: сайт всё равно делает по одной картинке на сессию,
а у нескольких вкладок общая история результатов, и картинки перепутываются.
Никогда не тратит кредиты: если на кнопке не «Бесплатно» (кончился бесплатный лимит,
слетел вход), скрипт останавливается. Бесплатно gstory даёт 5 картинок в сутки, дальше
2 кредита за картинку (проверено 2026-12-07).
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_audio import asset_key, entries  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CARDS = ROOT / "src" / "assets" / "cards"
PROMPTS = ROOT / "tools" / "image-prompts.json"
DONE_FILE = ROOT / "tools" / ".image-done.json"
REPORT = ROOT / "tools" / "image-report.md"
PROFILE = ROOT / "tools" / ".gstory-profile"
FAIL_SHOTS = ROOT / "tools" / "screenshots"
TEST_OUT = ROOT / "design" / "image-test"
URL = "https://www.gstory.ai/ru"
RESULT_RE = re.compile(r"open-cdn\.gstory\.ai/x2i/result/.+\.(png|jpe?g|webp)", re.I)
VARIANT_RE = re.compile(r"\d+\.\d+")
# кнопка «Создавать / Бесплатно» — это div; пока поле пустое или идёт генерация, она disabled
CREATE_BTN = ".picture-content-action .action-button:not(.action-button-disabled)"
FREE_MARK = "Бесплатно"  # без этой надписи на кнопке генерация платная — не жмём
SIZE = 1024           # все картинки: квадрат SIZE x SIZE
RATIO = "1:1"         # формат, который выбираем на сайте
WEBP_QUALITY = 82
MODEL = "«Быстрое Изображение v1.0»"  # модель gstory по умолчанию, скрипт её не переключает
LOGIN_WAIT_S = 1800   # сколько ждать входа, если --login запущен не из терминала
PAUSE_S = 3           # пауза между картинками
MAX_FAILS_IN_ROW = 3  # подряд ошибок -> стоп (капча, лимит, сайт поменялся)
BAD_NAME = set('\\/:*?"<>|')
LEVELS = ["обычный", "усиленный", "максимальный"]


def file_key(word: str) -> str:
    key = asset_key(word)
    clean = "".join(c for c in key if c not in BAD_NAME)
    return clean if asset_key(clean) == key else key


def name_key(path: Path) -> str:
    """Ключ файла так, как его видит приложение: assetKey от имени без расширения."""
    return asset_key(path.name.split(".")[0])


def load_json(path: Path, default):
    return json.loads(path.read_text("utf-8")) if path.exists() else default


def lookup(block: dict, es: str, word: str):
    return block.get(es) or block.get(word)


def jobs(lessons: set[int] | None, prompts: dict):
    """(урок, слово, промпт, урок-источник). Источник != урок, если промпт взят из другого урока."""
    numbered = sorted(int(k) for k in prompts if k.isdigit())
    for n, e in entries():
        if lessons and n not in lessons:
            continue
        word = e.get("asset") or e["es"]
        prompt, src = lookup(prompts.get(str(n), {}), e["es"], word), n
        if not prompt:
            for m in numbered:
                prompt = lookup(prompts[str(m)], e["es"], word)
                if prompt:
                    src = m
                    break
        if prompt:
            yield n, word, prompt, src


def variant_key(vid: str) -> tuple[int, ...]:
    return tuple(int(x) for x in vid.split("."))


def picked(block: dict, pick: list[str] | None) -> list[str]:
    """Номера вариантов слова, которые берём: все, только лучший («best» — самая удачная
    ассоциация в обычной силе) или перечисленные («1.1 2.3»)."""
    ids = sorted((v for v in block if VARIANT_RE.fullmatch(v)), key=variant_key)
    if not pick:
        return ids
    want = {f"{block.get('_best', 1)}.1" if p == "best" else p for p in pick}
    return [v for v in ids if v in want]


def test_jobs(path: Path, out: Path, pick: list[str] | None = None):
    """Пробные варианты: (слово, номер варианта, полный промпт, куда сохранить)."""
    data = load_json(path, {})
    style = data.get("_style", "")
    for word, block in data.items():
        if word.startswith("_"):
            continue
        for vid in picked(block, pick):
            yield word, vid, full_prompt(block[vid], style), out / file_key(word) / f"{vid}.webp"


def full_prompt(scene: str, style: str) -> str:
    scene = scene.strip()
    if not style:
        return scene
    return f"{scene.rstrip('.')}. {style.strip()}"


def to_webp(src: Path, dst: Path):
    """Обрезка по центру до квадрата, масштаб до SIZE x SIZE, WebP."""
    vf = f"crop='min(iw,ih)':'min(iw,ih)',scale={SIZE}:{SIZE}:flags=lanczos"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src),
                    "-vf", vf, "-c:v", "libwebp", "-quality", str(WEBP_QUALITY), str(dst)], check=True)


def replace_card(folder: Path, key: str, make: Callable[[Path], None]):
    """Кладёт новую картинку слова через make(dst) и удаляет все старые файлы с тем же ключом
    (в том числе с другим написанием имени: «Cómo te llamas.webp» и «como-te-llamas.webp»)."""
    dst = folder / f"{key}.webp"
    tmp = folder / f"{key}.__new.webp"
    make(tmp)
    for old in folder.iterdir():
        if old != tmp and old.is_file() and name_key(old) == key:
            old.unlink()
    tmp.rename(dst)


def mark_done(done: dict, n: int, word: str):
    done[f"{n}|{word}"] = time.strftime("%Y-%m-%d %H:%M")
    DONE_FILE.write_text(json.dumps(done, ensure_ascii=False, indent=1), "utf-8")


class Job:
    def __init__(self, label: str, prompt: str, save: Callable[[bytes], None]):
        self.label, self.prompt, self.save = label, prompt, save


def card_saver(n: int, word: str, done: dict) -> Callable[[bytes], None]:
    folder = CARDS / f"lesson-{n:02d}"
    key = file_key(word)

    def save(data: bytes):
        folder.mkdir(parents=True, exist_ok=True)
        raw = folder / f"{key}.__tmp.png"
        raw.write_bytes(data)
        try:
            replace_card(folder, key, lambda dst: to_webp(raw, dst))
        finally:
            raw.unlink(missing_ok=True)
        mark_done(done, n, word)

    return save


def test_saver(dst: Path) -> Callable[[bytes], None]:
    def save(data: bytes):
        dst.parent.mkdir(parents=True, exist_ok=True)
        raw = dst.with_suffix(".__tmp.png")
        raw.write_bytes(data)
        try:
            to_webp(raw, dst)
        finally:
            raw.unlink(missing_ok=True)

    return save


def level_name(c: str) -> str:
    return LEVELS[int(c) - 1] if 0 < int(c) <= len(LEVELS) else c


def write_gallery(path: Path, out: Path, pick: list[str] | None = None):
    """design/image-test/index.html: по каждому слову варианты «ассоциация x уровень силы».
    Показывает выбранные варианты и всё, что уже было нарисовано раньше."""
    data = load_json(path, {})
    parts = []
    for word, block in data.items():
        if word.startswith("_"):
            continue
        key = file_key(word)
        assoc, why, ru = block.get("_assoc", []), block.get("_why", []), block.get("_ru", {})
        chosen = set(picked(block, pick))
        shown = [v for v in picked(block, None) if v in chosen or (out / key / f"{v}.webp").exists()]
        if not shown:
            continue
        cols = sorted({v.split(".")[1] for v in shown}, key=int)
        rows = []
        for r in sorted({v.split(".")[0] for v in shown}, key=int):
            i = int(r)
            name = html.escape(assoc[i - 1]) if i <= len(assoc) else ""
            mark = " ★" if block.get("_best") == i else ""
            sound = f'<p class="why">Созвучие: {html.escape(why[i - 1])}</p>' if i <= len(why) else ""
            cells = []
            for c in cols:
                vid = f"{r}.{c}"
                if vid not in shown:
                    cells.append("<figure></figure>")
                    continue
                rel = f"{key}/{vid}.webp"
                if (out / rel).exists():
                    pic = f'<a href="{rel}" target="_blank"><img src="{rel}" loading="lazy" alt=""></a>'
                else:
                    pic = '<div class="empty">нет картинки</div>'
                cells.append(f"<figure>{pic}<figcaption><b>{html.escape(word)} {vid}</b>, {level_name(c)}"
                             f"<span>{html.escape(ru.get(vid, ''))}</span></figcaption></figure>")
            rows.append(f"<h3>{i}. {name}{mark}</h3>{sound}<div class=\"row\">{''.join(cells)}</div>")
        title = html.escape(block.get("_title", word))
        says = f'<p class="says">звучит «{html.escape(block["_sound"])}»</p>' if block.get("_sound") else ""
        parts.append(f"<section><h2>{title}</h2>{says}{''.join(rows)}</section>")
    page = (
        '<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1"><title>Картинки-ассоциации</title><style>'
        "body{font-family:system-ui,sans-serif;background:#1d1b22;color:#eee;margin:24px;line-height:1.4}"
        "h1{font-size:24px;margin:0 0 4px}.lead{color:#aaa;margin:0 0 28px;max-width:70ch}"
        "main{display:flex;flex-wrap:wrap;gap:36px 28px;align-items:flex-start}"
        "h2{font-size:20px;margin:0}.says{color:#aaa;margin:2px 0 10px;font-size:14px}"
        "h3{font-size:15px;margin:14px 0 2px;font-weight:600}.why{color:#aaa;margin:0 0 8px;font-size:13px}"
        ".row{display:flex;gap:12px}figure{margin:0;width:300px}"
        "img{width:300px;height:300px;object-fit:cover;border-radius:10px;display:block}"
        ".empty{width:300px;height:300px;box-sizing:border-box;border:1px dashed #555;border-radius:10px;"
        "display:grid;place-items:center;color:#777}"
        "figcaption{font-size:14px;color:#aaa;margin-top:6px}figcaption b{color:#eee;font-weight:600}"
        "figcaption span{display:block;font-size:13px;color:#c9c6d1;margin-top:4px}"
        "</style></head><body><h1>Картинки-ассоциации</h1>"
        '<p class="lead">Номер варианта: первая цифра — ассоциация, вторая — сила (1 обычный, 2 усиленный, '
        "3 максимальный). ★ — ассоциация, которая кажется самой удачной для слова. "
        "Картинка открывается в полном размере по щелчку.</p><main>"
        + ("".join(parts) or "<p>Картинок пока нет.</p>") + "</main></body></html>"
    )
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page, "utf-8")


def write_sheet(path: Path, pick: list[str] | None = None) -> Path:
    """Лист готовых промптов для чтения (.md рядом с файлом пробы): у каждого варианта описание
    по-русски и ровно тот текст, который уйдёт на сайт. С выбором «best» — по одному промпту на слово."""
    data = load_json(path, {})
    style = data.get("_style", "").strip()
    words = [(w, b) for w, b in data.items() if not w.startswith("_")]
    chosen = {w: picked(b, pick) for w, b in words}
    total = sum(len(v) for v in chosen.values())
    single = bool(pick) and all(len(v) <= 1 for v in chosen.values())
    pre = "_best" if pick == ["best"] else "_pick" if pick else ""
    title = data.get(pre + "_title") or data.get("_title", "Готовые промпты")
    note = data.get(pre + "_note") if pick else data.get("_note")
    name = data.get(pre + "_sheet") or path.stem + ("-" + "-".join(pick) if pick else "") + ".md"
    try:
        shown = path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        shown = path.as_posix()
    cmd = f"python tools/gen_images.py --test {shown}" + (" --pick " + " ".join(pick) if pick else "")
    first = words[0][0] if words else "слово"

    if single:
        intro = [f"Слов: {len(words)}. Готовых промптов: {total}. У каждого слова одна картинка: "
                 "самая удачная ассоциация в обычной силе.",
                 "",
                 "У каждого слова сначала идёт описание по-русски, под ним в рамке готовый промпт на английском. "
                 "Скрипт отправляет на сайт ровно этот текст, его же можно скопировать и вставить вручную."]
    else:
        intro = [f"Слов: {len(words)}. Готовых промптов: {total}. У каждого слова 3 ассоциации, у каждой 3 уровня силы.",
                 "",
                 "У каждого варианта сначала идёт описание по-русски, под ним в рамке готовый промпт на английском. "
                 "Скрипт отправляет на сайт ровно этот текст, его же можно скопировать и вставить вручную."]
    md = [
        f"# {title}",
        "",
        *intro,
        "",
        "## Параметры всех картинок",
        "",
        "| Параметр | Значение |",
        "|---|---|",
        f"| Соотношение сторон | {RATIO}, квадрат |",
        f"| Размер | {SIZE} × {SIZE} пикселей |",
        f"| Формат файла | WebP, качество {WEBP_QUALITY} |",
        f"| Сайт и модель | gstory.ai, {MODEL} |",
        "| Картинок на один промпт | 1 |",
        "| Текст на картинке | нет: ни букв, ни цифр, ни подписей |",
        "| Стиль | один на все картинки |",
        "",
        "Стиль, формат и запрет на текст вписаны в конец каждого промпта. Этот хвост у всех одинаковый:",
        "",
        "```text",
        style,
        "```",
        "",
        "Размер в пикселях в текст промпта не вписан нарочно: нейросеть его не слушает, а цифры иногда рисует "
        f"прямо на картинке. Квадрат {RATIO} скрипт выбирает на сайте, а готовую картинку сам приводит "
        f"к {SIZE} × {SIZE} и сохраняет в WebP.",
    ]
    if not single:
        md += [
            "",
            "## Как читать номера",
            "",
            "Первая цифра — ассоциация (1, 2 или 3), вторая — сила:",
            "",
            "- **1, обычный:** понятная, немного нелепая, спокойная сцена.",
            "- **2, усиленный:** преувеличены размеры, количество и сила действия.",
            "- **3, максимальный:** ключ огромный или заполняет весь кадр, эмоции на пределе, вокруг хаос.",
            "",
            f"Например, «{first} 2.3» — вторая ассоциация слова {first} в максимальной силе.",
            "",
            "★ отмечена ассоциация, которая кажется самой удачной для слова: созвучие точнее, ключ сразу узнаётся, "
            "а по сцене понятно значение.",
        ]
    if note:
        md += ["", note]
    md += ["", "В строке «Звучит» большая буква показывает ударение."]

    if single:
        md += ["", "## Все слова коротко", "", "| Слово | Звучит | Ассоциация | Созвучие |", "|---|---|---|---|"]
        for word, block in words:
            for vid in chosen[word]:
                i = int(vid.split(".")[0])
                assoc, why = block.get("_assoc", []), block.get("_why", [])
                md.append(f"| {block.get('_title', word)} | {block.get('_sound', '')} | "
                          f"{assoc[i - 1] if i <= len(assoc) else ''} | {why[i - 1] if i <= len(why) else ''} |")
        for word, block in words:
            assoc, why, ru = block.get("_assoc", []), block.get("_why", []), block.get("_ru", {})
            for vid in chosen[word]:
                i = int(vid.split(".")[0])
                md += ["", "---", "", f"## {block.get('_title', word)}", ""]
                if block.get("_sound"):
                    md += [f"Звучит: «{block['_sound']}».", ""]
                if i <= len(assoc):
                    md += [f"Ассоциация: {assoc[i - 1]}.", ""]
                if i <= len(why):
                    md += [f"Созвучие: {why[i - 1]}", ""]
                if ru.get(vid):
                    md += [ru[vid], ""]
                md += ["```text", full_prompt(block[vid], style), "```"]
        md += [""]
    else:
        md += ["", "## Все ассоциации коротко", "",
               "| Слово | Звучит | Ассоциация 1 | Ассоциация 2 | Ассоциация 3 |", "|---|---|---|---|---|"]
        for word, block in words:
            assoc = [a + (" ★" if block.get("_best") == i else "") for i, a in enumerate(block.get("_assoc", []), 1)]
            md.append(f"| {block.get('_title', word)} | {block.get('_sound', '')} | " + " | ".join(assoc) + " |")
        for word, block in words:
            assoc, why, ru = block.get("_assoc", []), block.get("_why", []), block.get("_ru", {})
            md += ["", "---", "", f"## {block.get('_title', word)}", ""]
            if block.get("_sound"):
                md += [f"Звучит: «{block['_sound']}».", ""]
            for r in sorted({v.split(".")[0] for v in chosen[word]}, key=int):
                i = int(r)
                label = f": {assoc[i - 1]}" if i <= len(assoc) else ""
                mark = " ★" if block.get("_best") == i else ""
                md += [f"### Ассоциация {i}{label}{mark}", ""]
                if i <= len(why):
                    md += [f"Созвучие: {why[i - 1]}", ""]
                for vid in chosen[word]:
                    if vid.split(".")[0] != r:
                        continue
                    md += [f"**{word} {vid}, {level_name(vid.split('.')[1])}**", ""]
                    if ru.get(vid):
                        md += [ru[vid], ""]
                    md += ["```text", full_prompt(block[vid], style), "```", ""]

    md += [
        "---",
        "",
        "## Как сделать картинки по этим промптам",
        "",
        "1. Один раз войти в gstory: `python tools/gen_images.py --login`.",
        f"2. Запустить: `{cmd}` (с ключом `--hidden` — в фоне, без окна браузера).",
        "3. Открыть галерею `design/image-test/index.html`: там все картинки с подписями.",
        "",
        f"Этот файл собран из `{shown}`. Править нужно тот файл, а этот пересобирается командой `{cmd} --sheet`.",
        "",
    ]
    dst = path.parent / name
    dst.write_text("\n".join(md), "utf-8")
    return dst


def prepare(page):
    """Ждёт поле промпта и выбирает на сайте формат 1:1."""
    page.locator("textarea.editor").first.wait_for(timeout=60000)
    try:
        select = page.locator(".el-select").first
        if RATIO not in select.inner_text():
            select.click()
            page.locator(".el-select-dropdown__item", has_text=RATIO).first.click()
    except Exception as ex:  # noqa: BLE001
        print(f"  (формат {RATIO} на сайте выбрать не удалось, обрежу сам: {str(ex)[:80]})", flush=True)


class NotFree(Exception):
    """На кнопке нет «Бесплатно»: генерация стала платной — останавливаемся, ничего не тратим."""


class Slot:
    """Вкладка gstory: вставляет промпт, жмёт «Создавать», ждёт новую картинку."""

    def __init__(self, page, wait_s: int):
        self.page, self.wait_s = page, wait_s
        self.job: Job | None = None
        self.found: list[str] = []
        self.seen: set[str] = set()
        self.t0 = 0.0
        page.on("response", self._on_resp)

    def _on_resp(self, r):
        if self.job is not None and RESULT_RE.search(r.url):
            self.found.append(r.url)

    def _imgs(self) -> list[str]:
        return self.page.eval_on_selector_all("img", "els => els.map(e => e.src)")

    def start(self, job: Job):
        self.job, self.t0 = job, time.time()
        self.seen = set(self._imgs())   # всё, что уже на странице, — старые результаты
        self.found = []
        box = self.page.locator("textarea.editor").first
        box.fill("")
        box.fill(job.prompt)
        btn = self.page.locator(CREATE_BTN).first
        btn.wait_for(timeout=60000)
        label = " ".join(btn.inner_text().split())
        if FREE_MARK not in label:
            raise NotFree(f"на кнопке «{label}» вместо «{FREE_MARK}»: бесплатные картинки на сегодня кончились "
                          "(сайт даёт 5 в сутки) или слетел вход (python tools/gen_images.py --login)")
        btn.click()

    def poll(self) -> str | None:
        fresh = [u for u in self.found if u not in self.seen]
        if not fresh:  # запасной путь: новая картинка появилась в DOM
            fresh = [s for s in self._imgs() if RESULT_RE.search(s) and s not in self.seen]
        if fresh:
            return fresh[-1]
        if time.time() - self.t0 > self.wait_s:
            raise TimeoutError(f"нет картинки за {self.wait_s} с")
        return None

    def reset(self):
        self.job = None
        try:
            self.page.goto(URL, wait_until="domcontentloaded")
            prepare(self.page)
        except Exception:  # noqa: BLE001
            pass


def run(ctx, todo: list[Job], wait_s: int) -> tuple[int, list, bool]:
    """Делает картинки по одной. Возвращает (сделано, ошибки, остановлен ли)."""
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto(URL, wait_until="domcontentloaded")
    prepare(page)
    slot = Slot(page, wait_s)
    ok, failed, row, t0 = 0, [], 0, time.time()
    stopped = False
    for i, job in enumerate(todo, 1):
        try:
            slot.start(job)
            while (url := slot.poll()) is None:
                page.wait_for_timeout(1000)
            job.save(page.request.get(url).body())
            ok, row = ok + 1, 0
            left = (time.time() - t0) / i * (len(todo) - i) / 60
            print(f"OK [{i}/{len(todo)}] {job.label}  {time.time() - slot.t0:.0f} с, "
                  f"осталось ~{left:.0f} мин", flush=True)
            slot.job = None
            time.sleep(PAUSE_S)
        except NotFree as ex:
            print(f"СТОП: {ex}", flush=True)
            stopped = True
            break
        except Exception as ex:  # noqa: BLE001
            row += 1
            failed.append((job.label, str(ex)[:150]))
            print(f"!! [{i}/{len(todo)}] {job.label}: {ex}", flush=True)
            try:
                FAIL_SHOTS.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(FAIL_SHOTS / f"gen-fail-{len(failed)}.png"))
            except Exception:  # noqa: BLE001
                pass
            slot.reset()
            if row >= MAX_FAILS_IN_ROW:
                print("Стоп: несколько ошибок подряд. Скриншоты в tools/screenshots/gen-fail-*.png", flush=True)
                stopped = True
                break
    print(f"Время: {(time.time() - t0) / 60:.1f} мин на {ok} картинок", flush=True)
    return ok, failed, stopped


def do_copies(copies: list, done: dict) -> list:
    missing = []
    for n, word, src in copies:
        key = file_key(word)
        ready = CARDS / f"lesson-{src:02d}" / f"{key}.webp"
        if not ready.exists():
            missing.append((f"урок {n} '{word}'", f"нет картинки в уроке {src}, копировать нечего"))
            continue
        folder = CARDS / f"lesson-{n:02d}"
        folder.mkdir(parents=True, exist_ok=True)
        replace_card(folder, key, lambda dst, r=ready: shutil.copyfile(r, dst))
        mark_done(done, n, word)
        print(f"OK урок {n} '{word}' (копия из урока {src})", flush=True)
    return missing


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except Exception:  # noqa: BLE001
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--login", action="store_true", help="открыть gstory, чтобы войти в аккаунт")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--lessons", type=int, nargs="*")
    ap.add_argument("--test", type=Path, help="файл пробных вариантов {слово: {'1.1': сцена}}")
    ap.add_argument("--sheet", action="store_true",
                    help="вместе с --test: собрать лист готовых промптов (.md) и выйти, ничего не генерируя")
    ap.add_argument("--pick", nargs="+", metavar="ВАРИАНТ",
                    help="вместе с --test: какие варианты брать. best — у каждого слова одна картинка "
                         "(самая удачная ассоциация в обычной силе), или номера: 1.1 2.3")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--redo", action="store_true", help="переделать уже готовые")
    ap.add_argument("--dry-run", action="store_true", help="только показать, что будет сделано")
    ap.add_argument("--hidden", action="store_true", help="без окна браузера")
    ap.add_argument("--wait", type=int, default=240, help="сколько секунд ждать одну картинку")
    args = ap.parse_args()
    if not (args.login or args.all or args.lessons or args.test):
        ap.error("укажите --login, --all, --lessons или --test")
    if (args.sheet or args.pick) and not args.test:
        ap.error("--sheet и --pick работают только вместе с --test")
    if args.pick and any(p != "best" and not VARIANT_RE.fullmatch(p) for p in args.pick):
        ap.error("--pick: best или номера вариантов, например 1.1 2.3")
    if args.sheet:
        print(f"Лист промптов: {write_sheet(args.test, args.pick)}", flush=True)
        return

    todo: list[Job] = []
    copies: list = []
    done = {} if args.redo else load_json(DONE_FILE, {})
    if args.test:
        for word, vid, prompt, dst in test_jobs(args.test, TEST_OUT, args.pick):
            if args.redo or not dst.exists():
                todo.append(Job(f"{word} {vid}", prompt, test_saver(dst)))
    elif not args.login:
        prompts = load_json(PROMPTS, {})
        style = prompts.get("_style", "")
        selected = [j for j in jobs(set(args.lessons) if args.lessons else None, prompts)
                    if f"{j[0]}|{j[1]}" not in done]
        own = {(n, file_key(word)) for n, word, _, src in selected if src == n}
        for n, word, scene, src in selected:
            ready = CARDS / f"lesson-{src:02d}" / f"{file_key(word)}.webp"
            if src != n and ((src, file_key(word)) in own or ready.exists()):
                copies.append((n, word, src))
            else:
                todo.append(Job(f"урок {n} '{word}'", full_prompt(scene, style), card_saver(n, word, done)))
    if args.limit:
        todo = todo[: args.limit]

    if args.dry_run:
        for job in todo:
            print(f"{job.label}\n    {job.prompt}")
        for n, word, src in copies:
            print(f"урок {n} '{word}': копия из урока {src}")
        print(f"К генерации: {len(todo)}, копий: {len(copies)}")
        return

    ok, failed, stopped = 0, [], False
    if args.login or todo:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as pw:
            ctx = pw.chromium.launch_persistent_context(
                str(PROFILE), headless=args.hidden and not args.login, channel="chrome",
                viewport={"width": 1280, "height": 900})
            if args.login:
                page = ctx.pages[0] if ctx.pages else ctx.new_page()
                page.goto(URL, wait_until="domcontentloaded")
                try:
                    input("Войдите в gstory в открывшемся окне, затем нажмите Enter здесь "
                          "(или просто закройте окно)... ")
                    ctx.close()
                except EOFError:  # запущено не из терминала, Enter нажать некому: ждём, пока окно закроют
                    print("Войдите в gstory в открывшемся окне и закройте его.", flush=True)
                    try:
                        ctx.wait_for_event("close", timeout=LOGIN_WAIT_S * 1000)
                        print("Окно закрыто.", flush=True)
                    except Exception:  # noqa: BLE001
                        print("Окно так и не закрыли, закрываю сам.", flush=True)
                        ctx.close()
                except Exception:  # noqa: BLE001  окно закрыли раньше, чем нажали Enter
                    pass
                return
            print(f"К генерации: {len(todo)}, копий: {len(copies)}", flush=True)
            ok, failed, stopped = run(ctx, todo, args.wait)
            ctx.close()
    if copies and not stopped:
        failed += do_copies(copies, done)
    if args.test:
        write_gallery(args.test, TEST_OUT, args.pick)
        print(f"Галерея: {TEST_OUT / 'index.html'}", flush=True)

    lines = ["# Генерация картинок", "", f"Сделано за запуск: {ok} из {len(todo)}", "", "## Ошибки", ""]
    lines += [f"- {label} — {err}" for label, err in failed] or ["- нет"]
    REPORT.write_text("\n".join(lines) + "\n", "utf-8")
    print(f"Готово: {ok} из {len(todo)}. Отчёт: {REPORT}", flush=True)
    sys.exit(1 if stopped or (todo and ok == 0) else 0)


if __name__ == "__main__":
    main()
