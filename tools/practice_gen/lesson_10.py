"""Урок 10: прошедшее время неправильных глаголов — фразы для поля more в practice.json.

Что строится:
  • спряжение всех глаголов урока по 12 лицам — утверждение, отрицание, вопрос — с подходящими
    дополнениями и иногда со словом времени (el lunes, ayer, el año pasado, durante dos días):
    tuve, estuve, pude, puse, supe · hice, quise, vine · dije, traje, traduje · fui, di, vi ·
    pedí/pidió, mentí/mintió, dormí/durmió;
  • tener que + глагол («мне пришлось»), tener ganas de + глагол («мне хотелось»), tener fiebre;
  • вопросы со словом: ¿Qué hiciste el domingo? ¿Dónde pusiste las llaves? ¿Quién trajo el regalo?
  • дни недели: el lunes (в прошедшем), los lunes («по понедельникам», в настоящем), Hoy es lunes.

Местоимение yo, tú, nosotros, vosotros опущено, как в основных фразах урока (Pedí la cuenta.);
у остальных лиц оно стоит в начале (Ella mintió.) или подлежащее — существительное (Mis padres
vinieron.). Формы глаголов сверяются с theory.json и основными фразами.

    python -I -X utf8 tools/practice_gen/lesson_10.py
    python -I -X utf8 tools/check_lessons.py 10 --stats
"""
from __future__ import annotations

import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    LESSONS, PERSONS, TWIN, WHO, P, cap, confused_forms, present, preterite, pronoun_trap, save, uniq,
)

LESSON = 10

# ---------- Формы: прошедшее (как в theory.json), настоящее и неправильно образованные ----------

PRET = {
    "tener": ["tuve", "tuviste", "tuvo", "tuvimos", "tuvisteis", "tuvieron"],
    "estar": ["estuve", "estuviste", "estuvo", "estuvimos", "estuvisteis", "estuvieron"],
    "poder": ["pude", "pudiste", "pudo", "pudimos", "pudisteis", "pudieron"],
    "poner": ["puse", "pusiste", "puso", "pusimos", "pusisteis", "pusieron"],
    "saber": ["supe", "supiste", "supo", "supimos", "supisteis", "supieron"],
    "hacer": ["hice", "hiciste", "hizo", "hicimos", "hicisteis", "hicieron"],
    "querer": ["quise", "quisiste", "quiso", "quisimos", "quisisteis", "quisieron"],
    "venir": ["vine", "viniste", "vino", "vinimos", "vinisteis", "vinieron"],
    "decir": ["dije", "dijiste", "dijo", "dijimos", "dijisteis", "dijeron"],
    "traer": ["traje", "trajiste", "trajo", "trajimos", "trajisteis", "trajeron"],
    "traducir": ["traduje", "tradujiste", "tradujo", "tradujimos", "tradujisteis", "tradujeron"],
    "ser": ["fui", "fuiste", "fue", "fuimos", "fuisteis", "fueron"],
    "ir": ["fui", "fuiste", "fue", "fuimos", "fuisteis", "fueron"],
    "dar": ["di", "diste", "dio", "dimos", "disteis", "dieron"],
    "ver": ["vi", "viste", "vio", "vimos", "visteis", "vieron"],
    "pedir": ["pedí", "pediste", "pidió", "pedimos", "pedisteis", "pidieron"],
    "mentir": ["mentí", "mentiste", "mintió", "mentimos", "mentisteis", "mintieron"],
    "dormir": ["dormí", "dormiste", "durmió", "dormimos", "dormisteis", "durmieron"],
    # глаголы прошлых уроков, что идут после tener que / poder / querer (ловушка «tuve que fui»)
    "salir": ["salí", "saliste", "salió", "salimos", "salisteis", "salieron"],
}

# Настоящее время — ловушка «не то время» (tengo вместо tuve).
PRES = {
    "tener": ["tengo", "tienes", "tiene", "tenemos", "tenéis", "tienen"],
    "estar": ["estoy", "estás", "está", "estamos", "estáis", "están"],
    "poder": ["puedo", "puedes", "puede", "podemos", "podéis", "pueden"],
    "poner": ["pongo", "pones", "pone", "ponemos", "ponéis", "ponen"],
    "saber": ["sé", "sabes", "sabe", "sabemos", "sabéis", "saben"],
    "hacer": ["hago", "haces", "hace", "hacemos", "hacéis", "hacen"],
    "querer": ["quiero", "quieres", "quiere", "queremos", "queréis", "quieren"],
    "venir": ["vengo", "vienes", "viene", "venimos", "venís", "vienen"],
    "decir": ["digo", "dices", "dice", "decimos", "decís", "dicen"],
    "traer": ["traigo", "traes", "trae", "traemos", "traéis", "traen"],
    "traducir": ["traduzco", "traduces", "traduce", "traducimos", "traducís", "traducen"],
    "ser": ["soy", "eres", "es", "somos", "sois", "son"],
    "ir": ["voy", "vas", "va", "vamos", "vais", "van"],
    "dar": ["doy", "das", "da", "damos", "dais", "dan"],
    "ver": ["veo", "ves", "ve", "vemos", "veis", "ven"],
    "pedir": ["pido", "pides", "pide", "pedimos", "pedís", "piden"],
    "mentir": ["miento", "mientes", "miente", "mentimos", "mentís", "mienten"],
    "dormir": ["duermo", "duermes", "duerme", "dormimos", "dormís", "duermen"],
}

# Неправильно образованные формы — так ошибаются: по правилу (tení, hací), лишняя i после j
# (dijieron), знак там, где его нет (dió, tuvó), смена гласной не у того лица (pidí, dormió).
BAD = {
    "tener": [["tení"], ["teniste"], ["tenió", "tuvó"], ["tenimos"], ["tenisteis"], ["tenieron"]],
    "estar": [["estuví"], ["estaste"], ["estuvó", "estó"], [], ["estasteis"], ["estaron"]],
    "poder": [["podí"], ["podiste"], ["podió", "pudó"], ["podimos"], ["podisteis"], ["podieron"]],
    "poner": [["poní"], ["poniste"], ["ponió", "pusó"], ["ponimos"], ["ponisteis"], ["ponieron"]],
    "saber": [["sabí"], ["sabiste"], ["sabió", "supó"], ["sabimos"], ["sabisteis"], ["sabieron"]],
    "hacer": [["hací"], ["haciste"], ["hició", "hico"], ["hacimos"], ["hacisteis"], ["hacieron"]],
    "querer": [["querí"], ["queriste"], ["querió", "quisó"], ["querimos"], ["queristeis"], ["querieron"]],
    "venir": [["viní"], ["veniste"], ["venió", "vinó"], [], ["venisteis"], ["venieron"]],
    "decir": [["dijí"], ["deciste"], ["dició", "dijó"], [], ["decisteis"], ["dijieron", "dicieron"]],
    "traer": [["traí"], ["traíste"], ["trayó", "trajó"], [], ["traísteis"], ["trajieron", "trayeron"]],
    "traducir": [["traducí"], ["traduciste", "tradijiste"], ["tradució", "tradujó"], [], ["traducisteis"],
                 ["tradujieron", "traducieron"]],
    "ser": [["fuí"], ["fueste"], ["fué"], [], ["fuísteis"], ["fuieron"]],
    "ir": [["fuí"], ["fueste"], ["fué"], [], ["fuísteis"], ["fuieron"]],
    "dar": [["dí"], ["daste"], ["dió"], [], ["dísteis", "dasteis"], ["daron"]],
    "ver": [["ví"], [], ["vió"], [], ["vísteis"], []],
    "pedir": [["pidí"], ["pidiste"], ["pedió"], ["pidimos"], ["pidisteis"], ["pedieron"]],
    "mentir": [["mintí"], ["mintiste"], ["mentió"], ["mintimos"], ["mentísteis"], ["mentieron"]],
    "dormir": [["durmí"], ["durmiste"], ["dormió"], ["durmimos"], ["dormísteis"], ["dormieron"]],
}


# Настоящее глаголов прошлых уроков с особыми формами (ловушка «не то время»).
PRES_REG = {"volver": ["vuelvo", "vuelves", "vuelve", "volvemos", "volvéis", "vuelven"]}


def pret(inf: str) -> list[str]:
    """Прошедшее любого глагола: неправильные — из PRET, правильные — по правилу (common)."""
    return PRET.get(inf) or preterite(inf)


def g(m: str, f: str, pl: str) -> list[str]:
    """Русское прошедшее для 6 форм: «был|была» у я, ты, он/она; «были» у мы, вы/Вы, они."""
    return [f"{m}|{f}"] * 3 + [pl] * 3


# ---------- Лица ----------

DROP = {"yo", "tú", "nosotros", "vosotros"}   # без местоимения, как в основных фразах урока
NO_Q = {"yo", "nosotros", "nosotras"}         # «Я ходил в кино?» — вопрос самому себе, не даём
WH_WHO = ["tú", "él", "ella", "usted", "vosotros", "vosotras", "ellos", "ellas", "ustedes"]
ME_BAD = {"yo", "nosotros", "nosotras"}                       # «me» при этих лицах — не то
TE_BAD = {"tú", "vosotros", "vosotras", "usted", "ustedes"}   # «te» при этих лицах — не то

RU_DAT = {"yo": "мне", "tú": "тебе", "él": "ему", "ella": "ей", "usted": "Вам", "nosotros": "нам",
          "nosotras": "нам", "vosotros": "вам", "vosotras": "вам", "ellos": "им", "ellas": "им",
          "ustedes": "Вам"}
RU_GEN = {"yo": "меня", "tú": "тебя", "él": "его", "ella": "её", "usted": "Вас", "nosotros": "нас",
          "nosotras": "нас", "vosotros": "вас", "vosotras": "вас", "ellos": "их", "ellas": "их",
          "ustedes": "Вас"}
RU_U = {"yo": "у меня", "tú": "у тебя", "él": "у него", "ella": "у неё", "usted": "у Вас",
        "nosotros": "у нас", "nosotras": "у нас", "vosotros": "у вас", "vosotras": "у вас",
        "ellos": "у них", "ellas": "у них", "ustedes": "у Вас"}
POSS = {"yo": "mis", "tú": "tus", "él": "sus", "ella": "sus", "usted": "sus", "nosotros": "nuestros",
        "nosotras": "nuestros", "vosotros": "vuestros", "vosotras": "vuestros", "ellos": "sus",
        "ellas": "sus", "ustedes": "sus"}

