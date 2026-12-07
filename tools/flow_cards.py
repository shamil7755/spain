"""Картинки карточек через Google Flow: что генерировать дальше и приём скачанных файлов.

Flow отдаёт картинку только кнопкой «Скачать» (файл падает в «Загрузки»), поэтому шага два:

    python tools/flow_cards.py status                 сколько картинок готово по урокам
    python tools/flow_cards.py next 5 [10]            что генерировать дальше в уроке 5 (JSON: слово и полный промпт)
    python tools/flow_cards.py take 5 "aquí" [файл]   забрать скачанную картинку слова (без имени файла —
                                                      самый свежий файл в «Загрузках»)
    python tools/flow_cards.py pilot                  поставить 13 пробных картинок из design/image-test
    python tools/flow_cards.py watch                  следить за «Загрузками»: файлы flowcard__<урок>__<слово
                                                      в кодировке URL>.jpg раскладываются сами

Промпты и подсказки берутся из tools/image-prompts.json и tools/image-hints.json
(их собирает tools/build_prompts.py). take и pilot кладут src/assets/cards/lesson-XX/<assetKey>.webp
(старая картинка слова заменяется), копируют картинку во все уроки, где слово повторяется,
и переносят новую подсказку (hint) в words.json этих уроков. Оригинал уходит в design/flow-originals/.
Что уже сделано, записано в tools/.flow-done.json.
"""
from __future__ import annotations

import json
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import gen_images as g  # noqa: E402

LESSONS = ROOT / "src" / "section1" / "lessons"
HINTS = ROOT / "tools" / "image-hints.json"
DONE = ROOT / "tools" / ".flow-done.json"
ORIGINALS = ROOT / "design" / "flow-originals"
DL = Path.home() / "Downloads"
PICS = {".jpg", ".jpeg", ".png", ".webp"}
FRESH_S = 900  # файл без имени берём, только если он скачан не раньше 15 минут назад
PILOT = "tomar hablar trabajar descansar cantar bailar ayudar llamar estudiar llegar terminar buscar pasear".split()


def words_path(n: int) -> Path:
    return LESSONS / f"lesson-{n:02d}" / "words.json"


def load_lessons() -> dict[int, dict]:
    return {int(p.parent.name.split("-")[1]): json.loads(p.read_text("utf-8"))
            for p in sorted(LESSONS.glob("lesson-*/words.json"))}


