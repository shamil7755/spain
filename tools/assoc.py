"""Девять вариантов картинки на слово: 3 ассоциации × 3 уровня силы.

Исходники лежат в tools/assoc/LNN-MM.txt (NN — урок, MM — порядковый номер файла), по несколько слов
в файле. Их пишет тот, кто придумывает ассоциации, по ТЗ «КАК ПРИДУМЫВАТЬ АССОЦИАЦИИ И ПРОМПТЫ.md».
Скрипт проверяет исходники и собирает из них:

  design/associations/lesson-NN.json   все варианты урока. Формат тот же, что у design/association-test-prompts.json,
                                       поэтому годится для python tools/gen_images.py --test
  design/associations/Урок NN.md       лист для чтения: все ассоциации урока по-русски
  design/associations/ПРОГРЕСС.md      сколько готово и с какого слова продолжать

Запуск из корня проекта:
  python tools/assoc.py build            проверить и собрать (замечания — по последнему файлу; --all — по всем)
  python tools/assoc.py next 5           следующие 5 слов без вариантов: перевод, звучание, готовая карточка
  python tools/assoc.py show trabajar    готовые ассоциации слова (нужно для форм и фраз)
  python tools/assoc.py free комод сыр   занят ли ключ другим словом

Формат исходника (одно слово):

  @ usar
  best 1
  A1 гусар :: гусар орудует саблей вместо всех инструментов :: «(г)усар» → усАр
  A2 ключ :: название ассоциации :: на чём держится созвучие
  A3 ключ :: название ассоциации :: на чём держится созвучие
  1.2 English scene, one line, 40-80 words.
  = То же по-русски, одна-две фразы.
  1.3 ...
  = ...
  2.1 ...   (и так до 3.3)

Первая цифра номера — ассоциация, вторая — сила: 1 обычный, 2 усиленный, 3 максимальный.
Ассоциация 1 — та, что уже стоит на карточке. Вариант 1.1 писать не нужно: английский текст берётся
из tools/image-prompts.json (это готовая картинка слова), русский — из первой фразы подсказки.
Если русское описание 1.1 нужно своё: строка «1.1 -» и под ней «= описание».
Строка «same слово, слово» перечисляет слова, с которыми ключи совпадают нарочно (серии и формы).
Строки, которые начинаются с #, и пустые строки пропускаются.
"""
import argparse
import glob
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "tools" / "assoc"
OUT = ROOT / "design" / "associations"
OLD_TEST = ROOT / "design" / "association-test-prompts.json"
HINTS = ROOT / "tools" / "image-hints.json"
PROMPTS = ROOT / "tools" / "image-prompts.json"

STYLE = (
    "Vivid cartoon illustration in the style of a modern animated film, expressive exaggerated "
    "characters, bold clean shapes, rich saturated colors, cinematic lighting, one clear focal point, "
    "main subject centered. Landscape image, aspect ratio 4:3. No text, no letters, no numbers, "
    "no captions, no speech bubbles, no watermark."
)
VARIANTS = [f"{a}.{s}" for a in (1, 2, 3) for s in (1, 2, 3)]
LEVEL = {"1": "обычный", "2": "усиленный", "3": "максимальный"}
MIN_WORDS, MAX_WORDS = 40, 80
SAME_AS_ENGLISH = set("doctor hotel hospital director".split())
# Ключи 13 слов из первой пробы (design/association-test-prompts.json): там поля _key не было.
OLD_KEYS = {
    "tomar": ["Том и томаты", "томат", "томагавк"],
    "hablar": ["облаял", "облако", "облава"],
    "trabajar": ["раб пахал", "трах-бабах", "краб пахал"],
    "descansar": ["десантник", "диско-шар", "где стакан, сэр"],
    "cantar": ["Кант", "кентавр", "кантри"],
    "bailar": ["балет", "байкер", "бойлер"],
    "ayudar": ["ай, удар", "Айболит", "злодей в чёрном шлеме"],
    "llamar": ["лама", "яма", "я — мэр"],
    "estudiar": ["студент", "студень", "стадион"],
    "llegar": ["Баба-Яга", "ягуар", "егерь"],
    "terminar": ["Терминатор", "терминал", "термиты"],
    "buscar": ["бусы", "буксир", "автобус"],
    "pasear": ["пасечник", "пастух", "пассажир"],
}


