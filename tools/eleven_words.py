"""Озвучка слов уроков через ElevenLabs (сайт, бесплатный тариф).

Сама генерация идёт в браузере, на странице Text to Speech: каждое слово отправляется
отдельно, сайт отдаёт два варианта (Generation 1 и 2) по цене одного — 1 кредит за символ.
Все варианты урока скачиваются одним JSON-файлом. Этот скрипт делает остальное.

Запуск из корня проекта:
    python tools/eleven_words.py texts --lesson 2-16
        список того, что озвучивать (JSON для страницы ElevenLabs, без повторов) и сколько это символов
    python tools/eleven_words.py install файл.json [ещё.json ...] --lesson 2-16
        для каждого слова: Whisper слушает все его варианты, берётся лучший, срезается тишина,
        выравнивается громкость, файл ложится в src/assets/audio/lesson-XX/ вместо старого.
        Сомнительные слова — в отчёте tools/eleven-report.md.

Вариант засчитывается слову, если тексты совпадают без учёта регистра и знаков препинания:
«Ayudar.» и «ayudar,» — тоже варианты для «ayudar». Так переозвучивают слово, которое вышло плохо.

Ручной выбор: у варианта в JSON можно поставить поле "for": "слово". Тогда для этого слова берутся
только такие варианты. Так ставят дубль, выбранный на слух, или записанный другим текстом с тем же
звучанием: «Ben.» для «ven» (в испанском v = b), «ayí,» для «allí».

Теория урока (lessons/lesson-XX/theory.json) — тем же голосом:
    python tools/eleven_words.py texts --theory 1
        примеры теории, для которых нет записи ни в теории, ни среди слов уроков
    python tools/eleven_words.py install файл.json --theory 1
        лучшие варианты ложатся в src/assets/theory-audio/lesson-01/ (имя — theory_key)

Практика урока (lessons/lesson-XX/practice.json: 100 фраз урока) — так же:
    python tools/eleven_words.py texts --practice 1
    python tools/eleven_words.py install файл.json --practice 1
        записи ложатся туда же, в src/assets/theory-audio/lesson-01/: приложение ищет звук фразы там

Голос, модель и настройки: tools/eleven-voice.md.
"""
import argparse
import base64
import difflib
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_audio import asset_key, entries, plain  # noqa: E402
from voice_words import finish  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
AUDIO = ROOT / "src" / "assets" / "audio"
MEDIA_DONE = ROOT / "tools" / ".media-done.json"
REPORT = ROOT / "tools" / "eleven-report.md"
THEORY_AUDIO = ROOT / "src" / "assets" / "theory-audio"
THEORY_REPORT = ROOT / "tools" / "eleven-theory-report.md"
LESSONS = ROOT / "src" / "section1" / "lessons"
BAD_NAME = set('\\/:*?"<>|')
GOOD = 0.8


def spoken(es: str) -> str:
    """Что произносить.

    «¡Encantado/a!» → «¡Encantado! ¡Encantada!»: обе формы, без «барра».
    «tener frío (tengo frío)» → «tener frío, tengo frío»: скобки — просто пауза.
    """
    text = re.sub(r"\s*\(([^)]*)\)", lambda m: ", " + m.group(1), es).strip()
    if "/" not in text:
        return text
    base = text.strip("¡!")
    first, ending = base.split("/", 1)
    if len(ending) <= 2:  # окончание: «bueno/a» → «buena»
        second = (first[:-1] if first.endswith("o") else first) + ending
    else:  # два слова: «este/esta»
        second = ending
    if text.startswith("¡"):
        return f"¡{first}! ¡{second}!"
    return f"{first}, {second}"


def lesson_words(lesson: int):
    """[(имя файла, ключ, текст для озвучки)] в порядке урока."""
    out = []
    for n, e in entries():
        if n != lesson:
            continue
        wanted = e.get("asset") or e["es"]
        name = "".join(c for c in wanted if c not in BAD_NAME).strip()
        if not name or asset_key(name) != asset_key(wanted):
            print(f"! «{e['es']}»: имя файла не получается, задайте поле asset в words.json")
            continue
        out.append((name, asset_key(name), spoken(e["es"])))
    return out


