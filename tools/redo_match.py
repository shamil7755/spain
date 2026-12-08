"""Сопоставляет картинки из Flow с промптами переделки (tools/image-prompts-redo.json).

python tools/redo_match.py <проект> <prompts.json из Flow> <выход map.json> [префикс файлов]
prompts.json — список {"i", "prompt"}, его выгружает скрипт в браузере вместе с картинками <префикс>NN.jpg.
Сначала ищется точное совпадение со сценой из redo-файла, потом со старой сценой
из image-prompts.json (это не переделка), иначе ближайшая redo-сцена с оценкой.
"""
import difflib
import json
import re
import sys
from pathlib import Path

for s in (sys.stdout, sys.stderr):
    s.reconfigure(encoding="utf-8", errors="replace")

root, meta_path, out_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
prefix = sys.argv[4] if len(sys.argv) > 4 else "rdtmp_"
meta = json.loads(meta_path.read_text("utf-8"))
prompts = json.loads((root / "tools" / "image-prompts.json").read_text("utf-8"))
redo = json.loads((root / "tools" / "image-prompts-redo.json").read_text("utf-8"))
style = prompts["_style"]

redo_sc, old_sc = {}, {}
for lesson, words in redo.items():
    if not lesson.startswith("_"):
        for es, e in words.items():
            redo_sc[(int(lesson), es)] = e["scene"]
for lesson, words in prompts.items():
    if not lesson.startswith("_"):
        for es, scene in words.items():
            old_sc[(int(lesson), es)] = scene

LABEL = re.compile(r"^\s*(\d+)\.\s*([^\n]+?)\s*\n")


def norm(s):
    s = LABEL.sub("", s or "", count=1)
    return " ".join(s.replace(style, "").replace("keyboard_return", "").split()).strip().rstrip(".")


def label(s):
    m = LABEL.match(s or "")
    return f"{m.group(1)}. {m.group(2)}" if m else "—"


res, used = [], {}
for m in meta:
    p = norm(m["prompt"])
    exact = [k for k, sc in redo_sc.items() if norm(sc) == p]
    if exact:
        key, how = exact[0], "redo"
    else:
        old = [k for k, sc in old_sc.items() if norm(sc) == p]
        if old:
            key, how = old[0], "старый промпт"
        elif not p:
            key, how = None, "нет промпта"
        else:
            key = max(redo_sc, key=lambda k: difflib.SequenceMatcher(None, norm(redo_sc[k]), p).ratio())
            how = f"похоже на redo {difflib.SequenceMatcher(None, norm(redo_sc[key]), p).ratio():.3f}"
    if how == "redo":
        used.setdefault(key, []).append(m["i"])
    res.append({"i": m["i"], "file": f'{prefix}{m["i"]:02d}.jpg', "lesson": key[0] if key else None,
                "es": key[1] if key else None, "how": how, "label": label(m["prompt"])})

out_path.write_text(json.dumps(res, ensure_ascii=False, indent=1), "utf-8")
for r in res:
    print(f'{r["i"]:2d} {r["file"]}  L{r["lesson"]} {r["es"]!s:<22s} {r["label"]:<26s} {r["how"]}')
print()
print("дубли:", {f"{k[0]}/{k[1]}": v for k, v in used.items() if len(v) > 1})
order = sorted(redo_sc, key=lambda k: (redo[str(k[0])][k[1]]["severity"] != "redo", k[0], redo[str(k[0])][k[1]]["num"]))
print("сделано:", len(used), "из", len(redo_sc))
print("не сделано:", ", ".join(f"{k[0]}/{redo[str(k[0])][k[1]]['num']} {k[1]}" for k in order if k not in used))