def load(path: Path):
    return json.loads(path.read_text("utf-8"))


def lessons_words():
    """{урок: [(группа, запись words.json)]} в порядке уроков."""
    out = {}
    for f in sorted(glob.glob(str(ROOT / "src/section1/lessons/lesson-*/words.json"))):
        d = load(Path(f))
        out[int(d["lessonNumber"])] = [(g.get("label", ""), e) for g in d.get("groups", []) for e in g.get("entries", [])]
    return out


def first_sentence(hint: str) -> str:
    m = re.match(r"(.+?[.!?])(?=\s+[А-ЯЁA-Z¡¿«]|$)", hint.strip(), re.S)
    return (m.group(1) if m else hint).strip()


def norm_key(k: str) -> str:
    k = re.sub(r"[«»\"'!?.,:;()\-–—]", " ", k.lower().replace("ё", "е"))
    return " ".join(k.split())


def parse_sources():
    """Исходники → {(урок, слово): блок}, список ошибок, имена файлов по порядку."""
    words, problems, files = {}, [], []
    for f in sorted(SRC.glob("L*.txt")):
        m = re.fullmatch(r"L(\d\d)-(\d+)", f.stem)
        if not m:
            problems.append(f"{f.name}: имя файла должно быть LNN-MM.txt")
            continue
        files.append(f.name)
        lesson, cur, last = int(m.group(1)), None, None
        for i, raw in enumerate(f.read_text("utf-8").splitlines(), 1):
            line = raw.strip()
            where = f"{f.name}:{i}"
            if not line or line.startswith("#"):
                continue
            if line.startswith("@"):
                es = line[1:].strip()
                cur = {"es": es, "lesson": lesson, "file": f.name, "line": i, "A": {}, "en": {}, "ru": {},
                       "best": None, "same": []}
                if (lesson, es) in words:
                    problems.append(f"{where}: слово «{es}» уже есть в {words[(lesson, es)]['file']}")
                words[(lesson, es)] = cur
                last = None
                continue
            if cur is None:
                problems.append(f"{where}: строка до первого слова (@ слово)")
                continue
            m = re.fullmatch(r"best\s+([123])", line)
            if m:
                cur["best"] = int(m.group(1))
                continue
            m = re.fullmatch(r"same\s+(.+)", line)
            if m:
                cur["same"] += [x.strip() for x in m.group(1).split(",") if x.strip()]
                continue
            m = re.fullmatch(r"A([123])\s+(.*)", line)
            if m:
                parts = [x.strip() for x in m.group(2).split("::")]
                if len(parts) != 3 or not all(parts):
                    problems.append(f"{where}: в строке A{m.group(1)} нужно «ключ :: название :: созвучие»")
                else:
                    cur["A"][int(m.group(1))] = parts
                continue
            m = re.fullmatch(r"([123]\.[123])\s+(.*)", line)
            if m:
                last = m.group(1)
                if last in cur["en"] or (last in cur["ru"] and m.group(2).strip() != "-"):
                    problems.append(f"{where}: вариант {last} у «{cur['es']}» записан дважды")
                if m.group(2).strip() != "-":
                    cur["en"][last] = m.group(2).strip()
                continue
            if line.startswith("="):
                if last is None:
                    problems.append(f"{where}: строка «=» без варианта над ней")
                else:
                    cur["ru"][last] = line[1:].strip()
                continue
            problems.append(f"{where}: непонятная строка: {line[:60]}")
    return words, problems, files