# Подлежащее-существительное вместо él, ella, ellos.
NOUNS = {
    "niño": dict(who="él", es="el niño", ru="ребёнок", dat="ребёнку", gen="ребёнка"),
    "padre": dict(who="él", es="mi padre", ru="мой отец", dat="моему отцу", gen="моего отца"),
    "director": dict(who="él", es="el director", ru="директор", dat="директору", gen="директора"),
    "pedro": dict(who="él", es="Pedro", ru="Педро", dat="Педро", gen="Педро"),
    "maria": dict(who="ella", es="María", ru="Мария", dat="Марии", gen="Марии", fem=True),
    "ana": dict(who="ella", es="Ana", ru="Ана", dat="Ане", gen="Аны", fem=True),
    "amiga": dict(who="ella", es="mi amiga", ru="моя подруга", dat="моей подруге", gen="моей подруги",
                  fem=True),
    "padres": dict(who="ellos", es="mis padres", ru="мои родители", dat="моим родителям",
                   gen="моих родителей"),
    "tuspadres": dict(who="ellos", es="tus padres", ru="твои родители", dat="твоим родителям",
                      gen="твоих родителей"),
    "niños": dict(who="ellos", es="los niños", ru="дети", dat="детям", gen="детей"),
    "amigos": dict(who="ellos", es="mis amigos", ru="мои друзья", dat="моим друзьям", gen="моих друзей"),
}
ADULTS = ["padre", "director", "pedro", "maria", "ana", "amiga", "padres", "tuspadres", "amigos"]

# ---------- Когда ----------


def T(es: str, ru: str, x=(), day: bool = False) -> dict:
    return {"es": es, "ru": ru, "x": list(x), "day": day}


DAY_NAMES = [  # es, «в …», «по …», им. падеж, род (для «был/была/было»)
    ("lunes", "в понедельник", "по понедельникам", "понедельник", "m"),
    ("martes", "во вторник", "по вторникам", "вторник", "m"),
    ("miércoles", "в среду", "по средам", "среда", "f"),
    ("jueves", "в четверг", "по четвергам", "четверг", "m"),
    ("viernes", "в пятницу", "по пятницам", "пятница", "f"),
    ("sábado", "в субботу", "по субботам", "суббота", "f"),
    ("domingo", "в воскресенье", "по воскресеньям", "воскресенье", "n"),
]
DAYS = [T(f"el {d}", v, ["en", "los"], day=True) for d, v, _, _, _ in DAY_NAMES]
WEEKEND = [T("el fin de semana", "в выходные", ["en", "los"], day=True)]
RECENT = [T("ayer", "вчера", ["anteayer"]), T("anteayer", "позавчера", ["ayer"]),
          T("hace dos días", "два дня назад", ["durante"]), T("hace tres días", "три дня назад", ["durante"])]
LONG = [T("la semana pasada", "на прошлой неделе", ["pasado"]),
        T("el mes pasado", "в прошлом месяце", ["pasada"]),
        T("el año pasado", "в прошлом году", ["pasada"]),
        T("el verano pasado", "прошлым летом", ["pasada"]),
        T("hace una semana", "неделю назад", ["durante"]),
        T("hace un mes", "месяц назад", ["durante"]),
        T("hace dos años", "два года назад", ["durante"])]
DUR_DAYS = [T("durante dos días", "в течение двух дней", ["hace"]),
            T("durante tres días", "в течение трёх дней", ["hace"]),
            T("durante cinco días", "в течение пяти дней", ["hace"]),
            T("durante una semana", "в течение недели", ["hace"])]
DUR_MONTH = [T("durante una semana", "в течение недели", ["hace"]),
             T("durante dos semanas", "в течение двух недель", ["hace"]),
             T("durante un mes", "в течение месяца", ["hace"])]
DUR_YEARS = [T("durante un año", "в течение года", ["hace"]),
             T("durante dos años", "в течение двух лет", ["hace"]),
             T("durante tres años", "в течение трёх лет", ["hace"]),
             T("durante cinco años", "в течение пяти лет", ["hace"]),
             T("durante diez años", "в течение десяти лет", ["hace"])]
# d — день (дни недели чаще), w — выходные, l — давно, D/M/Y — «в течение» дней/недель/лет
TIMES = {"d": DAYS + DAYS + RECENT, "w": WEEKEND, "l": LONG, "D": DUR_DAYS, "M": DUR_MONTH, "Y": DUR_YEARS}


def pick_time(cats: str, rng: random.Random) -> dict | None:
    pool = [t for c in cats for t in TIMES.get(c, [])]
    return rng.choice(pool) if pool else None


# ---------- Сборка фразы ----------


def fem_for(who: str, noun: dict | None, rng: random.Random) -> bool:
    """Женский род в русском прошедшем: ella, nosotras…; у «я» и «ты» — иногда (Я плохо спала)."""
    if noun:
        return bool(noun.get("fem"))
    if PERSONS[who].get("fem"):
        return True
    return who in ("yo", "tú") and rng.random() < 0.35


def rpast(forms: list[str], who: str, fem: bool) -> str:
    f = forms[PERSONS[who]["ru_form"]]
    if "|" in f:
        m, w = f.split("|", 1)
        return w if fem else m
    return f


def sentence(words: list[str], q: bool) -> str:
    body = cap(" ".join(words))
    return f"¿{body}?" if q else f"{body}."


def ru_sentence(body: str, time_ru: str, q: bool, time_first: bool) -> str:
    if time_ru:
        body = f"{time_ru} {body}" if time_first and not q else f"{body} {time_ru}"
    return cap(body) + ("?" if q else ".")


def variants(S: list, V: list, R: list, Tw: list, q: bool, time_first: bool):
    """Порядок слов. S — подлежащее, V — (no) + me/te/lo + глагол, R — остальное, Tw — «когда».
    Утверждение: «когда» в начале или в конце (второе — в alt). Вопрос: «когда» в конце;
    в alt — «когда» в начале и глагол перед подлежащим (¿Pidió usted un café?)."""
    base = S + V + R
    if not q:
        if not Tw:
            return base, []
        return (Tw + base, [base + Tw]) if time_first else (base + Tw, [Tw + base])
    alts = [Tw + base] if Tw else []
    if S:
        inv = V + S + R
        alts.append(inv + Tw)
        if Tw:
            alts.append(Tw + inv)
    return base + Tw, alts


def traps(verb: str, who: str, words: list[str], rng: random.Random, pronoun: bool, more=(),
          inner: str | None = None, neg: bool = False) -> list[str]:
    """2–4 ловушки: форма другого лица; неправильно образованная форма или настоящее время;
    чужое местоимение (если местоимение есть в ответе); ловушка дополнения или «когда»."""
    ans = {w.lower() for w in words}
    fi = PERSONS[who]["form"]
    conf = confused_forms(PRET[verb], who, 2, exclude=ans)
    bad = [b for b in BAD[verb][fi] if b not in ans]
    pres = PRES[verb][fi] if PRES[verb][fi] not in ans else None
    r = rng.random()
    if bad and r < 0.7:
        second = [rng.choice(bad)]
    elif pres and r < 0.9:
        second = [pres]
    else:
        second = conf[1:2] or ([pres] if pres else [])
    rest = ([rng.choice(bad)] if bad else []) + ([pres] if pres else []) + conf[1:]
    pron = []
    if pronoun:
        tw = TWIN.get(who)
        if tw and tw not in ans and rng.random() < 0.7:
            pron = [tw]
        else:
            t = pronoun_trap(who, rng, exclude=ans)
            pron = [t] if t else []
    extra_obj = [x for x in more if x]
    first_obj = ([inner] if inner else []) + extra_obj[:1]
    if inner and extra_obj and rng.random() < 0.5:
        first_obj.reverse()
    order = conf[:1] + second + pron + first_obj + rest + extra_obj[1:]
    if not neg and rng.random() < 0.1:
        order.insert(3, "no")
    out = uniq([x for x in order if x and x.lower() not in ans])
    return out[: max(2, min(4, 12 - len(words)))]


def O(es: str = "", ru: str = "", **kw) -> dict:
    """Дополнение. es — после глагола ({poss} → mis/tus/sus…), ru — по-русски после глагола.
    pre — по-русски перед «не» и глаголом (ничего, хорошо, мне); cl — me/te/lo перед глаголом;
    rv / rv_no — свои русские формы глагола (для отрицания); ru_no — русское дополнение в отрицании;
    kinds — yes no q qno; t — какие слова времени подходят (d w l D M Y), treq — без него никак;
    x — ловушки дополнения; inner — глагол после tener que / poder / querer (ловушка tuve que fui);
    not_who — с какими лицами нельзя; nouns — какие существительные-подлежащие подходят;
    no_gen — в отрицании «Меня не было дома»."""
    d = {"es": es, "ru": ru, "kinds": "yes no q", "t": "d"}
    d.update(kw)
    return d


def kind_for(obj: dict, kind: str) -> str | None:
    ks = obj["kinds"].split()
    if kind in ks:
        return kind
    if kind == "q" and "qno" in ks:
        return "qno"
    return None


def ru_std(fr, obj, who, neg, noun, fem, rng) -> str:
    if neg and obj.get("no_gen"):
        gen = noun["gen"] if noun else RU_GEN[who]
        return f"{gen} не было {obj['ru']}"
    if neg:
        forms = obj.get("rv_no") or fr.get("rv_no") or obj.get("rv") or fr["rv"]
        after = obj.get("ru_no", obj["ru"])
    else:
        forms = obj.get("rv") or fr["rv"]
        after = obj["ru"]
    subj = noun["ru"] if noun else PERSONS[who]["ru"]
    parts = [subj, obj.get("pre", ""), "не" if neg else "", rpast(forms, who, fem), after]
    return " ".join(p for p in parts if p)


def ru_tq(fr, obj, who, neg, noun, fem, rng) -> str:
    dat = noun["dat"] if noun else RU_DAT[who]
    inf = obj.get("ru_no", obj["ru"]) if neg else obj["ru"]
    return f"{dat} {'не ' if neg else ''}пришлось {inf}"


def ru_tg(fr, obj, who, neg, noun, fem, rng) -> str:
    dat = noun["dat"] if noun else RU_DAT[who]
    verb = "захотелось" if not neg and rng.random() < 0.4 else "хотелось"
    return f"{dat} {'не ' if neg else ''}{verb} {obj['ru']}"


def ru_tf(fr, obj, who, neg, noun, fem, rng) -> str:
    u = f"у {noun['gen']}" if noun else RU_U[who]
    return f"{u} {'не было температуры' if neg else 'была температура'}"


