"""Оптимизация медиа карточек (запускать из корня проекта: python tools/optimize_media.py).

1. Картинки src/assets/cards/**  .png/.jpg/.jpeg -> .webp, ширина до 1200 px, качество 82.
   Оригинал удаляется (он остаётся в git-истории). Код ищет картинку по имени без расширения,
   так что .webp подхватывается сам.
2. Озвучка src/assets/audio/**/*.mp3: срезать тишину в начале и в конце, выровнять громкость
   (средняя -20 dB, пик не выше -1 dB), чтобы все слова звучали одинаково и начинались сразу.

Нужен ffmpeg в PATH. Повторный запуск безопасен: уже обработанные файлы пропускаются
(список в tools/.media-done.json).
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CARDS = ROOT / "src" / "assets" / "cards"
AUDIO = ROOT / "src" / "assets" / "audio"
DONE_FILE = ROOT / "tools" / ".media-done.json"

TARGET_MEAN_DB = -20.0
MAX_PEAK_DB = -1.0


def run(args):
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")


def images():
    before = after = 0
    for src in sorted(CARDS.rglob("*")):
        if src.suffix.lower() not in (".png", ".jpg", ".jpeg"):
            continue
        dst = src.with_suffix(".webp")
        r = run(["ffmpeg", "-v", "error", "-y", "-i", str(src),
                 "-vf", "scale='min(1200,iw)':-2", "-c:v", "libwebp", "-quality", "82",
                 "-compression_level", "6", str(dst)])
        if r.returncode != 0 or not dst.exists():
            print("  ! картинка не сжалась:", src, r.stderr[-300:])
            continue
        before += src.stat().st_size
        after += dst.stat().st_size
        src.unlink()
    if before:
        print(f"Картинки: {before / 2**20:.1f} МБ -> {after / 2**20:.1f} МБ")


def volume(path):
    r = run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"])
    mean = re.search(r"mean_volume: (-?[\d.]+) dB", r.stderr)
    peak = re.search(r"max_volume: (-?[\d.]+) dB", r.stderr)
    return (float(mean.group(1)), float(peak.group(1))) if mean and peak else (None, None)


def audio():
    done = set(json.loads(DONE_FILE.read_text("utf-8"))) if DONE_FILE.exists() else set()
    report = []
    for src in sorted(AUDIO.rglob("*.mp3")):
        key = src.relative_to(ROOT).as_posix()
        if key in done:
            continue
        tmp = src.with_name(src.stem + ".__trim.wav")
        # Тишина: всё тише -45 dB в начале и в конце; по краям оставляем 30 мс воздуха.
        trim = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,"
                "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse")
        r = run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", trim, str(tmp)])
        if r.returncode != 0:
            print("  ! не обрезалось:", src.name, r.stderr[-200:])
            continue
        mean, peak = volume(tmp)
        if mean is None:
            tmp.unlink(missing_ok=True)
            continue
        gain = min(TARGET_MEAN_DB - mean, MAX_PEAK_DB - peak)
        out = src.with_name(src.stem + ".__out.mp3")
        r = run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", f"volume={gain:.2f}dB",
                 "-ac", "1", "-ar", "44100", "-b:a", "64k", str(out)])
        tmp.unlink(missing_ok=True)
        if r.returncode != 0:
            print("  ! не сохранилось:", src.name, r.stderr[-200:])
            continue
        out.replace(src)
        report.append((key, round(mean, 1), round(gain, 1)))
        done.add(key)
    DONE_FILE.write_text(json.dumps(sorted(done), ensure_ascii=False, indent=1), "utf-8")
    if report:
        gains = [g for _, _, g in report]
        print(f"Озвучка: {len(report)} файлов, усиление от {min(gains)} до {max(gains)} dB")
        for key, mean, gain in report:
            if abs(gain) >= 6:
                print(f"  заметно поправлено: {key}  (было {mean} dB, {gain:+} dB)")


if __name__ == "__main__":
    if "--audio-only" not in sys.argv:
        images()
    if "--images-only" not in sys.argv:
        audio()