def lessons_arg(values) -> list:
    """«2-16», «3 5 7» → [2, ..., 16], [3, 5, 7]."""
    out = []
    for v in values:
        for part in str(v).split(","):
            a, _, b = part.partition("-")
            out += list(range(int(a), int(b or a) + 1))
    return out


def take_key(text: str) -> str:
    """Чей это вариант: без регистра и знаков, ударения остаются («qué» ≠ «que»)."""
    return " ".join(re.sub(r"[^\w\s]", " ", text.lower()).split())


def cmd_texts(args) -> int:
    seen, texts = set(), []
    for lesson in lessons_arg(args.lesson):
        for _, _, t in lesson_words(lesson):
            if t not in seen:
                seen.add(t)
                texts.append(t)
    print(json.dumps(texts, ensure_ascii=False))
    print(f"Текстов: {len(texts)}, символов (= кредитов): {sum(len(t) for t in texts)}", file=sys.stderr)
    return 0


def hear(model, path: Path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    pad = np.zeros(4800, dtype=np.float32)
    segs, _ = model.transcribe(np.concatenate([pad, np.frombuffer(raw, dtype=np.float32), pad]),
                               language="es", beam_size=5, condition_on_previous_text=False)
    segs = list(segs)
    text = " ".join(s.text for s in segs).strip()
    logprob = float(np.mean([s.avg_logprob for s in segs])) if segs else -9.0
    return text, logprob


NUMBERS = {"0": "cero", "1": "uno", "2": "dos", "3": "tres", "4": "cuatro", "5": "cinco", "6": "seis",
           "7": "siete", "8": "ocho", "9": "nueve", "10": "diez"}


def similarity(expected: str, heard: str) -> float:
    # Whisper пишет числа цифрами: «tres» → «3».
    heard = re.sub(r"\d+", lambda m: NUMBERS.get(m.group(), m.group()), heard)
    return difflib.SequenceMatcher(None, plain(heard), plain(expected)).ratio()


def take_id(it) -> str:
    return hashlib.sha1(it["b64"].encode()).hexdigest()


def listen_all(pool, cache_path: Path, tmp: Path) -> dict:
    """Whisper по всем вариантам, параллельно. Услышанное хранится рядом с JSON: повторный запуск не слушает заново."""
    heard = json.loads(cache_path.read_text("utf-8")) if cache_path.exists() else {}
    todo = {take_id(it): it for it in pool}
    todo = [(k, it) for k, it in todo.items() if k not in heard]
    if not todo:
        return heard
    from faster_whisper import WhisperModel

    workers = max(1, (os.cpu_count() or 4) // 4)
    model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4, num_workers=workers)

    def job(pair):
        k, it = pair
        raw = tmp / f"{k}.mp3"
        raw.write_bytes(base64.b64decode(it["b64"]))
        return k, hear(model, raw)

    print(f"Whisper: {len(todo)} вариантов, потоков {workers}", flush=True)
    with ThreadPoolExecutor(workers) as ex:
        for n, (k, res) in enumerate(ex.map(job, todo), 1):
            heard[k] = list(res)
            if n % 50 == 0 or n == len(todo):
                cache_path.write_text(json.dumps(heard, ensure_ascii=False), "utf-8")
                print(f"  услышано {n}/{len(todo)}", flush=True)
    return heard


def cmd_install(args) -> int:
    items = []
    for path in args.json:
        items += json.loads(Path(path).read_text("utf-8"))
    takes = {}
    for it in items:
        takes.setdefault(take_key(it.get("for") or it["text"]), []).append(it)

    media_done = set(json.loads(MEDIA_DONE.read_text("utf-8"))) if MEDIA_DONE.exists() else set()
    lessons = lessons_arg(args.lesson)
    words = {lesson: lesson_words(lesson) for lesson in lessons}
    per_lesson, doubtful, manual, missing = {}, [], [], []

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        pool = [it for ws in words.values() for _, _, text in ws for it in takes.get(take_key(text), [])]
        heard_by_id = listen_all(pool, Path(args.json[0] + ".heard.json"), tmp)
        for lesson in lessons:
            folder = AUDIO / f"lesson-{lesson:02d}"
            folder.mkdir(parents=True, exist_ok=True)
            rows = per_lesson.setdefault(lesson, [])
            for name, key, text in words[lesson]:
                pool = takes.get(take_key(text))
                if not pool:
                    missing.append(f"{lesson}: {text}")
                    continue
                chosen = [it for it in pool if it.get("for")]
                pool = chosen or pool  # выбранное на слух важнее Whisper
                scored = []
                for i, it in enumerate(pool):
                    heard, logprob = heard_by_id[take_id(it)]
                    # «Ben.» для «ven»: Whisper может записать и то, и другое.
                    sim = max(similarity(text, heard), similarity(it["text"], heard))
                    scored.append((sim, logprob, i, it, heard))
                # Сначала верно ли услышано, при равенстве — насколько уверенно (чище произнесено).
                sim, logprob, i, it, heard = max(scored, key=lambda s: (round(s[0], 2), s[1]))
                raw = tmp / f"{take_id(it)}.pick.mp3"
                raw.write_bytes(base64.b64decode(it["b64"]))

                target = folder / f"{name}.mp3"
                for old in folder.glob("*.mp3"):  # старый звук этого слова (в git остаётся)
                    if asset_key(old.stem) == key:
                        old.unlink()
                finish(raw, target)
                media_done.add(target.relative_to(ROOT).as_posix())

                how = "на слух" if chosen else f"{i + 1} из {len(pool)}"
                row = (lesson, name, it["text"], heard, round(sim, 2), how)
                rows.append(row)
                if chosen:
                    manual.append(row)
                elif sim < GOOD:
                    doubtful.append(row)
                mark = "РУЧ" if chosen else "OK" if sim >= GOOD else "??"
                print(f"{mark} урок {lesson}: {it['text']!r} -> {heard!r} (вариант {i + 1} из {len(pool)}, "
                      f"сходство {sim:.2f})", flush=True)

    MEDIA_DONE.write_text(json.dumps(sorted(media_done), ensure_ascii=False, indent=1), "utf-8")
    voice = items[0].get("voice", "?") if items else "?"
    total = sum(len(r) for r in per_lesson.values())
    span = f"{lessons[0]}–{lessons[-1]}" if len(lessons) > 1 else str(lessons[0])
    lines = [f"# Озвучка уроков {span} (ElevenLabs)", "",
             f"Голос: **{voice}**. Слов: **{total}**, под вопросом: **{len(doubtful)}**, "
             f"выбрано на слух: **{len(manual)}**.", ""]
    if missing:
        lines += ["## Нет вариантов", "", *[f"- {m}" for m in missing], ""]
    if doubtful:
        lines += ["## Послушать вручную", "", "| Урок | Файл | Текст | Whisper услышал | Сходство |",
                  "|---|---|---|---|---|"]
        lines += [f"| {l} | {n} | {t} | {h} | {s} |" for l, n, t, h, s, _ in doubtful]
        lines.append("")
    if manual:
        lines += ["## Выбрано на слух", "", "Дубль поставлен вручную (поле \"for\" в JSON), Whisper не решает.", "",
                  "| Урок | Файл | Что произносилось | Whisper услышал |", "|---|---|---|---|"]
        lines += [f"| {l} | {n} | {t} | {h} |" for l, n, t, h, _, _ in manual]
        lines.append("")
    for lesson, rows in per_lesson.items():
        lines += [f"## Урок {lesson}", "", "| Файл | Текст | Whisper услышал | Сходство | Вариант |",
                  "|---|---|---|---|---|"]
        lines += [f"| {n} | {t} | {h} | {s} | {v} |" for _, n, t, h, s, v in rows]
        lines.append("")
    REPORT.write_text("\n".join(lines), "utf-8")
    if missing:
        print("! нет вариантов для:", "; ".join(missing))
    print(f"Готово: {total} слов, под вопросом {len(doubtful)}, на слух {len(manual)}. Отчёт: {REPORT}")
    return 0


# ---------- Теория урока ----------

def theory_key(say: str) -> str:
    """Имя файла записи теории. Копия theoryAudioKey из src/section1/theory/theoryAudio.ts.

    «¿Tú trabajas?» → «tu-trabajas-q», «Él no habla.» → «el-no-habla»: у вопроса своё имя,
    он звучит иначе, чем утверждение.
    """
    base = asset_key(re.sub(r'[¿?¡!.,;:…«»"]', " ", say))
    return f"{base}-q" if say.rstrip().endswith("?") else base


def theory_take_key(text: str) -> str:
    """Как take_key, но вопрос и утверждение — разные тексты («Tú tomas.» ≠ «¿Tú tomas?»)."""
    return take_key(text) + ("?" if text.rstrip().endswith("?") else "")


def end_height(mp3: Path) -> float:
    """Насколько конец фразы выше самого низкого места, в полутонах (высота голоса по YIN).

    Вопрос в испанском кончается подъёмом голоса: у «¿Tú trabajas?» около 6, а утверждение
    падает — меньше 2. Считаются только громкие кадры: тихий выдох после слова сбивал оценку.
    """
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp3), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    sr, frame, hop = 16000, 640, 320
    tau_min, tau_max = sr // 450, sr // 110
    frames = []
    for start in range(0, len(x) - frame, hop):
        w = x[start:start + frame]
        rms = float(np.sqrt(np.mean(w ** 2)))
        f0 = 0.0
        if rms >= 0.01:
            w = w - w.mean()
            d = np.array([np.sum((w[:frame - tau_max] - w[t:t + frame - tau_max]) ** 2) for t in range(tau_max + 1)])
            c = np.ones_like(d)
            c[1:] = d[1:] * np.arange(1, len(d)) / np.maximum(np.cumsum(d[1:]), 1e-9)
            cand = np.where(c[tau_min:] < 0.15)[0]
            if len(cand):
                t = cand[0] + tau_min
                while t + 1 < len(c) and c[t + 1] < c[t]:
                    t += 1
                f0 = sr / t
        frames.append((f0, rms))
    if not frames:
        return 0.0
    peak = max(r for _, r in frames)
    loud = [f for f, r in frames if f and r >= 0.12 * peak]
    clean = []
    for j, f in enumerate(loud):  # скачки на октаву — ошибки измерения
        near = loud[max(0, j - 2):j] + loud[j + 1:j + 3]
        if near and not 0.62 < f / float(np.median(near)) < 1.6:
            continue
        clean.append(f)
    if len(clean) < 4:
        return 0.0
    return float(12 * np.log2(np.median(clean[-3:]) / min(clean)))