def conj_phrase(fr: dict, who: str, kind: str, obj: dict, rng: random.Random, time=None, noun=None):
    """Фраза «(когда) + кто + (no) + глагол + дополнение» — или None, если вышло длинно."""
    verb = fr["verb"]
    fi = PERSONS[who]["form"]
    neg = kind in ("no", "qno")
    q = kind in ("q", "qno")
    fem = fem_for(who, noun, rng)
    S = noun["es"].split() if noun else ([] if who in DROP else [who])
    V = (["no"] if neg else []) + ([obj["cl"]] if obj.get("cl") else []) + [PRET[verb][fi]]
    R = obj["es"].replace("{poss}", POSS[who]).split()
    Tw = time["es"].split() if time else []
    if time and len(S + V + R + Tw) > 8:
        time, Tw = None, []
    n = len(S + V + R + Tw)
    if n < 2 or n > 8:
        return None
    time_first = bool(time) and rng.random() < 0.5
    main, alts = variants(S, V, R, Tw, q, time_first)
    body = (fr.get("ru_fn") or ru_std)(fr, obj, who, neg, noun, fem, rng)
    ru = ru_sentence(body, time["ru"] if time else "", q, time_first)
    more = list(obj.get("x", []))
    if obj.get("poss"):
        more.insert(0, POSS[who][:-1])  # mis → mi: «свои родители» — много
    if time and time["x"]:
        more.append(rng.choice(time["x"]))
    inner = pret(obj["inner"])[fi] if obj.get("inner") else None
    ex = traps(verb, who, main, rng, pronoun=bool(S) and not noun, more=more, inner=inner, neg=neg)
    topics = list(fr["topics"]) + list(obj.get("topics", [])) + (["days"] if time and time["day"] else [])
    return P(ru, sentence(main, q), ex, who=who, verb=verb, topics=topics,
             hint=PERSONS[who].get("hint"), alt=[sentence(a, q) for a in alts])


# ---------- Повторы и столкновения ----------


def norm(text: str) -> str:
    mark = "?" if "?" in text else "."
    return mark + " ".join(re.sub(r"[¿?¡!.,]", " ", text.lower()).split())


class Sink:
    """Собирает фразы: не берёт повтор (в том числе с основными фразами и их alt, и те же слова
    в другом порядке) и одинаковый русский текст с подсказкой у разных ответов."""

    def __init__(self, core: list[dict]):
        self.items: list[dict] = []
        self.keys: set = set()
        self.bags: set = set()
        self.prompts: set = set()
        for p in core:
            self._register(p)

    @staticmethod
    def _keys(p: dict) -> list[str]:
        return [norm(x) for x in [p["es"]] + p.get("alt", [])]

    @staticmethod
    def _bag(p: dict) -> tuple:
        k = norm(p["es"])
        return k[0], tuple(sorted(k[1:].split()))

    @staticmethod
    def _prompt(p: dict) -> tuple:
        return p["ru"].strip(), (p.get("hint") or "").strip()

    def _register(self, p: dict) -> None:
        self.keys.update(self._keys(p))
        self.bags.add(self._bag(p))
        self.prompts.add(self._prompt(p))

    def add(self, p: dict | None) -> bool:
        if p is None:
            return False
        if any(k in self.keys for k in self._keys(p)) or self._bag(p) in self.bags:
            return False
        if self._prompt(p) in self.prompts:
            return False
        self._register(p)
        self.items.append(p)
        return True


def pick_noun(allowed, who: str, obj_es: str, rng: random.Random, p: float):
    words = obj_es.lower().split()
    cands = [k for k in allowed if NOUNS[k]["who"] == who and NOUNS[k]["es"].split()[-1].lower() not in words]
    if cands and rng.random() < p:
        return NOUNS[rng.choice(cands)]
    return None


def gen_frame(fr: dict, rng: random.Random, sink: Sink, p_time: float = 0.4, p_noun: float = 0.3) -> None:
    """Все лица × утверждение, отрицание, вопрос; на каждое — reps дополнений, реже бывшие — раньше."""
    usage: Counter = Counter()
    for who in WHO:
        for kind in ("yes", "no", "q"):
            if kind == "q" and who in NO_Q:
                continue
            cands = []
            for i, o in enumerate(fr["objs"]):
                k = kind_for(o, kind)
                if k and who not in o.get("not_who", ()):
                    cands.append((i, o, k))
            rng.shuffle(cands)
            cands.sort(key=lambda c: usage[c[0]])
            made = 0
            for i, o, k in cands:
                if made >= fr.get("reps", 1):
                    break
                noun = pick_noun(o.get("nouns", fr.get("nouns", [])), who, o["es"], rng, p_noun)
                time = pick_time(o["t"], rng) if o["t"] and (o.get("treq") or rng.random() < p_time) else None
                ok = sink.add(conj_phrase(fr, who, k, o, rng, time, noun))
                if not ok and (noun or time):
                    ok = sink.add(conj_phrase(fr, who, k, o, rng, time if o.get("treq") else None, None))
                if ok:
                    usage[i] += 1
                    made += 1


# ---------- Глаголы урока и подходящие дополнения ----------

PRINES = g("принёс", "принесла", "принесли")
PRIEHAL = g("приехал", "приехала", "приехали")
PODARIL = g("подарил", "подарила", "подарили")
ZAKAZAL = g("заказал", "заказала", "заказали")
POSTAVIL = g("поставил", "поставила", "поставили")
SMOTREL = g("смотрел", "смотрела", "смотрели")
EZDIL = g("ездил", "ездила", "ездили")
KIDS = ["niño", "niños"]