def check_en(es: str, text: str) -> list[str]:
    warn = []
    count = len(text.split())
    if not MIN_WORDS <= count <= MAX_WORDS:
        warn.append(f"длина {count} слов (нужно {MIN_WORDS}-{MAX_WORDS})")
    if re.search(r"[\"«»“”]", text):
        warn.append("кавычки")
    if re.search(r"[А-Яа-яЁё]", text):
        warn.append("русские буквы")
    if re.search(r"\d", text):
        warn.append("цифры")
    for w in re.sub(r"[¡¿!?.,…()/]", " ", es).split():
        if len(w) >= 5 and w.lower() not in SAME_AS_ENGLISH and re.search(rf"\b{re.escape(w)}\b", text, re.I):
            warn.append(f"само слово «{w}»")
    return warn


class Data:
    def __init__(self):
        self.lessons = lessons_words()
        self.hints = load(HINTS)
        self.prompts = load(PROMPTS)
        self.old = {w: b for w, b in load(OLD_TEST).items() if not w.startswith("_")}
        self.src, self.problems, self.files = parse_sources()
        self.ru = {(n, e["es"]): e.get("ru", "") for n, lst in self.lessons.items() for _, e in lst}
        # «Своё» слово урока — то, у которого в этом уроке своя картинка; остальные повторяют прежний урок.
        self.own = [(n, e["es"]) for n, lst in self.lessons.items() for _, e in lst
                    if e["es"] in self.prompts.get(str(n), {})]

    def first_lesson(self, n: int, es: str) -> int:
        """Урок, где лежат варианты слова: свой или более ранний."""
        if (n, es) in self.own:
            return n
        return next((m for m, w in self.own if w == es), n)

    def is_old(self, n: int, es: str) -> bool:
        return n == 1 and es in self.old

    def done(self, n: int, es: str) -> bool:
        return self.is_old(n, es) or (n, es) in self.src

    def block(self, n: int, es: str):
        """Готовый блок слова в формате пробы и список замечаний."""
        title = f"{es} — {self.ru.get((n, es), '')}"
        if self.is_old(n, es):
            b = dict(self.old[es])
            out = {"_title": b.get("_title", title), "_sound": b.get("_sound", ""), "_best": b.get("_best", 1),
                   "_key": OLD_KEYS[es], "_assoc": b["_assoc"], "_why": b["_why"]}
            out.update({v: b[v] for v in VARIANTS})
            out["_ru"] = {v: b["_ru"][v] for v in VARIANTS}
            return out, []
        s = self.src[(n, es)]
        warn = []
        hint = self.hints.get(str(n), {}).get(es, {})
        en, ru = dict(s["en"]), dict(s["ru"])
        if "1.1" not in en:
            en["1.1"] = self.prompts.get(str(n), {}).get(es, "")
        if "1.1" not in ru:
            ru["1.1"] = first_sentence(hint.get("hint", ""))
        if s["best"] is None:
            warn.append("нет строки best")
        for i in (1, 2, 3):
            if i not in s["A"]:
                warn.append(f"нет строки A{i}")
        for v in VARIANTS:
            if not en.get(v):
                warn.append(f"{v}: нет английского текста")
            elif v != "1.1" or "1.1" in s["en"]:
                warn += [f"{v}: {w}" for w in check_en(es, en[v])]
            if not ru.get(v):
                warn.append(f"{v}: нет русского описания")
            elif not re.search(r"[А-Яа-яЁё]", ru[v]) or len(ru[v].split()) < 6:
                warn.append(f"{v}: русское описание слишком короткое")
        texts = [en.get(v, "") for v in VARIANTS]
        if len(set(texts)) < len(texts):
            warn.append("два варианта с одинаковым английским текстом")
        a = [s["A"].get(i, ["", "", ""]) for i in (1, 2, 3)]
        out = {"_title": title, "_sound": hint.get("sound", ""), "_best": s["best"] or 1,
               "_key": [x[0] for x in a], "_assoc": [x[1] for x in a], "_why": [x[2] for x in a]}
        out.update({v: en.get(v, "") for v in VARIANTS})
        out["_ru"] = {v: ru.get(v, "") for v in VARIANTS}
        return out, warn

    def key_registry(self):
        """{ключ: [(урок, слово, номер ассоциации)]} по всем готовым словам."""
        reg = {}
        for n, es in self.own:
            if not self.done(n, es):
                continue
            keys = OLD_KEYS[es] if self.is_old(n, es) else [self.src[(n, es)]["A"].get(i, [""])[0] for i in (1, 2, 3)]
            for i, k in enumerate(keys, 1):
                if norm_key(k):
                    reg.setdefault(norm_key(k), []).append((n, es, i))
        return reg

    def key_clashes(self, n: int, es: str, reg) -> list[str]:
        """С какими словами совпадают ключи слова (кроме перечисленных в строке same)."""
        s = self.src.get((n, es))
        if not s:
            return []
        allowed = set(s["same"]) | {es}
        out = []
        for i in (1, 2, 3):
            k = norm_key(s["A"].get(i, [""])[0])
            if not k:
                continue
            for m, other, j in reg.get(k, []):
                if other not in allowed and es not in self.src.get((m, other), {}).get("same", []):
                    out.append(f"ключ {i} «{k}» уже у слова «{other}» (урок {m}, ассоциация {j})")
            if i == 1:
                continue
            for m, other in self.own:  # основные ключи слов, до которых очередь ещё не дошла
                if other in allowed or self.done(m, other):
                    continue
                main = norm_key(self.hints.get(str(m), {}).get(other, {}).get("key", ""))
                if len(k) >= 4 and re.search(rf"(?<![а-я]){re.escape(k)}(?![а-я])", main):
                    out.append(f"ключ {i} «{k}» занят карточкой «{other}» (урок {m}: {main})")
        return out


