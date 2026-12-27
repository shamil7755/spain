"""Общие помощники генераторов практики: лица, формы глаголов, ловушки, запись practice.json.

Что лежит в src/section1/lessons/lesson-XX/practice.json:
  topics  — темы урока (ветки грамматики) для «Разбора ошибок»;
  phrases — 100 основных фраз, написаны вручную; генератор их не трогает;
  more    — остальные фразы урока, их строит генератор урока (tools/practice_gen/lesson_XX.py).
Приложение берёт за подход 100 фраз из phrases + more, сначала те, что ещё не попадались.

Генератор урока строит список фраз и вызывает save(номер_урока, фразы). Запуск:
    python -I -X utf8 tools/practice_gen/lesson_01.py
Потом проверка:
    python -I -X utf8 tools/check_lessons.py 1 --stats
"""
from __future__ import annotations

import json
import random
from collections import Counter
from pathlib import Path

from fixes import fix

ROOT = Path(__file__).resolve().parents[2]
LESSONS = ROOT / "src" / "section1" / "lessons"

# Лица. form — номер испанской формы глагола (0 yo, 1 tú, 2 él/ella/usted, 3 nosotros, 4 vosotros,
# 5 ellos/ustedes); ru_form — номер русской формы (0 я, 1 ты, 2 он/она, 3 мы, 4 вы/Вы, 5 они);
# fem — женский род (в прошедшем «говорила»); hint — подсказка под русской фразой: без неё фразу
# не отличить (Вы одному / Вы нескольким / вы друзьям; «мы» и «они» — только женщины).
PERSONS: dict[str, dict] = {
    "yo": {"ru": "я", "form": 0, "ru_form": 0},
    "tú": {"ru": "ты", "form": 1, "ru_form": 1},
    "él": {"ru": "он", "form": 2, "ru_form": 2},
    "ella": {"ru": "она", "form": 2, "ru_form": 2, "fem": True},
    "usted": {"ru": "Вы", "form": 2, "ru_form": 4, "hint": "вежливо, одному"},
    "nosotros": {"ru": "мы", "form": 3, "ru_form": 3},
    "nosotras": {"ru": "мы", "form": 3, "ru_form": 3, "fem": True, "hint": "только женщины"},
    "vosotros": {"ru": "вы", "form": 4, "ru_form": 4, "hint": "друзьям"},
    "vosotras": {"ru": "вы", "form": 4, "ru_form": 4, "fem": True, "hint": "подругам"},
    "ellos": {"ru": "они", "form": 5, "ru_form": 5},
    "ellas": {"ru": "они", "form": 5, "ru_form": 5, "fem": True, "hint": "только женщины"},
    "ustedes": {"ru": "Вы", "form": 5, "ru_form": 4, "hint": "вежливо, нескольким"},
}
WHO = list(PERSONS)

# С какими формами путают (номера испанских форм); у вежливых — свои.
CONFUSED = {0: [2, 1, 3], 1: [2, 4, 0], 2: [1, 5, 0], 3: [5, 4, 2], 4: [1, 3, 5], 5: [2, 4, 3]}
CONFUSED_POLITE = {"usted": [1, 4, 5], "ustedes": [4, 2, 1]}

# Пары, которые по-русски без подсказки не различить: такую ловушку не даём («они» → ellas).
SAME_RU = {"ellos": "ellas", "nosotros": "nosotras", "vosotros": "vosotras"}
# А такую — даём всегда: по-русски видно, кто нужен («она», «только женщины»).
TWIN = {"él": "ella", "ella": "él", "nosotras": "nosotros", "vosotras": "vosotros", "ellas": "ellos"}

KEYS = ["ru", "hint", "es", "alt", "extra", "who", "verb", "topics"]


def cap(text: str) -> str:
    return text[:1].upper() + text[1:]


def uniq(items) -> list:
    out = []
    for x in items:
        if x not in out:
            out.append(x)
    return out


def P(ru, es, extra, who=None, verb=None, topics=(), hint=None, alt=None) -> dict:
    """Одна фраза в формате practice.json (как в phrases)."""
    d = {"ru": ru}
    if hint:
        d["hint"] = hint
    d["es"] = es
    if alt:
        d["alt"] = list(alt)
    d["extra"] = list(extra)
    if who:
        d["who"] = who
    if verb:
        d["verb"] = verb
    d["topics"] = uniq(topics)
    return d


# ---------- Формы правильных глаголов (неправильные — пиши списком из 6 форм) ----------