FRAMES = [
    # ----- основа с u -----
    dict(verb="estar", topics=["u"], rv=g("был", "была", "были"), reps=2,
         nouns=["padre", "director", "maria", "ana", "padres", "amigos"], objs=[
             O("en casa", "дома", t="dw", x=["a"], no_gen=True, nouns=ADULTS + KIDS),
             O("en el cine", "в кино", t="dw", x=["al"]),
             O("en el banco", "в банке", x=["al"]),
             O("en el hotel", "в отеле", t="dwD", x=["al"]),
             O("en el museo", "в музее", t="dw", x=["al"]),
             O("en el parque", "в парке", t="dw", x=["al"], nouns=ADULTS + KIDS),
             O("en el teatro", "в театре", t="dw", x=["al"]),
             O("en Madrid", "в Мадриде", t="dwlM", x=["a"]),
             O("en España", "в Испании", t="lM", x=["a"]),
             O("en la fiesta", "на вечеринке", t="dw", x=["el"]),
             O("en el concierto", "на концерте", t="dw", x=["al"]),
             O("en el hospital", "в больнице", t="dlD", x=["al"]),
             O("en el campo", "в деревне", t="wlM", x=["al"]),
             O("en la universidad", "в университете", x=["a"]),
             O("en el restaurante", "в ресторане", t="dw", x=["al"]),
             O("en Argentina", "в Аргентине", t="lM", x=["a"]),
             O("en Inglaterra", "в Англии", t="lM", x=["a"]),
             O("en el mercado", "на рынке", x=["al"]),
             O("en la cafetería", "в кафе", t="dw", x=["a"]),
         ]),
    dict(verb="poder", topics=["u"], rv=g("смог", "смогла", "смогли"), reps=2,
         nouns=["padre", "director", "maria", "ana", "padres", "amigos"], objs=[
             O("venir", "прийти", inner="venir", t="dw"),
             O("dormir", "уснуть", inner="dormir", nouns=ADULTS + KIDS),
             O("trabajar", "работать", inner="trabajar"),
             O("ayudar", "помочь", inner="ayudar"),
             O("llamar", "позвонить", inner="llamar"),
             O("pagar la cuenta", "оплатить счёт", inner="pagar", x=["el"]),
             O("traducir el documento", "перевести документ", inner="traducir"),
             O("terminar", "закончить", inner="terminar"),
             O("ir al médico", "пойти к врачу", inner="ir", nouns=ADULTS + KIDS),
             O("ir a la fiesta", "пойти на вечеринку", inner="ir", t="dw"),
             O("hablar con el director", "поговорить с директором", inner="hablar",
               nouns=["padre", "maria", "ana", "padres", "amigos"]),
             O("comprar un regalo", "купить подарок", inner="comprar", t="dw"),
             O("estudiar", "позаниматься", inner="estudiar", nouns=ADULTS + KIDS),
             O("descansar", "отдохнуть", inner="descansar", t="dw"),
             O("salir", "выйти", inner="salir"),
             O("leer la carta", "прочитать письмо", inner="leer", x=["el"]),
             O("abrir la puerta", "открыть дверь", inner="abrir", t="", x=["el"], nouns=ADULTS + KIDS),
             O("comer", "поесть", inner="comer", nouns=ADULTS + KIDS),
             O("volver a casa", "вернуться домой", inner="volver", x=["en"]),
             O("abrir la maleta", "открыть чемодан", inner="abrir", t="", x=["el"]),
         ]),
    dict(verb="poner", topics=["u"], rv=g("положил", "положила", "положили"), reps=1,
         nouns=["padre", "director", "maria", "ana", "niño"], objs=[
             O("el bolso en la mesa", "сумку на стол", t="", x=["la"]),
             O("las llaves en el bolso", "ключи в сумку", t="", x=["los"]),
             O("el dinero en el monedero", "деньги в кошелёк", t="", x=["los"]),
             O("los documentos en la mesa", "документы на стол", t="", x=["las"]),
             O("la taza en la mesa", "чашку на стол", rv=POSTAVIL, t="", x=["el"]),
             O("el regalo en la mesa", "подарок на стол", t="", x=["a"]),
             O("la carta en el bolso", "письмо в сумку", t="", x=["el"]),
             O("las llaves en la mesa", "ключи на стол", t="", x=["los"]),
             O("el ordenador en la mesa", "компьютер на стол", rv=POSTAVIL, t="", x=["la"]),
             O("la maleta en el coche", "чемодан в машину", t="", x=["el"]),
             O("el paquete en la mesa", "посылку на стол", t="", x=["la"]),
             O("el monedero en el bolso", "кошелёк в сумку", t="", x=["la"]),
             O("el pan en la mesa", "хлеб на стол", t="", x=["a"]),
         ]),
    dict(verb="saber", topics=["u"], rv=g("узнал", "узнала", "узнали"), reps=1,
         nouns=["padre", "director", "maria", "ana", "padres", "amigos"], objs=[
             O("la verdad", "правду", t="dl", x=["el"]),
             O("las noticias", "новости", x=["los"]),
             O("el secreto", "тайну", t="dl", x=["la"]),
             O("todo", "", pre="всё", kinds="yes q", t=""),
             O("nada", "", pre="ничего", kinds="no qno"),
         ]),
    # ----- основа с i -----
    dict(verb="hacer", topics=["i"], rv=g("сделал", "сделала", "сделали"), reps=2,
         nouns=["padre", "maria", "ana", "padres", "amigos"], objs=[
             O("los deberes", "домашнюю работу", x=["las"], nouns=["niño", "maria", "ana", "pedro", "niños"]),
             O("todo", "всё", kinds="yes q", t=""),
             O("nada", "", pre="ничего", kinds="no qno", t="dw"),
             O("nada especial", "ничего особенного", rv=g("делал", "делала", "делали"), kinds="no qno",
               t="dw", x=["especiales"]),
             O("deporte", "спортом", rv=g("занимался", "занималась", "занимались"), t="dwl", x=["el"]),
             O("la cama", "кровать", rv=g("заправил", "заправила", "заправили"), t="", x=["el"],
               nouns=["niño", "maria", "ana", "pedro"]),
             O("café", "кофе", rv=g("сварил", "сварила", "сварили"), t=""),
             O("el trabajo", "работу", x=["la"]),
             O("bien", "это хорошо", cl="lo", kinds="yes q", t="", x=["la"]),
             O("mal", "это плохо", cl="lo", kinds="yes q", t="", x=["la"]),
             O("", "это", cl="lo", kinds="yes q", treq=True, x=["la"]),
         ]),
    dict(verb="querer", topics=["i"], rv=g("хотел", "хотела", "хотели"),
         rv_no=g("захотел", "захотела", "захотели"), reps=2,
         nouns=["padre", "director", "maria", "ana", "padres", "amigos"], objs=[
             O("comer", "есть", kinds="no qno", inner="comer", nouns=ADULTS + KIDS),
             O("venir", "прийти", kinds="no qno", inner="venir", t="dw"),
             O("ayudar", "помочь", ru_no="помогать", inner="ayudar"),
             O("pagar la cuenta", "оплатить счёт", inner="pagar", x=["de"]),
             O("hablar con el director", "поговорить с директором", ru_no="говорить с директором",
               inner="hablar", nouns=["padre", "maria", "ana", "padres", "amigos"]),
             O("decir la verdad", "сказать правду", ru_no="говорить правду", inner="decir"),
             O("ir al médico", "пойти к врачу", ru_no="идти к врачу", inner="ir", nouns=ADULTS + KIDS),
             O("bailar", "потанцевать", ru_no="танцевать", inner="bailar", x=["de"]),
             O("ir al cine", "пойти в кино", ru_no="идти в кино", inner="ir", t="dw"),
             O("salir", "выйти", ru_no="выходить", inner="salir"),
             O("volver a casa", "вернуться домой", ru_no="возвращаться домой", inner="volver"),
             O("dormir", "поспать", ru_no="спать", inner="dormir", nouns=KIDS),
             O("traducir el documento", "перевести документ", ru_no="переводить документ", inner="traducir"),
             O("trabajar", "работать", inner="trabajar", x=["de"]),
         ]),
    dict(verb="venir", topics=["i"], rv=g("пришёл", "пришла", "пришли"), reps=2,
         nouns=["padres", "tuspadres", "director", "padre", "maria", "ana", "amigos", "pedro"], objs=[
             O("", ""),
             O("a la fiesta", "на вечеринку", t="dw", x=["al"]),
             O("al concierto", "на концерт", t="dw", x=["a"]),
             O("a las nueve", "в девять", x=["en"]),
             O("a las ocho", "в восемь", x=["en"]),
             O("a las diez", "в десять", x=["en"]),
             O("a la una", "в час", x=["las"]),
             O("con {poss} padres", "с родителями", t="dw", poss=True, nouns=[]),
             O("del cine", "из кино", x=["al"], nouns=ADULTS + KIDS),
             O("del médico", "от врача", x=["al"], nouns=ADULTS + KIDS),
             O("a Madrid", "в Мадрид", rv=PRIEHAL, t="dwl", x=["en"]),
             O("a España", "в Испанию", rv=PRIEHAL, t="l", x=["en"]),
             O("en coche", "на машине", rv=PRIEHAL, x=["a"]),
             O("con María", "с Марией", t="dw", x=["a"]),
             O("con un amigo", "с другом", t="dw", x=["una"]),
             O("al hotel", "в отель", x=["en"]),
         ]),
    # ----- основа с j -----
    dict(verb="decir", topics=["j"], rv=g("сказал", "сказала", "сказали"), reps=2,
         nouns=["padre", "director", "maria", "ana", "padres", "amigos", "pedro", "niño"], objs=[
             O("la verdad", "правду", x=["el"]),
             O("nada", "", pre="ничего", kinds="no qno"),
             O("gracias", "спасибо", t="", x=["las"]),
             O("la verdad", "мне правду", cl="me", not_who=ME_BAD, x=["el"]),
             O("la verdad", "тебе правду", cl="te", not_who=TE_BAD, x=["el"]),
             O("nada", "", pre="мне ничего", cl="me", kinds="no qno", not_who=ME_BAD),
             O("nada", "", pre="тебе ничего", cl="te", kinds="no qno", not_who=TE_BAD),
             O("gracias", "мне спасибо", cl="me", t="", not_who=ME_BAD, x=["las"]),
         ]),
    dict(verb="traer", topics=["j"], rv=PRINES, reps=2,
         nouns=["padres", "tuspadres", "padre", "maria", "ana", "director", "amigos", "pedro"], objs=[
             O("un regalo", "подарок", t="dw", x=["una"]),
             O("los documentos", "документы", x=["las"]),
             O("las llaves", "ключи", x=["los"]),
             O("el bolso", "сумку", x=["la"]),
             O("el dinero", "деньги", x=["los"]),
             O("pan", "хлеб", nouns=ADULTS + KIDS),
             O("agua", "воду", nouns=ADULTS + KIDS),
             O("cerveza", "пиво", t="dw"),
             O("café", "кофе"),
             O("leche", "молоко", nouns=ADULTS + KIDS),
             O("el paquete", "посылку", x=["la"]),
             O("la maleta", "чемодан", x=["el"]),
             O("el ordenador", "компьютер", x=["la"]),
             O("la carta", "письмо", x=["el"]),
             O("nada", "", pre="ничего", kinds="no qno", t="dw"),
             O("un regalo", "мне подарок", cl="me", t="dw", not_who=ME_BAD, x=["una"]),
             O("un regalo", "тебе подарок", cl="te", t="dw", not_who=TE_BAD, x=["una"]),
         ]),
    dict(verb="traducir", topics=["j"], rv=g("перевёл", "перевела", "перевели"), reps=2,
         nouns=["director", "maria", "ana", "padre", "amigos"], objs=[
             O("el documento", "документ", t="dl", x=["la"]),
             O("la carta", "письмо", x=["el"]),
             O("el poema", "стихотворение", t="dl", x=["la"]),
             O("la novela", "роман", t="l", x=["el"]),
             O("las noticias", "новости", x=["los"]),
             O("los documentos", "документы", x=["las"]),
             O("todo", "всё", kinds="yes q", t=""),
             O("nada", "", pre="ничего", kinds="no qno"),
         ]),
    # ----- ser, ir, dar, ver -----
    dict(verb="ir", topics=["fui"], rv=g("ходил", "ходила", "ходили"), reps=2,
         nouns=["padres", "tuspadres", "padre", "maria", "ana", "director", "amigos", "pedro"], objs=[
             O("al cine", "в кино", t="dw", x=["en"], nouns=ADULTS + KIDS),
             O("al médico", "к врачу", x=["en"], nouns=ADULTS + KIDS),
             O("al banco", "в банк", x=["en"]),
             O("al parque", "в парк", t="dw", x=["en"], nouns=ADULTS + KIDS),
             O("al museo", "в музей", t="dw", x=["en"], nouns=ADULTS + KIDS),
             O("al teatro", "в театр", t="dw", x=["en"]),
             O("al concierto", "на концерт", t="dw", x=["en"]),
             O("a la fiesta", "на вечеринку", t="dw", x=["al"]),
             O("al mercado", "на рынок", x=["en"]),
             O("al supermercado", "в супермаркет", x=["en"]),
             O("a la farmacia", "в аптеку", x=["al"]),
             O("a la tienda", "в магазин", x=["al"]),
             O("a la universidad", "в университет", x=["al"]),
             O("al hospital", "в больницу", t="dl", x=["en"]),
             O("al restaurante", "в ресторан", t="dw", x=["en"]),
             O("al bar", "в бар", t="dw", x=["en"]),
             O("a la cafetería", "в кафе", t="dw", x=["al"]),
             O("a Madrid", "в Мадрид", rv=EZDIL, t="dwl", x=["en"]),
             O("a España", "в Испанию", rv=EZDIL, t="l", x=["en"]),
             O("a Argentina", "в Аргентину", rv=EZDIL, t="l", x=["en"]),
             O("a Inglaterra", "в Англию", rv=EZDIL, t="l", x=["en"]),
             O("al campo", "в деревню", rv=EZDIL, t="wl", x=["en"], nouns=ADULTS + KIDS),
             O("a casa", "домой", rv=g("пошёл", "пошла", "пошли"), x=["en"], nouns=ADULTS + KIDS),
         ]),
    dict(verb="dar", topics=["fui"], rv=g("дал", "дала", "дали"), reps=2,
         nouns=["padres", "tuspadres", "padre", "maria", "ana", "director", "amigos", "pedro"], objs=[
             O("una fiesta", "вечеринку", rv=g("устроил", "устроила", "устроили"), t="dwl", x=["un"]),
             O("un concierto", "концерт", t="dwl", x=["una"], nouns=["maria", "ana", "pedro", "amigos"]),
             O("las gracias", "", rv=g("поблагодарил", "поблагодарила", "поблагодарили"), t="", x=["los"]),
             O("un regalo", "тебе подарок", cl="te", rv=PODARIL, t="dw", not_who=TE_BAD, x=["una"]),
             O("un regalo", "мне подарок", cl="me", rv=PODARIL, t="dw", not_who=ME_BAD, x=["una"]),
             O("un bolso", "мне сумку", cl="me", rv=PODARIL, t="dw", not_who=ME_BAD, x=["una"]),
             O("la llave", "мне ключ", cl="me", not_who=ME_BAD, x=["el"]),
             O("la llave", "тебе ключ", cl="te", not_who=TE_BAD, x=["el"]),
             O("el dinero", "мне деньги", cl="me", not_who=ME_BAD, x=["los"]),
             O("el dinero", "тебе деньги", cl="te", not_who=TE_BAD, x=["los"]),
             O("los documentos", "мне документы", cl="me", not_who=ME_BAD, x=["las"]),
             O("el bolso", "тебе сумку", cl="te", not_who=TE_BAD, x=["la"]),
         ]),
    dict(verb="ver", topics=["fui"], rv=g("видел", "видела", "видели"), reps=2,
         nouns=["director", "padre", "maria", "ana", "padres", "amigos", "pedro", "niño"], objs=[
             O("a María", "Марию", t="dwl", x=["la"]),
             O("a Pedro", "Педро", t="dwl", x=["el"]),
             O("a Ana", "Ану", t="dwl", x=["la"]),
             O("al director", "директора", x=["el"]),
             O("al médico", "врача", x=["el"]),
             O("al niño", "ребёнка", x=["el"]),
             O("a tus padres", "твоих родителей", t="dw", not_who=TE_BAD, x=["tu"]),
             O("el concierto", "концерт", rv=SMOTREL, t="dw", x=["al"]),
             O("las noticias", "новости", rv=SMOTREL, x=["los"]),
             O("el regalo", "подарок", x=["la"]),
             O("el bolso", "сумку", x=["la"]),
             O("el coche", "машину", x=["la"]),
             O("nada", "", pre="ничего", kinds="no qno"),
             O("todo", "", pre="всё", kinds="yes q", t=""),
         ]),
    # ----- e → i, o → u у «он» и «они» -----
    dict(verb="pedir", topics=["ei"], rv=g("попросил", "попросила", "попросили"), reps=2,
         nouns=["padre", "director", "maria", "ana", "padres", "amigos", "pedro"], objs=[
             O("la cuenta", "счёт", x=["el"]),
             O("un café", "кофе", rv=ZAKAZAL, x=["una"]),
             O("una cerveza", "пиво", rv=ZAKAZAL, t="dw", x=["un"]),
             O("agua", "воды", nouns=ADULTS + KIDS),
             O("pan", "хлеба", nouns=ADULTS + KIDS),
             O("un vaso de agua", "стакан воды", x=["una"], nouns=ADULTS + KIDS),
             O("una taza de café", "чашку кофе", rv=ZAKAZAL, x=["un"]),
             O("carne", "мясо", rv=ZAKAZAL),
             O("la llave", "ключ", x=["el"]),
             O("leche", "молока", nouns=ADULTS + KIDS),
         ]),
    dict(verb="mentir", topics=["ei"], rv=g("солгал", "солгала", "солгали"), reps=1,
         nouns=ADULTS + KIDS, objs=[
             O("", ""),
             O("a {poss} padres", "родителям", poss=True, nouns=[]),
             O("al director", "директору", x=["el"]),
             O("a María", "Марии", x=["la"]),
             O("", "", pre="мне", cl="me", not_who=ME_BAD),
             O("", "", pre="тебе", cl="te", not_who=TE_BAD),
             O("al médico", "врачу", x=["el"]),
         ]),
    dict(verb="dormir", topics=["ei"], rv=g("спал", "спала", "спали"), reps=2,
         nouns=["padre", "maria", "ana", "padres", "pedro", "niño", "niños"], objs=[
             O("bien", "", pre="хорошо", kinds="yes q", x=["mal"]),
             O("mal", "", pre="плохо", kinds="yes q", x=["bien"]),
             O("mucho", "", pre="много", kinds="yes q", t="dw", x=["muy"]),
             O("nada", "", pre="совсем", kinds="no qno"),
             O("", "", kinds="no qno"),
             O("en el hotel", "в отеле", x=["al"]),
             O("en casa", "дома", t="dw", x=["a"]),
             O("en el sofá", "на диване", x=["la"]),
             O("ocho horas", "восемь часов", kinds="yes q", x=["hora"]),
             O("dos horas", "два часа", kinds="yes q", x=["hora"]),
             O("cinco horas", "пять часов", kinds="yes q", x=["hora"]),
             O("diez horas", "десять часов", kinds="yes q", x=["hora"]),
             O("en el campo", "в деревне", t="w", x=["al"]),
             O("en el coche", "в машине", x=["la"]),
         ]),
    # ----- tener que, tener ganas de, tener fiebre -----
    dict(verb="tener", topics=["tener", "u"], rv=None, ru_fn=ru_tq, reps=2,
         nouns=["padre", "director", "maria", "ana", "padres", "amigos"], objs=[
             O("que ir al médico", "пойти к врачу", ru_no="идти к врачу", inner="ir", x=["de"], nouns=ADULTS + KIDS),
             O("que ir al banco", "пойти в банк", ru_no="идти в банк", inner="ir", x=["de"]),
             O("que trabajar", "работать", inner="trabajar", t="dw", x=["de"]),
             O("que esperar", "ждать", inner="esperar", x=["de"]),
             O("que pagar la cuenta", "оплатить счёт", ru_no="оплачивать счёт", inner="pagar", x=["de"]),
             O("que volver a casa", "вернуться домой", ru_no="возвращаться домой", inner="volver", x=["de"], nouns=ADULTS + KIDS),
             O("que traducir el documento", "перевести документ", ru_no="переводить документ", inner="traducir", x=["de"]),
             O("que estudiar", "заниматься", inner="estudiar", t="dw", x=["de"], nouns=ADULTS + KIDS),
             O("que salir", "уйти", ru_no="уходить", inner="salir", x=["de"]),
             O("que llamar al director", "позвонить директору", ru_no="звонить директору", inner="llamar", x=["de"],
               nouns=["padre", "maria", "ana", "padres", "amigos"]),
             O("que comprar un regalo", "купить подарок", ru_no="покупать подарок", inner="comprar", t="dw", x=["de"]),
             O("que vender el coche", "продать машину", ru_no="продавать машину", inner="vender", t="dl", x=["de"]),
             O("que cambiar de trabajo", "сменить работу", ru_no="менять работу", inner="cambiar", t="l", x=["el"]),
             O("que escribir una carta", "написать письмо", ru_no="писать письмо", inner="escribir", x=["de"]),
             O("que hablar con el director", "поговорить с директором", ru_no="говорить с директором", inner="hablar", x=["de"],
               nouns=["padre", "maria", "ana", "padres", "amigos"]),
             O("que decir la verdad", "сказать правду", ru_no="говорить правду", inner="decir", x=["de"]),
             O("que pagar", "платить", inner="pagar", x=["de"]),
             O("que alquilar un coche", "арендовать машину", inner="alquilar", t="dw", x=["de"]),
             O("que traer los documentos", "принести документы", ru_no="приносить документы", inner="traer", x=["de"]),
             O("que abrir la maleta", "открыть чемодан", ru_no="открывать чемодан", inner="abrir", x=["de"]),
             O("que dormir en el hotel", "спать в отеле", inner="dormir", x=["de"]),
         ]),
    dict(verb="tener", topics=["tener", "u"], rv=None, ru_fn=ru_tg, reps=2,
         nouns=["padre", "director", "maria", "ana", "padres", "amigos", "niño", "niños"], objs=[
             O("ganas de bailar", "танцевать", inner="bailar", t="dw", x=["que"]),
             O("ganas de cantar", "петь", inner="cantar", t="dw", x=["que"]),
             O("ganas de comer", "есть", inner="comer", x=["que"]),
             O("ganas de trabajar", "работать", inner="trabajar", x=["que"]),
             O("ganas de salir", "выходить", inner="salir", t="dw", x=["que"]),
             O("ganas de leer", "читать", inner="leer", x=["que"]),
             O("ganas de dormir", "спать", inner="dormir", x=["que"]),
             O("ganas de pasear", "гулять", inner="pasear", t="dw", x=["que"]),
             O("ganas de estudiar", "заниматься", inner="estudiar", x=["que"]),
             O("ganas de ir al cine", "идти в кино", inner="ir", t="dw", x=["que"]),
             O("ganas de ir a la fiesta", "идти на вечеринку", inner="ir", t="dw", x=["que"]),
             O("ganas de hablar", "разговаривать", inner="hablar", x=["que"]),
             O("ganas de viajar", "путешествовать", inner="viajar", t="l", x=["que"]),
             O("ganas de volver a casa", "возвращаться домой", inner="volver", x=["que"]),
             O("ganas de descansar", "отдыхать", inner="descansar", t="dw", x=["que"]),
             O("ganas de correr", "бегать", inner="correr", x=["que"]),
             O("ganas de jugar", "играть", inner="jugar", x=["que"]),
         ]),
    dict(verb="tener", topics=["tener", "u"], rv=None, ru_fn=ru_tf, reps=2,
         nouns=["niño", "padre", "director", "maria", "ana", "niños", "padres"], objs=[
             O("fiebre", "", t="d", treq=True, x=["la"]),
             O("fiebre", "", t="D", treq=True, kinds="yes q"),
             O("fiebre", "", t="", x=["la"]),
         ]),
]