def tone_ok(say: str, heard: str, height: float) -> int:
    """Совпала ли интонация. Вопрос: Whisper услышал «?» или голос в конце поднялся.
    Утверждение: ни «!», ни «?» («¡Gente!» — сказано с нажимом) и голос в конце не поднят."""
    if say.rstrip().endswith("?"):
        return int("?" in heard or height >= 2.5)
    if say.rstrip().endswith("!"):
        return 1
    return int("!" not in heard and "?" not in heard and height < 2.5)


def theory_says(lesson: int) -> list:
    """Всё, что звучит в теории урока (поле say или текст примера), в порядке экрана."""
    data = json.loads((LESSONS / f"lesson-{lesson:02d}" / "theory.json").read_text("utf-8"))
    out = []

    def add(text):
        if text and text not in out:
            out.append(text)

    def ex_say(ex):
        say = ex.get("say")
        return None if say is False else (say or re.sub(r"\*\*|==|__", "", ex["es"]))

    for section in data["sections"]:
        for b in section["blocks"]:
            kind = b["type"]
            if kind == "rule":
                for ex in b.get("examples", []):
                    add(ex_say(ex))
            elif kind in ("examples",):
                for ex in b["items"]:
                    add(ex_say(ex))
            elif kind == "pattern":
                for ex in b["examples"]:
                    add(ex_say(ex))
            elif kind == "letters":
                for row in b["rows"]:
                    for ex in row.get("examples") or [row["example"]]:
                        add(ex_say(ex))
            elif kind == "pairs":
                for row in b["rows"]:
                    add(None if row.get("say") is False else (row.get("say") or row["es"]))
            elif kind == "conj":
                add(b["verb"])
                for row in b["rows"]:
                    add(row.get("say") or None)
            elif kind == "check":
                for item in b["items"]:
                    add(item.get("say"))
            elif kind == "drill":
                for say in drill_says(lesson, b):
                    add(say)
    return out


