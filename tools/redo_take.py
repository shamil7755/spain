"""Ставит принятые картинки переделки: новую подсказку из redo-файла, затем flow_cards.py take.

python tools/redo_take.py <проект> <map.json> <папка в «Загрузках»> <номера через запятую>
map.json выдаёт tools/redo_match.py; номера — поле i принятых картинок. Если у записи в
tools/image-prompts-redo.json есть hint, он сначала заменяет подсказку в tools/image-hints.json
(во всех уроках, где у слова была та же подсказка), и take переносит её в words.json.
После этого запустить tools/redo_apply.py.
"""
import json
import subprocess
import sys
from pathlib import Path

for s in (sys.stdout, sys.stderr):
    s.reconfigure(encoding="utf-8", errors="replace")

root, map_path, folder = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
keep = {int(x) for x in sys.argv[4].split(",")}
items = [it for it in json.loads(map_path.read_text("utf-8")) if it["i"] in keep]
bad = sorted(keep - {it["i"] for it in items if it["how"] == "redo"})
if bad:
    sys.exit(f"нет в map.json или промпт не из redo-файла: {bad}")

redo = json.loads((root / "tools" / "image-prompts-redo.json").read_text("utf-8"))
hints_path = root / "tools" / "image-hints.json"
hints = json.loads(hints_path.read_text("utf-8"))
changed = []
for it in items:
    lesson, es = str(it["lesson"]), it["es"]
    new = redo[lesson][es].get("hint")
    old = hints.get(lesson, {}).get(es, {}).get("hint")
    if not new or new == old:
        continue
    if old is None:
        hints.setdefault(lesson, {}).setdefault(es, {})["hint"] = new
    for words in hints.values():
        if old is not None and es in words and words[es].get("hint") == old:
            words[es]["hint"] = new
    changed.append(f"{lesson}/{es}")
if changed:
    hints_path.write_text(json.dumps(hints, ensure_ascii=False, indent=2) + "\n", "utf-8")
    print("новые подсказки:", ", ".join(changed))

ok = 0
for it in items:
    r = subprocess.run([sys.executable, "tools/flow_cards.py", "take", str(it["lesson"]), it["es"],
                        f'{folder}/{it["file"]}'], cwd=root, capture_output=True, text=True, encoding="utf-8")
    lines = (r.stdout + r.stderr).strip().splitlines()
    print(f'{it["i"]:2d} L{it["lesson"]} {it["es"]}: {lines[-1] if lines else "?"}')
    ok += r.returncode == 0
print(f"поставлено {ok} из {len(items)}")