# «Я очень его любила» — querer + lo/la + mucho (mucho — после глагола).
FRAMES.append(dict(verb="querer", topics=["i"], rv=g("любил", "любила", "любили"), reps=1, nouns=ADULTS, objs=[
    O("mucho", "", pre="очень его", cl="lo", kinds="yes q", t="", x=["muy"]),
    O("mucho", "", pre="очень её", cl="la", kinds="yes q", t="", x=["muy"]),
]))

VERB_TOPIC = {"tener": "u", "estar": "u", "poder": "u", "poner": "u", "saber": "u", "hacer": "i", "querer": "i",
              "venir": "i", "decir": "j", "traer": "j", "traducir": "j", "ser": "fui", "ir": "fui", "dar": "fui",
              "ver": "fui", "pedir": "ei", "mentir": "ei", "dormir": "ei"}

# ---------- ser + профессия: Fui profesor. Mi padre fue director. ----------

JOBS = [  # испанский: м. ед., ж. ед., м. мн., ж. мн. | русский тв. падеж: м. ед., ж. ед., м. мн., ж. мн.
    ("profesor profesora profesores profesoras",
     "преподавателем преподавательницей преподавателями преподавательницами"),
    ("maestro maestra maestros maestras", "учителем учительницей учителями учительницами"),
    ("médico médica médicos médicas", "врачом врачом врачами врачами"),
    ("traductor traductora traductores traductoras", "переводчиком переводчицей переводчиками переводчицами"),
    ("abogado abogada abogados abogadas", "адвокатом адвокатом адвокатами адвокатами"),
    ("director directora directores directoras", "директором директором директорами директорами"),
    ("camarero camarera camareros camareras", "официантом официанткой официантами официантками"),
    ("cocinero cocinera cocineros cocineras", "поваром поваром поварами поварами"),
    ("periodista periodista periodistas periodistas", "журналистом журналисткой журналистами журналистками"),
    ("estudiante estudiante estudiantes estudiantes", "студентом студенткой студентами студентками"),
    ("programador programadora programadores programadoras",
     "программистом программистом программистами программистами"),
    ("economista economista economistas economistas", "экономистом экономистом экономистами экономистами"),
    ("peluquero peluquera peluqueros peluqueras", "парикмахером парикмахером парикмахерами парикмахерами"),
    ("dependiente dependienta dependientes dependientas", "продавцом продавщицей продавцами продавщицами"),
]
JOB_NOUNS = ["padre", "pedro", "maria", "ana", "amiga", "padres", "amigos"]