PERSON_FORM = {
    "yo": 0, "tú": 1, "él": 2, "ella": 2, "usted": 2, "nosotros": 3, "nosotras": 3,
    "vosotros": 4, "vosotras": 4, "ellos": 5, "ellas": 5, "ustedes": 5,
}


def drill_says(lesson: int, block: dict) -> list:
    """«Попробуй сам» с выбором глагола: что звучит после ответа — шаблон say блока
    («{Who} {form}.» по умолчанию) для каждого глагола и каждого лица («él|ella» — оба).
    Как в drillBlock (src/section1/theory/theoryView.ts)."""
    template = block.get("say") or "{Who} {form}."
    out = []
    for verb in block["verbs"]:
        for spec in block["persons"]:
            for es in spec.split("|"):
                form = verb["forms"][PERSON_FORM[es]]
                values = {"Who": es[:1].upper() + es[1:], "who": es, "form": form, "Form": form[:1].upper() + form[1:]}
                out.append(re.sub(r"\{(\w+)\}", lambda m: values.get(m.group(1), m.group(0)), template))
    return out


def practice_says(lesson: int, more: bool = False) -> list:
    """Фразы практики урока (поле es; варианты alt не озвучиваются): 100 основных,
    с more=True — и все остальные фразы урока (поле more)."""
    data = json.loads((LESSONS / f"lesson-{lesson:02d}" / "practice.json").read_text("utf-8"))
    out = []
    for p in data["phrases"] + (data.get("more", []) if more else []):
        if p["es"] not in out:
            out.append(p["es"])
    return out


