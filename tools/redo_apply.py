"""После раскладки переделок: обновляет image-prompts.json, redo-файл и design/flow-manual/Переделка.md.

python tools/redo_apply.py <проект> <apply.json>   (запускать после flow_cards.py take)
apply.json: {"date": "ГГГГ-ММ-ДД",
             "accepted": ["урок/слово", ...],               установлены, вопрос закрыт
             "interim": {"урок/слово": "что не так", ...},  установлены, но промпт ещё уточнить
             "rejected": {"урок/слово": "что не так", ...}, не установлены, промпт уточнить
             "rewrite": {"урок/слово": {"scene": "...", "hint": "..."}}}  новый промпт для следующей
                                                            попытки; hint — подсказка к будущей картинке
Сцена установленной картинки переносится в image-prompts.json, принятые удаляются из redo-файла,
у остальных в redo-файле копится история попыток (attempts). Новую подсказку из redo-файла
ставит tools/redo_take.py вместе с картинкой.
"""
import json
import sys
from pathlib import Path

for s in (sys.stdout, sys.stderr):
    s.reconfigure(encoding="utf-8", errors="replace")

ROOT, APPLY = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(ROOT / "tools"))
import gen_images as g  # noqa: E402

P_PATH = ROOT / "tools" / "image-prompts.json"
R_PATH = ROOT / "tools" / "image-prompts-redo.json"
MD_PATH = ROOT / "design" / "flow-manual" / "Переделка.md"
prompts = json.loads(P_PATH.read_text("utf-8"))
redo = json.loads(R_PATH.read_text("utf-8"))
ap = json.loads(APPLY.read_text("utf-8"))
date = ap["date"]


def split(key):
    lesson, es = key.split("/", 1)
    if es not in redo.get(lesson, {}):
        sys.exit(f"в redo-файле нет {key}")
    return lesson, es


for key in ap.get("accepted", []) + list(ap.get("interim", {})):
    lesson, es = split(key)
    if es not in prompts.get(lesson, {}):
        sys.exit(f"в image-prompts.json нет {key}")
    prompts[lesson][es] = redo[lesson][es]["scene"]
for key, note in ap.get("interim", {}).items():
    lesson, es = split(key)
    redo[lesson][es].setdefault("attempts", []).append({"date": date, "installed": True, "result": note})
for key, note in ap.get("rejected", {}).items():
    lesson, es = split(key)
    redo[lesson][es].setdefault("attempts", []).append({"date": date, "installed": False, "result": note})
for key in ap.get("accepted", []):
    if key in ap.get("rewrite", {}):
        sys.exit(f"{key}: принят, переписывать нечего")
    lesson, es = split(key)
    del redo[lesson][es]
    if not redo[lesson]:
        del redo[lesson]
for key, new in ap.get("rewrite", {}).items():
    lesson, es = split(key)
    redo[lesson][es]["scene"] = new["scene"]
    if new.get("hint"):
        redo[lesson][es]["hint"] = new["hint"]

P_PATH.write_text(json.dumps(prompts, ensure_ascii=False, indent=2) + "\n", "utf-8")
R_PATH.write_text(json.dumps(redo, ensure_ascii=False, indent=1) + "\n", "utf-8")

# Переделка.md заново из того, что осталось в redo-файле.
style = prompts["_style"]
items = [(int(lesson), es, e) for lesson, words in redo.items() if not lesson.startswith("_")
         for es, e in words.items()]
items.sort(key=lambda t: (t[2]["severity"] != "redo", t[0], t[2]["num"]))
md = ["# Переделка картинок после пересмотра", "",
      "Осталось переделать. Промпт в блоке исправленный: проблемная часть описана подробнее. "
      "Первая строка блока «номер. слово» — номер слова в уроке. Готовые картинки отсюда убираются.", ""]
for sev, title in (("redo", "Стоит переделать"), ("minor", "Мелочи, по желанию")):
    part = [t for t in items if t[2]["severity"] == sev]
    if not part:
        continue
    md += [f"## {title} ({len(part)})", ""]
    lesson_now = None
    for lesson, es, e in part:
        if lesson != lesson_now:
            lesson_now = lesson
            md += [f"### Урок {lesson}", ""]
        md += [f"**{e['num']}. {es}.** Что было не так: {e['problem']}", ""]
        for a in e.get("attempts", []):
            state = "стоит временно" if a["installed"] else "не взята"
            md += [f"Попытка {a['date']} ({state}): {a['result']}", ""]
        md += ["```", f"{e['num']}. {es}", g.full_prompt(e["scene"], style), "```", ""]
MD_PATH.write_text("\n".join(md), "utf-8")

left = sum(1 for _ in items)
print("принято:", len(ap.get("accepted", [])), "| временно:", len(ap.get("interim", {})),
      "| не взято:", len(ap.get("rejected", {})), "| переписано:", len(ap.get("rewrite", {})),
      "| осталось в redo-файле:", left)