def gen_ser_jobs(rng: random.Random, sink: Sink) -> None:
    """ser + профессия без артикля (урок 7): Fui profesora. Ellos fueron médicos."""
    jobs = JOBS[:]
    rng.shuffle(jobs)
    k = 0
    for who in WHO:
        for kind in ("yes", "no", "q"):
            if kind == "q" and who in NO_Q:
                continue
            for _ in range(3):  # другая профессия, если вышел повтор
                es_job, ru_job = (s.split() for s in jobs[k % len(jobs)])
                k += 1
                noun = pick_noun(JOB_NOUNS, who, "", rng, 0.3)
                fem = fem_for(who, noun, rng)
                plural = PERSONS[who]["form"] >= 3
                idx = (2 if plural else 0) + (1 if fem else 0)
                neg = kind == "no"
                q = kind == "q"
                fi = PERSONS[who]["form"]
                S = noun["es"].split() if noun else ([] if who in DROP else [who])
                V = (["no"] if neg else []) + [PRET["ser"][fi]]
                R = [es_job[idx]]
                time = rng.choice(DUR_YEARS) if not neg and rng.random() < 0.35 else None
                Tw = time["es"].split() if time else []
                time_first = bool(time) and rng.random() < 0.3
                main, alts = variants(S, V, R, Tw, q, time_first)
                subj = noun["ru"] if noun else PERSONS[who]["ru"]
                body = " ".join(x for x in [subj, "не" if neg else "", rpast(g("был", "была", "были"), who, fem),
                                            ru_job[idx]] if x)
                ru = ru_sentence(body, time["ru"] if time else "", q, time_first)
                art = ("unas" if fem else "unos") if plural else ("una" if fem else "un")
                more = [art, PRET["estar"][fi]] + ([rng.choice(time["x"])] if time else [])
                ex = traps("ser", who, main, rng, pronoun=bool(S) and not noun, more=more, neg=neg)
                if sink.add(P(ru, sentence(main, q), ex, who=who, verb="ser", topics=["fui"],
                              hint=PERSONS[who].get("hint"), alt=[sentence(a, q) for a in alts])):
                    break


# ---------- Вопросы со словом: ¿Qué hiciste el domingo? ¿Dónde pusiste las llaves? ----------

BYL, HODIL, SKAZAL = g("был", "была", "были"), g("ходил", "ходила", "ходили"), g("сказал", "сказала", "сказали")
PRISHEL, SPAL, UZNAL = g("пришёл", "пришла", "пришли"), g("спал", "спала", "спали"), g("узнал", "узнала", "узнали")
WH = [  # ru: {S} — кто, {V} — глагол, {O} — дополнение, {D} — кому; «когда» добавляется в конец
    dict(verb="hacer", wh="Qué", ru="Что {S} {V}", rv=g("делал", "делала", "делали"), t="dw", treq=True,
         nouns=ADULTS + KIDS),
    dict(verb="hacer", wh="Qué", ru="Что {S} {V}", rv=g("сделал", "сделала", "сделали"), nouns=ADULTS + KIDS),
    dict(verb="estar", wh="Dónde", ru="Где {S} {V}", rv=BYL, t="dw", x=["adónde"]),
    dict(verb="ir", wh="Adónde", ru="Куда {S} {V}", rv=HODIL, t="dw", x=["cuándo"]),
    dict(verb="decir", wh="Qué", ru="Что {S} {V}", rv=SKAZAL, x=["quién"]),
    dict(verb="decir", wh="Qué", cl="te", ru="Что {S} тебе {V}", rv=SKAZAL, who=["él", "ella", "ellos", "ellas"],
         x=["me"]),
    dict(verb="traer", wh="Qué", ru="Что {S} {V}", rv=PRINES, t="dw", x=["quién"]),
    dict(verb="traer", wh="Qué", cl="te", ru="Что {S} тебе {V}", rv=PRINES, who=["él", "ella", "ellos", "ellas"],
         x=["me"]),
    dict(verb="pedir", wh="Qué", ru="Что {S} {V}", rv=g("попросил", "попросила", "попросили"), x=["quién"]),
    dict(verb="traducir", wh="Qué", ru="Что {S} {V}", rv=g("перевёл", "перевела", "перевели"), x=["quién"]),
    dict(verb="poner", wh="Dónde", ru="Куда {S} {V} {O}", rv=g("положил", "положила", "положили"), objs=[
        ("el bolso", "сумку", ["la"]), ("las llaves", "ключи", ["los"]), ("el dinero", "деньги", ["los"]),
        ("los documentos", "документы", ["las"]), ("el regalo", "подарок", ["la"]),
        ("la carta", "письмо", ["el"]), ("el monedero", "кошелёк", ["la"])], x=["cuándo"]),
    dict(verb="venir", wh="Por qué", neg=True, ru="Почему {S} не {V}", rv=PRISHEL, t="dw", x=["porque"]),
    dict(verb="venir", wh="Cuándo", ru="Когда {S} {V}", rv=PRISHEL, x=["dónde"]),
    dict(verb="venir", wh="A qué hora", ru="Во сколько {S} {V}", rv=PRISHEL, t="d", x=["en"]),
    dict(verb="venir", wh="Con quién", ru="С кем {S} {V}", rv=PRISHEL, t="dw", x=["de"]),
    dict(verb="mentir", wh="Por qué", ru="Почему {S} {V}", rv=g("солгал", "солгала", "солгали"), x=["porque"],
         nouns=ADULTS + KIDS),
    dict(verb="poder", wh="Por qué", neg=True, ru="Почему {S} не {V} {O}", rv=g("смог", "смогла", "смогли"),
         objs=[("venir", "прийти", ["@venir"]), ("dormir", "уснуть", ["@dormir"]),
               ("ayudar", "помочь", ["@ayudar"]), ("llamar", "позвонить", ["@llamar"])], t="d", x=["porque"]),
    dict(verb="decir", wh="Por qué", neg=True, es="la verdad", ru="Почему {S} не {V} правду", rv=SKAZAL,
         x=["porque"]),
    dict(verb="dormir", wh="Dónde", ru="Где {S} {V}", rv=SPAL, t="d", x=["adónde"], nouns=ADULTS + KIDS),
    dict(verb="dormir", wh="Cuántas horas", ru="Сколько часов {S} {V}", rv=SPAL, t="d", x=["cuántos"],
         nouns=ADULTS + KIDS),
    dict(verb="ver", wh="Qué", ru="Что {S} {V}", rv=g("видел", "видела", "видели"), t="d", x=["quién"],
         nouns=ADULTS + KIDS),
    dict(verb="saber", wh="Cuándo", es="la verdad", ru="Когда {S} {V} правду", rv=UZNAL, x=["dónde"]),
    dict(verb="saber", wh="Cómo", es="la verdad", ru="Как {S} {V} правду", rv=UZNAL, x=["qué"]),
    dict(verb="estar", wh="Cuántos días", ru="Сколько дней {S} {V} {O}", rv=BYL, objs=[
        ("en Madrid", "в Мадриде", ["a"]), ("en España", "в Испании", ["a"]), ("en el hotel", "в отеле", ["al"]),
        ("en el hospital", "в больнице", ["al"]), ("en Argentina", "в Аргентине", ["a"]),
        ("en Inglaterra", "в Англии", ["a"]), ("en el campo", "в деревне", ["al"])], x=["cuántas"]),
    dict(verb="ir", wh="Con quién", ru="С кем {S} {V} {O}", rv=HODIL, objs=[
        ("al cine", "в кино", ["en"]), ("al concierto", "на концерт", ["en"]), ("a la fiesta", "на вечеринку", ["al"]),
        ("al teatro", "в театр", ["en"]), ("al museo", "в музей", ["en"]), ("al parque", "в парк", ["en"])],
         t="dw", x=["de"]),
    dict(verb="ir", wh="Cuándo", ru="Когда {S} {V} {O}", rv=EZDIL, objs=[
        ("a Madrid", "в Мадрид", ["en"]), ("a España", "в Испанию", ["en"]), ("a Argentina", "в Аргентину", ["en"]),
        ("a Inglaterra", "в Англию", ["en"])], x=["dónde"]),
    dict(verb="tener", wh="Por qué", ru="Почему {D} пришлось {O}", objs=[
        ("que salir", "уйти", ["@salir"]), ("que volver a casa", "вернуться домой", ["@volver"]),
        ("que trabajar", "работать", ["@trabajar"]), ("que esperar", "ждать", ["@esperar"]),
        ("que pagar", "платить", ["@pagar"]), ("que ir al médico", "пойти к врачу", ["@ir"])],
         t="d", x=["de"], topics=["tener", "u"]),
    dict(verb="hacer", wh="Por qué", neg=True, es="los deberes", ru="Почему {S} не {V} домашнюю работу",
         rv=g("сделал", "сделала", "сделали"), x=["porque"], nouns=["niño", "niños", "pedro", "maria", "ana"]),
    dict(verb="querer", wh="Por qué", neg=True, ru="Почему {S} не {V} {O}", rv=g("захотел", "захотела", "захотели"),
         objs=[("venir", "прийти", ["@venir"]), ("comer", "есть", ["@comer"]), ("ayudar", "помогать", ["@ayudar"]),
               ("bailar", "танцевать", ["@bailar"]), ("pagar", "платить", ["@pagar"])], x=["porque"],
         nouns=ADULTS + KIDS),
    dict(verb="dar", wh="Qué", cl="te", ru="Что {S} тебе {V}", rv=PODARIL, who=["él", "ella", "ellos", "ellas"],
         x=["me"]),
]