def word_audio() -> dict:
    """Ключ записи слова → это вопрос? (по words.json). Только слова, у которых файл есть."""
    files = {asset_key(f.stem) for f in AUDIO.glob("lesson-*/*.mp3")}
    out = {}
    for _, e in entries():
        key = asset_key(e.get("asset") or e["es"])
        if key in files:
            out[key] = out.get(key, False) or e["es"].rstrip().endswith("?")
    for key in files:
        out.setdefault(key, False)
    return out


def theory_todo(lesson: int, redo: bool = False, practice: bool = False, more: bool = False) -> list:
    """Что озвучить для теории (practice — для практики): нет своей записи (redo — и уже записанное)
    и нет такого же слова среди уроков. Вопрос можно взять у слова, только если и слово — вопрос:
    «¿Hablas?» ≠ «hablas».
    """
    words = word_audio()
    folder = THEORY_AUDIO / f"lesson-{lesson:02d}"
    todo = []
    for say in practice_says(lesson, more) if practice else theory_says(lesson):
        if not redo and (folder / f"{theory_key(say)}.mp3").exists():
            continue
        key = asset_key(say)
        question = say.rstrip().endswith("?")
        if key in words and (words[key] or not question):
            continue
        todo.append(say)
    return todo


def cmd_theory_texts(lesson: int, all_texts: bool, practice: bool = False, more: bool = False) -> int:
    texts = theory_todo(lesson, redo=all_texts, practice=practice, more=more)
    print(json.dumps(texts, ensure_ascii=False))
    print(f"Текстов: {len(texts)}, символов (= кредитов): {sum(len(t) for t in texts)}", file=sys.stderr)
    return 0