def dump(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def all_entries(data: dict):
    for group in data["groups"]:
        yield from group["entries"]


def source(prompts: dict, n: int, es: str) -> int | None:
    """Урок, из которого берётся картинка слова: свой, иначе первый, где у слова есть промпт."""
    if es in prompts.get(str(n), {}):
        return n
    for m in sorted(int(k) for k in prompts if k.isdigit()):
        if es in prompts[str(m)]:
            return m
    return None


def own(prompts: dict, lessons: dict, n: int) -> list[str]:
    """Слова урока, у которых картинка своя (а не взята из более раннего урока)."""
    out = []
    for e in all_entries(lessons[n]):
        if e["es"] in prompts.get(str(n), {}) and e["es"] not in out:
            out.append(e["es"])
    return out


def targets(prompts: dict, lessons: dict, n: int, es: str) -> list[tuple[int, dict]]:
    """Все карточки (урок, запись), которым идёт картинка слова es из урока n."""
    return [(m, e) for m, data in lessons.items() for e in all_entries(data)
            if e["es"] == es and source(prompts, m, es) == n]


def install(prompts, lessons, hints, done, n: int, es: str, make) -> list[int]:
    """Кладёт картинку слова во все его уроки и переносит подсказку. make(dst) пишет webp."""
    hit = targets(prompts, lessons, n, es)
    if not hit:
        sys.exit(f"в уроке {n} нет слова «{es}» со своей картинкой")
    changed = set()
    for m, e in hit:
        folder = g.CARDS / f"lesson-{m:02d}"
        folder.mkdir(parents=True, exist_ok=True)
        g.replace_card(folder, g.file_key(e.get("asset") or e["es"]), make)
        hint = hints.get(str(m), {}).get(es, {}).get("hint")
        if hint and e.get("hint") != hint:
            e["hint"] = hint
            changed.add(m)
    for m in changed:
        words_path(m).write_text(dump(lessons[m]), "utf-8")
    done[f"{n}|{es}"] = time.strftime("%Y-%m-%d %H:%M")
    DONE.write_text(json.dumps(done, ensure_ascii=False, indent=1), "utf-8")
    return sorted({m for m, _ in hit})


def newest_download() -> Path:
    files = [p for p in DL.iterdir() if p.is_file() and p.suffix.lower() in PICS]
    files = [p for p in files if time.time() - p.stat().st_mtime < FRESH_S]
    if not files:
        sys.exit("в «Загрузках» нет свежей картинки")
    return max(files, key=lambda p: p.stat().st_mtime)


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    cmd = args[0] if args else "status"
    prompts = g.load_json(g.PROMPTS, {})
    hints = g.load_json(HINTS, {})
    done = g.load_json(DONE, {})
    lessons = load_lessons()

    if cmd == "status":
        total = ready = 0
        for n in sorted(lessons):
            words = own(prompts, lessons, n)
            ok = sum(f"{n}|{es}" in done for es in words)
            total, ready = total + len(words), ready + ok
            print(f"урок {n:2d}: {ok:3d} из {len(words)}")
        print(f"всего: {ready} из {total}")
    elif cmd == "next":
        n, count = int(args[1]), int(args[2]) if len(args) > 2 else 0
        todo = [es for es in own(prompts, lessons, n) if f"{n}|{es}" not in done]
        todo = todo[:count] if count else todo
        style = prompts.get("_style", "")
        print(json.dumps([{"es": es, "prompt": g.full_prompt(prompts[str(n)][es], style)} for es in todo],
                         ensure_ascii=False, indent=1))
    elif cmd == "take":
        n, es = int(args[1]), args[2]
        src = DL / args[3] if len(args) > 3 else newest_download()
        if not src.exists():
            sys.exit(f"нет файла {src}")
        where = install(prompts, lessons, hints, done, n, es, lambda dst: g.to_webp(src, dst))
        keep = ORIGINALS / f"lesson-{n:02d}" / f"{g.file_key(es)}{src.suffix.lower()}"
        keep.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), keep)
        print(f"OK урок {n} «{es}»: {src.name} -> уроки {where}")
    elif cmd == "pilot":
        for es in PILOT:
            found = sorted((g.TEST_OUT / g.file_key(es)).glob("*.webp"))
            if len(found) != 1:  # у слова должна лежать ровно одна, выбранная картинка
                print(f"«{es}»: пробных картинок {len(found)}, пропускаю")
                continue
            src = found[0]
            where = install(prompts, lessons, hints, done, 1, es, lambda dst, s=src: shutil.copyfile(s, dst))
            print(f"OK «{es}» -> уроки {where}")
    elif cmd == "watch":
        from urllib.parse import unquote
        print("слежу за «Загрузками»", flush=True)
        while True:
            for f in sorted(DL.glob("flowcard__*__*.jpg")):
                try:
                    _, n, enc = f.stem.split("__", 2)
                    n, es = int(n), unquote(enc)
                    time.sleep(0.5)
                    prompts, done = g.load_json(g.PROMPTS, {}), g.load_json(DONE, {})
                    where = install(prompts, load_lessons(), g.load_json(HINTS, {}), done, n, es,
                                    lambda dst, s=f: g.to_webp(s, dst))
                    keep = ORIGINALS / f"lesson-{n:02d}" / f"{g.file_key(es)}.jpg"
                    keep.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(f), keep)
                    print(f"OK урок {n} «{es}» -> {where}", flush=True)
                except (Exception, SystemExit) as e:  # noqa: BLE001
                    bad = f.with_name(f.name + ".error")
                    f.rename(bad)
                    print(f"ОШИБКА {f.name}: {e}", flush=True)
            time.sleep(2)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
