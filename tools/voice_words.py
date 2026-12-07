"""Озвучка слов уроков голосом VoiceStudio «Spanish Narrator».

Запуск из корня проекта (VoiceStudio должна быть запущена):
    python tools/voice_words.py                  # озвучить слова, у которых ещё нет звука
    python tools/voice_words.py --lessons 5,6    # только эти уроки
    python tools/voice_words.py --all            # переозвучить всё (заменить старые файлы)
    python tools/voice_words.py --dry-run        # только показать, что будет озвучено

Что делает с каждым словом:
1. Просит VoiceStudio озвучить слово (REST /generate, VoxCPM2). Без приписки «speaking Spanish»
   модель читает отдельное слово по-английски — поэтому она обязательна.
2. Срезает тишину по краям и выравнивает громкость (как tools/optimize_media.py), сохраняет mp3
   в src/assets/audio/lesson-XX/.
3. Whisper слушает результат. Если услышал не то слово или не испанский — до 3 попыток,
   оставляет лучшую. Сомнительные попадают в отчёт tools/voice-report.md.

Можно прервать и запустить снова: готовое пропускается (журнал tools/.voice-done.json).
Время: ~12 с на слово (первое слово ~45 с — модель загружается).
"""
import argparse
import difflib
import json
import subprocess
import sys
import time
import urllib.request
import uuid
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_audio import asset_key, entries, plain  # noqa: E402
from optimize_media import MAX_PEAK_DB, TARGET_MEAN_DB, run, volume  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
AUDIO = ROOT / "src" / "assets" / "audio"
DONE_FILE = ROOT / "tools" / ".voice-done.json"
MEDIA_DONE = ROOT / "tools" / ".media-done.json"
REPORT = ROOT / "tools" / "voice-report.md"

API = "http://127.0.0.1:3900/generate"
PROFILE = "943b85a4"  # Spanish Narrator (Галерея → Архетипы)
INSTRUCT = "female, middle-aged, low pitch, speaking Spanish (español de España)"
TRIES = 3
GOOD = 0.8
BAD_NAME = set('\\/:*?"<>|')


def speak(text: str) -> bytes:
    b = uuid.uuid4().hex
    fields = {"text": text, "language": "Spanish", "profile_id": PROFILE, "instruct": INSTRUCT}
    body = b"".join(
        f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in fields.items()
    ) + f"--{b}--\r\n".encode()
    req = urllib.request.Request(API, data=body, headers={"Content-Type": f"multipart/form-data; boundary={b}"})
    with urllib.request.urlopen(req, timeout=900) as r:
        return r.read()


def finish(wav: Path, mp3: Path) -> None:
    """Тишина по краям, громкость, mp3 — те же правила, что в optimize_media.py."""
    trimmed = wav.with_suffix(".trim.wav")
    trim = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,"
            "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse")
    run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af", trim, str(trimmed)])
    mean, peak = volume(trimmed)
    gain = min(TARGET_MEAN_DB - mean, MAX_PEAK_DB - peak) if mean is not None else 0
    run(["ffmpeg", "-v", "error", "-y", "-i", str(trimmed), "-af", f"volume={gain:.2f}dB",
         "-ac", "1", "-ar", "44100", "-b:a", "64k", str(mp3)])
    trimmed.unlink(missing_ok=True)