def present(inf: str) -> list[str]:
    """Настоящее время правильного глагола: hablar → hablo, hablas, habla, hablamos, habláis, hablan."""
    stem, end = inf[:-2], inf[-2:]
    ends = {
        "ar": ["o", "as", "a", "amos", "áis", "an"],
        "er": ["o", "es", "e", "emos", "éis", "en"],
        "ir": ["o", "es", "e", "imos", "ís", "en"],
    }[end]
    return [stem + e for e in ends]


def future(inf: str) -> list[str]:
    """Будущее правильного глагола: hablaré, hablarás, hablará, hablaremos, hablaréis, hablarán."""
    return [inf + e for e in ["é", "ás", "á", "emos", "éis", "án"]]


def preterite(inf: str) -> list[str]:
    """Прошедшее (pretérito indefinido) правильного глагола, с обычными сменами букв:
    buscar → busqué, pagar → pagué, empezar → empecé; leer → leyó, leyeron, leíste.
    Неправильные (tener, hacer, ir…) и смену гласной (pidió, durmió) пиши списком."""
    stem, end = inf[:-2], inf[-2:]
    if end == "ar":
        yo = stem + "é"
        if stem.endswith("c"):
            yo = stem[:-1] + "qué"
        elif stem.endswith("g"):
            yo = stem[:-1] + "gué"
        elif stem.endswith("z"):
            yo = stem[:-1] + "cé"
        return [yo, stem + "aste", stem + "ó", stem + "amos", stem + "asteis", stem + "aron"]
    if stem and stem[-1] in "aeo":  # leer, creer, caer, oír
        return [stem + "í", stem + "íste", stem + "yó", stem + "ímos", stem + "ísteis", stem + "yeron"]
    if not set(stem) & set("aeiouáéíóú"):  # ver: vi, vio — односложные, без ударения
        return [stem + "i", stem + "iste", stem + "io", stem + "imos", stem + "isteis", stem + "ieron"]
    return [stem + "í", stem + "iste", stem + "ió", stem + "imos", stem + "isteis", stem + "ieron"]


def ru_form(forms: list[str], who: str) -> str:
    """Русская форма для лица; «говорил|говорила» — мужская|женская (для прошедшего)."""
    p = PERSONS[who]
    f = forms[p["ru_form"]]
    if "|" in f:
        masc, fem = f.split("|", 1)
        return fem if p.get("fem") else masc
    return f


# ---------- Ловушки ----------

def confused_forms(forms: list[str], who: str, n: int = 2, exclude=()) -> list[str]:
    """n форм того же глагола, которые путают с нужной (hablas → habla, habláis)."""
    right = forms[PERSONS[who]["form"]]
    order = CONFUSED_POLITE.get(who) or CONFUSED[PERSONS[who]["form"]]
    order = order + [i for i in range(6) if i not in order]
    out = []
    for i in order:
        f = forms[i]
        if f != right and f not in out and f not in exclude:
            out.append(f)
        if len(out) >= n:
            break
    return out


def pronoun_trap(who: str, rng: random.Random, exclude=()) -> str | None:
    """Чужое местоимение: с другой формой глагола; «они» к ellos не даём ellas и т. п."""
    form = PERSONS[who]["form"]
    pool = [w for w in WHO if PERSONS[w]["form"] != form and w not in exclude and w != SAME_RU.get(who)]
    # Чаще — те лица, чьи формы путают с нужной.
    near = [w for w in pool if PERSONS[w]["form"] in (CONFUSED_POLITE.get(who) or CONFUSED[form])[:2]]
    pick = near if near and rng.random() < 0.6 else pool
    return rng.choice(pick) if pick else None


# ---------- Фраза «кто + (не) + глагол + (дополнение)» ----------

