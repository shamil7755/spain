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


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("texts")
    t.add_argument("--lesson", nargs="+", required=True, help="2, 2-16 или 3 5 7")
    i = sub.add_parser("install")
    i.add_argument("json", nargs="+")
    i.add_argument("--lesson", nargs="+", required=True, help="2, 2-16 или 3 5 7")
    args = ap.parse_args()
    return cmd_texts(args) if args.cmd == "texts" else cmd_install(args)


if __name__ == "__main__":
    sys.exit(main())