def cmd_theory_install(args, lesson: int, practice: bool = False) -> int:
    items = []
    for path in args.json:
        items += json.loads(Path(path).read_text("utf-8"))
    takes = {}
    for it in items:
        takes.setdefault(theory_take_key(it.get("for") or it["text"]), []).append(it)

    wanted = theory_todo(lesson, redo=args.all, practice=practice, more=args.more)
    folder = THEORY_AUDIO / f"lesson-{lesson:02d}"
    folder.mkdir(parents=True, exist_ok=True)
    rows, doubtful, missing = [], [], []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        pool = [it for say in wanted for it in takes.get(theory_take_key(say), [])]
        heard_by_id = listen_all(pool, Path(args.json[0] + ".heard.json"), tmp)
        for say in wanted:
            pool = takes.get(theory_take_key(say))
            if not pool:
                missing.append(say)
                continue
            chosen = [it for it in pool if it.get("for")]
            pool = chosen or pool
            question = say.rstrip().endswith("?")
            scored = []
            for i, it in enumerate(pool):
                heard, logprob = heard_by_id[take_id(it)]
                sim = max(similarity(say, heard), similarity(it["text"], heard))
                raw = tmp / f"{take_id(it)}.mp3"
                raw.write_bytes(base64.b64decode(it["b64"]))
                height = end_height(raw)
                tone = tone_ok(say, heard, height)
                # Слова верные — дальше интонация; у вопроса ещё и подъём повыше, потом уверенность.
                scored.append(((round(sim, 2), tone, round(height, 1) if question else 0, logprob),
                               sim, i, it, heard, height, tone))
            _, sim, i, it, heard, height, tone = max(scored, key=lambda s: s[0])
            raw = tmp / f"{take_id(it)}.mp3"
            target = folder / f"{theory_key(say)}.mp3"
            finish(raw, target)
            how = "на слух" if chosen else f"{i + 1} из {len(pool)}"
            row = (target.name, it["text"], heard, round(sim, 2), f"{how}, конец {height:+.1f}")
            rows.append(row)
            if not chosen and (sim < GOOD or not tone):
                doubtful.append(row)
            mark = "РУЧ" if chosen else "OK" if sim >= GOOD and tone else "??"
            print(f"{mark} {it['text']!r} -> {heard!r} (вариант {how}, сходство {sim:.2f}, "
                  f"конец {height:+.1f} пт) -> {target.name}", flush=True)

    lines = [f"# Озвучка {'практики' if practice else 'теории'} урока {lesson} (ElevenLabs)", "",
             f"Записей: **{len(rows)}**, под вопросом: **{len(doubtful)}**.", ""]
    if missing:
        lines += ["## Нет вариантов", "", *[f"- {m}" for m in missing], ""]
    if doubtful:
        lines += ["## Послушать вручную", "", "| Файл | Текст | Whisper услышал | Сходство |", "|---|---|---|---|"]
        lines += [f"| {n} | {t} | {h} | {s} |" for n, t, h, s, _ in doubtful]
        lines.append("")
    lines += ["## Все записи", "", "| Файл | Текст | Whisper услышал | Сходство | Вариант |", "|---|---|---|---|---|"]
    lines += [f"| {n} | {t} | {h} | {s} | {v} |" for n, t, h, s, v in rows]
    THEORY_REPORT.write_text("\n".join(lines) + "\n", "utf-8")
    if missing:
        print("! нет вариантов для:", "; ".join(missing))
    print(f"Готово: {len(rows)} записей, под вопросом {len(doubtful)}. Отчёт: {THEORY_REPORT}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("texts")
    t.add_argument("--lesson", nargs="+", help="2, 2-16 или 3 5 7")
    t.add_argument("--theory", type=int, help="номер урока: тексты его теории")
    t.add_argument("--practice", type=int, help="номер урока: фразы его практики")
    t.add_argument("--all", action="store_true", help="с --theory/--practice: и уже записанные (для переозвучки)")
    t.add_argument("--more", action="store_true", help="с --practice: не только 100 основных фраз, но и все остальные")
    i = sub.add_parser("install")
    i.add_argument("json", nargs="+")
    i.add_argument("--lesson", nargs="+", help="2, 2-16 или 3 5 7")
    i.add_argument("--theory", type=int, help="номер урока: записи для его теории")
    i.add_argument("--practice", type=int, help="номер урока: записи для его практики")
    i.add_argument("--all", action="store_true", help="с --theory/--practice: переставить и уже записанные")
    i.add_argument("--more", action="store_true", help="с --practice: не только 100 основных фраз, но и все остальные")
    args = ap.parse_args()
    if args.theory or args.practice:
        lesson, practice = (args.practice, True) if args.practice else (args.theory, False)
        if args.cmd == "texts":
            return cmd_theory_texts(lesson, args.all, practice, args.more)
        return cmd_theory_install(args, lesson, practice)
    if not args.lesson:
        ap.error("нужен --lesson, --theory или --practice")
    return cmd_texts(args) if args.cmd == "texts" else cmd_install(args)


if __name__ == "__main__":
    sys.exit(main())