def cmd_build(args) -> int:
    d = Data()
    known = set(d.own)
    for (n, es), s in d.src.items():
        if (n, es) not in known:
            d.problems.append(f"{s['file']}:{s['line']}: слова «{es}» нет среди своих слов урока {n} "
                              "(проверьте написание или это повтор из прежнего урока)")
        elif d.is_old(n, es):
            d.problems.append(f"{s['file']}:{s['line']}: «{es}» уже есть в первой пробе (13 слов), второй раз не нужен")
    for p in d.problems:
        print("ОШИБКА:", p)
    if d.problems:
        return 1

    reg = d.key_registry()
    watch = set(d.files if args.all else d.files[-args.last:])
    OUT.mkdir(parents=True, exist_ok=True)
    total_done = total = warned = 0
    progress = []
    for n, lst in d.lessons.items():
        blocks, lines, short = {}, [], []
        own_here = [(g, e) for g, e in lst if (n, e["es"]) in known]
        ready = 0
        for group, e in lst:
            es = e["es"]
            if (n, es) not in known:
                src_n = d.first_lesson(n, es)
                lines += ["", "---", "", f"## {es} — {e.get('ru', '')}", "",
                          f"Те же варианты, что в уроке {src_n}: слово повторяется.", ""]
                continue
            total += 1
            if not d.done(n, es):
                continue
            ready += 1
            total_done += 1
            b, warn = d.block(n, es)
            warn += d.key_clashes(n, es, reg)
            if warn and (n, es) in d.src and d.src[(n, es)]["file"] in watch:
                warned += len(warn)
                for w in warn:
                    print(f"замечание: урок {n} «{es}»: {w}")
            blocks[es] = b
            star = lambda i: " ★" if b["_best"] == i else ""  # noqa: E731
            short.append(f"| {b['_title']} | {b['_sound']} | "
                         + " | ".join(f"{a}{star(i)}" for i, a in enumerate(b["_assoc"], 1)) + " |")
            lines += ["", "---", "", f"## {b['_title']}", "", f"Звучит: «{b['_sound']}».", ""]
            for i in (1, 2, 3):
                lines += [f"### Ассоциация {i}: {b['_assoc'][i - 1]}{star(i)}", "",
                          f"Ключ: **{b['_key'][i - 1]}**. Созвучие: {b['_why'][i - 1]}", ""]
                lines += [f"- **{i}.{lv}, {LEVEL[str(lv)]}.** {b['_ru'][f'{i}.{lv}']}" for lv in (1, 2, 3)]
                lines.append("")
        todo = [e["es"] for _, e in own_here if not d.done(n, e["es"])]
        progress.append((n, ready, len(own_here), todo))
        if not blocks:
            continue
        head = {
            "_comment": f"Урок {n}: 3 ассоциации x 3 уровня силы на каждое слово. Номер: ассоциация.уровень "
                        "(1 обычный, 2 усиленный, 3 максимальный). В блоке слова: номер -> сцена на английском, "
                        "_ru -> то же по-русски, _key -> ключ, _assoc -> название ассоциации, _why -> созвучие, "
                        "_best -> самая удачная ассоциация. Файл собирает python tools/assoc.py build из tools/assoc/, "
                        "руками его не править. Картинки: python tools/gen_images.py --test этот_файл.",
            "_title": f"Урок {n}: 9 вариантов на слово (3 ассоциации × 3 уровня силы)",
            "_sheet": f"Промпты - урок {n:02d}.md",
            "_style": STYLE,
        }
        (OUT / f"lesson-{n:02d}.json").write_text(
            json.dumps({**head, **blocks}, ensure_ascii=False, indent=1) + "\n", "utf-8")
        state = "все слова готовы" if not todo else f"готово {ready} из {len(own_here)}, дальше «{todo[0]}»"
        md = [f"# Урок {n}: 9 вариантов на слово", "",
              f"Своих слов в уроке: {len(own_here)}, {state}. У каждого слова 3 ассоциации, у каждой 3 уровня силы.", "",
              "## Как читать номера", "",
              "Первая цифра — ассоциация (1, 2 или 3), вторая — сила:", "",
              "- **1, обычный:** понятная, немного нелепая, спокойная сцена.",
              "- **2, усиленный:** преувеличены размеры, количество и сила действия.",
              "- **3, максимальный:** ключ огромный или заполняет весь кадр, эмоции на пределе, вокруг хаос.", "",
              "Ассоциация 1 — та, что уже стоит на карточке: вариант 1.1 и есть нынешняя картинка слова. "
              "★ отмечена ассоциация, которая кажется самой удачной. В строке «Звучит» большая буква показывает ударение.", "",
              f"Английские промпты для генератора лежат в `design/associations/lesson-{n:02d}.json`. "
              "Этот лист собирает `python tools/assoc.py build`, править нужно исходники в `tools/assoc/`.", "",
              "## Все ассоциации коротко", "",
              "| Слово | Звучит | Ассоциация 1 | Ассоциация 2 | Ассоциация 3 |", "|---|---|---|---|---|", *short]
        (OUT / f"Урок {n:02d}.md").write_text("\n".join(md + lines) + "\n", "utf-8")

    nxt = next(((n, t[0]) for n, _, _, t in progress if t), None)
    pm = ["# Девять вариантов на слово: что готово", "",
          f"Готово слов: **{total_done} из {total}** (вариантов: {total_done * 9} из {total * 9}).",
          (f"Продолжать с урока {nxt[0]}, слово «{nxt[1]}»." if nxt else "Все слова готовы."), "",
          "| Урок | Готово | Всего своих слов | Осталось |", "|---|---|---|---|"]
    pm += [f"| {n} | {r} | {t} | {len(todo)} |" for n, r, t, todo in progress]
    pm += ["", "«Свои слова» — слова, у которых в этом уроке своя картинка. Слово, которое повторяется "
           "в следующих уроках, считается один раз, в первом уроке.", "",
           "Как продолжать: `python tools/assoc.py next 5` показывает следующие слова, варианты дописываются "
           "в новый файл `tools/assoc/LNN-MM.txt`, затем `python tools/assoc.py build`. Формат описан в начале `tools/assoc.py`.", ""]
    (OUT / "ПРОГРЕСС.md").write_text("\n".join(pm), "utf-8")
    print(f"готово слов: {total_done} из {total}; замечаний по {'всем файлам' if args.all else 'последнему файлу'}: {warned}")
    return 0


