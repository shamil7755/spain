"""Озвучка слов уроков через ElevenLabs (сайт, бесплатный тариф).

Сама генерация идёт в браузере, на странице Text to Speech: каждое слово отправляется
отдельно, сайт отдаёт два варианта (Generation 1 и 2) по цене одного — 1 кредит за символ.
Все варианты урока скачиваются одним JSON-файлом. Этот скрипт делает остальное.

Запуск из корня проекта:
    python tools/eleven_words.py texts --lesson 2
        список того, что озвучивать (JSON для страницы ElevenLabs) и сколько это символов
    python tools/eleven_words.py install путь/к/eleven_lesson02.json --lesson 2
        для каждого слова: Whisper слушает оба варианта, берётся лучший, срезается тишина,
        выравнивается громкость, файл ложится в src/assets/audio/lesson-XX/ вместо старого.
        Сомнительные слова — в отчёте tools/eleven-report.md.

Голос, модель и настройки: tools/eleven-voice.md.
"""
import argparse
import base64
import difflib
import json
import subprocess
import sys
import tempfile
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
    """Что произносить. «¡Encantado/a!» → «¡Encantado! ¡Encantada!»: обе формы, без «барра»."""
    if "/" not in es:
        return es
    base = es.strip("¡!")
    first, ending = base.split("/", 1)
    second = (first[:-1] if first.endswith("o") else first) + ending
    if es.startswith("¡"):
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


def cmd_texts(args) -> int:
    words = lesson_words(args.lesson)
    print(json.dumps([t for _, _, t in words], ensure_ascii=False))
    print(f"Слов: {len(words)}, символов (= кредитов): {sum(len(t) for _, _, t in words)}", file=sys.stderr)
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


def similarity(expected: str, heard: str) -> float:
    return difflib.SequenceMatcher(None, plain(heard), plain(expected)).ratio()


def cmd_install(args) -> int:
    items = json.loads(Path(args.json).read_text("utf-8"))
    takes = {}
    for it in items:
        takes.setdefault(it["text"], []).append(it)

    words = lesson_words(args.lesson)
    missing = [t for _, _, t in words if t not in takes]
    if missing:
        print("! нет вариантов для:", ", ".join(missing))

    from faster_whisper import WhisperModel

    model = WhisperModel("small", device="cpu", compute_type="int8")
    folder = AUDIO / f"lesson-{args.lesson:02d}"
    folder.mkdir(parents=True, exist_ok=True)
    media_done = set(json.loads(MEDIA_DONE.read_text("utf-8"))) if MEDIA_DONE.exists() else set()
    rows, doubtful = [], []

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for name, key, text in words:
            if text not in takes:
                continue
            scored = []
            for i, it in enumerate(takes[text]):
                raw = tmp / f"{key}.{i}.raw.mp3"
                raw.write_bytes(base64.b64decode(it["b64"]))
                heard, logprob = hear(model, raw)
                scored.append((similarity(text, heard), logprob, i, raw, heard))
            # Сначала верно ли услышано, при равенстве — насколько уверенно (чище произнесено).
            sim, logprob, i, raw, heard = max(scored, key=lambda s: (round(s[0], 2), s[1]))

            target = folder / f"{name}.mp3"
            for old in folder.glob("*.mp3"):  # старый звук этого слова (в git остаётся)
                if asset_key(old.stem) == key:
                    old.unlink()
            finish(raw, target)
            media_done.add(target.relative_to(ROOT).as_posix())

            mark = "OK" if sim >= GOOD else "??"
            rows.append((name, text, heard, round(sim, 2), round(logprob, 2), i + 1))
            if sim < GOOD:
                doubtful.append(rows[-1])
            print(f"{mark} {text!r} -> {heard!r} (вариант {i + 1}, сходство {sim:.2f})", flush=True)

    MEDIA_DONE.write_text(json.dumps(sorted(media_done), ensure_ascii=False, indent=1), "utf-8")
    voice = items[0].get("voice", "?") if items else "?"
    lines = [f"# Озвучка урока {args.lesson} (ElevenLabs)", "",
             f"Голос: **{voice}**. Слов: **{len(rows)}**, под вопросом: **{len(doubtful)}**.", ""]
    if doubtful:
        lines += ["## Послушать вручную", "", "| Файл | Текст | Whisper услышал | Сходство |", "|---|---|---|---|"]
        lines += [f"| {n} | {t} | {h} | {s} |" for n, t, h, s, _, _ in doubtful]
        lines.append("")
    lines += ["## Все слова", "", "| Файл | Текст | Whisper услышал | Сходство | Вариант |", "|---|---|---|---|---|"]
    lines += [f"| {n} | {t} | {h} | {s} | {v} |" for n, t, h, s, _, v in rows]
    REPORT.write_text("\n".join(lines) + "\n", "utf-8")
    print(f"Готово: {len(rows)} слов, под вопросом {len(doubtful)}. Отчёт: {REPORT}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("texts")
    t.add_argument("--lesson", type=int, required=True)
    i = sub.add_parser("install")
    i.add_argument("json")
    i.add_argument("--lesson", type=int, required=True)
    args = ap.parse_args()
    return cmd_texts(args) if args.cmd == "texts" else cmd_install(args)


if __name__ == "__main__":
    sys.exit(main())
