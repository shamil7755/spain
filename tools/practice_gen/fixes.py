"""Правки фраз практики после проверки испанского (версия 0.5.0).

common.save() пропускает через fix() каждую фразу урока, поэтому правки не теряются, если
генератор урока запустить заново. Применить к уже готовым practice.json:

    python -I -X utf8 tools/practice_gen/fixes.py
"""
from __future__ import annotations

import re

# Имя Ana по-русски пишется с двумя «н».
ANNA = re.compile(r"\bАн(а|ы|е|у|ой)\b")

MANDAR = {"требую": "приказываю", "требуешь": "приказываешь", "требует": "приказывает",
          "требуем": "приказываем", "требуете": "приказываете", "требуют": "приказывают"}
CAMBIAR = {"меняю": "меняюсь", "меняешь": "меняешься", "меняет": "меняется",
           "меняем": "меняемся", "меняете": "меняетесь", "меняют": "меняются"}
OVEN = {"плита": "духовка", "плиты": "духовки", "плиту": "духовку", "плитой": "духовкой",
        "плите": "духовке", "плит": "духовок", "плитами": "духовками"}

# Основные фразы (их всегда ровно 100) не выбрасываем, а заменяем целиком: старый es → новое.
REPLACE = {
    (2, "Ellos temen mucho."): {"ru": "Они боятся экзамена.", "es": "Ellos temen el examen.", "extra": ["teme", "teméis", "la"]},
    (6, "Ellos no llegan al colegio."): {"ru": "Они не идут в школу.", "es": "Ellos no van al colegio.",
                                         "extra": ["a", "vamos", "del"], "verb": "ir"},
    (6, "Ella no llega a casa."): {"ru": "Она не идёт домой.", "es": "Ella no va a casa.",
                                   "extra": ["al", "vas", "del"], "verb": "ir"},
    (8, "Él no tomó el coche."): {"ru": "Он не взял такси.", "es": "Él no tomó un taxi.", "extra": ["tomo", "tomé", "tomaron"]},
    (8, "No tomé el coche de Pedro."): {"ru": "Я не брал книгу Педро.", "es": "No tomé el libro de Pedro."},
}

# Фразы, которых быть не должно: бессмысленные или так не говорят.
DROP = [
    (2, re.compile(r"\btem\w+ mucho\b")),
    (6, re.compile(r"\bno lleg\w+")),
    (8, re.compile(r"\b(tom\w+) (el coche|las llaves|mi coche)\b")),
    (13, re.compile(r"^¿(Nosotr[oa]s )?(romperemos el ordenador|pensaremos|te preguntaremos)\?$", re.I)),
]

QUISO = re.compile(r"\bхотел(а|и)?\b")
CAP = lambda s: s[:1].upper() + s[1:]  # noqa: E731


def _words(text: str, table: dict[str, str]) -> str:
    def one(m):
        w = m.group(0)
        new = table.get(w.lower())
        return w if new is None else CAP(new) if w[0].isupper() else new

    return re.sub(r"[А-Яа-яЁё]+", one, text)


def _es(p: dict, f) -> None:
    p["es"] = f(p["es"])
    if p.get("alt"):
        p["alt"] = [f(a) for a in p["alt"]]


def _drop_extra(p: dict, *words: str) -> None:
    p["extra"] = [x for x in p.get("extra", []) if x.lower() not in words]


def fix(lesson: int, phrase: dict, core: bool = False) -> dict | None:
    """Исправленная фраза или None — выбросить. Второй проход ничего не меняет."""
    p = {**phrase, "extra": list(phrase.get("extra", []))}
    new = REPLACE.get((lesson, p["es"]))
    if new:
        p.update(new)
        p.pop("alt", None)
    if not core and any(n == lesson and rx.search(p["es"]) for n, rx in DROP):
        return None
    p["ru"] = ANNA.sub(r"Анн\1", p["ru"])
    es, ru = p["es"].lower(), p["ru"].lower()

    if lesson == 1:
        if p.get("verb") == "mandar":
            p["ru"] = _words(p["ru"], MANDAR)
        elif p.get("verb") == "cambiar":
            p["ru"] = _words(p["ru"], CAMBIAR)
        elif p.get("verb") == "tratar" and " de " not in p["es"]:
            _es(p, lambda s: re.sub(r"([.?!])$", r" de hablar\1", s))
            p["ru"] = re.sub(r"([.?!])$", r" говорить\1", p["ru"])
            _drop_extra(p, "de", "hablar")
    if lesson == 6:
        p["ru"] = _words(p["ru"], OVEN)
    if lesson == 7 and re.search(r"\b(teng|tien|tene)\w* (ellos |ellas )?llave\b", es):
        _es(p, lambda s: re.sub(r"\bllave\b", "una llave", s))
        p["extra"] = ["un" if x == "la" else x for x in p["extra"]]
    if lesson == 8 and "тайну" in ru:
        # «рассказал тайну Марии» — непонятно, чья тайна или кому; «тайну Лауры» — понятно.
        p["ru"] = p["ru"].replace("тайну Марии", "тайну Лауры").replace("тайну Педро", "тайну Хуана")
        _es(p, lambda s: s.replace("secreto de María", "secreto de Laura").replace("secreto de Pedro", "secreto de Juan"))
    if lesson in (9, 10) and re.search(r"\baprend", es):
        p["ru"] = re.sub(r"\bизучал(а|и)?\b", lambda m: "выучил" + (m.group(1) or ""), p["ru"])
    if lesson == 10:
        if re.search(r"\bquis", es):
            p["ru"] = QUISO.sub(lambda m: "захотел" + (m.group(1) or ""), p["ru"])
        if re.search(r"\bsalir\b", es):
            p["ru"] = p["ru"].replace("уйти", "выйти")

    # Ловушки, с которыми получается второй верный ответ.
    if "temprano" in es:
        _drop_extra(p, "pronto")
    if "no" in es.split() and "недалеко" in ru:
        _drop_extra(p, "cerca")
    if "adónde" in es:
        _drop_extra(p, "dónde")
    if "cuánto cuesta" in es:
        _drop_extra(p, "qué")
    return p


if __name__ == "__main__":
    import json
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import common  # noqa: E402

    for n in range(1, 17):
        path = common.LESSONS / f"lesson-{n:02d}" / "practice.json"
        common.save(n, json.loads(path.read_text(encoding="utf-8"))["more"])