def cmd_next(args) -> int:
    d = Data()
    todo = [(n, es) for n, es in d.own if not d.done(n, es)]
    print(f"осталось слов: {len(todo)} из {len(d.own)}")
    groups = {(n, e["es"]): g for n, lst in d.lessons.items() for g, e in lst}
    for n, es in todo[: args.count]:
        h = d.hints.get(str(n), {}).get(es, {})
        print(f"\n@ {es}\n  урок {n} · {groups[(n, es)]} · перевод: {d.ru[(n, es)]} · звучит: {h.get('sound', '?')}"
              f"\n  ключ карточки: {h.get('key', '?')}"
              f"\n  подсказка: {h.get('hint', '')}"
              f"\n  1.1 EN: {d.prompts.get(str(n), {}).get(es, '')}"
              f"\n  1.1 RU: {first_sentence(h.get('hint', ''))}")
    return 0


def cmd_show(args) -> int:
    d = Data()
    for word in args.words:
        found = [(n, es) for n, es in d.own if es == word and d.done(n, es)]
        if not found:
            print(f"«{word}»: вариантов ещё нет")
        for n, es in found:
            b, _ = d.block(n, es)
            print(f"\n{b['_title']} (урок {n}) · звучит {b['_sound']} · лучшая {b['_best']}")
            for i in (1, 2, 3):
                print(f"  A{i} {b['_key'][i - 1]} :: {b['_assoc'][i - 1]} :: {b['_why'][i - 1]}")
                levels = (1, 2, 3) if args.full else (1,)
                for lv in levels:
                    print(f"     {i}.{lv} {b[f'{i}.{lv}']}")
    return 0