def hear(model, path: Path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    pad = np.zeros(4800, dtype=np.float32)
    audio = np.concatenate([pad, np.frombuffer(raw, dtype=np.float32), pad])
    # Язык не угадываем: на одиночном слове Whisper путается («hablar» → арабский). Слушаем как
    # испанский и сравниваем текст — неверно произнесённое слово всё равно не совпадёт.
    segs, info = model.transcribe(audio, language="es", beam_size=5, condition_on_previous_text=False)
    return " ".join(s.text for s in segs).strip(), info.language, info.language_probability


def score(expected: str, heard: str, lang: str) -> float:
    variants = {plain(v) for v in expected.split("/")} | {plain(expected.replace("/", " "))}
    sim = max(difflib.SequenceMatcher(None, plain(heard), v).ratio() for v in variants)
    return sim


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lessons", help="номера уроков через запятую, по умолчанию все")
    ap.add_argument("--all", action="store_true", help="переозвучить и те слова, у которых звук уже есть")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    only = {int(x) for x in args.lessons.split(",")} if args.lessons else None

    done = set(json.loads(DONE_FILE.read_text("utf-8"))) if DONE_FILE.exists() else set()
    todo = []
    for lesson, e in entries():
        if only and lesson not in only:
            continue
        wanted = e.get("asset") or e["es"]
        # «?» и т.п. нельзя в имени файла Windows. Убираем их, если ключ поиска от этого не меняется
        # (assetKey и так отбрасывает ¿? по краям); иначе нужен явный asset в words.json.
        name = "".join(c for c in wanted if c not in BAD_NAME).strip()
        if not name or asset_key(name) != asset_key(wanted):
            print(f"! урок {lesson}: «{e['es']}» — имя файла не получается, задайте поле asset в words.json")
            continue
        folder = AUDIO / f"lesson-{lesson:02d}"
        key = asset_key(name)
        existing = [f for f in folder.glob("*.mp3")] if folder.exists() else []
        has = any(asset_key(f.stem) == key for f in existing)
        done_key = f"{lesson}/{key}"
        if (has and not args.all) or done_key in done:
            continue
        todo.append((lesson, e, folder, name, key, done_key, [f for f in existing if asset_key(f.stem) == key]))

    print(f"К озвучке: {len(todo)} слов (≈ {len(todo) * 12 / 60:.0f} мин)")
    if args.dry_run:
        for lesson, e, *_ in todo:
            print(f"  урок {lesson}: {e['es']}")
        return 0
    if not todo:
        return 0

    from faster_whisper import WhisperModel

    model = WhisperModel("small", device="cpu", compute_type="int8")
    media_done = set(json.loads(MEDIA_DONE.read_text("utf-8"))) if MEDIA_DONE.exists() else set()
    doubtful = []
    started = time.time()

    for i, (lesson, e, folder, name, key, done_key, old_files) in enumerate(todo, 1):
        folder.mkdir(parents=True, exist_ok=True)
        text = e["es"].replace("/", " / ")
        best = None
        for attempt in range(1, TRIES + 1):
            wav = folder / f"{key}.__try{attempt}.wav"
            mp3 = folder / f"{key}.__try{attempt}.mp3"
            try:
                wav.write_bytes(speak(text))
            except Exception as ex:  # программа закрыта или упала
                print(f"! VoiceStudio не ответила на «{e['es']}»: {ex}")
                return 1
            finish(wav, mp3)
            wav.unlink(missing_ok=True)
            heard, lang, prob = hear(model, mp3)
            s = score(e["es"], heard, lang)
            if best is None or s > best[0]:
                if best:
                    best[1].unlink(missing_ok=True)
                best = (s, mp3, heard, lang, prob, attempt)
            else:
                mp3.unlink(missing_ok=True)
            if s >= GOOD:
                break

        s, mp3, heard, lang, prob, attempt = best
        for f in old_files:  # старый звук этого слова (в git остаётся)
            f.unlink(missing_ok=True)
        target = folder / f"{name}.mp3"
        mp3.replace(target)
        rel = target.relative_to(ROOT).as_posix()
        media_done.add(rel)
        done.add(done_key)
        DONE_FILE.write_text(json.dumps(sorted(done), ensure_ascii=False, indent=1), "utf-8")
        MEDIA_DONE.write_text(json.dumps(sorted(media_done), ensure_ascii=False, indent=1), "utf-8")
        mark = "OK" if s >= GOOD else "??"
        if s < GOOD:
            doubtful.append((lesson, e["es"], heard, lang, round(s, 2), rel))
        left = (time.time() - started) / i * (len(todo) - i)
        print(f"{mark} [{i}/{len(todo)}] урок {lesson} {e['es']!r} -> {heard!r} ({lang} {prob:.2f}, попыток {attempt})"
              f"  осталось ~{left / 60:.0f} мин", flush=True)

    lines = ["# Отчёт озвучки (Spanish Narrator)", "",
             f"Озвучено: **{len(todo)}**, под вопросом: **{len(doubtful)}**. "
             f"Время: {(time.time() - started) / 60:.0f} мин.", ""]
    if doubtful:
        lines += ["## Послушать вручную", "", "| Урок | Слово | Whisper услышал | Язык | Сходство | Файл |",
                  "|---|---|---|---|---|---|"]
        lines += [f"| {l} | {w} | {h} | {lg} | {sc} | `{p}` |" for l, w, h, lg, sc, p in doubtful]
    REPORT.write_text("\n".join(lines) + "\n", "utf-8")
    print("Отчёт:", REPORT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