def wh_phrase(item: dict, who: str, rng: random.Random, noun=None, obj=None, time=None):
    verb = item["verb"]
    fi = PERSONS[who]["form"]
    fem = fem_for(who, noun, rng)
    S = noun["es"].split() if noun else ([] if who in DROP else [who])
    o_es, o_ru, o_x = obj if obj else (item.get("es", ""), "", [])
    words = (item["wh"].split() + (["no"] if item.get("neg") else []) + ([item["cl"]] if item.get("cl") else [])
             + [PRET[verb][fi]] + S + o_es.split())
    Tw = time["es"].split() if time else []
    if len(words + Tw) > 8:
        time, Tw = None, []
    words += Tw
    if len(words) > 8:
        return None
    tpl = item["ru"]
    if noun and tpl.endswith("{S} {V}"):  # Что сказал директор?
        tpl = tpl[: -len("{S} {V}")] + "{V} {S}"
    body = tpl.format(S=noun["ru"] if noun else PERSONS[who]["ru"],
                      V=rpast(item["rv"], who, fem) if item.get("rv") else "",
                      O=o_ru, D=noun["dat"] if noun else RU_DAT[who])
    ru = ru_sentence(body, time["ru"] if time else "", True, False)
    # «@venir» — форма этого глагола у того же лица: ¿Por qué no pudiste vin…? → viniste
    o_x = [pret(x[1:])[fi] if x.startswith("@") else x for x in o_x]
    more = list(o_x) + list(item.get("x", [])) + ([rng.choice(time["x"])] if time and time["x"] else [])
    ex = traps(verb, who, words, rng, pronoun=bool(S) and not noun, more=more, neg=True)
    topics = item.get("topics", [VERB_TOPIC[verb]]) + (["days"] if time and time["day"] else [])
    return P(ru, sentence(words, True), ex, who=who, verb=verb, topics=topics, hint=PERSONS[who].get("hint"))


def gen_wh(rng: random.Random, sink: Sink) -> None:
    for item in WH:
        objs = item.get("objs") or [None]
        order = objs[:]
        rng.shuffle(order)
        k = 0
        for who in item.get("who", WH_WHO):
            for _ in range(len(objs) + 1):
                obj = order[k % len(order)]
                k += 1
                o_es = obj[0] if obj else item.get("es", "")
                noun = pick_noun(item.get("nouns", ADULTS), who, o_es, rng, 0.4)
                time = None
                if item.get("t") and (item.get("treq") or rng.random() < 0.45):
                    time = pick_time(item["t"], rng)
                if sink.add(wh_phrase(item, who, rng, noun, obj, time)):
                    break
                if noun and sink.add(wh_phrase(item, who, rng, None, obj, time)):
                    break


# ---------- ¿Quién…? — глагол как у «он» ----------

QUIEN = [  # глагол, после глагола, по-русски, отрицание, me/te
    ("traer", "los documentos", "Кто принёс документы", False, None),
    ("traer", "las llaves", "Кто принёс ключи", False, None),
    ("traer", "pan", "Кто принёс хлеб", False, None),
    ("traer", "cerveza", "Кто принёс пиво", False, None),
    ("traer", "el dinero", "Кто принёс деньги", False, None),
    ("traer", "la maleta", "Кто принёс чемодан", False, None),
    ("hacer", "los deberes", "Кто сделал домашнюю работу", False, None),
    ("hacer", "café", "Кто сварил кофе", False, None),
    ("hacer", "todo", "Кто сделал всё", False, None),
    ("hacer", "la cama", "Кто заправил кровать", False, None),
    ("venir", "", "Кто пришёл", False, None),
    ("venir", "", "Кто не пришёл", True, None),
    ("venir", "a la fiesta", "Кто пришёл на вечеринку", False, None),
    ("venir", "con María", "Кто пришёл с Марией", False, None),
    ("decir", "la verdad", "Кто сказал правду", False, None),
    ("decir", "la verdad", "Кто не сказал правду", True, None),
    ("pedir", "la cuenta", "Кто попросил счёт", False, None),
    ("pedir", "un café", "Кто заказал кофе", False, None),
    ("pedir", "una cerveza", "Кто заказал пиво", False, None),
    ("traducir", "el documento", "Кто перевёл документ", False, None),
    ("traducir", "la carta", "Кто перевёл письмо", False, None),
    ("traducir", "el poema", "Кто перевёл стихотворение", False, None),
    ("dar", "la llave", "Кто дал тебе ключ", False, "te"),
    ("dar", "el bolso", "Кто дал тебе сумку", False, "te"),
    ("dar", "el dinero", "Кто дал тебе деньги", False, "te"),
    ("dar", "una fiesta", "Кто устроил вечеринку", False, None),
    ("poner", "las llaves en la mesa", "Кто положил ключи на стол", False, None),
    ("poner", "el bolso en la mesa", "Кто положил сумку на стол", False, None),
    ("dormir", "en el sofá", "Кто спал на диване", False, None),
    ("dormir", "mal", "Кто плохо спал", False, None),
    ("mentir", "", "Кто солгал", False, None),
    ("ir", "al médico", "Кто ходил к врачу", False, None),
    ("ir", "a la fiesta", "Кто ходил на вечеринку", False, None),
    ("ir", "al banco", "Кто ходил в банк", False, None),
    ("estar", "en casa", "Кто был дома", False, None),
    ("estar", "en el hotel", "Кто был в отеле", False, None),
    ("poder", "venir", "Кто не смог прийти", True, None),
    ("poder", "ayudar", "Кто смог помочь", False, None),
    ("tener", "fiebre", "У кого была температура", False, None),
    ("tener", "que trabajar", "Кому пришлось работать", False, None),
    ("tener", "que pagar la cuenta", "Кому пришлось оплатить счёт", False, None),
    ("tener", "ganas de bailar", "Кому захотелось танцевать", False, None),
    ("ver", "al director", "Кто видел директора", False, None),
    ("ver", "el bolso", "Кто видел сумку", False, None),
    ("saber", "la verdad", "Кто узнал правду", False, None),
    ("querer", "venir", "Кто не захотел прийти", True, None),
    ("querer", "pagar", "Кто не захотел платить", True, None),
]


def gen_quien(rng: random.Random, sink: Sink) -> None:
    for verb, obj, ru, neg, cl in QUIEN:
        time = pick_time("d", rng) if rng.random() < 0.35 and obj != "todo" else None
        for t in ([time, None] if time else [None]):
            words = (["Quién"] + (["no"] if neg else []) + ([cl] if cl else []) + [PRET[verb][2]] + obj.split()
                     + (t["es"].split() if t else []))
            if len(words) > 8:
                continue
            more = ["qué"] + ([rng.choice(t["x"])] if t else [])
            if obj.split()[:1] == ["que"]:
                more.insert(0, "de")
            ex = traps(verb, "él", words, rng, pronoun=False, more=more, neg=True)
            topics = [VERB_TOPIC[verb]] + (["tener"] if verb == "tener" else []) + (["days"] if t and t["day"] else [])
            # Кто вчера принёс хлеб? У кого вчера была…? Но без дополнения — в конце: Кто пришёл в среду?
            head = 2 if ru.startswith("У кого") else 1 if obj else len(ru.split())
            w = ru.split()
            text = " ".join(w[:head] + ([t["ru"]] if t else []) + w[head:]) + "?"
            if sink.add(P(text, sentence(words, True), ex, who="él", verb=verb, topics=topics)):
                break


# ---------- Дни недели ----------


def gen_misc(rng: random.Random, sink: Sink) -> None:
    """Hoy es martes. Ayer fue domingo. La fiesta fue el viernes. El lunes fue un día especial."""
    was = {"m": "был", "f": "была", "n": "было"}
    for d, _, _, nom, gen in DAY_NAMES:
        sink.add(P(f"Сегодня {nom}.", f"Hoy es {d}.", ["el", "fue", "está"], verb="ser", topics=["days"]))
        sink.add(P(f"Вчера {was[gen]} {nom}.", f"Ayer fue {d}.", ["el", "es", "fui"], verb="ser",
                   topics=["fui", "days"]))
        sink.add(P(f"{cap(nom)} {was[gen]} особенным днём.", f"El {d} fue un día especial.",
                   ["una", "fui", "en"], who="él", verb="ser", topics=["fui", "days"]))
    sink.add(P("Какой сегодня день?", "¿Qué día es hoy?", ["fue", "el", "cuándo"], verb="ser", topics=["days"]))
    sink.add(P("Какой вчера был день?", "¿Qué día fue ayer?", ["es", "el", "fui"], verb="ser",
               topics=["fui", "days"]))
    sink.add(P("Вчера был особенный день.", "Ayer fue un día especial.", ["una", "fui", "es"], who="él",
               verb="ser", topics=["fui"], alt=["Fue un día especial ayer."]))
    sink.add(P("Позавчера был особенный день.", "Anteayer fue un día especial.", ["una", "fui", "ayer"],
               who="él", verb="ser", topics=["fui"], alt=["Fue un día especial anteayer."]))
    sink.add(P("Это был особенный день?", "¿Fue un día especial?", ["una", "fui", "es"], who="él", verb="ser",
               topics=["fui"]))
    for ev_es, ev_ru, w, who in (("la fiesta", "вечеринка", "была", "ella"), ("el concierto", "концерт", "был", "él")):
        days = DAYS + WEEKEND
        for t in days:
            sink.add(P(f"{cap(ev_ru)} {w} {t['ru']}.", f"{cap(ev_es)} fue {t['es']}.",
                       ["fui", rng.choice(t["x"]), rng.choice(["estuvo", "fueron"])], who=who, verb="ser",
                       topics=["fui", "days"]))
        for t in rng.sample(days, 4):
            sink.add(P(f"{cap(ev_ru)} {w} {t['ru']}?", f"¿{cap(ev_es)} fue {t['es']}?",
                       ["fui", rng.choice(t["x"]), "estuvo"], who=who, verb="ser", topics=["fui", "days"],
                       alt=[f"¿Fue {ev_es} {t['es']}?"]))
        sink.add(P(f"Когда {w} {ev_ru}?", f"¿Cuándo fue {ev_es}?", ["fui", "fueron", "dónde"], who=who,
                   verb="ser", topics=["fui"]))
        sink.add(P(f"Где {w} {ev_ru}?", f"¿Dónde fue {ev_es}?", ["fui", "estuvo", "adónde"], who=who,
                   verb="ser", topics=["fui"]))


def ru6(s: str) -> list[str]:
    return s.split()


