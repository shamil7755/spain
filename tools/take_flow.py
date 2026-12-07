"""Забирает картинку, скачанную из Google Flow, в проект.

Flow отдаёт файлы только через кнопку «Скачать» (прямая ссылка без входа в Google не открывается),
поэтому они попадают в «Загрузки» с именем от автозаголовка: Cat_taking_tomatoes_at_market_6610668e.jpg.

    python tools/take_flow.py <слово> <вариант> <имя файла в «Загрузках»>
    python tools/take_flow.py tomar 1.1 Cat_taking_tomatoes_at_market_6610668e.jpg

Кладёт design/image-test/<слово>/<вариант>.webp (квадрат 1024 x 1024, как все картинки),
оригинал переносит в design/image-test/_flow-originals/. Галерея: gen_images.write_gallery.
"""
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import gen_images as g  # noqa: E402

DL = Path.home() / "Downloads"
word, vid, name = sys.argv[1], sys.argv[2], sys.argv[3]
src = DL / name
assert src.exists(), f"нет файла {src}"
dst = g.TEST_OUT / g.file_key(word) / f"{vid}.webp"
dst.parent.mkdir(parents=True, exist_ok=True)
g.to_webp(src, dst)
orig = g.TEST_OUT / "_flow-originals" / f"{g.file_key(word)}-{vid}{src.suffix}"
orig.parent.mkdir(parents=True, exist_ok=True)
shutil.move(str(src), orig)
print(f"OK {word} {vid}: {dst} ({dst.stat().st_size // 1024} КБ), оригинал {orig.name}")