def cmd_free(args) -> int:
    d = Data()
    reg = d.key_registry()
    for raw in args.keys:
        k = norm_key(raw)
        hits = [f"{es} (урок {n}, ассоциация {i})" for n, es, i in reg.get(k, [])]
        for n, es in d.own:
            main = norm_key(d.hints.get(str(n), {}).get(es, {}).get("key", ""))
            if not d.done(n, es) and re.search(rf"(?<![а-я]){re.escape(k)}", main):
                hits.append(f"{es} (урок {n}, карточка: {main})")
        near = sorted({x for x in reg if x != k and len(k) >= 4 and (x.startswith(k[:5]) or k.startswith(x[:5]))})
        print(f"«{raw}»: " + ("; ".join(hits) if hits else "свободен") + (f" · похожие: {', '.join(near)}" if near else ""))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="9 вариантов картинки на слово: проверка и сборка")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--all", action="store_true", help="замечания по всем файлам, а не по последним")
    b.add_argument("--last", type=int, default=1, help="по скольким последним файлам показывать замечания")
    n = sub.add_parser("next")
    n.add_argument("count", type=int, nargs="?", default=5)
    s = sub.add_parser("show")
    s.add_argument("words", nargs="+")
    s.add_argument("--full", action="store_true", help="все три уровня, а не только обычный")
    f = sub.add_parser("free")
    f.add_argument("keys", nargs="+")
    args = ap.parse_args()
    return {"build": cmd_build, "next": cmd_next, "show": cmd_show, "free": cmd_free}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
