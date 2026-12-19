"""Урок 5: неправильные глаголы ser, estar, ir, venir, tener, decir, oír; aquí, ahí, allí; профессии.

Строит поле more урока 5 (основные 100 фраз — phrases — не трогает). Конструкции, все 12 лиц,
утверждение, отрицание, вопрос (и немного вопросов с «не»):
  ser + профессия (род и число по лицу: Ella es doctora, Ellos son cocineros), ser de + откуда,
      «Это я» (Soy yo), ¿Quién / Qué / De dónde / Cómo + ser?;
  estar + где (aquí, ahí, allí, en casa, en clase, en Madrid…), estar (muy) bien,
      ¿Dónde / Cómo + estar?, «Мадрид находится в Испании»;
  ir a + куда (a casa, a clase, a Madrid…) и allí, venir aquí / hoy / de + откуда,
      ¿Cuándo / Por qué no / Quién / De dónde?;
  tener + что (у меня есть / нет), tener amigos aquí / en Madrid, ¿Qué tiene usted ahí?;
  decir hola / gracias / que sí, decir que + фраза с ser, estar, venir, tener, oír;
  oír (bien, música, me / te / nos / os), ¿Qué oyes?
Ловушки — то, что путают: формы того же глагола, ser ↔ estar, ir ↔ venir, род и число профессии,
aquí / ahí / allí, предлоги a / de / en, escuchar вместо oír, hablar вместо decir.

    python -I -X utf8 tools/practice_gen/lesson_05.py
    python -I -X utf8 tools/check_lessons.py 5 --stats
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import LESSONS, PERSONS, TWIN, WHO, P, cap, confused_forms, present, save  # noqa: E402

LESSON = 5
rng = random.Random(20261205)

# ---------- Глаголы: yo, tú, él/ella/usted, nosotros, vosotros, ellos/ustedes ----------
SER = ["soy", "eres", "es", "somos", "sois", "son"]
ESTAR = ["estoy", "estás", "está", "estamos", "estáis", "están"]
IR = ["voy", "vas", "va", "vamos", "vais", "van"]
VENIR = ["vengo", "vienes", "viene", "venimos", "venís", "vienen"]
TENER = ["tengo", "tienes", "tiene", "tenemos", "tenéis", "tienen"]
DECIR = ["digo", "dices", "dice", "decimos", "decís", "dicen"]
OIR = ["oigo", "oyes", "oye", "oímos", "oís", "oyen"]
HABLAR = present("hablar")
ESCUCHAR = present("escuchar")

# Русские формы: я, ты, он/она, мы, вы/Вы, они.
R_IDTI = ["иду", "идёшь", "идёт", "идём", "идёте", "идут"]
R_EHAT = ["еду", "едешь", "едет", "едем", "едете", "едут"]
R_PRIHODIT = ["прихожу", "приходишь", "приходит", "приходим", "приходите", "приходят"]
R_PRIYTI = ["приду", "придёшь", "придёт", "придём", "придёте", "придут"]
R_GOVORIT = ["говорю", "говоришь", "говорит", "говорим", "говорите", "говорят"]
R_SLYSHAT = ["слышу", "слышишь", "слышит", "слышим", "слышите", "слышат"]

# Русские местоимения: кто (я), у кого (у меня), кого нет (меня нет), кому (мне).
RU_CASES = {
    "yo": ("я", "меня", "меня", "мне"),
    "tú": ("ты", "тебя", "тебя", "тебе"),
    "él": ("он", "него", "его", "ему"),
    "ella": ("она", "неё", "её", "ей"),
    "usted": ("Вы", "Вас", "Вас", "Вам"),
    "nosotros": ("мы", "нас", "нас", "нам"),
    "nosotras": ("мы", "нас", "нас", "нам"),
    "vosotros": ("вы", "вас", "вас", "вам"),
    "vosotras": ("вы", "вас", "вас", "вам"),
    "ellos": ("они", "них", "их", "им"),
    "ellas": ("они", "них", "их", "им"),
    "ustedes": ("Вы", "Вас", "Вас", "Вам"),
}


def S(who: str) -> dict:
    """Подлежащее-местоимение."""
    nom, gen_u, gen, dat = RU_CASES[who]
    p = PERSONS[who]
    return {
        "who": who, "es": [who], "nom": nom, "gen_u": gen_u, "gen": gen, "dat": dat,
        "hint": p.get("hint"), "f": p["form"], "rf": p["ru_form"], "fem": bool(p.get("fem")),
        "pl": p["form"] >= 3, "name": False,
    }


def N(es: str, who: str, nom: str, gen_u: str, gen: str, dat: str) -> dict:
    """Подлежащее-имя: Pedro, Ana y María."""
    p = PERSONS[who]
    return {
        "who": who, "es": es.split(), "nom": nom, "gen_u": gen_u, "gen": gen, "dat": dat,
        "hint": None, "f": p["form"], "rf": p["ru_form"], "fem": who in ("ella", "ellas"),
        "pl": p["form"] >= 3, "name": True,
    }


def bare(s: dict) -> dict:
    """То же лицо без местоимения: Tengo agua. (так в основных фразах с yo, tú, nosotros)."""
    d = dict(s)
    d["es"] = []
    return d


PRON = {w: S(w) for w in WHO}
NAMES = [
    N("Pedro", "él", "Педро", "Педро", "Педро", "Педро"),
    N("María", "ella", "Мария", "Марии", "Марии", "Марии"),
    N("Ana", "ella", "Ана", "Аны", "Аны", "Ане"),
    N("Juan", "él", "Хуан", "Хуана", "Хуана", "Хуану"),
]
PAIRS = [
    N("Ana y María", "ellas", "Ана и Мария", "Аны и Марии", "Аны и Марии", "Ане и Марии"),
    N("Pedro y Juan", "ellos", "Педро и Хуан", "Педро и Хуана", "Педро и Хуана", "Педро и Хуану"),
    N("Pedro y Ana", "ellos", "Педро и Ана", "Педро и Аны", "Педро и Аны", "Педро и Ане"),
]
THIRD = ["él", "ella", "ellos", "ellas"]
SECOND = ("tú", "usted", "vosotros", "vosotras", "ustedes")  # собеседник

# ---------- Помощники ----------

WEIGHT = {"yes": 4, "no": 3, "q": 3, "qno": 1}


def pick(allowed, k: int) -> list[str]:
    """k видов фразы из разрешённых (утверждение чаще, вопрос с «не» реже)."""
    pool, out = list(allowed), []
    while pool and len(out) < k:
        x = rng.choices(pool, weights=[WEIGHT[v] for v in pool])[0]
        out.append(x)
        pool.remove(x)
    return [x for x in allowed if x in out]


def k12(p2: float) -> int:
    """1 вид, а с вероятностью p2 — 2."""
    return 2 if rng.random() < p2 else 1


def NQ(kind: str) -> tuple[bool, bool]:
    return kind in ("no", "qno"), kind in ("q", "qno")


def sentence(words: list[str], q: bool) -> str:
    body = " ".join(words)
    body = body[:1].upper() + body[1:]
    return f"¿{body}?" if q else f"{body}."


def no_trap(neg: bool, p: float = 0.3) -> list[str]:
    return ["no"] if not neg and rng.random() < p else []


def conf(forms: list[str], s: dict, n: int = 2) -> list[str]:
    return confused_forms(forms, s["who"], n)


def make(ru, words, q, s, verb, topics, traps, alt=None, hint="", who=True) -> dict:
    """Фраза: ru без точки, words — слова ответа, traps — ловушки по важности (берём до 4)."""
    es = sentence(words, q)
    alts = [sentence(a, q) for a in (alt or []) if a != words]
    answer = {w.lower() for w in words}
    extra: list[str] = []
    for t in traps:
        if t and t.lower() not in answer and t not in extra:
            extra.append(t)
        if len(extra) == 4:
            break
    while extra and len(words) + len(extra) > 12:
        extra.pop()
    if hint == "":
        hint = s.get("hint") if s else None
    tp = list(topics)
    if any(w in ("aquí", "ahí", "allí") for w in words):
        tp.append("place")
    return P(
        cap(ru) + ("?" if q else "."), es, extra,
        who=s["who"] if (s and who) else None, verb=verb, topics=tp, hint=hint, alt=alts or None,
    )


def svo(s, neg, verb_form, rest=(), pre=()):
    """кто + (no) + (me/te…) + глагол + остальное."""
    return s["es"] + (["no"] if neg else []) + list(pre) + [verb_form] + list(rest)


def inverted(s, neg, verb_form, rest=(), pre=()):
    """Вопрос с глаголом впереди: ¿Es usted abogado? (только когда есть кто)."""
    if not s["es"]:
        return None
    return (["no"] if neg else []) + list(pre) + [verb_form] + s["es"] + list(rest)


# ---------- 1. ser + профессия ----------

PROFS = [
    # es: он, она, они, они (ж.); ru: он, она (если слово другое), они, они (ж.)
    ("abogado", "abogada", "abogados", "abogadas", "адвокат", None, "адвокаты", None),
    ("profesor", "profesora", "profesores", "profesoras", "преподаватель", "преподавательница", "преподаватели", "преподавательницы"),
    ("traductor", "traductora", "traductores", "traductoras", "переводчик", "переводчица", "переводчики", "переводчицы"),
    ("programador", "programadora", "programadores", "programadoras", "программист", None, "программисты", None),
    ("doctor", "doctora", "doctores", "doctoras", "врач", None, "врачи", None),
    ("peluquero", "peluquera", "peluqueros", "peluqueras", "парикмахер", None, "парикмахеры", None),
    ("estudiante", "estudiante", "estudiantes", "estudiantes", "студент", "студентка", "студенты", "студентки"),
    ("economista", "economista", "economistas", "economistas", "экономист", None, "экономисты", None),
    ("cocinero", "cocinera", "cocineros", "cocineras", "повар", None, "повара", None),
    ("camarero", "camarera", "camareros", "camareras", "официант", "официантка", "официанты", "официантки"),
    ("dependiente", "dependienta", "dependientes", "dependientas", "продавец", "продавщица", "продавцы", "продавщицы"),
    ("periodista", "periodista", "periodistas", "periodistas", "журналист", "журналистка", "журналисты", "журналистки"),
    ("maestro", "maestra", "maestros", "maestras", "учитель", "учительница", "учителя", "учительницы"),
]


def prof_forms(prof, pl: bool, fem: bool, fem_word: bool):
    """(испанское слово, русское слово, ловушка рода, ловушка числа).
    fem_word — женский вариант только там, где по-русски своё слово (учительница)."""
    esm, esf, esmp, esfp, rum, ruf, rump, rufp = prof
    if fem_word:
        ru = rufp if pl else ruf
        es = esfp if pl else esf
        if not ru or es == (esmp if pl else esm):
            return None
    elif fem:
        ru = (rufp or rump) if pl else (ruf or rum)
        es = esfp if pl else esf
    else:
        ru = rump if pl else rum
        es = esmp if pl else esm
    female = fem or fem_word
    g = (esmp if female else esfp) if pl else (esm if female else esf)
    n = (esf if female else esm) if pl else (esfp if female else esmp)
    return es, ru, (g if g != es else None), (n if n != es else None)


def ser_prof_phrase(s, prof, kind, fem, fem_word, gender_seen):
    forms = prof_forms(prof, s["pl"], fem, fem_word)
    if not forms:
        return None
    es_noun, ru_noun, g_trap, n_trap = forms
    neg, q = NQ(kind)
    if s["name"]:
        ru = f"{s['nom']} не {ru_noun}" if neg else f"{s['nom']} — {ru_noun}"
    else:
        ru = f"{s['nom']} {'не ' if neg else ''}{ru_noun}"
    words = svo(s, neg, SER[s["f"]], [es_noun])
    alt = [inverted(s, neg, SER[s["f"]], [es_noun])] if q else None
    use_estar = rng.random() < 0.5
    # Род в ловушки — только когда по-русски он виден (он/она, учительница, «только женщины»):
    # «Я врач» может сказать и женщина, тогда doctora тоже верно.
    prof_traps = [g_trap, n_trap] if gender_seen and g_trap else [n_trap]
    c = conf(SER, s)
    traps = ([ESTAR[s["f"]]] if use_estar else []) + [prof_traps[0], c[0]] + prof_traps[1:] + c[1:] + no_trap(neg, 0.2)
    topics = ["ser", "jobs"] + (["serestar"] if use_estar else [])
    return make(ru, words, q, s, "ser", topics, traps, alt)


def gen_ser_prof(out):
    full = ("yes", "no", "q", "qno")
    for who in WHO:
        s = PRON[who]
        allowed = ("yes", "no") if who in ("yo", "nosotros", "nosotras") else full
        seen = who in ("él", "ella") or s["fem"]
        for prof in PROFS:
            for kind in pick(allowed, k12(0.25)):
                out.append(ser_prof_phrase(s, prof, kind, s["fem"], False, seen))
            # Женщина-«я», «ты», «Вы»: только где по-русски своё слово (Я учительница).
            if who in ("yo", "tú", "usted", "ustedes"):
                for kind in pick(allowed, 1):
                    out.append(ser_prof_phrase(s, prof, kind, False, True, True))
    for s in NAMES + PAIRS:
        for prof in rng.sample(PROFS, 5):
            for kind in pick(("yes", "no", "q"), 1):
                out.append(ser_prof_phrase(s, prof, kind, s["fem"], False, True))


# ---------- 2. ser de + откуда, «Это я», вопросы с ser ----------

ORIGINS = [
    (["de", "Madrid"], "из Мадрида"),
    (["de", "Barcelona"], "из Барселоны"),
    (["de", "España"], "из Испании"),
    (["de", "Moscú"], "из Москвы"),
    (["de", "Rusia"], "из России"),
    (["de", "aquí"], "отсюда"),
    (["de", "allí"], "оттуда"),
]


def ser_origin_phrase(s, origin, kind):
    words_o, ru_from = origin
    neg, q = NQ(kind)
    ru = f"{s['nom']} {'не ' if neg else ''}{ru_from}"
    words = svo(s, neg, SER[s["f"]], words_o)
    alt = [inverted(s, neg, SER[s["f"]], words_o)] if q else None
    use_estar = rng.random() < 0.75
    place = words_o[1]
    p_trap = {"aquí": "allí", "allí": "aquí"}.get(place) or ("en" if rng.random() < 0.5 else None)
    c = conf(SER, s)
    traps = ([ESTAR[s["f"]]] if use_estar else []) + [p_trap, c[0], c[1]] + no_trap(neg, 0.2)
    topics = ["ser"] + (["serestar"] if use_estar else [])
    return make(ru, words, q, s, "ser", topics, traps, alt)


def gen_ser_origin(out):
    full = ("yes", "no", "q", "qno")
    for who in WHO:
        s = PRON[who]
        allowed = ("yes", "no") if who in ("yo", "nosotros", "nosotras") else full
        for origin in ORIGINS:
            for kind in pick(allowed, k12(0.4)):
                out.append(ser_origin_phrase(s, origin, kind))
    for s in NAMES + PAIRS:
        for origin in rng.sample(ORIGINS, 2):
            for kind in pick(("yes", "no", "q"), 1):
                out.append(ser_origin_phrase(s, origin, kind))


def gen_ser_identity(out):
    """Это я. — Soy yo. / Это не он. — No es él. / Это Вы? — ¿Es usted?"""
    for who in WHO:
        s = PRON[who]
        kinds = ["yes"]
        if rng.random() < 0.6:
            kinds.append("no")
        if who not in ("yo", "nosotros", "nosotras"):
            kinds.append("q")
            if who in ("tú", "él", "ella", "usted") and rng.random() < 0.5:
                kinds.append("qno")
        for kind in kinds:
            neg, q = NQ(kind)
            ru = f"Это {'не ' if neg else ''}{s['nom']}"
            words = (["no"] if neg else []) + [SER[s["f"]], who]
            c = conf(SER, s)
            traps = [ESTAR[s["f"]], TWIN.get(who), c[0], c[1]]
            out.append(make(ru, words, q, s, "ser", ["ser", "serestar"], traps))


def wh(qwords, verb_form, s, rest=(), neg=False, course_alt=True):
    """Вопрос со словом: ¿Dónde está él? (+ alt в порядке курса ¿Dónde él está?)."""
    words = list(qwords) + (["no"] if neg else []) + [verb_form] + s["es"] + list(rest)
    alt = None
    if s["es"] and course_alt and not s["name"]:
        alt = [list(qwords) + s["es"] + (["no"] if neg else []) + [verb_form] + list(rest)]
    return words, alt


def gen_ser_wh(out):
    # ¿Quién es él? — Кто он? (много людей — quiénes)
    quien = [
        ("tú", "Кто ты", True), ("él", "Кто он", False), ("ella", "Кто она", False),
        ("usted", "Кто Вы", False), ("vosotros", "Кто вы", True), ("ellos", "Кто они", False),
        ("ellas", "Кто они", False), ("ustedes", "Кто Вы", False),
    ]
    for who, ru, bare_ in quien:
        s = bare(PRON[who]) if bare_ else PRON[who]
        qw = "quiénes" if s["pl"] else "quién"
        words, alt = wh([qw], SER[s["f"]], s)
        c = conf(SER, s)
        traps = ["quién" if s["pl"] else "quiénes", ESTAR[s["f"]], c[0], "qué"]
        out.append(make(ru, words, True, s, "ser", ["ser", "serestar"], traps, alt))
    for s, ru in [(NAMES[0], "Кто такой Педро"), (NAMES[1], "Кто такая Мария"), (NAMES[2], "Кто такая Ана"), (NAMES[3], "Кто такой Хуан")]:
        words, alt = wh(["quién"], "es", s)
        out.append(make(ru, words, True, s, "ser", ["ser", "serestar"], ["quiénes", "está", "qué", "eres"]))
    # ¿Qué es él? — Кто он по профессии? / Кем он работает?
    que = [
        ("él", "Кем он работает", False), ("ella", "Кто она по профессии", False),
        ("usted", "Кто Вы по профессии", False), ("vosotros", "Кто вы по профессии", True),
        ("ellas", "Кем они работают", False), ("ustedes", "Кем Вы работаете", False),
        ("tú", "Кем ты работаешь", True),
    ]
    for who, ru, bare_ in que:
        s = bare(PRON[who]) if bare_ else PRON[who]
        words, alt = wh(["qué"], SER[s["f"]], s)
        if who == "tú":  # «Кто ты по профессии?» — в основных; «Кем ты работаешь?» — с местоимением
            s = PRON["tú"]
            words, alt = ["qué", "eres", "tú"], [["qué", "tú", "eres"]]
        c = conf(SER, s)
        traps = ["quién", ESTAR[s["f"]], c[0], c[1]]
        out.append(make(ru, words, True, s, "ser", ["ser", "jobs", "serestar"], traps, alt))
    for s, ru in [(NAMES[0], "Кем работает Педро"), (NAMES[2], "Кто Ана по профессии"), (NAMES[3], "Кем работает Хуан"),
                  (PAIRS[0], "Кем работают Ана и Мария")]:
        words, _ = wh(["qué"], SER[s["f"]], s)
        c = conf(SER, s)
        out.append(make(ru, words, True, s, "ser", ["ser", "jobs", "serestar"], ["quién", ESTAR[s["f"]], c[0]]))
    # ¿De dónde es él? — Откуда он?
    de_donde = [
        ("él", "Откуда он", False), ("ella", "Откуда она", False), ("usted", "Откуда Вы", False),
        ("vosotros", "Откуда вы", True), ("ellos", "Откуда они", False), ("ellas", "Откуда они", False),
    ]
    for who, ru, bare_ in de_donde:
        s = bare(PRON[who]) if bare_ else PRON[who]
        words, alt = wh(["de", "dónde"], SER[s["f"]], s)
        c = conf(SER, s)
        traps = [ESTAR[s["f"]], c[0], c[1], "qué"]
        out.append(make(ru, words, True, s, "ser", ["ser", "serestar"], traps, alt))
    for s, ru in [(NAMES[0], "Откуда Педро"), (NAMES[2], "Откуда Ана"), (NAMES[3], "Откуда Хуан"), (PAIRS[0], "Откуда Ана и Мария")]:
        words, _ = wh(["de", "dónde"], SER[s["f"]], s)
        c = conf(SER, s)
        out.append(make(ru, words, True, s, "ser", ["ser", "serestar"], [ESTAR[s["f"]], c[0], c[1]]))
    # ¿Cómo es él? — Какой он человек? (характер; а ¿Cómo está? — как дела)
    como = [
        ("tú", "Какой ты", True), ("él", "Какой он человек", False), ("ella", "Какой она человек", False),
        ("usted", "Какой Вы человек", False), ("ellos", "Какие они люди", False), ("ellas", "Какие они люди", False),
    ]
    for who, ru, bare_ in como:
        s = bare(PRON[who]) if bare_ else PRON[who]
        words, alt = wh(["cómo"], SER[s["f"]], s)
        c = conf(SER, s)
        traps = [ESTAR[s["f"]], "qué", c[0], c[1]]
        out.append(make(ru, words, True, s, "ser", ["ser", "serestar"], traps, alt))
    for s, ru in [(NAMES[0], "Что за человек Педро"), (NAMES[1], "Что за человек Мария")]:
        words, _ = wh(["cómo"], "es", s)
        out.append(make(ru, words, True, s, "ser", ["ser", "serestar"], ["está", "qué", "eres"]))


# ---------- 3. estar ----------

LOCS = [
    # испанские слова, русское «где», ловушка-предлог
    (["aquí"], "здесь"),
    (["en", "casa"], "дома"),
    (["en", "clase"], "на занятиях"),
    (["en", "Madrid"], "в Мадриде"),
    (["en", "Barcelona"], "в Барселоне"),
    (["en", "España"], "в Испании"),
    (["en", "Moscú"], "в Москве"),
    (["en", "Rusia"], "в России"),
]
# Отрицание «Я не дома» (кто + не), у остальных — «Его нет дома», как в основных фразах.
NEG_NOM = ("yo", "tú", "nosotros", "nosotras")
BARE_OK = ("yo", "tú", "nosotros")  # без местоимения: Estoy en casa. ¿Estás en casa? Estamos aquí.


def estar_ru(s, loc_ru, kind, adverb: bool) -> str | None:
    neg, q = NQ(kind)
    if not neg:
        return f"{s['nom']} {loc_ru}"
    if s["who"] in NEG_NOM and not s["name"]:
        if adverb:
            return None  # «Я не здесь» — так не говорят
        return f"{s['nom']} не {loc_ru}"
    if adverb:
        return f"{s['gen']} {loc_ru} нет"  # Его здесь нет. Их там нет.
    return f"{s['gen']} нет {loc_ru}"  # Его нет дома.


def estar_place_phrase(s, loc_words, loc_ru, kind, p_trap, ser_p=0.7):
    neg, q = NQ(kind)
    adverb = len(loc_words) == 1
    ru = estar_ru(s, loc_ru, kind, adverb)
    if ru is None:
        return None
    if s["who"] in BARE_OK and not s["name"] and rng.random() < 0.3:
        s = bare(s)
    words = svo(s, neg, ESTAR[s["f"]], loc_words)
    alt = [inverted(s, neg, ESTAR[s["f"]], loc_words)] if q and s["es"] else None
    use_ser = rng.random() < ser_p
    c = conf(ESTAR, s)
    traps = ([SER[s["f"]]] if use_ser else []) + [p_trap, c[0], c[1]] + no_trap(neg, 0.2)
    topics = ["estar"] + (["serestar"] if use_ser else [])
    return make(ru, words, q, s, "estar", topics, traps, alt)


def gen_estar_place(out):
    for who in WHO:
        s = PRON[who]
        for loc_words, loc_ru in [LOCS[0]] + rng.sample(LOCS[1:], 5):  # здесь + 5 мест
            adverb = len(loc_words) == 1
            if who in ("yo", "nosotros", "nosotras"):
                allowed = ("yes",) if adverb else ("yes", "no")
            elif adverb:
                allowed = ("yes", "no", "q", "qno") if who in THIRD else ("yes", "q")
            else:
                allowed = ("yes", "no", "q", "qno")
            p_trap = "allí" if adverb else ("a" if rng.random() < 0.6 else "de")
            for kind in pick(allowed, k12(0.4)):
                ph = estar_place_phrase(s, loc_words, loc_ru, kind, p_trap)
                if ph:
                    out.append(ph)
    # Там: ahí — рядом с тобой, allí — далеко (он, она, они; Педро…).
    for s in [PRON[w] for w in THIRD] + NAMES + PAIRS:
        for kind in pick(("yes", "q"), 1):
            neg, q = NQ(kind)
            ru = f"{s['nom']} там, рядом с тобой"
            words = svo(s, neg, ESTAR[s["f"]], ["ahí"])
            alt = [inverted(s, neg, ESTAR[s["f"]], ["ahí"])] if q else None
            c = conf(ESTAR, s, 1)
            out.append(make(ru, words, q, s, "estar", ["estar", "serestar"], ["allí", "aquí", SER[s["f"]], c[0]], alt))
        kinds = ["yes"] + (["no"] if rng.random() < 0.6 else [])
        for kind in kinds:
            neg, q = NQ(kind)
            ru = f"{s['gen']} там нет" if neg else f"{s['nom']} там, далеко"
            words = svo(s, neg, ESTAR[s["f"]], ["allí"])
            c = conf(ESTAR, s, 1)
            # «Его там нет» — просто «там»: ahí в ловушки не даём, там тоже было бы верно.
            traps = ["aquí", SER[s["f"]], c[0]] if neg else ["ahí", "aquí", SER[s["f"]], c[0]]
            out.append(make(ru, words, q, s, "estar", ["estar", "serestar"], traps))
    # Вы там? — собеседник там, где он: ahí (как ¿Estás ahí? в основных фразах).
    for who in ("usted", "vosotros", "vosotras"):
        s = PRON[who]
        words = svo(s, False, ESTAR[s["f"]], ["ahí"])
        alt = [inverted(s, False, ESTAR[s["f"]], ["ahí"])]
        c = conf(ESTAR, s)
        out.append(make("Вы там", words, True, s, "estar", ["estar", "serestar"], ["aquí", SER[s["f"]], c[0], c[1]], alt))
    # Имена: Педро дома. Марии нет в Мадриде. Ана здесь?
    for s in NAMES + PAIRS:
        for loc_words, loc_ru in rng.sample(LOCS, 3):
            adverb = len(loc_words) == 1
            p_trap = "allí" if adverb else "a"
            for kind in pick(("yes", "no", "q"), 1):
                ph = estar_place_phrase(s, loc_words, loc_ru, kind, p_trap)
                if ph:
                    out.append(ph)
    # Города: Барселона находится в Испании. Где находится Москва?
    cities = [
        ("Madrid", "él", "Мадрид"), ("Barcelona", "ella", "Барселона"), ("Moscú", "él", "Москва"),
        ("España", "ella", "Испания"), ("Rusia", "ella", "Россия"),
    ]
    for es, who, ru in cities:
        s = {"who": who, "es": [es], "hint": None, "f": 2, "name": True}
        out.append(make(f"Где находится {ru}", ["dónde", "está", es], True, s, "estar", ["estar", "serestar"],
                        ["es", "cómo", "están", "estás"]))
    out.append(make("Барселона находится в Испании", ["Barcelona", "está", "en", "España"], False,
                    {"who": "ella", "es": ["Barcelona"], "hint": None}, "estar", ["estar", "serestar"], ["es", "están", "a"]))
    out.append(make("Москва находится в России", ["Moscú", "está", "en", "Rusia"], False,
                    {"who": "él", "es": ["Moscú"], "hint": None}, "estar", ["estar", "serestar"], ["es", "están", "de"]))


def gen_estar_bien(out):
    """У меня всё хорошо. — Estoy bien. / Мне нехорошо. — No estoy bien."""
    for s in [PRON[w] for w in WHO] + NAMES + PAIRS[:2]:
        who = s["who"]
        if s["name"]:
            allowed = ("yes", "no", "q")
        elif who in ("yo", "nosotros", "nosotras"):
            allowed = ("yes", "no")
        else:
            allowed = ("yes", "no", "q", "qno")
        for kind in pick(allowed, 1 if s["name"] else 2):
            neg, q = NQ(kind)
            muy = kind == "yes" and rng.random() < 0.35  # «очень» — только в утверждении
            if neg:
                ru = f"{s['dat']} нехорошо"
            else:
                ru = f"У {s['gen_u']} всё {'очень ' if muy else ''}хорошо"
            ss = bare(s) if who in BARE_OK and not s["name"] and rng.random() < 0.3 else s
            rest = (["muy"] if muy else []) + ["bien"]
            words = svo(ss, neg, ESTAR[s["f"]], rest)
            alt = [inverted(ss, neg, ESTAR[s["f"]], rest)] if q and ss["es"] else None
            c = conf(ESTAR, s)
            traps = [SER[s["f"]], "mucho" if muy else None, c[0], c[1]] + no_trap(neg, 0.2)
            out.append(make(ru, words, q, ss, "estar", ["estar", "serestar"], traps, alt))


def gen_estar_wh(out):
    donde = [("ella", "Где она", False), ("usted", "Где Вы", False), ("vosotros", "Где вы", True),
             ("ellos", "Где они", False), ("ellas", "Где они", False), ("ustedes", "Где Вы", False)]
    for who, ru, bare_ in donde:
        s = bare(PRON[who]) if bare_ else PRON[who]
        words, alt = wh(["dónde"], ESTAR[s["f"]], s)
        c = conf(ESTAR, s)
        out.append(make(ru, words, True, s, "estar", ["estar", "serestar"], [SER[s["f"]], "cómo", c[0], c[1]], alt))
    for s in NAMES + PAIRS[:2]:
        words, _ = wh(["dónde"], ESTAR[s["f"]], s)
        c = conf(ESTAR, s)
        out.append(make(f"Где {s['nom']}", words, True, s, "estar", ["estar", "serestar"], [SER[s["f"]], "cómo", c[0]]))
    como = [("él", "Как он", False), ("ella", "Как она", False), ("vosotros", "Как у вас дела", True),
            ("ellos", "Как они", False), ("ellas", "Как они", False), ("ustedes", "Как у Вас дела", False)]
    for who, ru, bare_ in como:
        s = bare(PRON[who]) if bare_ else PRON[who]
        words, alt = wh(["cómo"], ESTAR[s["f"]], s)
        c = conf(ESTAR, s)
        out.append(make(ru, words, True, s, "estar", ["estar", "serestar"], [SER[s["f"]], "dónde", c[0], c[1]], alt))
    for s in NAMES[:3]:
        words, _ = wh(["cómo"], ESTAR[s["f"]], s)
        out.append(make(f"Как дела у {s['gen_u']}", words, True, s, "estar", ["estar", "serestar"], ["es", "dónde", "estás"]))


# ---------- 4. ir и venir ----------

DESTS = [
    # испанские слова, русское «куда», русский глагол (None — идти или ехать)
    (["a", "casa"], "домой", R_IDTI),
    (["a", "clase"], "на занятия", R_IDTI),
    (["a", "Madrid"], "в Мадрид", R_EHAT),
    (["a", "Barcelona"], "в Барселону", R_EHAT),
    (["a", "España"], "в Испанию", R_EHAT),
    (["a", "Moscú"], "в Москву", R_EHAT),
    (["a", "Rusia"], "в Россию", R_EHAT),
    (["allí"], "туда", None),
]


def ir_phrase(s, dest, kind):
    dest_words, dest_ru, rverb = dest
    rverb = rverb or rng.choice([R_IDTI, R_EHAT])
    neg, q = NQ(kind)
    go = rverb[s["rf"]]
    if dest_words == ["allí"] and neg:
        ru = f"{s['nom']} туда не {go}"
    else:
        ru = f"{s['nom']} {'не ' if neg else ''}{go} {dest_ru}"
    words = svo(s, neg, IR[s["f"]], dest_words)
    alt = [inverted(s, neg, IR[s["f"]], dest_words)] if q else None
    # venir — ловушка, только когда он точно неверен: «туда» или идёт сам говорящий.
    # «Он едет в Мадрид» — если говорящий в Мадриде, по-испански viene: такую ловушку не даём.
    v_trap = VENIR[s["f"]] if dest_words == ["allí"] or s["who"] in ("yo", "nosotros", "nosotras") else None
    p_trap = "aquí" if dest_words == ["allí"] else rng.choice(["en", "de"])
    c = conf(IR, s)
    traps = [v_trap, p_trap, c[0], c[1]] + no_trap(neg, 0.25)
    return make(ru, words, q, s, "ir", ["irvenir"], traps, alt)


def gen_ir(out):
    for who in WHO:
        s = PRON[who]
        allowed = ("yes", "no") if who == "yo" else ("yes", "no", "q", "qno")
        for dest in rng.sample(DESTS, 6):
            for kind in pick(allowed, k12(0.35)):
                out.append(ir_phrase(s, dest, kind))
    for s in NAMES + PAIRS:
        for dest in rng.sample(DESTS, 2):
            for kind in pick(("yes", "no", "q"), 1):
                out.append(ir_phrase(s, dest, kind))
    # Ты едешь туда сегодня? — ¿Vas allí hoy?
    for who in ("tú", "usted", "vosotros", "ellos", "nosotros"):
        s = PRON[who]
        q = who != "nosotros"
        go = rng.choice([R_IDTI, R_EHAT])[s["rf"]]
        words = svo(s, False, IR[s["f"]], ["allí", "hoy"])
        alt = [inverted(s, False, IR[s["f"]], ["allí", "hoy"])] if q else None
        c = conf(IR, s)
        out.append(make(f"{s['nom']} {go} туда сегодня", words, q, s, "ir", ["irvenir"], [VENIR[s["f"]], "aquí", c[0], c[1]], alt))


VEN_FROM = [
    (["de", "casa"], "из дома", R_IDTI),
    (["de", "clase"], "с занятий", R_IDTI),
    (["de", "Madrid"], "из Мадрида", R_EHAT),
    (["de", "España"], "из Испании", R_EHAT),
    (["de", "Moscú"], "из Москвы", R_EHAT),
    (["de", "Barcelona"], "из Барселоны", R_EHAT),
]


def venir_phrase(s, comp, kind):
    """comp: aquí / hoy / plain / ("from", words, ru, verb)."""
    neg, q = NQ(kind)
    rf = s["rf"]
    if comp == "aquí":
        # «Я прихожу сюда» (обычно); он/ты — ещё и «идёт сюда» (сейчас).
        first = s["who"] in ("yo", "nosotros", "nosotras") and not s["name"]
        rv = R_PRIHODIT if first or rng.random() < 0.5 else R_IDTI
        ru = f"{s['nom']} сюда не {rv[rf]}" if neg else f"{s['nom']} {rv[rf]} сюда"
        rest, p_trap = ["aquí"], "allí"
    elif comp == "hoy":
        ru = f"{s['nom']} сегодня не {R_PRIYTI[rf]}" if neg else f"{s['nom']} {R_PRIYTI[rf]} сегодня"
        rest, p_trap = ["hoy"], None
    elif comp == "plain":
        ru = f"{s['nom']} {'не ' if neg else ''}{R_PRIYTI[rf]}"
        rest, p_trap = [], None
    else:
        _, words_f, ru_from, rverb = comp
        ru = f"{s['nom']} {rverb[rf]} {ru_from}"
        rest, p_trap = words_f, "a"
    if s["who"] in BARE_OK and not s["name"] and s["es"] and rng.random() < 0.3:
        s = bare(s)
    words = svo(s, neg, VENIR[s["f"]], rest)
    alt = [inverted(s, neg, VENIR[s["f"]], rest)] if q and s["es"] else None
    c = conf(VENIR, s)
    traps = [IR[s["f"]], p_trap, c[0], c[1]] + no_trap(neg, 0.25)
    return make(ru, words, q, s, "venir", ["irvenir"], traps, alt)


def gen_venir(out):
    comps = ["aquí", "hoy", "plain"] + [("from",) + f for f in VEN_FROM]
    for who in WHO:
        s = PRON[who]
        first = who in ("yo", "nosotros", "nosotras")
        for comp in rng.sample(comps, 6):
            if isinstance(comp, tuple):
                # «Ты идёшь из дома.» как утверждение звучит странно — собеседнику только вопрос.
                allowed = ("yes",) if first else ("q",) if who in SECOND else ("yes", "q")
            elif first:
                allowed = ("yes", "no")
            elif who in SECOND and comp != "aquí":
                # «Ты придёшь.» — странное утверждение; оставляем «не придёшь» и вопросы.
                allowed = ("no", "q", "qno")
            else:
                allowed = ("yes", "no", "q", "qno")
            for kind in pick(allowed, k12(0.3)):
                out.append(venir_phrase(s, comp, kind))
    for s in NAMES + PAIRS:
        for comp in rng.sample(comps, 2):
            allowed = ("yes", "q") if isinstance(comp, tuple) else ("yes", "no", "q")
            for kind in pick(allowed, 1):
                out.append(venir_phrase(s, comp, kind))


def gen_irvenir_wh(out):
    T = ["irvenir"]
    # ¿Quién viene hoy? — без лица.
    for ru, words, trap in [
        ("Кто придёт сегодня", ["quién", "viene", "hoy"], "va"),
        ("Кто идёт сюда", ["quién", "viene", "aquí"], "va"),
        ("Кто идёт туда", ["quién", "va", "allí"], "viene"),
        ("Кто едет в Мадрид", ["quién", "va", "a", "Madrid"], None),
        ("Кто идёт домой", ["quién", "va", "a", "casa"], None),
        ("Кто идёт на занятия", ["quién", "va", "a", "clase"], None),
        ("Кто едет в Испанию", ["quién", "va", "a", "España"], None),
    ]:
        verb = "venir" if "viene" in words else "ir"
        forms = VENIR if verb == "venir" else IR
        traps = [trap, "qué", forms[1], forms[5], "en"]
        out.append(make(ru, words, True, None, verb, T, traps))
    # ¿Cuándo vienes? ¿Cuándo vas a Madrid?
    items = [
        ("tú", True, "venir", [], "Когда ты придёшь"),
        ("él", False, "venir", [], "Когда он придёт"),
        ("ellos", False, "venir", [], "Когда они придут"),
        ("vosotros", True, "venir", ["aquí"], "Когда вы придёте сюда"),
        ("ustedes", False, "venir", [], "Когда Вы придёте"),
        ("tú", True, "ir", ["a", "Madrid"], "Когда ты едешь в Мадрид"),
        ("usted", False, "ir", ["a", "España"], "Когда Вы едете в Испанию"),
        ("vosotros", True, "ir", ["a", "Moscú"], "Когда вы едете в Москву"),
        ("nosotros", True, "ir", ["a", "casa"], "Когда мы идём домой"),
        ("ellas", False, "ir", ["a", "Barcelona"], "Когда они едут в Барселону"),
        ("ella", False, "ir", ["a", "clase"], "Когда она идёт на занятия"),
    ]
    for who, bare_, verb, rest, ru in items:
        s = bare(PRON[who]) if bare_ else PRON[who]
        forms, other = (VENIR, IR) if verb == "venir" else (IR, VENIR)
        words, alt = wh(["cuándo"], forms[s["f"]], s, rest)
        c = conf(forms, s)
        # venir как ловушка к «Когда ты едешь в Мадрид?» не годится (вдруг говорящий в Мадриде).
        traps = [other[s["f"]] if verb == "venir" else None, "dónde", c[0], c[1]]
        out.append(make(ru, words, True, s, verb, T, traps, alt))
    # ¿Por qué no vienes? ¿Por qué no vas a clase?
    items = [
        ("tú", True, "ir", ["a", "clase"], "Почему ты не идёшь на занятия"),
        ("él", False, "venir", [], "Почему он не приходит"),
        ("ella", False, "ir", ["a", "casa"], "Почему она не идёт домой"),
        ("vosotros", True, "venir", ["hoy"], "Почему вы сегодня не придёте"),
        ("usted", False, "venir", ["aquí"], "Почему Вы сюда не приходите"),
        ("ellos", False, "ir", ["allí"], "Почему они туда не едут"),
        ("ustedes", False, "venir", ["hoy"], "Почему Вы сегодня не придёте"),
    ]
    for who, bare_, verb, rest, ru in items:
        s = bare(PRON[who]) if bare_ else PRON[who]
        forms, other = (VENIR, IR) if verb == "venir" else (IR, VENIR)
        words, alt = wh(["por", "qué"], forms[s["f"]], s, rest, neg=True)
        c = conf(forms, s)
        ok_other = verb == "venir" or rest == ["allí"]
        traps = ["porque", other[s["f"]] if ok_other else None, c[0], c[1]]
        out.append(make(ru, words, True, s, verb, T, traps, alt))
    # ¿De dónde vienes? — Откуда ты идёшь?
    items = [("tú", True, "Откуда ты идёшь"), ("él", False, "Откуда он идёт"), ("usted", False, "Откуда Вы идёте"),
             ("vosotros", True, "Откуда вы идёте"), ("ellos", False, "Откуда они едут"), ("ella", False, "Откуда она едет")]
    for who, bare_, ru in items:
        s = bare(PRON[who]) if bare_ else PRON[who]
        words, alt = wh(["de", "dónde"], VENIR[s["f"]], s)
        c = conf(VENIR, s)
        out.append(make(ru, words, True, s, "venir", T, [IR[s["f"]], SER[s["f"]], c[0], c[1]], alt))


# ---------- 5. tener ----------

OBJS = [
    # испанские слова, «есть что», «нет чего», ловушка
    (["agua"], "вода", "воды", None),
    (["pan"], "хлеб", "хлеба", None),
    (["café"], "кофе", "кофе", None),
    (["vino"], "вино", "вина", None),
    (["dinero"], "деньги", "денег", None),
    (["casa"], "дом", "дома", "estar"),  # «нет дома» ≠ «не дома»
    (["amigos"], "друзья", "друзей", "amigo"),
    (["libros"], "книги", "книг", "libro"),
    (["tiempo"], "время", "времени", None),
    (["clase"], "занятия", "занятий", None),
    (["abogado"], "адвокат", "адвоката", "abogados"),
    (["traductor"], "переводчик", "переводчика", "traductores"),
    (["profesor"], "преподаватель", "преподавателя", "profesores"),
]
OBJS_PLACE = [
    # испанские слова, «есть», «нет» (после «У меня»), ловушка
    (["amigos", "aquí"], "здесь есть друзья", "здесь нет друзей", "allí"),
    (["amigos", "allí"], "там есть друзья", "там нет друзей", "aquí"),
    (["amigos", "en", "Madrid"], "есть друзья в Мадриде", "нет друзей в Мадриде", "a"),
    (["amigos", "en", "España"], "есть друзья в Испании", "нет друзей в Испании", "de"),
    (["casa", "en", "España"], "есть дом в Испании", "нет дома в Испании", "a"),
    (["casa", "aquí"], "здесь есть дом", "здесь нет дома", "allí"),
]


def tener_phrase(s, obj, kind, place=False):
    neg, q = NQ(kind)
    if place:
        words_o, ru_yes, ru_no, o_trap = obj
        ru = f"У {s['gen_u']} {ru_no if neg else ru_yes}"
    else:
        words_o, nom, gen, o_trap = obj
        if words_o == ["clase"]:  # У меня занятия. У него нет занятий.
            ru = f"У {s['gen_u']} нет {gen}" if neg else f"У {s['gen_u']} {nom}"
        else:
            ru = f"У {s['gen_u']} нет {gen}" if neg else f"У {s['gen_u']} есть {nom}"
        if o_trap == "estar":
            o_trap = ESTAR[s["f"]]
    if s["who"] in BARE_OK and not s["name"] and rng.random() < 0.3:
        s = bare(s)
    words = svo(s, neg, TENER[s["f"]], words_o)
    alt = [inverted(s, neg, TENER[s["f"]], words_o)] if q and s["es"] else None
    c = conf(TENER, s)
    traps = [c[0], o_trap, c[1]] + no_trap(neg, 0.3)
    return make(ru, words, q, s, "tener", ["other"], traps, alt)


def gen_tener(out):
    for who in WHO:
        s = PRON[who]
        we = who in ("nosotros", "nosotras")
        allowed = ("yes", "no") if who == "yo" else ("yes", "no", "q", "qno")
        for obj in rng.sample(OBJS, 9):
            # «У нас есть хлеб?» — да, а «У нас есть дом?», «У нас есть друзья?» так не спрашивают.
            al = ("yes", "no") if we and obj[0][0] in ("casa", "amigos") else allowed
            for kind in pick(al, k12(0.15)):
                out.append(tener_phrase(s, obj, kind))
        for obj in rng.sample(OBJS_PLACE, 2):
            for kind in pick(("yes", "no") if we else allowed, 1):
                out.append(tener_phrase(s, obj, kind, place=True))
    for s in NAMES + PAIRS[:2]:
        for obj in rng.sample(OBJS, 3):
            for kind in pick(("yes", "no", "q"), 1):
                out.append(tener_phrase(s, obj, kind))
    T = ["other"]
    # ¿Qué tiene usted ahí? — Что у Вас там? (там, где собеседник, — ahí)
    for who, bare_ in (("usted", False), ("vosotros", True), ("vosotras", False)):
        s = bare(PRON[who]) if bare_ else PRON[who]
        words, alt = wh(["qué"], TENER[s["f"]], s, ["ahí"])
        c = conf(TENER, s)
        out.append(make(f"Что у {s['gen_u']} там", words, True, s, "tener", T, ["aquí", c[0], c[1], "quién"], alt))
    # ¿Quién tiene agua? — У кого есть вода?
    for words_o, nom, _, _ in [OBJS[0], OBJS[1], OBJS[4], OBJS[8], OBJS[7], OBJS[2]]:
        out.append(make(f"У кого есть {nom}", ["quién", "tiene"] + words_o, True, None, "tener", T,
                        ["tienes", "qué", "tienen"]))
    # ¿Por qué no tienes dinero? ¿Cuándo tienes clase?
    for who, bare_, wq, rest, ru in [
        ("tú", True, ["por", "qué"], ["dinero"], "Почему у тебя нет денег"),
        ("vosotros", True, ["por", "qué"], ["libros"], "Почему у вас нет книг"),
        ("tú", True, ["por", "qué"], ["tiempo"], "Почему у тебя нет времени"),
        ("tú", True, ["cuándo"], ["clase"], "Когда у тебя занятия"),
        ("vosotros", True, ["cuándo"], ["clase"], "Когда у вас занятия"),
        ("usted", False, ["cuándo"], ["clase"], "Когда у Вас занятия"),
    ]:
        s = bare(PRON[who]) if bare_ else PRON[who]
        neg = wq == ["por", "qué"]
        words, alt = wh(wq, TENER[s["f"]], s, rest, neg=neg)
        c = conf(TENER, s)
        traps = ["porque" if neg else "dónde", c[0], c[1]]
        out.append(make(ru, words, True, s, "tener", T, traps, alt))


# ---------- 6. decir ----------

GREETS = [
    (["hola"], "«привет»", "adiós"),
    (["adiós"], "«пока»", "hola"),
    (["gracias"], "«спасибо»", "hola"),
    (["buenos", "días"], "«доброе утро»", "noches"),
    (["buenas", "noches"], "«доброй ночи»", "días"),
    (["por", "favor"], "«пожалуйста»", "gracias"),
]


def decir_greet_phrase(s, greet, kind):
    words_g, ru_g, g_trap = greet
    neg, q = NQ(kind)
    ru = f"{s['nom']} {'не ' if neg else ''}{R_GOVORIT[s['rf']]} {ru_g}"
    words = svo(s, neg, DECIR[s["f"]], words_g)
    alt = [inverted(s, neg, DECIR[s["f"]], words_g)] if q else None
    c = conf(DECIR, s)
    h_trap = HABLAR[s["f"]] if rng.random() < 0.35 else None
    traps = [c[0], g_trap, h_trap, c[1]] + no_trap(neg, 0.25)
    return make(ru, words, q, s, "decir", ["other"], traps, alt)


def gen_decir(out):
    for who in WHO:
        s = PRON[who]
        allowed = ("yes", "no") if who in ("yo", "nosotros", "nosotras") else ("yes", "no", "q", "qno")
        for greet in rng.sample(GREETS, 5):
            for kind in pick(allowed, k12(0.2)):
                out.append(decir_greet_phrase(s, greet, kind))
        # Она говорит, что да.
        for yes_no, ru_yn in ((["que", "sí"], "да"), (["que", "no"], "нет")):
            kinds = ["yes"] + (["q"] if who not in ("yo", "nosotros", "nosotras") and rng.random() < 0.5 else [])
            for kind in pick(kinds, 1):
                neg, q = NQ(kind)
                ru = f"{s['nom']} {R_GOVORIT[s['rf']]}, что {ru_yn}"
                words = svo(s, False, DECIR[s["f"]], yes_no)
                alt = [inverted(s, False, DECIR[s["f"]], yes_no)] if q else None
                c = conf(DECIR, s)
                traps = [c[0], "no" if yes_no[1] == "sí" else "sí", c[1]]
                out.append(make(ru, words, q, s, "decir", ["other"], traps, alt))
    for s in NAMES + PAIRS:
        for greet in rng.sample(GREETS, 2):
            for kind in pick(("yes", "no", "q"), 1):
                out.append(decir_greet_phrase(s, greet, kind))


def gen_decir_que(out):
    """Он говорит, что он врач. — Él dice que es doctor. (+ estar, venir, ir, tener, oír)"""
    def clauses(s):
        f, rf, who = s["f"], s["rf"], s["who"]
        nom2 = s["nom"] if not s["name"] else RU_CASES[who][0]
        gen_u2 = s["gen_u"] if not s["name"] else RU_CASES[who][1]
        prof = rng.choice(PROFS)
        es_noun, ru_noun, g_trap, n_trap = prof_forms(prof, s["pl"], s["fem"], False)
        # Род в ловушки — только когда он виден (он, она, имена, «только женщины»), см. ser_prof_phrase.
        seen = s["name"] or who in ("él", "ella") or s["fem"]
        p_trap = (g_trap or n_trap) if seen else n_trap
        return [
            (["que", SER[f], es_noun], f"что {nom2} {ru_noun}", ["ser", "jobs", "serestar"], [ESTAR[f], p_trap]),
            (["que", ESTAR[f], "en", "casa"], f"что {nom2} дома", ["estar", "serestar"], [SER[f], "a"]),
            (["que", ESTAR[f], "aquí"], f"что {nom2} здесь", ["estar", "serestar"], [SER[f], "allí"]),
            (["que", SER[f], "de", "Madrid"], f"что {nom2} из Мадрида", ["ser", "serestar"], [ESTAR[f], "en"]),
            (["que", ESTAR[f], "bien"], f"что у {gen_u2} всё хорошо", ["estar", "serestar"], [SER[f], "mucho"]),
            (["que", VENIR[f], "hoy"], f"что {R_PRIYTI[rf]} сегодня", ["irvenir"], [IR[f]]),
            (["que", IR[f], "a", "casa"], f"что {R_IDTI[rf]} домой", ["irvenir"], ["en"]),
            (["que", "no", TENER[f], "dinero"], f"что у {gen_u2} нет денег", [], [conf(TENER, s, 1)[0]]),
            (["que", "no", TENER[f], "tiempo"], f"что у {gen_u2} нет времени", [], [conf(TENER, s, 1)[0]]),
            (["que", "no", OIR[f], "bien"], f"что плохо {R_SLYSHAT[rf]}", [], [conf(OIR, s, 1)[0]]),
        ]

    subjects = [(PRON[w], "yes") for w in THIRD] + [(s, "yes") for s in NAMES[:3] + PAIRS[:1]]
    subjects += [(PRON[w], "q") for w in ("tú", "usted", "vosotros", "ustedes")]
    for s, kind in subjects:
        n = 3 if kind == "q" else (5 if not s["name"] else 2)
        for words_c, ru_c, topics, c_traps in rng.sample(clauses(s), n):
            q = kind == "q"
            ru = f"{s['nom']} {R_GOVORIT[s['rf']]}, {ru_c}"
            words = s["es"] + [DECIR[s["f"]]] + words_c
            alt = [[DECIR[s["f"]]] + s["es"] + words_c] if q else None
            traps = [conf(DECIR, s, 1)[0]] + c_traps + [conf(DECIR, s, 2)[1]]
            out.append(make(ru, words, q, s, "decir", ["other"] + topics, traps, alt))


def gen_decir_wh(out):
    T = ["other"]
    for who, ru in (("ella", "Что она говорит"), ("ellos", "Что они говорят"), ("ellas", "Что они говорят"),
                    ("ustedes", "Что Вы говорите")):
        s = PRON[who]
        words, alt = wh(["qué"], DECIR[s["f"]], s)
        c = conf(DECIR, s)
        out.append(make(ru, words, True, s, "decir", T, [c[0], c[1], "quién", HABLAR[s["f"]]], alt))
    for s in NAMES[:3] + PAIRS[:1]:
        words, _ = wh(["qué"], DECIR[s["f"]], s)
        c = conf(DECIR, s)
        out.append(make(f"Что {R_GOVORIT[s['rf']]} {s['nom']}", words, True, s, "decir", T, [c[0], c[1], "quién"]))
    for ru, yn in (("Кто говорит, что да", "sí"), ("Кто говорит, что нет", "no")):
        out.append(make(ru, ["quién", "dice", "que", yn], True, None, "decir", T, ["qué", "dices", "dicen"]))
    for who, bare_, ru in (("tú", True, "Почему ты говоришь, что нет"), ("vosotros", True, "Почему вы говорите, что нет"),
                           ("usted", False, "Почему Вы говорите, что нет"), ("ellos", False, "Почему они говорят, что нет")):
        s = bare(PRON[who]) if bare_ else PRON[who]
        words, alt = wh(["por", "qué"], DECIR[s["f"]], s, ["que", "no"])
        c = conf(DECIR, s)
        out.append(make(ru, words, True, s, "decir", T, ["porque", c[0], c[1], "sí"], alt))


# ---------- 7. oír ----------

def oir_phrase(s, comp, kind):
    neg, q = NQ(kind)
    hear = R_SLYSHAT[s["rf"]]
    if comp == "plain":
        ru = f"{s['nom']} {'не ' if neg else ''}{hear}"
        rest, traps_c = [], []
    elif comp == "bien":
        ru = f"{s['nom']} {'плохо' if neg else 'хорошо'} {hear}"
        rest, traps_c = ["bien"], []
    else:  # música
        ru = f"{s['nom']} {'не ' if neg else ''}{hear} музыку"
        rest, traps_c = ["música"], [ESCUCHAR[s["f"]] if rng.random() < 0.6 else None]
    if s["who"] in BARE_OK and not s["name"] and rng.random() < 0.3:
        s = bare(s)
    words = svo(s, neg, OIR[s["f"]], rest)
    alt = [inverted(s, neg, OIR[s["f"]], rest)] if q and s["es"] else None
    c = conf(OIR, s)
    traps = [c[0]] + traps_c + [c[1]] + no_trap(neg, 0.25)
    return make(ru, words, q, s, "oír", ["other"], traps, alt)


# Кого слышат: me — меня, te — тебя, nos — нас, os — вас (друзьям).
OBJ_RU = {"me": "меня", "te": "тебя", "nos": "нас", "os": "вас"}
OBJ_SWAP = {"me": "te", "te": "me", "nos": "os", "os": "nos"}
OBJ_OK = {
    "yo": ["te", "os"], "tú": ["me", "nos"], "él": ["me", "te", "nos", "os"], "ella": ["me", "te", "nos", "os"],
    "usted": ["me", "nos"], "nosotros": ["te", "os"], "nosotras": ["te"], "vosotros": ["me", "nos"],
    "vosotras": ["me"], "ellos": ["me", "te", "nos", "os"], "ellas": ["me", "te"], "ustedes": ["me", "nos"],
}


def oir_obj_phrase(s, obj, bien, kind):
    neg, q = NQ(kind)
    hear = R_SLYSHAT[s["rf"]]
    if bien:
        adv = "плохо" if neg else "хорошо"
        ru = f"{s['nom']} {OBJ_RU[obj]} {adv} {hear}"
    else:
        ru = f"{s['nom']} {OBJ_RU[obj]} {'не ' if neg else ''}{hear}"
    rest = ["bien"] if bien else []
    words = svo(s, neg, OIR[s["f"]], rest, pre=[obj])
    alt = [inverted(s, neg, OIR[s["f"]], rest, pre=[obj])] if q and s["es"] else None
    # «вас» — друзьям (os); подсказка о том, кого слышат.
    hint = "друзьям" if obj == "os" else ""
    c = conf(OIR, s)
    traps = [OBJ_SWAP[obj], c[0], c[1]] + no_trap(neg, 0.2)
    return make(ru, words, q, s, "oír", ["other"], traps, alt, hint=hint)


def gen_oir(out):
    for who in WHO:
        s = PRON[who]
        allowed = ("yes", "no") if who in ("yo", "nosotros", "nosotras") else ("yes", "no", "q", "qno")
        for comp in ("plain", "bien", "música"):
            if comp == "plain":  # «Вы слышите.» без дополнения — только «не слышу» и вопрос
                al = tuple(k for k in allowed if k in ("no", "q"))
            elif comp == "música":
                # «Ты слышишь музыку.» собеседнику — странное утверждение: только «не слышишь» и вопрос.
                al = ("no", "q") if who in SECOND else tuple(k for k in allowed if k != "qno")
            else:
                al = allowed
            for kind in pick(al, k12(0.35)):
                out.append(oir_phrase(s, comp, kind))
        objs = OBJ_OK[who]
        if s["hint"]:
            objs = [o for o in objs if o != "os"]  # две подсказки сразу не даём
        for obj in rng.sample(objs, min(2, len(objs))):
            bien = rng.random() < 0.45
            # «Вы меня слышите.» собеседнику — утверждение звучит странно, кроме «плохо слышишь».
            al = ("no", "q", "qno") if who in SECOND else allowed
            for kind in pick(al, 1):
                out.append(oir_obj_phrase(s, obj, bien, kind))
    for s in NAMES + PAIRS[:1]:
        for comp in rng.sample(("plain", "bien", "música"), 2):
            for kind in pick(("no", "q") if comp == "plain" else ("yes", "no", "q"), 1):
                out.append(oir_phrase(s, comp, kind))
    # Здесь он плохо слышит. — Él no oye bien aquí.
    for s in [PRON[w] for w in THIRD] + NAMES[:2]:
        neg = rng.random() < 0.6
        hear = R_SLYSHAT[s["rf"]]
        ru = f"Здесь {s['nom']} {'плохо' if neg else 'хорошо'} {hear}"
        words = svo(s, neg, OIR[s["f"]], ["bien", "aquí"])
        alt = [["aquí"] + svo(s, neg, OIR[s["f"]], ["bien"])]
        c = conf(OIR, s)
        out.append(make(ru, words, False, s, "oír", ["other"], ["allí", c[0], c[1]], alt))
    # ¿Qué oyes? — Что ты слышишь?
    for who, bare_, ru in (("tú", True, "Что ты слышишь"), ("él", False, "Что он слышит"), ("ella", False, "Что она слышит"),
                           ("vosotros", True, "Что вы слышите"), ("ellos", False, "Что они слышат"),
                           ("ustedes", False, "Что Вы слышите")):
        s = bare(PRON[who]) if bare_ else PRON[who]
        words, alt = wh(["qué"], OIR[s["f"]], s)
        c = conf(OIR, s)
        out.append(make(ru, words, True, s, "oír", ["other"], [c[0], c[1], ESCUCHAR[s["f"]], "quién"], alt))


# ---------- Сборка ----------

def build() -> list[dict]:
    out: list[dict] = []
    for gen in (gen_ser_prof, gen_ser_origin, gen_ser_identity, gen_ser_wh,
                gen_estar_place, gen_estar_bien, gen_estar_wh,
                gen_ir, gen_venir, gen_irvenir_wh,
                gen_tener, gen_decir, gen_decir_que, gen_decir_wh, gen_oir):
        gen(out)
    out = [p for p in out if p]

    # Основные фразы урока: такие же не повторяем (совпал ответ или русский текст с подсказкой).
    core = json.loads((LESSONS / f"lesson-{LESSON:02d}" / "practice.json").read_text(encoding="utf-8"))["phrases"]
    core_es = {p["es"] for p in core}
    core_prompt = {(p["ru"], p.get("hint") or "") for p in core}
    seen_es: set[str] = set()
    prompts: dict[tuple, str] = {}
    res, same_core, same_prompt, dup = [], 0, 0, 0
    for p in out:
        prompt = (p["ru"], p.get("hint") or "")
        if p["es"] in core_es or prompt in core_prompt:
            same_core += 1
            continue
        if p["es"] in seen_es:
            dup += 1
            continue
        if prompt in prompts:
            same_prompt += 1
            print("  тот же русский текст:", prompt, prompts[prompt], "≠", p["es"])
            continue
        seen_es.add(p["es"])
        prompts[prompt] = p["es"]
        res.append(p)
    print(f"Сгенерировано {len(out)}: как в основных {same_core}, повторов {dup}, тот же русский текст {same_prompt}")
    rng.shuffle(res)
    return res


if __name__ == "__main__":
    save(LESSON, build())