HAB = [  # «по понедельникам» — настоящее: инфинитив, формы, русские формы, es, ru, перед глаголом, виды
    ("trabajar", present("trabajar"), ru6("работаю работаешь работает работаем работаете работают"), "", "", "",
     "yes no q"),
    ("trabajar", present("trabajar"), ru6("работаю работаешь работает работаем работаете работают"), "en casa",
     "дома", "", "yes no q"),
    ("descansar", present("descansar"), ru6("отдыхаю отдыхаешь отдыхает отдыхаем отдыхаете отдыхают"), "", "", "",
     "yes no q"),
    ("estudiar", present("estudiar"), ru6("учу учишь учит учим учите учат"), "español", "испанский", "",
     "yes no q"),
    ("ir", PRES["ir"], ru6("хожу ходишь ходит ходим ходите ходят"), "al cine", "в кино", "", "yes no q"),
    ("ir", PRES["ir"], ru6("хожу ходишь ходит ходим ходите ходят"), "al mercado", "на рынок", "", "yes no q"),
    ("ir", PRES["ir"], ru6("хожу ходишь ходит ходим ходите ходят"), "al teatro", "в театр", "", "yes no q"),
    ("bailar", present("bailar"), ru6("танцую танцуешь танцует танцуем танцуете танцуют"), "salsa", "сальсу", "",
     "yes no q"),
    ("practicar", present("practicar"),
     ru6("занимаюсь занимаешься занимается занимаемся занимаетесь занимаются"), "deporte", "спортом", "",
     "yes no q"),
    ("comer", present("comer"), ru6("ем ешь ест едим едите едят"), "en casa", "дома", "", "yes no q"),
    ("llamar", present("llamar"), ru6("звоню звонишь звонит звоним звоните звонят"), "a {poss} padres",
     "родителям", "", "yes no q"),
    ("dormir", PRES["dormir"], ru6("сплю спишь спит спим спите спят"), "mucho", "", "много", "yes q"),
    ("pasear", present("pasear"), ru6("гуляю гуляешь гуляет гуляем гуляете гуляют"), "por el parque", "по парку",
     "", "yes no q"),
]

DPAST = [  # «в понедельник» — прошедшее правильных глаголов (уроки 8–9)
    ("trabajar", g("работал", "работала", "работали"), "", ""),
    ("estudiar", g("занимался", "занималась", "занимались"), "", ""),
    ("descansar", g("отдыхал", "отдыхала", "отдыхали"), "", ""),
    ("bailar", g("танцевал", "танцевала", "танцевали"), "salsa", "сальсу"),
    ("comer", g("ел", "ела", "ели"), "en casa", "дома"),
    ("volver", g("вернулся", "вернулась", "вернулись"), "a casa", "домой"),
    ("llegar", g("пришёл", "пришла", "пришли"), "a casa", "домой"),
    ("comprar", g("купил", "купила", "купили"), "un coche", "машину"),
    ("escribir", g("написал", "написала", "написали"), "una carta", "письмо"),
    ("llamar", g("позвонил", "позвонила", "позвонили"), "a {poss} padres", "родителям"),
]


def day_phrase(who, kind, rng, forms, ru_verb, o_es, o_ru, pre, Tw, t_ru, t_x, other_form):
    """Фраза с днём недели для глаголов прошлых уроков (без ловушек BAD/PRES из PRET)."""
    fi = PERSONS[who]["form"]
    neg, q = kind == "no", kind == "q"
    S = [] if who in DROP else [who]
    V = (["no"] if neg else []) + [forms[fi]]
    R = o_es.replace("{poss}", POSS[who]).split()
    if len(S + V + R + Tw) > 8:
        return None
    time_first = rng.random() < 0.5
    main, alts = variants(S, V, R, Tw, q, time_first)
    body = " ".join(x for x in [PERSONS[who]["ru"], pre, "не" if neg else "", ru_verb, o_ru] if x)
    ru = ru_sentence(body, t_ru, q, time_first)
    ans = {w.lower() for w in main}
    order = confused_forms(forms, who, 1, exclude=ans) + [other_form] + [rng.choice(t_x)]
    if "{poss}" in o_es:
        order.append(POSS[who][:-1])
    if S:
        tw = TWIN.get(who)
        order.append(tw if tw and tw not in ans else pronoun_trap(who, rng, exclude=ans))
    order += confused_forms(forms, who, 2, exclude=ans)[1:]
    ex = uniq([x for x in order if x and x.lower() not in ans])[: max(2, min(4, 12 - len(main)))]
    return P(ru, sentence(main, q), ex, who=who, verb=None, topics=["days"], hint=PERSONS[who].get("hint"),
             alt=[sentence(a, q) for a in alts])


def gen_habitual(rng: random.Random, sink: Sink, per: int = 4) -> None:
    """Los lunes trabajo. ¿Trabajas los sábados? — «по понедельникам», настоящее время."""
    usage: Counter = Counter()
    for who in WHO:
        for kind in ("yes", "no", "q"):
            if kind == "q" and who in NO_Q:
                continue
            cands = [i for i, h in enumerate(HAB) if kind in h[6].split()]
            rng.shuffle(cands)
            cands.sort(key=lambda i: usage[i])
            made = 0
            for i in cands:
                if made >= per:
                    break
                inf, forms, ru_forms, o_es, o_ru, pre, _ = HAB[i]
                d, _, por, _, _ = rng.choice(DAY_NAMES)
                plural = d if d.endswith("s") else d + "s"
                t_x = ["el", "en"] + ([d] if plural != d else [])
                fi = PERSONS[who]["form"]
                p = day_phrase(who, kind, rng, forms, ru_forms[PERSONS[who]["ru_form"]], o_es, o_ru, pre,
                               ["los", plural], por, t_x, pret(inf)[fi])
                if p:
                    p["verb"] = inf
                if sink.add(p):
                    usage[i] += 1
                    made += 1


def gen_days_past(rng: random.Random, sink: Sink, per: int = 2) -> None:
    """El lunes trabajé. ¿Qué…? — «в понедельник», прошедшее правильных глаголов."""
    usage: Counter = Counter()
    for who in WHO:
        for kind in ("yes", "no", "q"):
            if kind == "q" and who in NO_Q:
                continue
            cands = list(range(len(DPAST)))
            rng.shuffle(cands)
            cands.sort(key=lambda i: usage[i])
            made = 0
            for i in cands:
                if made >= per:
                    break
                inf, ru_forms, o_es, o_ru = DPAST[i]
                t = rng.choice(DAYS + WEEKEND)
                fi = PERSONS[who]["form"]
                p = day_phrase(who, kind, rng, pret(inf), rpast(ru_forms, who, fem_for(who, None, rng)), o_es, o_ru,
                               "", t["es"].split(), t["ru"], t["x"], PRES_REG.get(inf, present(inf))[fi])
                if p:
                    p["verb"] = inf
                if sink.add(p):
                    usage[i] += 1
                    made += 1


# ---------- Сверка с теорией и проверка фраз ----------


def walk(x):
    if isinstance(x, dict):
        yield x
        for v in x.values():
            yield from walk(v)
    elif isinstance(x, list):
        for v in x:
            yield from walk(v)


def verify(core: list[dict]) -> None:
    """Формы PRET = формы из theory.json (drill и таблицы conj) и из основных фраз; BAD — не настоящие формы."""
    theory = json.loads((LESSONS / f"lesson-{LESSON:02d}" / "theory.json").read_text(encoding="utf-8"))
    errors, n_theory = [], 0
    for b in walk(theory):
        if b.get("type") == "drill":
            for v in b.get("verbs", []):
                if v.get("es") in PRET:
                    n_theory += 1
                    if v["forms"] != PRET[v["es"]]:
                        errors.append(f"drill {v['es']}: {v['forms']} ≠ {PRET[v['es']]}")
        if b.get("type") == "conj":
            forms = [re.sub(r"==|\*\*|__", "", r.get("form", "")) for r in b.get("rows", [])]
            for name in str(b.get("verb", "")).split(","):
                name = name.strip()
                if name in PRET:
                    n_theory += 1
                    if forms != PRET[name]:
                        errors.append(f"conj {name}: {forms} ≠ {PRET[name]}")
    n_core = 0
    for p in core:
        v, who = p.get("verb"), p.get("who")
        if v in PRET and who and set(p.get("topics", [])) & {"u", "i", "j", "fui", "ei", "tener"}:
            n_core += 1
            if PRET[v][PERSONS[who]["form"]] not in norm(p["es"])[1:].split():
                errors.append(f"основная фраза {p['es']!r}: нет формы {PRET[v][PERSONS[who]['form']]!r}")
    for verb, rows in BAD.items():
        real = set(PRET[verb]) | set(PRES[verb])
        for x in (x for row in rows for x in row):
            if x in real:
                errors.append(f"BAD {verb}: {x!r} — настоящая форма")
    if errors:
        raise SystemExit("Формы не сходятся:\n  " + "\n  ".join(errors))
    print(f"Формы сверены: theory.json — {n_theory} таблиц, основные фразы — {n_core}")


def lint(p: dict) -> list[str]:
    probs = []
    words = norm(p["es"])[1:].split()
    if not 2 <= len(words) <= 8:
        probs.append(f"слов {len(words)}")
    if len(words) + len(p["extra"]) > 12:
        probs.append(f"плиток {len(words) + len(p['extra'])}")
    if not 2 <= len(p["extra"]) <= 4:
        probs.append(f"ловушек {len(p['extra'])}")
    for x in p["extra"]:
        if x.lower() in words:
            probs.append(f"ловушка {x!r} есть в ответе")
    for a in p.get("alt", []):
        if Counter(norm(a)[1:].split()) != Counter(words):
            probs.append(f"alt {a!r} — другие слова")
    return probs


def build() -> list[dict]:
    core = json.loads((LESSONS / f"lesson-{LESSON:02d}" / "practice.json").read_text(encoding="utf-8"))["phrases"]
    verify(core)
    rng = random.Random(20261910)
    sink = Sink(core)
    for fr in FRAMES:
        gen_frame(fr, rng, sink)
    gen_ser_jobs(rng, sink)
    gen_wh(rng, sink)
    gen_quien(rng, sink)
    gen_misc(rng, sink)
    gen_habitual(rng, sink)
    gen_days_past(rng, sink)
    bad = [(p["es"], lint(p)) for p in sink.items if lint(p)]
    for es, probs in bad[:20]:
        print("  ПРОБЛЕМА", es, probs)
    if bad:
        raise SystemExit(f"фраз с проблемами: {len(bad)}")
    by_kind = Counter(norm(p["es"])[0] for p in sink.items)
    print(f"Собрано {len(sink.items)} фраз (вопросов {by_kind['?']}, утверждений и отрицаний {by_kind['.']})")
    return sink.items


if __name__ == "__main__":
    save(LESSON, build())
