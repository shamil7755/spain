"""Собирает ассоциации из tools/prompts/L*.json и проверяет их.

Каждый файл tools/prompts/LNN-M.json:
  {"lesson": N, "words": {"<es как в words.json>": {"s": звучание, "k": ключ, "h": подсказка, "p": промпт}}}

Что делает:
  - сверяет слова с words.json (чего не хватает, что лишнее);
  - проверяет промпты (длина 40-80 слов, нет кавычек, нет самого испанского слова);
  - пишет tools/image-prompts.json   (урок -> слово -> промпт, для генерации картинок);
  - пишет tools/image-hints.json     (урок -> слово -> звучание, ключ, подсказка);
  - пишет design/prompts/Урок NN.md  (листы для чтения).

Запуск:  python tools/build_prompts.py          (сборка и проверка)
         python tools/build_prompts.py --check  (только проверка, файлы не трогает)
"""
import glob
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "tools" / "prompts"
OUT_PROMPTS = ROOT / "tools" / "image-prompts.json"
OUT_HINTS = ROOT / "tools" / "image-hints.json"
SHEETS = ROOT / "design" / "prompts"
STYLE = (
    "Vivid cartoon illustration in the style of a modern animated film, expressive exaggerated "
    "characters, bold clean shapes, rich saturated colors, cinematic lighting, one clear focal point, "
    "main subject centered. Square image, aspect ratio 1:1. No text, no letters, no numbers, "
    "no captions, no speech bubbles, no watermark."
)
MIN_WORDS, MAX_WORDS = 40, 80
FIXED = set("tomar hablar trabajar descansar cantar bailar ayudar llamar estudiar llegar terminar buscar pasear".split())
# Слова, которые пишутся так же, как английские: в промпте они законны.
SAME_AS_ENGLISH = set("doctor hotel hospital director".split())


def lessons_words():
    out = {}
    for f in sorted(glob.glob(str(ROOT / "src/section1/lessons/lesson-*/words.json"))):
        n = int(Path(f).parent.name.split("-")[1])
        d = json.loads(Path(f).read_text("utf-8"))
        out[n] = [(g.get("label", ""), e) for g in d.get("groups", []) for e in g.get("entries", [])]
    return out


def load_source():
    data, problems = {}, []
    for f in sorted(SRC.glob("L*.json")):
        try:
            d = json.loads(f.read_text("utf-8"))
        except json.JSONDecodeError as e:
            problems.append(f"{f.name}: не читается как JSON: {e}")
            continue
        block = data.setdefault(int(d["lesson"]), {})
        for es, v in d["words"].items():
            if es in block:
                problems.append(f"{f.name}: слово «{es}» уже есть в уроке {d['lesson']}")
            for field in "skhp":
                if not str(v.get(field, "")).strip():
                    problems.append(f"{f.name}: у «{es}» пустое поле {field}")
            block[es] = v
    return data, problems


def find(data, n, es):
    """Запись слова: из своего урока, иначе из первого урока, где она есть."""
    if es in data.get(n, {}):
        return n, data[n][es]
    for m in sorted(data):
        if es in data[m]:
            return m, data[m][es]
    return None, None


def check_prompt(es, p):
    warn = []
    count = len(p.split())
    if es not in FIXED and not MIN_WORDS <= count <= MAX_WORDS:
        warn.append(f"длина промпта {count} слов")
    if '"' in p or "«" in p or "“" in p:
        warn.append("в промпте кавычки")
    if re.search(r"[А-Яа-яЁё]", p):
        warn.append("в промпте русские буквы")
    core = re.sub(r"[¡¿!?.,…()/]", " ", es).split()
    for w in core:
        if len(w) >= 5 and w.lower() not in SAME_AS_ENGLISH and re.search(rf"\b{re.escape(w)}\b", p, re.I):
            warn.append(f"в промпте есть само слово «{w}»")
    return warn


def main():
    only_check = "--check" in sys.argv
    words = lessons_words()
    data, problems = load_source()
    missing, total, ready, warns = [], 0, 0, []
    known = {(n, e["es"]) for n, lst in words.items() for _, e in lst}
    for n, block in data.items():
        for es in block:
            if (n, es) not in known:
                problems.append(f"урок {n}: слова «{es}» нет в words.json")
    prompts, hints = {"_style": STYLE}, {}
    for n, lst in words.items():
        for _, e in lst:
            total += 1
            src, v = find(data, n, e["es"])
            if not v:
                missing.append((n, e["es"]))
                continue
            ready += 1
            if src == n:
                for w in check_prompt(e["es"], v["p"]):
                    warns.append(f"урок {n} «{e['es']}»: {w}")
                prompts.setdefault(str(n), {})[e["es"]] = v["p"]
            hints.setdefault(str(n), {})[e["es"]] = {"sound": v["s"], "key": v["k"], "hint": v["h"]}
    keys = {}
    for n, block in data.items():
        for es, v in block.items():
            keys.setdefault(v["k"].lower(), []).append(f"{es} (урок {n})")
    dup = {k: v for k, v in keys.items() if len(v) > 1}

    print(f"готово слов: {ready} из {total}")
    by_lesson = {}
    for n, es in missing:
        by_lesson.setdefault(n, []).append(es)
    for n, lst in by_lesson.items():
        print(f"  урок {n}: не хватает {len(lst)}: {', '.join(lst)}")
    for p in problems:
        print("ОШИБКА:", p)
    for w in warns:
        print("замечание:", w)
    for k, v in dup.items():
        print(f"одинаковый ключ «{k}»: {'; '.join(v)}")
    if only_check or problems:
        return 1 if problems else 0

    OUT_PROMPTS.write_text(json.dumps(prompts, ensure_ascii=False, indent=2) + "\n", "utf-8")
    OUT_HINTS.write_text(json.dumps(hints, ensure_ascii=False, indent=2) + "\n", "utf-8")
    SHEETS.mkdir(parents=True, exist_ok=True)
    for n, lst in words.items():
        lines = [f"# Урок {n}: ассоциации и промпты", ""]
        label = None
        for group, e in lst:
            src, v = find(data, n, e["es"])
            if group != label:
                label = group
                lines += [f"## {group}", ""]
            lines.append(f"### {e['es']} — {e.get('ru', '')}")
            if not v:
                lines += ["", "*ещё не готово*", ""]
                continue
            lines += [
                "",
                f"- **Звучит:** {v['s']}",
                f"- **Ключ:** {v['k']}",
                f"- **Подсказка:** {v['h']}",
                f"- **Промпт:** {v['p']}",
            ]
            if src != n:
                lines.append(f"- Картинка та же, что в уроке {src}.")
            lines.append("")
        (SHEETS / f"Урок {n:02d}.md").write_text("\n".join(lines), "utf-8")
    print(f"записано: {OUT_PROMPTS.name}, {OUT_HINTS.name}, листы в {SHEETS.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