def conj(
    verb: dict,
    who: str,
    kind: str,
    rng: random.Random,
    obj: dict | None = None,
    topics=(),
    no_trap: float = 0.35,
    pronoun: bool = True,
) -> dict:
    """Фраза из лица и формы глагола.

    verb: {"es": "hablar", "forms": [6 испанских форм], "ru": [6 русских форм], "topics": [...]}
    kind: "yes" — Yo hablo. / "no" — Yo no hablo. / "q" — ¿Tú hablas? / "qno" — ¿Tú no hablas?
    obj:  {"es": "español", "ru": "по-испански", "ru_first": False, "topics": [...], "extra": [...]}
          — дополнение после глагола; ru_first — по-русски впереди («Вчера я работал.»).
    pronoun: False — без местоимения (Hablo español.); тогда по-русски местоимение остаётся.
    """
    p = PERSONS[who]
    form = verb["forms"][p["form"]]
    neg = kind in ("no", "qno")
    q = kind in ("q", "qno")
    obj_es = obj["es"].split() if obj else []
    words = ([who] if pronoun else []) + (["no"] if neg else []) + [form] + obj_es
    body = cap(" ".join(words))
    es = f"¿{body}?" if q else f"{body}."

    ru_main = [p["ru"]] + (["не"] if neg else []) + [ru_form(verb["ru"], who)]
    if obj and obj.get("ru"):
        ru_words = [obj["ru"]] + ru_main if obj.get("ru_first") else ru_main + [obj["ru"]]
    else:
        ru_words = ru_main
    ru = cap(" ".join(ru_words)) + ("?" if q else ".")

    answer = {w.lower() for w in words}
    extra = confused_forms(verb["forms"], who, 2, exclude=answer)
    if pronoun:
        t = pronoun_trap(who, rng, exclude=answer)
        if t:
            extra.append(t)
        twin = TWIN.get(who)
        if twin and twin not in answer and twin not in extra:
            extra.append(twin)
    for x in (obj or {}).get("extra", []):
        if x.lower() not in answer and x not in extra:
            extra.append(x)
    if not neg and rng.random() < no_trap:
        extra.append("no")
    return P(
        ru,
        es,
        extra,
        who=who,
        verb=verb["es"],
        topics=list(verb.get("topics", [])) + list(topics) + list((obj or {}).get("topics", [])),
        hint=p.get("hint"),
    )


# ---------- Запись ----------

def _line(p: dict) -> str:
    d = {k: p[k] for k in KEYS if k in p and p[k] not in (None, "", [])}
    return "    " + json.dumps(d, ensure_ascii=False)


def save(lesson: int, more: list[dict]) -> dict:
    """Записывает фразы в more урока (topics и phrases — как были). Повторы и фразы с тем же
    русским текстом, что у другой фразы (а ответ другой), выбрасывает и считает."""
    path = LESSONS / f"lesson-{lesson:02d}" / "practice.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["phrases"] = [fix(lesson, p, core=True) for p in data["phrases"]]
    more = [p for p in (fix(lesson, p) for p in more) if p]
    topics = {t["id"] for t in data["topics"]}
    seen_es = {p["es"] for p in data["phrases"]}
    prompts = {(p["ru"].strip(), (p.get("hint") or "").strip()): p["es"] for p in data["phrases"]}
    out, dup, clash = [], 0, []
    for p in more:
        bad = [t for t in p.get("topics", []) if t not in topics]
        if bad:
            raise SystemExit(f"нет таких тем {bad} в topics: {p['es']!r}")
        if not p.get("topics"):
            raise SystemExit(f"фраза без тем: {p['es']!r}")
        if p.get("who") and p["who"] not in PERSONS:
            raise SystemExit(f"неизвестное лицо {p['who']!r}: {p['es']!r}")
        if p["es"] in seen_es:
            dup += 1
            continue
        prompt = (p["ru"].strip(), (p.get("hint") or "").strip())
        if prompt in prompts:
            clash.append(f"{prompt[0]} ({prompt[1]}) → {prompts[prompt]!r} и {p['es']!r}")
            continue
        seen_es.add(p["es"])
        prompts[prompt] = p["es"]
        out.append(p)

    lines = ["{", f'  "lessonNumber": {lesson},', '  "topics": [']
    lines.append(",\n".join("    " + json.dumps(t, ensure_ascii=False) for t in data["topics"]))
    lines.append("  ],")
    lines.append('  "phrases": [')
    lines.append(",\n".join(_line(p) for p in data["phrases"]))
    lines.append("  ],")
    lines.append('  "more": [')
    lines.append(",\n".join(_line(p) for p in out))
    lines.append("  ]")
    lines.append("}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    pool = data["phrases"] + out
    by_topic = Counter(t for p in pool for t in p.get("topics", []))
    print(f"Урок {lesson}: основных {len(data['phrases'])}, ещё {len(out)}, всего {len(pool)}")
    print(f"  выброшено: повторов {dup}, с тем же русским текстом {len(clash)}")
    for c in clash[:8]:
        print("    ", c)
    print("  по темам:", dict(by_topic))
    return {"core": len(data["phrases"]), "more": len(out), "dup": dup, "clash": len(clash)}
