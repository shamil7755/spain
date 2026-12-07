"""Проверка озвучки: распознаёт каждый mp3 (faster-whisper, испанский) и сверяет со словом урока.

Запуск из корня проекта:  python tools/check_audio.py [--model small]
Пишет отчёт в tools/audio-check-report.md: какие файлы звучат не так, как написано слово,
у каких слов нет звука, какие файлы ни к одному слову не относятся.
Нужен пакет faster-whisper (pip install faster-whisper); модель скачивается один раз.
"""
import argparse
import difflib
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LESSONS = ROOT / "src" / "section1" / "lessons"
AUDIO = ROOT / "src" / "assets" / "audio"
REPORT = ROOT / "tools" / "audio-check-report.md"


def normalize_word(s: str) -> str:
    """Копия normalizeWord из src/shared/wordKey.ts."""
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"^[!¡¿?]+", "", s)
    s = re.sub(r"[!?.,…]+$", "", s)
    return s.strip()


def asset_key(s: str) -> str:
    """Копия assetKey из src/shared/wordKey.ts."""
    return re.sub(r"[\s_-]+", "-", normalize_word(s))


def plain(s: str) -> str:
    """Для сравнения на слух: без ударений, знаков и регистра."""
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return " ".join(re.sub(r"[^a-zñ ]+", " ", s).split())

def load_audio(path):
    """16 кГц моно float32 через ffmpeg (встроенный декодер faster-whisper ломается на новых av)."""
    import subprocess
    import numpy as np

    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, dtype=np.float32)
    # Whisper плохо слышит совсем короткие клипы — добавим по 0.3 с тишины с краёв.
    pad = np.zeros(4800, dtype=np.float32)
    return np.concatenate([pad, audio, pad])


def entries():
    for path in sorted(LESSONS.glob("lesson-*/words.json")):
        data = json.loads(path.read_text("utf-8"))
        n = data.get("lessonNumber")
        for g in data.get("groups", []):
            for e in g.get("entries", []):
                yield n, e


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="small")
    args = ap.parse_args()

    from faster_whisper import WhisperModel

    model = WhisperModel(args.model, device="cpu", compute_type="int8")

    files = {}
    for f in AUDIO.rglob("*.mp3"):
        files[(f.parent.name, asset_key(f.stem))] = f

    bad, ok, missing = [], [], []
    used = set()
    for lesson, e in entries():
        es = e["es"]
        key = (f"lesson-{lesson:02d}", asset_key(e.get("asset") or es))
        f = files.get(key)
        if not f:
            missing.append((lesson, es))
            continue
        used.add(key)
        segs, _ = model.transcribe(load_audio(f), language="es", beam_size=5, vad_filter=False,
                                   initial_prompt=None, condition_on_previous_text=False)
        heard = " ".join(s.text for s in segs).strip()
        # «Encantado/a» и т.п.: сравниваем с любым из вариантов через слэш.
        variants = {plain(v) for v in re.split(r"/", es)} | {plain(es.replace("/", " "))}
        score = max(difflib.SequenceMatcher(None, plain(heard), v).ratio() for v in variants)
        (ok if score >= 0.75 else bad).append((lesson, es, heard, round(score, 2), f.relative_to(ROOT).as_posix()))
        print(f"{'OK ' if score >= 0.75 else '?? '} {lesson:>2} {es!r:30} -> {heard!r} ({score:.2f})", flush=True)

    orphans = [f.relative_to(ROOT).as_posix() for k, f in files.items() if k not in used]

    lines = ["# Проверка озвучки (faster-whisper)", "",
             f"Модель: `{args.model}`. Совпало: **{len(ok)}**, под вопросом: **{len(bad)}**, "
             f"слов без звука: **{len(missing)}**, лишних файлов: **{len(orphans)}**.", "",
             "Под вопросом не значит ошибка: короткие слова распознаются хуже. Послушайте их.", ""]
    if bad:
        lines += ["## Под вопросом — послушать", "", "| Урок | Слово | Распознано | Сходство | Файл |", "|---|---|---|---|---|"]
        lines += [f"| {l} | {es} | {h or '(тишина)'} | {s} | `{p}` |" for l, es, h, s, p in sorted(bad, key=lambda x: x[3])]
        lines.append("")
    if missing:
        lines += ["## Слова без озвучки", ""] + [f"- урок {l}: {es}" for l, es in missing] + [""]
    if orphans:
        lines += ["## Файлы, не привязанные ни к одному слову", ""] + [f"- `{p}`" for p in sorted(orphans)] + [""]
    REPORT.write_text("\n".join(lines), "utf-8")
    print("Отчёт:", REPORT)


if __name__ == "__main__":
    main()
