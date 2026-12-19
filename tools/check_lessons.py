"""Проверка теории и практики уроков: схема, ответы, ловушки, повторы.

    python -I -X utf8 tools/check_lessons.py            # все уроки
    python -I -X utf8 tools/check_lessons.py 2 3        # только уроки 2 и 3
    python -I -X utf8 tools/check_lessons.py 2 --stats  # ещё и сводка по фразам

Ошибки (ERR) нужно исправить, предупреждения (warn) — посмотреть глазами.
Файлы: src/section1/lessons/lesson-XX/theory.json и practice.json (phrases — 100 основных фраз,
more — остальные, их строит tools/practice_gen/lesson_XX.py).
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LESSONS = ROOT / "src" / "section1" / "lessons"

PERSONS = {
    "yo": (0, 0), "tú": (1, 1), "él": (2, 2), "ella": (2, 2), "usted": (2, 4),
    "nosotros": (3, 3), "nosotras": (3, 3), "vosotros": (4, 4), "vosotras": (4, 4),
    "ellos": (5, 5), "ellas": (5, 5), "ustedes": (5, 4),
}
CONFUSED = {0: [2, 1, 3], 1: [2, 4, 0], 2: [1, 5, 0], 3: [5, 4, 2], 4: [1, 3, 5], 5: [2, 4, 3]}
CONFUSED_POLITE = {"usted": [1, 4, 5], "ustedes": [4, 2, 1]}

BLOCK_TYPES = {"p", "rule", "note", "examples", "letters", "pairs", "conj", "endings", "pattern", "check", "drill", "summary", "sheet"}
CARD_KINDS = {"sounds", "stress", "table", "formulas", "pairs"}
TILE_ROLES = {"who", "neg", "verb", "q", "obj", "mark"}
KNOWN_PROPER = set(
    "María José Juan Pedro Ana Carlos Lucía Elena Pablo Marta Luis Sofía Miguel Carmen Antonio Laura Javier "
    "Isabel Manuel Teresa Diego Rosa Andrés Paula Jorge Clara Raúl Alicia Tomás Inés Sergio Pilar Óscar "
    "Madrid Barcelona Sevilla Valencia Málaga Granada Toledo España Rusia México Moscú Perú Cuba Argentina "
    "Colombia Chile Londres París Roma Europa América Tokio Lima Inglaterra Francia Italia Alemania Japón China".split()
)


class Report:
    def __init__(self, lesson: int):
        self.lesson = lesson
        self.errors: list[str] = []
        self.warns: list[str] = []

    def err(self, where: str, msg: str) -> None:
        self.errors.append(f"ERR  {where}: {msg}")

    def warn(self, where: str, msg: str) -> None:
        self.warns.append(f"warn {where}: {msg}")


def rich_ok(r: Report, where: str, text) -> None:
    if not isinstance(text, str):
        r.err(where, f"ожидался текст, а не {type(text).__name__}")
        return
    for mark in ("**", "==", "__"):
        if text.count(mark) % 2:
            r.err(where, f"непарная разметка {mark}: {text!r}")
    if "<" in text and ">" in text:
        r.warn(where, f"похоже на HTML (не разбирается): {text!r}")


def es_marks_ok(r: Report, where: str, text: str) -> None:
    plain = re.sub(r"\*\*|==|__", "", text)
    if "?" in plain and "¿" not in plain:
        r.err(where, f"вопрос без ¿: {text!r}")
    if "!" in plain and "¡" not in plain:
        r.err(where, f"восклицание без ¡: {text!r}")
    if "¿" in plain and "?" not in plain:
        r.err(where, f"¿ без ?: {text!r}")
    if "¡" in plain and "!" not in plain:
        r.err(where, f"¡ без !: {text!r}")


def need(r: Report, where: str, obj: dict, key: str, typ) -> bool:
    if key not in obj:
        r.err(where, f"нет поля {key!r}")
        return False
    if not isinstance(obj[key], typ):
        r.err(where, f"поле {key!r} — не {typ}")
        return False
    return True


def example_ok(r: Report, where: str, ex) -> None:
    if not isinstance(ex, dict) or "es" not in ex:
        r.err(where, "пример без es")
        return
    rich_ok(r, where, ex["es"])
    es_marks_ok(r, where, ex["es"])
    if "ru" in ex:
        rich_ok(r, where, ex["ru"])
    if "say" in ex and ex["say"] is not False and not isinstance(ex["say"], str):
        r.err(where, "say — текст или false")


def check_item_ok(r: Report, where: str, item: dict) -> None:
    kind = item.get("kind")
    if kind == "choice":
        if need(r, where, item, "q", str):
            rich_ok(r, where, item["q"])
        if need(r, where, item, "options", list) and need(r, where, item, "answer", int):
            if len(item["options"]) < 2:
                r.err(where, "меньше двух вариантов")
            if not 0 <= item["answer"] < len(item["options"]):
                r.err(where, f"answer {item['answer']} вне вариантов")
            if len(set(item["options"])) != len(item["options"]):
                r.err(where, f"повтор вариантов: {item['options']}")
    elif kind == "stress":
        if need(r, where, item, "word", str) and need(r, where, item, "answer", int):
            parts = item["word"].split("·")
            if len(parts) < 2:
                r.err(where, f"слово без слогов через «·»: {item['word']}")
            if not 0 <= item["answer"] < len(parts):
                r.err(where, f"answer вне слогов: {item['word']}")
    elif kind == "ending":
        need(r, where, item, "who", str)
        need(r, where, item, "stem", str)
        if need(r, where, item, "options", list) and need(r, where, item, "answer", int):
            if not 0 <= item["answer"] < len(item["options"]):
                r.err(where, "answer вне вариантов")
    elif kind == "gap":
        if need(r, where, item, "options", list) and need(r, where, item, "answer", int):
            if len(item["options"]) < 2:
                r.err(where, "меньше двух вариантов")
            if not 0 <= item["answer"] < len(item["options"]):
                r.err(where, f"answer {item['answer']} вне вариантов")
            if len(set(item["options"])) != len(item["options"]):
                r.err(where, f"повтор вариантов: {item['options']}")
        if not item.get("before") and not item.get("after"):
            r.warn(where, "пропуск без текста вокруг (before/after)")
        if "ru" in item:
            rich_ok(r, where, item["ru"])
    elif kind == "build":
        if need(r, where, item, "ru", str) and need(r, where, item, "answer", list):
            ans = item["answer"]
            if not ans:
                r.err(where, "пустой ответ")
            extra = item.get("extra", [])
            for w in extra:
                if w in ans:
                    r.err(where, f"ловушка {w!r} есть в ответе")
            for w in ans + extra:
                if re.search(r"[¿?¡!.]", w):
                    r.err(where, f"знак внутри плитки {w!r} (знаки ставит question/exclaim)")
            if item.get("question") and "?" not in item["ru"]:
                r.warn(where, f"вопрос, а ru без «?»: {item['ru']}")
    else:
        r.err(where, f"неизвестный вид задания {kind!r}")
        return
    if "explain" in item:
        rich_ok(r, where, item["explain"])
    if "say" in item:
        if not isinstance(item["say"], str):
            r.err(where, "say — текст")
        elif re.search(r"\*\*|==|__", item["say"]):
            r.err(where, f"разметка в say: {item['say']!r}")
        else:
            es_marks_ok(r, where, item["say"])


def confused(items: list[str], person: str) -> list[str]:
    form = PERSONS[person][0]
    right = items[form]
    order = CONFUSED_POLITE.get(person, CONFUSED[form]) + [0, 1, 2, 3, 4, 5]
    out: list[str] = []
    for i in order:
        it = items[i] if i < len(items) else ""
        if not it or it == right or it in out:
            continue
        out.append(it)
        if len(out) >= 2:
            break
    return out


def drill_ok(r: Report, where: str, b: dict) -> dict:
    info = {"verbs": 0, "ending": 0, "form": 0}
    persons: list[str] = []
    if need(r, where, b, "persons", list):
        for spec in b["persons"]:
            for p in str(spec).split("|"):
                if p not in PERSONS:
                    r.err(where, f"неизвестное лицо {p!r}")
                else:
                    persons.append(p)
    endings = b.get("endings")
    if endings is not None and (not isinstance(endings, list) or len(endings) != 6):
        r.err(where, "endings — 6 окончаний")
        endings = None
    if not need(r, where, b, "verbs", list):
        return info
    for v in b["verbs"]:
        vw = f"{where} {v.get('es', '?')}"
        info["verbs"] += 1
        if not (need(r, vw, v, "es", str) and need(r, vw, v, "ru", str) and need(r, vw, v, "forms", list) and need(r, vw, v, "ruForms", list)):
            continue
        if len(v["forms"]) != 6 or len(v["ruForms"]) != 6:
            r.err(vw, "forms и ruForms — по 6")
            continue
        for p in persons:
            f, rf = PERSONS[p]
            if not v["forms"][f]:
                r.err(vw, f"нет формы для {p}")
            if not v["ruForms"][rf]:
                r.err(vw, f"нет русской формы для {p}")
            if p in ("ella", "nosotras", "vosotras", "ellas") and "|" not in v["ruForms"][rf] and re.search(r"л$", v["ruForms"][rf]):
                r.warn(vw, f"прошедшее для {p} без женской формы: {v['ruForms'][rf]!r} (нужно «…л|…ла»)")
        stem = None
        if endings:
            stem_ok = True
            for p in persons:
                f = PERSONS[p][0]
                form, end = v["forms"][f], endings[f]
                if not form.endswith(end):
                    stem_ok = False
                    break
                s = form[: len(form) - len(end)]
                if stem is None:
                    stem = s
                elif stem != s:
                    stem_ok = False
                    break
            if not stem_ok:
                stem = None
        if stem is not None:
            info["ending"] += 1
        else:
            info["form"] += 1
            for p in persons:
                if len(confused(v["forms"], p)) < 2:
                    r.err(vw, f"для {p} не набрать двух неверных форм")
        if len(set(x for x in v["forms"] if x)) < len([x for x in v["forms"] if x]):
            dup = [x for x, n in Counter(x for x in v["forms"] if x).items() if n > 1]
            r.warn(vw, f"одинаковые формы у разных лиц: {dup}")
    return info


def tiles_ok(r: Report, where: str, tiles) -> None:
    if not isinstance(tiles, list) or not tiles:
        r.err(where, "пустая схема tiles")
        return
    for t in tiles:
        if not isinstance(t, dict) or not isinstance(t.get("t"), str):
            r.err(where, f"плитка без t: {t}")
        elif t.get("role", "verb") not in TILE_ROLES:
            r.err(where, f"неизвестная роль {t.get('role')!r}")


def card_ok(r: Report, where: str, c: dict) -> None:
    kind = c.get("kind")
    if kind not in CARD_KINDS:
        r.err(where, f"неизвестная карточка {kind!r}")
        return
    need(r, where, c, "icon", str)
    need(r, where, c, "title", str)
    if "note" in c:
        rich_ok(r, where, c["note"])
    if kind == "table":
        if need(r, where, c, "cols", list) and need(r, where, c, "rows", list):
            n = len(c["cols"])
            if not 1 <= n <= 3:
                r.err(where, "в таблице 1–3 столбца")
            for row in c["rows"]:
                if len(row) != n:
                    r.err(where, f"в строке {len(row)} ячеек, столбцов {n}")
                for cell in row:
                    for k in ("who", "ru", "form"):
                        if not isinstance(cell.get(k), str):
                            r.err(where, f"ячейка без {k}: {cell}")
                    rich_ok(r, where, cell.get("form", ""))
    elif kind == "formulas":
        if need(r, where, c, "rows", list):
            for row in c["rows"]:
                tiles_ok(r, where, row.get("tiles"))
                if not isinstance(row.get("ru"), str):
                    r.err(where, "строка формулы без ru")
    elif kind == "pairs":
        if need(r, where, c, "rows", list):
            for row in c["rows"]:
                rich_ok(r, where, row.get("es"))
                rich_ok(r, where, row.get("ru"))
    elif kind == "sounds":
        need(r, where, c, "items", list)
    elif kind == "stress":
        need(r, where, c, "rows", list)


def check_theory(r: Report, data: dict) -> dict:
    stats = Counter()
    if data.get("lessonNumber") != r.lesson:
        r.err("theory", f"lessonNumber {data.get('lessonNumber')} ≠ {r.lesson}")
    need(r, "theory", data, "title", str)
    if need(r, "theory", data, "intro", str):
        rich_ok(r, "theory.intro", data["intro"])
    ids = set()
    for si, sec in enumerate(data.get("sections", [])):
        sw = f"section[{si}] {sec.get('id', '?')}"
        for k in ("id", "icon", "short", "title"):
            need(r, sw, sec, k, str)
        if sec.get("id") in ids:
            r.err(sw, "повтор id раздела")
        ids.add(sec.get("id"))
        if len(sec.get("short", "")) > 11:
            r.warn(sw, f"длинная подпись в строке разделов: {sec.get('short')!r}")
        blocks = sec.get("blocks", [])
        if not blocks:
            r.err(sw, "раздел без блоков")
        for bi, b in enumerate(blocks):
            t = b.get("type")
            bw = f"{sw} block[{bi}] {t}"
            if t not in BLOCK_TYPES:
                r.err(bw, "неизвестный тип блока")
                continue
            stats[t] += 1
            if t == "p":
                if need(r, bw, b, "text", str):
                    rich_ok(r, bw, b["text"])
            elif t == "rule":
                if need(r, bw, b, "text", str):
                    rich_ok(r, bw, b["text"])
                for ex in b.get("examples", []):
                    example_ok(r, bw, ex)
                    stats["examples"] += 1
            elif t == "note":
                if need(r, bw, b, "items", list):
                    for it in b["items"]:
                        rich_ok(r, bw, it)
            elif t == "examples":
                if need(r, bw, b, "items", list):
                    for ex in b["items"]:
                        example_ok(r, bw, ex)
                        stats["examples"] += 1
            elif t == "letters":
                for row in b.get("rows", []):
                    for ex in row.get("examples", []):
                        example_ok(r, bw, ex)
                        stats["examples"] += 1
            elif t == "pairs":
                if need(r, bw, b, "rows", list):
                    for row in b["rows"]:
                        if not isinstance(row.get("es"), str):
                            r.err(bw, f"пара без es: {row}")
                        rich_ok(r, bw, row.get("ru", ""))
                        stats["examples"] += 1
            elif t == "conj":
                need(r, bw, b, "verb", str)
                need(r, bw, b, "ru", str)
                stem = b.get("stem")
                if need(r, bw, b, "rows", list):
                    for row in b["rows"]:
                        if "form" not in row and ("end" not in row or not stem):
                            r.err(bw, f"строка без form (или end при stem): {row}")
                        if "form" in row:
                            rich_ok(r, bw, row["form"])
                        rich_ok(r, bw, row.get("ru", ""))
                        if isinstance(row.get("say"), str):
                            es_marks_ok(r, bw, row["say"])
                if "sub" in b:
                    rich_ok(r, bw, b["sub"])
            elif t == "endings":
                need(r, bw, b, "items", list)
            elif t == "pattern":
                for k in ("mark", "title", "text"):
                    need(r, bw, b, k, str)
                tiles_ok(r, bw, b.get("tiles"))
                for ex in b.get("examples", []):
                    example_ok(r, bw, ex)
                    stats["examples"] += 1
            elif t == "check":
                if need(r, bw, b, "items", list):
                    if len(b["items"]) < 3:
                        r.warn(bw, f"мало заданий: {len(b['items'])}")
                    for ii, item in enumerate(b["items"]):
                        check_item_ok(r, f"{bw} item[{ii}]", item)
                        stats["check-items"] += 1
                        stats[f"item:{item.get('kind')}"] += 1
            elif t == "drill":
                info = drill_ok(r, bw, b)
                stats["drill-verbs"] += info["verbs"]
            elif t == "summary":
                need(r, bw, b, "rows", list)
            elif t == "sheet":
                if need(r, bw, b, "cards", list):
                    for ci, c in enumerate(b["cards"]):
                        card_ok(r, f"{bw} card[{ci}]", c)
                        stats["sheet-cards"] += 1
    stats["sections"] = len(ids)
    return {"stats": stats, "sections": ids}


def split_words(es: str) -> list[str]:
    t = es.strip()
    t = re.sub(r"^[¿¡]", "", t)
    t = re.sub(r"[.?!…]+$", "", t)
    return [w for w in t.split() if w]


def strip_comma(w: str) -> str:
    return re.sub(r"[,;:]+$", "", w)


def lower_first(w: str) -> str:
    return w[:1].lower() + w[1:]


def is_upper(w: str) -> bool:
    return bool(w) and w[0] != w[0].lower()


PRON = set(PERSONS)
PREP = {"de", "a", "con", "para", "por", "sin", "en", "que", "como", "entre", "sobre", "hacia", "desde", "hasta"}
LINT_FIX = (("dió", "dio"), ("vió", "vio"), ("fué", "fue"), ("ví", "vi"), ("hablásteis", "hablasteis"),
            ("comísteis", "comisteis"), ("vivísteis", "vivisteis"), ("dísteis", "disteis"))


def lint_es(text: str) -> list[str]:
    """Типичные ошибки в испанском тексте."""
    t = re.sub(r"\*\*|==|__", "", text)
    probs = []
    if re.search(r"¿\s*(Que|Donde|Cuando|Como|Quien|Quienes|Cuanto|Cuanta|Cuantos|Cuantas|Cual|Adonde)\b", t):
        probs.append("вопросительное слово без знака ударения")
    if re.search(r"¿[^?]*\bpor que\b", t, re.I):
        probs.append("«por que» в вопросе — нужно por qué")
    if re.search(r"(^|\s)(a|A) el\s", t):
        probs.append("«a el» → al")
    if re.search(r"(^|\s)(de|De) el\s", t):
        probs.append("«de el» → del")
    if re.search(r"\s{2,}", t):
        probs.append("двойной пробел")
    if re.search(r"\s[,.?!]", t):
        probs.append("пробел перед знаком")
    if re.search(r"(^|[¿¡\s])Tu\s+\w+(as|es|ás|és)\b", t):
        probs.append("«Tu» перед глаголом — нужно Tú?")
    for bad, good in LINT_FIX:
        if re.search(rf"\b{bad}\b", t):
            probs.append(f"«{bad}» → {good}")
    return probs


def theory_texts(data) -> list[tuple[str, str]]:
    """Испанские строки теории (без вариантов ответа и ловушек: они бывают с ошибкой нарочно)."""
    out = []

    def walk(x, path):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in ("es", "say", "before", "after", "form", "t") and isinstance(v, str):
                    out.append((path + "." + k, v))
                elif k in ("options", "answer", "extra", "forms"):
                    continue
                else:
                    walk(v, path + "." + k)
        elif isinstance(x, list):
            for i, v in enumerate(x):
                walk(v, f"{path}[{i}]")

    walk(data, "")
    return out


def lint_theory(r: Report, data: dict) -> None:
    for path, text in theory_texts(data):
        for prob in lint_es(text):
            r.err(f"theory{path}", f"{prob}: {text!r}")


def check_practice(r: Report, data: dict, sections: set, show_stats: bool) -> int:
    """Проверяет phrases (ровно 100 основных) и more (остальные фразы урока). Возвращает размер набора."""
    if data.get("lessonNumber") != r.lesson:
        r.err("practice", f"lessonNumber {data.get('lessonNumber')} ≠ {r.lesson}")
    topics = {}
    for t in data.get("topics", []):
        if not isinstance(t.get("id"), str) or not isinstance(t.get("title"), str):
            r.err("practice.topics", f"тема без id/title: {t}")
            continue
        topics[t["id"]] = t
        if t.get("section") and t["section"] not in sections:
            r.err("practice.topics", f"тема {t['id']}: нет раздела теории {t['section']!r}")
    if not topics:
        r.err("practice", "нет topics")
    phrases = data.get("phrases", [])
    if len(phrases) != 100:
        r.err("practice", f"основных фраз {len(phrases)}, нужно ровно 100")
    more = data.get("more", [])
    if not isinstance(more, list):
        r.err("practice", "more — список")
        more = []
    pool = [(f"phrase[{i}]", p) for i, p in enumerate(phrases)] + [(f"more[{i}]", p) for i, p in enumerate(more)]
    proper = set(KNOWN_PROPER)
    for _, p in pool:
        for es in [p.get("es", "")] + p.get("alt", []):
            for w in split_words(es)[1:]:
                if is_upper(strip_comma(w)):
                    proper.add(strip_comma(w))
    by_prompt: dict[tuple, str] = {}
    seen_es: Counter = Counter()
    kinds = Counter()
    who_c = Counter()
    verb_c = Counter()
    topic_c = Counter()
    lengths = []
    for where, p in pool:
        w = f"{where} {p.get('es', '?')!r}"
        if not (need(r, w, p, "ru", str) and need(r, w, p, "es", str)):
            continue
        unknown = set(p) - {"ru", "hint", "es", "alt", "extra", "who", "verb", "topics"}
        if unknown:
            r.err(w, f"лишние поля {sorted(unknown)}")
        es = p["es"].strip()
        open_ = es[0] if es[:1] in "¿¡" else ""
        close = es[-1] if es[-1:] in "?!." else ""
        if not close:
            r.err(w, "в конце нет . ? !")
        if open_ == "¿" and close != "?" or close == "?" and open_ != "¿":
            r.err(w, "¿ и ? — только вместе, вокруг всей фразы")
        if open_ == "¡" and close != "!" or close == "!" and open_ != "¡":
            r.err(w, "¡ и ! — только вместе, вокруг всей фразы")
        inner = es[1:-1] if open_ else es[:-1]
        if re.search(r"[¿?¡!]", inner):
            r.err(w, "знаки ¿?¡! внутри фразы — разбей на две фразы")
        if re.search(r"\*\*|==|__", es):
            r.err(w, "разметка в es")
        for text in [es] + p.get("alt", []):
            for prob in lint_es(text):
                r.err(w, f"{prob}: {text!r}")
        words = split_words(es)
        keys = [strip_comma(x) for x in words]
        if keys and keys[0] not in proper:
            keys[0] = lower_first(keys[0])
        lengths.append(len(keys))
        if not 1 <= len(keys) <= 9:
            r.warn(w, f"слов {len(keys)} (лучше 2–8)")
        if words and not is_upper(words[0]):
            r.err(w, "фраза с маленькой буквы")
        if not is_upper(p["ru"].strip()):
            r.err(w, f"русская фраза с маленькой буквы: {p['ru']!r}")
        extra = p.get("extra", [])
        if not isinstance(extra, list):
            r.err(w, "extra — список")
            extra = []
        if len(extra) < 2:
            r.warn(w, f"ловушек {len(extra)} (лучше 2–4)")
        for x in extra:
            if not isinstance(x, str) or not x.strip():
                r.err(w, f"пустая ловушка {x!r}")
                continue
            if re.search(r"[\s¿?¡!.,]", x.strip()):
                r.err(w, f"ловушка — одно слово без знаков: {x!r}")
            k = strip_comma(x.strip())
            k = k if k in proper else lower_first(k)
            if k in keys:
                r.err(w, f"ловушка {x!r} совпадает со словом ответа")
            if is_upper(x) and x not in proper:
                r.warn(w, f"ловушка с большой буквы {x!r} (на плитке будет с маленькой)")
        if len(set(extra)) != len(extra):
            r.err(w, f"ловушки повторяются: {extra}")
        if len(keys) + len(extra) > 12:
            r.warn(w, f"плиток {len(keys) + len(extra)} — много для экрана")
        alt_keys = []
        for a in p.get("alt", []):
            aw = split_words(a)
            ak = [strip_comma(x) for x in aw]
            if ak and ak[0] not in proper:
                ak[0] = lower_first(ak[0])
            alt_keys.append(ak)
            a_open = a.strip()[:1] if a.strip()[:1] in "¿¡" else ""
            a_close = a.strip()[-1:]
            if a_open != open_ or a_close != close:
                r.err(w, f"alt {a!r}: другие знаки, чем у es")
            if ak == keys:
                r.err(w, f"alt {a!r} совпадает с es")
            if Counter(ak) - Counter(keys):
                r.err(w, f"alt {a!r}: слова {list((Counter(ak) - Counter(keys)).elements())} не из es")
        who = p.get("who")
        if who is not None and who not in PERSONS:
            r.err(w, f"неизвестное лицо who={who!r}")
        if who:
            who_c[who] += 1
            # Подлежащее-местоимение в фразе должно совпадать с who (в уроке 11 «кому» — не подлежащее).
            low = [strip_comma(x).lower() for x in words]
            subj = next((x for k, x in enumerate(low) if x in PRON and (k == 0 or low[k - 1] not in PREP)), None)
            if subj and subj != who and r.lesson != 11:
                r.err(w, f"who={who}, а в фразе {subj}")
        if p.get("verb"):
            verb_c[p["verb"]] += 1
        ts = p.get("topics", [])
        if not ts:
            r.err(w, "нет topics")
        for t in ts:
            if t not in topics:
                r.err(w, f"нет темы {t!r} в topics")
            topic_c[t] += 1
        kind = "q" if open_ == "¿" else "cmd" if open_ == "¡" else "no" if "no" in keys else "yes"
        kinds[kind] += 1
        if kind == "q" and "?" not in p["ru"]:
            r.warn(w, f"вопрос, а ru без «?»: {p['ru']!r}")
        if kind != "q" and p["ru"].rstrip().endswith("?"):
            r.warn(w, f"ru с «?», а es не вопрос: {p['ru']!r}")
        seen_es[es] += 1
        prompt = (p["ru"].strip(), (p.get("hint") or "").strip())
        if prompt in by_prompt and by_prompt[prompt] != es:
            r.err(w, f"одинаковый русский текст {prompt} у разных ответов: {by_prompt[prompt]!r}")
        by_prompt.setdefault(prompt, es)
    for es, n in seen_es.items():
        if n > 1:
            r.err("practice", f"фраза повторяется {n} раз: {es!r}")
    for t in topics:
        if topic_c[t] < 8:
            r.warn("practice.topics", f"по теме {t!r} всего {topic_c[t]} фраз (для тренировки лучше ≥ 8)")
    if show_stats:
        print(f"  виды: {dict(kinds)}  слов в среднем: {sum(lengths) / max(1, len(lengths)):.1f}")
        print(f"  темы: {dict(topic_c)}")
        print(f"  кто: {dict(who_c)}")
        print(f"  глаголы ({len(verb_c)}): {dict(verb_c.most_common())}")
    return len(pool)


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    show_stats = "--stats" in sys.argv
    lessons = [int(a) for a in args] or list(range(1, 17))
    total_err = 0
    for n in lessons:
        folder = LESSONS / f"lesson-{n:02d}"
        r = Report(n)
        tpath, ppath = folder / "theory.json", folder / "practice.json"
        sections: set = set()
        print(f"== Урок {n}")
        if tpath.exists():
            try:
                theory = json.loads(tpath.read_text(encoding="utf-8"))
                res = check_theory(r, theory)
                lint_theory(r, theory)
                sections = res["sections"]
                st = res["stats"]
                print(
                    f"  теория: разделов {st['sections']}, примеров {st['examples']}, заданий {st['check-items']}, "
                    f"глаголов в «Попробуй сам» {st['drill-verbs']}, карточек шпаргалки {st['sheet-cards']}"
                )
            except json.JSONDecodeError as e:
                r.err("theory.json", f"не JSON: {e}")
        else:
            print("  теории нет")
        if ppath.exists():
            try:
                practice = json.loads(ppath.read_text(encoding="utf-8"))
                size = check_practice(r, practice, sections, show_stats)
                print(
                    f"  практика: основных {len(practice.get('phrases', []))}, ещё {len(practice.get('more', []))}, "
                    f"всего {size}, тем {len(practice.get('topics', []))}"
                )
            except json.JSONDecodeError as e:
                r.err("practice.json", f"не JSON: {e}")
        else:
            print("  практики нет")
        for line in r.errors[:60]:
            print("  " + line)
        if len(r.errors) > 60:
            print(f"  … и ещё ошибок: {len(r.errors) - 60}")
        for line in r.warns[:30]:
            print("  " + line)
        if len(r.warns) > 30:
            print(f"  … и ещё предупреждений: {len(r.warns) - 30}")
        total_err += len(r.errors)
    print(f"ИТОГ: ошибок {total_err}")
    return 1 if total_err else 0


if __name__ == "__main__":
    sys.exit(main())
