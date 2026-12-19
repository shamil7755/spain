"""Урок 14: будущее неправильных глаголов, ir a + глагол, местоимение в конце, вероятность.

Что строится (100 основных фраз — в phrases, остальное — в more):
  • особая основа × 12 лиц × утверждение / отрицание / вопрос: querr-, sabr-, podr- (и habrá),
    pondr-, saldr-, tendr-, vendr-, har-, dir- — с подходящими дополнениями и словами времени;
  • tener: «у меня будет…», tendré hambre — «проголодаюсь», tendré que — «мне придётся»;
  • no haré nada, no diré nada; te diré la verdad, no te haré daño;
  • вопросы со словом: ¿Qué harás mañana? ¿Cuándo vendrás? ¿A qué hora saldréis?…;
  • ir a + глагол — «собираюсь»: утверждение, отрицание, вопрос, вопрос со словом;
  • местоимение в конце: voy a llamarte, podré ayudarte, tendré que llamarte, quiero verte, decírtelo;
  • вероятность: probablemente, seguramente, creo que, supongo que, estoy seguro de que + будущее.

Местоимение-подлежащее: у él, ella, usted, ustedes, nosotras, vosotras, ellos, ellas — всегда; у yo, tú,
nosotros, vosotros его, как в основных фразах, обычно опускают (No podré ir.). Ловушки — неверная основа
(poderé, hacerá, salirá, tenerá), формы настоящего и путаница лиц.

    python -I -X utf8 tools/practice_gen/lesson_14.py
"""
from __future__ import annotations

import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import PERSONS, TWIN, WHO, P, cap, confused_forms, future, present, pronoun_trap, save  # noqa: E402

LESSON = 14
SEED = 20261914
DROP = ("yo", "tú", "nosotros", "vosotros")
FEM = {"ella", "nosotras", "vosotras", "ellas"}
KINDS = ("yes", "no", "q")
ENDS = ["é", "ás", "á", "emos", "éis", "án"]

# ---------- Русские формы ----------
BUD = ["буду", "будешь", "будет", "будем", "будете", "будут"]
RU: dict[str, list[str]] = {}
for _line in """
быть: буду будешь будет будем будете будут
захотеть: захочу захочешь захочет захотим захотите захотят
смочь: смогу сможешь сможет сможем сможете смогут
узнать: узнаю узнаешь узнает узнаем узнаете узнают
положить: положу положишь положит положим положите положат
поставить: поставлю поставишь поставит поставим поставите поставят
накрыть: накрою накроешь накроет накроем накроете накроют
включить: включу включишь включит включим включите включат
выйти: выйду выйдешь выйдет выйдем выйдете выйдут
прийти: приду придёшь придёт придём придёте придут
приехать: приеду приедешь приедет приедем приедете приедут
сделать: сделаю сделаешь сделает сделаем сделаете сделают
приготовить: приготовлю приготовишь приготовит приготовим приготовите приготовят
заправить: заправлю заправишь заправит заправим заправите заправят
собрать: соберу соберёшь соберёт соберём соберёте соберут
сказать: скажу скажешь скажет скажем скажете скажут
причинить: причиню причинишь причинит причиним причините причинят
проголодаться: проголодаюсь проголодаешься проголодается проголодаемся проголодаетесь проголодаются
сдать: сдам сдашь сдаст сдадим сдадите сдадут
собираться: собираюсь собираешься собирается собираемся собираетесь собираются
хотеть: хочу хочешь хочет хотим хотите хотят
мочь: могу можешь может можем можете могут
""".strip().splitlines():
    _name, _forms = _line.split(":")
    RU[_name.strip()] = _forms.split()
assert all(len(f) == 6 for f in RU.values())

DAT = {"yo": "мне", "tú": "тебе", "él": "ему", "ella": "ей", "usted": "Вам", "nosotros": "нам", "nosotras": "нам",
       "vosotros": "вам", "vosotras": "вам", "ellos": "им", "ellas": "им", "ustedes": "Вам"}
U = {"yo": "у меня", "tú": "у тебя", "él": "у него", "ella": "у неё", "usted": "у Вас", "nosotros": "у нас",
     "nosotras": "у нас", "vosotros": "у вас", "vosotras": "у вас", "ellos": "у них", "ellas": "у них",
     "ustedes": "у Вас"}


def ru_v(spec: str, who: str) -> str:
    """«~делать» → «буду делать», «сказать» → «скажу»."""
    i = PERSONS[who]["ru_form"]
    if spec.startswith("~"):
        return f"{BUD[i]} {spec[1:]}"
    return RU[spec][i]


# ---------- Испанские глаголы ----------
VERBS: dict[str, dict] = {}


def irregular(inf: str, stem: str, topic: str, pres: str, past: str) -> None:
    VERBS[inf] = {
        "es": inf, "topic": topic,
        "fut": [stem + e for e in ENDS],
        "wrong": [inf + e for e in ENDS],  # poderé, salirá, tenerán — частая ошибка
        "pres": pres.split(), "past": past.split(),
    }


irregular("querer", "querr", "stem1", "quiero quieres quiere queremos queréis quieren",
          "quise quisiste quiso quisimos quisisteis quisieron")
irregular("saber", "sabr", "stem1", "sé sabes sabe sabemos sabéis saben", "supe supiste supo supimos supisteis supieron")
irregular("poder", "podr", "stem1", "puedo puedes puede podemos podéis pueden",
          "pude pudiste pudo pudimos pudisteis pudieron")
irregular("poner", "pondr", "stem2", "pongo pones pone ponemos ponéis ponen",
          "puse pusiste puso pusimos pusisteis pusieron")
irregular("salir", "saldr", "stem2", "salgo sales sale salimos salís salen", "salí saliste salió salimos salisteis salieron")
irregular("tener", "tendr", "stem2", "tengo tienes tiene tenemos tenéis tienen",
          "tuve tuviste tuvo tuvimos tuvisteis tuvieron")
irregular("venir", "vendr", "stem2", "vengo vienes viene venimos venís vienen",
          "vine viniste vino vinimos vinisteis vinieron")
irregular("hacer", "har", "stem3", "hago haces hace hacemos hacéis hacen", "hice hiciste hizo hicimos hicisteis hicieron")
irregular("decir", "dir", "stem3", "digo dices dice decimos decís dicen", "dije dijiste dijo dijimos dijisteis dijeron")
# poder ↔ poner путают: podré — смогу, pondré — положу
CROSS = {"poder": "poner", "poner": "poder"}

# Обычные глаголы (будущее по правилу урока 13) — в ir a, местоимениях и вероятности.
REG_PRES = {
    "ir": "voy vas va vamos vais van", "jugar": "juego juegas juega jugamos jugáis juegan",
    "aprobar": "apruebo apruebas aprueba aprobamos aprobáis aprueban",
    "contar": "cuento cuentas cuenta contamos contáis cuentan", "dar": "doy das da damos dais dan",
    "ver": "veo ves ve vemos veis ven", "enviar": "envío envías envía enviamos enviáis envían",
    "volver": "vuelvo vuelves vuelve volvemos volvéis vuelven", "cerrar": "cierro cierras cierra cerramos cerráis cierran",
    "estar": "estoy estás está estamos estáis están",
}


def reg_forms(inf: str) -> dict:
    pres = REG_PRES[inf].split() if inf in REG_PRES else present(inf)
    return {"es": inf, "fut": future(inf), "pres": pres}


IR = REG_PRES["ir"].split()


def fut(v: str, who: str) -> str:
    return VERBS[v]["fut"][PERSONS[who]["form"]]


def form_of(v: str, kind: str, who: str) -> str:
    """Форма глагола для ловушки: fut / pres / past / wrong; у обычных — по правилу."""
    if v in VERBS:
        return VERBS[v][kind][PERSONS[who]["form"]]
    return reg_forms(v)[kind][PERSONS[who]["form"]]


# ---------- Сборка ----------

def es_text(words, q: bool = False) -> str:
    s = cap(" ".join(w for w in words if w))
    return f"¿{s}?" if q else f"{s}."


def ru_text(words, q: bool = False) -> str:
    return cap(" ".join(w for w in words if w)) + ("?" if q else ".")


def n_words(es: str) -> int:
    return len(es.strip("¿?¡!.").split())


def answer_of(es: str) -> set[str]:
    return {w.lower() for w in es.strip("¿?¡!.").split()}


def obj_traps(obj: str) -> list[str]:
    w = obj.split()
    if not w:
        return []
    if w[0] == "al":
        return ["el"]
    if w[0] == "del":
        return ["el"]
    if w[:2] == ["a", "la"]:
        return ["al"]
    if w[:2] == ["a", "las"]:
        return ["los"]
    if w[:2] == ["de", "casa"]:
        return ["a"]
    if w[:2] == ["de", "la"]:
        return ["en"]
    if "en" in w[1:]:  # el dinero en el banco → «al banco», la llave en la mesa → «a la mesa»
        i = w.index("en")
        return ["al"] if w[i + 1:i + 2] == ["el"] else ["a"]
    if w[0] == "a" and len(w) == 2 and w[1] in ("España", "Madrid"):
        return ["en"]
    if w[0] == "temprano":
        return ["pronto"]
    if w[0] == "tarde":
        return ["temprano"]
    swap = {"un": "una", "una": "un", "el": "la", "la": "el", "los": "las", "las": "los", "mucho": "mucha",
            "muchos": "muchas"}
    if w[0] in swap:
        return [swap[w[0]]]
    return []


def pron_traps(who: str, rng: random.Random, answer: set[str]) -> list[str]:
    out = []
    twin = TWIN.get(who)
    if twin and twin not in answer:
        out.append(twin)
    t = pronoun_trap(who, rng, exclude=answer | set(out))
    if t:
        out.append(t)
    return out


def finish(ru, es, cands, who=None, verb=None, topics=(), alts=(), hint=None) -> dict:
    words = es.strip("¿?¡!.").split()
    answer = {w.lower() for w in words}
    extra = []
    for c in cands:
        if c and c.lower() not in answer and c not in extra:
            extra.append(c)
    extra = extra[: max(2, min(4, 12 - len(words)))]
    alts = [a for i, a in enumerate(alts) if a and a != es and a not in alts[:i]]
    if hint is None and who:
        hint = PERSONS[who].get("hint")
    return P(ru, es, extra, who=who, verb=verb, topics=topics, hint=hint, alt=alts or None)


def no_pres(v: str, rng: random.Random) -> str:
    """Ловушка без настоящего времени: в вопросах «¿Cuándo viene?», «¿Quién viene mañana?» оно тоже верно."""
    return rng.choice(["past", "cross"]) if v in CROSS else "past"


def stem_traps(v: str, who: str, answer: set[str], rng: random.Random, n_conf: int = 1, other: str | None = None,
               safe: bool = False):
    """Ловушки к форме с особой основой: неверная основа (poderé), путаница лиц, другое время или poder↔poner.
    safe — вопрос или фраза со словом времени: тогда без настоящего («¿Pones la mesa?», «Mañana puedo ir» —
    тоже верно). У venir и salir настоящее не даём никогда («Salimos a las ocho» — это и о будущем)."""
    wrong = [form_of(v, "wrong", who)]
    conf = confused_forms(VERBS[v]["fut"], who, n_conf, exclude=answer)
    risky = safe or v in ("venir", "salir")
    if other is None:
        other = no_pres(v, rng) if risky else rng.choice(["pres", "past"] + (["cross"] if v in CROSS else []))
    o = fut(CROSS[v], who) if other == "cross" else form_of(v, other, who)
    if other != "pres" and risky and o == form_of(v, "pres", who):
        o = None  # salimos — и прошедшее, и настоящее
    return [x for x in wrong + conf + ([o] if o else []) if x.lower() not in answer]


class Out(list):
    def __init__(self):
        super().__init__()
        self.es, self.prompts, self.dup, self.clash = set(), {}, 0, []

    def add(self, p: dict | None) -> None:
        if not p:
            return
        if p["es"] in self.es:
            self.dup += 1
            return
        key = (p["ru"], p.get("hint") or "")
        if key in self.prompts:
            self.clash.append(f"{key} → {self.prompts[key]!r} и {p['es']!r}")
            return
        self.es.add(p["es"])
        self.prompts[key] = p["es"]
        self.append(p)


# ---------- Слова времени ----------
TIMES = [  # испанский, русский, группы, ловушка
    ("mañana", "завтра", "d", "ayer"),
    ("pronto", "скоро", "s", "ayer"),
    ("más tarde", "позже", "s", "ayer"),
    ("después", "потом", "s", "ayer"),
    ("la semana que viene", "на следующей неделе", "dl", "pasada"),
    ("el año que viene", "в следующем году", "l", "pasado"),
    ("el sábado", "в субботу", "d", "ayer"),
    ("el fin de semana", "на выходных", "d", "ayer"),
    ("esta tarde", "сегодня вечером", "d", "este"),
]


def pick_time(groups: str, room: int, rng: random.Random, neg: bool = False, avoid=()):
    if neg:
        groups = groups.replace("s", "")
    cands = [t for t in TIMES if set(t[2]) & set(groups) and len(t[0].split()) <= room and t[0] not in avoid]
    return rng.choice(cands) if cands else None


def ru_timed(core: list, t_ru: str, front: bool, q: bool) -> str:
    if front:
        return ru_text([t_ru] + core, q)
    if t_ru == "скоро":
        return ru_text(core[:1] + ["скоро"] + core[1:], q)
    return ru_text(core + [t_ru], q)


# ---------- Особая основа: глагол + дополнение ----------
# (испанское дополнение, русский глагол, русское дополнение, группы времени, виды y/n/q, русское после «не»)
ACTS = {
    "querer": [
        ("comer", "захотеть", "есть", "s", "ynq", None),
        ("venir", "захотеть", "прийти", "", "ynq", "приходить"),
        ("trabajar", "захотеть", "работать", "", "ynq", None),
        ("tocar la guitarra", "захотеть", "играть на гитаре", "", "ynq", None),
        ("nadar", "захотеть", "плавать", "", "ynq", None),
        ("bailar", "захотеть", "танцевать", "", "ynq", None),
        ("ver la película", "захотеть", "посмотреть фильм", "", "ynq", "смотреть фильм"),
        ("jugar al tenis", "захотеть", "играть в теннис", "", "ynq", None),
        ("vender la casa", "захотеть", "продать дом", "", "ynq", "продавать дом"),
        ("comprar un coche", "захотеть", "купить машину", "", "ynq", "покупать машину"),
        ("estudiar", "захотеть", "учиться", "", "ynq", None),
        ("un café", "захотеть", "кофе", "s", "yq", None),
    ],
    "saber": [
        ("la verdad", "узнать", "правду", "sd", "ynq", None),
        ("el resultado", "узнать", "результат", "sd", "ynq", None),
        ("la noticia", "узнать", "новость", "sd", "ynq", None),
        ("nadar", "~уметь", "плавать", "l", "ynq", None),
        ("tocar la guitarra", "~уметь", "играть на гитаре", "l", "ynq", None),
        ("español", "~знать", "испанский", "l", "ynq", None),
    ],
    "poder": [
        ("ir", "смочь", "пойти", "d", "ynq", None),
        ("venir", "смочь", "прийти", "d", "ynq", None),
        ("trabajar", "смочь", "работать", "d", "ynq", None),
        ("nadar", "смочь", "плавать", "", "ynq", None),
        ("ahorrar dinero", "смочь", "копить деньги", "", "ynq", None),
        ("pagar", "смочь", "заплатить", "", "ynq", None),
        ("pagar la cena", "смочь", "заплатить за ужин", "", "ynq", None),
        ("comprar un coche", "смочь", "купить машину", "l", "ynq", None),
        ("estudiar", "смочь", "учиться", "", "ynq", None),
        ("tocar la guitarra", "смочь", "играть на гитаре", "", "ynq", None),
        ("jugar al tenis", "смочь", "играть в теннис", "d", "ynq", None),
        ("hablar español", "смочь", "говорить по-испански", "", "ynq", None),
        ("terminar el artículo", "смочь", "закончить статью", "d", "ynq", None),
        ("aprobar el examen", "смочь", "сдать экзамен", "", "ynq", None),
        ("salir temprano", "смочь", "выйти рано", "d", "ynq", None),
        ("ver el mar", "смочь", "увидеть море", "", "ynq", None),
        ("vivir aquí", "смочь", "жить здесь", "", "ynq", None),
    ],
    "poner": [
        ("la mesa", "накрыть", "на стол", "sd", "ynq", None),
        ("el dinero en el banco", "положить", "деньги в банк", "", "ynq", None),
        ("la llave en la mesa", "положить", "ключ на стол", "", "ynq", None),
        ("el regalo en la mesa", "положить", "подарок на стол", "", "ynq", None),
        ("el coche en el aparcamiento", "поставить", "машину на парковку", "", "ynq", None),
        ("la televisión", "включить", "телевизор", "s", "ynq", None),
        ("las maletas en el coche", "положить", "чемоданы в машину", "", "ynq", None),
    ],
    "salir": [
        ("temprano", "выйти", "рано", "d", "ynq", None),
        ("tarde", "выйти", "поздно", "d", "ynq", None),
        ("de casa", "выйти", "из дома", "d", "ynq", None),
        ("de la oficina", "выйти", "из офиса", "d", "ynq", None),
        ("del hotel", "выйти", "из отеля", "d", "ynq", None),
        ("del banco", "выйти", "из банка", "", "ynq", None),
        ("de casa temprano", "выйти", "из дома рано", "", "ynq", None),
        ("a las ocho", "выйти", "в восемь", "d", "ynq", None),
        ("a las siete", "выйти", "в семь", "d", "ynq", None),
    ],
    "venir": [
        ("", "прийти", "", "d", "ynq", None),
        ("temprano", "прийти", "рано", "d", "ynq", None),
        ("tarde", "прийти", "поздно", "d", "ynq", None),
        ("a la fiesta", "прийти", "на вечеринку", "d", "ynq", None),
        ("al concierto", "прийти", "на концерт", "d", "ynq", None),
        ("a la oficina", "прийти", "в офис", "d", "ynq", None),
        ("a Madrid", "приехать", "в Мадрид", "l", "ynq", None),
        ("a España", "приехать", "в Испанию", "l", "ynq", None),
        ("a las ocho", "прийти", "в восемь", "d", "ynq", None),
    ],
    "hacer": [
        ("los deberes", "сделать", "домашнюю работу", "sd", "ynq", None),
        ("el trabajo", "сделать", "работу", "sd", "ynq", None),
        ("la cena", "приготовить", "ужин", "s", "ynq", None),
        ("la cama", "заправить", "кровать", "", "ynq", None),
        ("la maleta", "собрать", "чемодан", "d", "ynq", None),
        ("deporte", "~заниматься", "спортом", "l", "ynq", None),
    ],
    "decir": [
        ("la verdad", "сказать", "правду", "", "ynq", None),
    ],
}


def drop_of(who: str, mode: str, rng: random.Random) -> bool:
    if who not in DROP or mode == "keep":
        return False
    return mode == "drop" or rng.random() < 0.5


def stem_phrase(v, act, who, kind, rng, mode="mix", time=None, front=False) -> dict | None:
    obj, spec, ru_obj, _, _, ru_neg = act
    neg, q = kind == "no", kind == "q"
    if neg and ru_neg:  # «Она не захочет приходить.»
        ru_obj = ru_neg
    drop = drop_of(who, mode, rng)
    subj = None if drop else who
    form = fut(v, who)
    core = [subj, "no" if neg else None, form, obj]
    ru_core = [PERSONS[who]["ru"], "не" if neg else None, ru_v(spec, who), ru_obj]
    alts = []
    if time:
        if q:
            es = es_text(core + [time[0]], True)
            alts.append(es_text([time[0]] + core, True))
            ru = ru_timed(ru_core, time[1], False, True)
        elif front:
            es = es_text([time[0]] + core)
            alts.append(es_text(core + [time[0]]))
            ru = ru_timed(ru_core, time[1], True, False)
        else:
            es = es_text(core + [time[0]])
            alts.append(es_text([time[0]] + core))
            ru = ru_timed(ru_core, time[1], False, False)
        if q and subj:
            alts.append(es_text(["no" if neg else None, form, subj, obj, time[0]], True))
    else:
        es = es_text(core, q)
        if q and subj:
            alts.append(es_text(["no" if neg else None, form, subj, obj], True))
        ru = ru_text(ru_core, q)
    if n_words(es) > 8:
        return None
    answer = answer_of(es)
    traps = stem_traps(v, who, answer, rng, 1 if subj else 2, safe=bool(time) or q)
    cands = traps[:2] + ([time[3]] if time else []) + traps[2:]
    low = (pron_traps(who, rng, answer)[:1] if subj else []) + obj_traps(obj)
    rng.shuffle(low)
    if not neg and rng.random() < 0.2:
        low.append("no")
    return finish(ru, es, cands + low, who=who, verb=v, topics=[VERBS[v]["topic"]], alts=alts)


def fam_stems(rng, out: Out) -> None:
    for v, acts in ACTS.items():
        order = acts[:]
        rng.shuffle(order)
        i = 0
        for who in WHO:
            for kind in KINDS:
                if who == "yo" and kind == "q":
                    continue
                for _ in range(len(order)):
                    act = order[i % len(order)]
                    i += 1
                    if {"yes": "y", "no": "n", "q": "q"}[kind] in act[4]:
                        out.add(stem_phrase(v, act, who, kind, rng))
                        break
        # со словом времени: по одной фразе на лицо
        timed = [a for a in acts if a[3]]
        for who in WHO:
            if not timed:
                break
            act = rng.choice(timed)
            kind = rng.choice(["yes", "yes", "no", "q"])
            if who == "yo" and kind == "q":
                kind = "yes"
            if {"yes": "y", "no": "n", "q": "q"}[kind] not in act[4]:
                kind = "yes"
            base = 1 + (0 if who in DROP else 1) + (1 if kind == "no" else 0) + len(act[0].split())
            # «Выйдет рано сегодня вечером», «скоро придёт рано» — странно: с рано / поздно — только дни
            avoid = [t[0] for t in TIMES if t[0] not in ("mañana", "el sábado")] if re.search(
                r"\b(temprano|tarde)\b", act[0]) else ()
            time = pick_time(act[3], 8 - base, rng, neg=kind == "no", avoid=avoid)
            if not time:
                continue
            out.add(stem_phrase(v, act, who, kind, rng, mode="drop", time=time, front=rng.random() < 0.6))


# ---------- tener ----------
TENER = [  # испанское, русское (им. п.), русское после «не» (род. п.) или None, «будут» (мн. ч.)
    ("un coche", "машина", None, False),
    ("una casa grande", "большой дом", None, False),
    ("mucho dinero", "много денег", None, False),
    ("dinero", "деньги", "денег", True),
    ("problemas", "проблемы", "проблем", True),
    ("mucho trabajo", "много работы", None, False),
    ("vacaciones", "отпуск", "отпуска", False),
    ("noticias", "новости", "новостей", True),
    ("un piso", "квартира", None, False),
    ("muchos amigos", "много друзей", None, False),
]
TENER_QUE = [  # испанское, русское, русское после «не»
    ("trabajar", "работать", None),
    ("estudiar más", "больше заниматься", None),
    ("esperar", "подождать", "ждать"),
    ("pagar", "заплатить", "платить"),
    ("volver", "вернуться", "возвращаться"),
    ("ahorrar dinero", "копить деньги", None),
    ("salir temprano", "выйти рано", "выходить рано"),
    ("venir mañana", "прийти завтра", "приходить завтра"),
    ("hacer los deberes", "сделать домашнюю работу", "делать домашнюю работу"),
    ("decir la verdad", "сказать правду", "говорить правду"),
    ("poner la mesa", "накрыть на стол", "накрывать на стол"),
    ("ir al médico", "пойти к врачу", "идти к врачу"),
    ("vender la casa", "продать дом", "продавать дом"),
    ("llamar al director", "позвонить директору", "звонить директору"),
    ("hablar con el director", "поговорить с директором", "говорить с директором"),
    ("trabajar el sábado", "работать в субботу", None),
    ("comprar un coche", "купить машину", "покупать машину"),
    ("ir a la oficina", "пойти в офис", "идти в офис"),
]


def fam_tener(rng, out: Out) -> None:
    k = 0
    # «У меня будет машина.» / «У нас не будет проблем.»
    for obj, ru_nom, ru_gen, pl in TENER:
        for who in WHO:
            kinds = "ynq" if ru_gen else "yq"
            kind = {"y": "yes", "n": "no", "q": "q"}[kinds[k % len(kinds)]]
            k += 1
            if who == "yo" and kind == "q":
                kind = "yes"
            neg, q = kind == "no", kind == "q"
            drop = drop_of(who, "mix", rng)
            subj = None if drop else who
            form = fut("tener", who)
            es = es_text([subj, "no" if neg else None, form, obj], q)
            alts = [es_text(["no" if neg else None, form, subj, obj], True)] if q and subj else []
            if neg:
                ru = ru_text([U[who], "не будет", ru_gen])
            else:
                ru = ru_text([U[who], "будут" if pl else "будет", ru_nom], q)
            answer = answer_of(es)
            cands = stem_traps("tener", who, answer, rng, 1 if subj else 2, safe=q) + obj_traps(obj)
            cands += pron_traps(who, rng, answer)[:1] if subj else []
            out.add(finish(ru, es, cands, who=who, verb="tener", topics=["stem2"], alts=alts))
    # «Ты проголодаешься.» — tener hambre
    for who in WHO:
        for kind in KINDS:
            if who == "yo" and kind == "q":
                continue
            neg, q = kind == "no", kind == "q"
            drop = drop_of(who, "mix", rng)
            subj = None if drop else who
            form = fut("tener", who)
            es = es_text([subj, "no" if neg else None, form, "hambre"], q)
            alts = [es_text(["no" if neg else None, form, subj, "hambre"], True)] if q and subj else []
            ru = ru_text([PERSONS[who]["ru"], "не" if neg else None, ru_v("проголодаться", who)], q)
            answer = answer_of(es)
            cands = stem_traps("tener", who, answer, rng, 1 if subj else 2, safe=q)
            cands += pron_traps(who, rng, answer)[:1] if subj else []
            out.add(finish(ru, es, cands, who=who, verb="tener", topics=["stem2"], alts=alts))
    # «Мне придётся работать.» — tener que
    for inf, ru_inf, ru_neg in TENER_QUE:
        for j in range(6):
            who = WHO[k % len(WHO)]
            k += 1
            kind = KINDS[(k + j) % 3]
            if who == "yo" and kind == "q":
                kind = "yes"
            neg, q = kind == "no", kind == "q"
            drop = who in DROP
            subj = None if drop else who
            form = fut("tener", who)
            es = es_text([subj, "no" if neg else None, form, "que", inf], q)
            if n_words(es) > 8:
                continue
            alts = [es_text(["no" if neg else None, form, subj, "que", inf], True)] if q and subj else []
            ru = ru_text([DAT[who], "не" if neg else None, "придётся", (ru_neg or ru_inf) if neg else ru_inf], q)
            answer = answer_of(es)
            traps = stem_traps("tener", who, answer, rng, 1 if subj else 2, other="past")
            cands = traps[:2] + ["de"] + traps[2:]
            cands += pron_traps(who, rng, answer)[:1] if subj else []
            cands += obj_traps(" ".join(inf.split()[1:]))
            out.add(finish(ru, es, cands, who=who, verb="tener", topics=["stem2"], alts=alts))
    # «Что нам придётся делать?», «Кому придётся работать?»
    for who in WHO:
        if who == "yo":
            continue
        drop = who in DROP
        form = fut("tener", who)
        es = es_text(["qué", form, None if drop else who, "que", "hacer"], True)
        alts = [] if drop else [es_text(["qué", form, "que", "hacer", who], True)]  # ¿Qué tendrá que hacer usted?
        ru = ru_text(["Что", DAT[who], "придётся делать"], True)
        answer = answer_of(es)
        cands = ["quién"] + stem_traps("tener", who, answer, rng, 1, other="past") + ["de"]
        out.add(finish(ru, es, cands, who=who, verb="tener", topics=["stem2"], alts=alts))
    for inf, ru_inf, _ in TENER_QUE[:8]:
        es = es_text(["quién", "tendrá", "que", inf], True)
        ru = ru_text(["Кому придётся", ru_inf], True)
        out.add(finish(ru, es, ["tenerá", "tendrán", "qué", "de"], verb="tener", topics=["stem2"]))
    # «Когда у тебя будет отпуск?»
    for who in WHO:
        if who == "yo":
            continue
        drop = who in DROP
        form = fut("tener", who)
        es = es_text(["cuándo", form, None if drop else who, "vacaciones"], True)
        alts = [] if drop else [es_text(["cuándo", who, form, "vacaciones"], True)]
        ru = ru_text(["Когда", U[who], "будет отпуск"], True)
        answer = answer_of(es)
        cands = ["dónde"] + stem_traps("tener", who, answer, rng, 1, other="past")
        cands += pron_traps(who, rng, answer)[:1] if not drop else []
        out.add(finish(ru, es, cands, who=who, verb="tener", topics=["stem2"], alts=alts))


# ---------- haber: habrá ----------
HABER = [  # с артиклем, без (после no), русское, русское после «не», «будут»
    ("una fiesta", "fiesta", "вечеринка", "вечеринки", False),
    ("un concierto", "concierto", "концерт", "концерта", False),
    ("problemas", "problemas", "проблемы", "проблем", True),
    ("un examen", "examen", "экзамен", "экзамена", False),
    ("noticias", "noticias", "новости", "новостей", True),
    ("mucho trabajo", None, "много работы", None, False),
]
HABER_T = [("mañana", "завтра", "ayer"), ("el sábado", "в субботу", "ayer"), ("la semana que viene", "на следующей неделе", "pasada"),
           ("pronto", "скоро", "ayer"), ("esta tarde", "сегодня вечером", "este"), ("el lunes", "в понедельник", "ayer"),
           ("el viernes", "в пятницу", "ayer"), ("el fin de semana", "на выходных", "ayer")]


def fam_haber(rng, out: Out) -> None:
    k = 0
    for obj, obj_neg, ru, ru_neg, pl in HABER:
        for t_es, t_ru, t_trap in rng.sample(HABER_T, 5):
            kind = KINDS[k % 3]
            k += 1
            if kind == "no" and (not obj_neg or t_es == "pronto"):
                kind = "yes"
            neg, q = kind == "no", kind == "q"
            o = obj_neg if neg else obj
            core = ["no" if neg else None, "habrá", o]
            if q:
                es = es_text(core + [t_es], True)
                alts = [es_text([t_es] + core, True)]
                r = cap(t_ru) + " " + ("будут" if pl else "будет") + " " + ru + "?"
            else:
                es = es_text([t_es] + core)
                alts = [es_text(core + [t_es])]
                if neg:
                    r = ru_text([t_ru, "не будет", ru_neg])
                else:
                    r = ru_text([t_ru, "будут" if pl else "будет", ru])
            cands = ["haberá", "hubo"]
            cands += ["habrán"] if pl else []
            cands += [t_trap] + obj_traps(o)
            out.add(finish(r, es, cands, verb="haber", topics=["stem1"], alts=alts))


# ---------- ничего: no haré nada, no diré nada ----------

def fam_nada(rng, out: Out) -> None:
    for v, spec in (("hacer", "~делать"), ("decir", "сказать")):
        for who in WHO:
            for q in (False, True):
                if q and who == "yo":
                    continue
                drop = drop_of(who, "drop" if q else "mix", rng)
                subj = None if drop else who
                form = fut(v, who)
                es = es_text([subj, "no", form, "nada"], q)
                alts = [es_text(["no", form, subj, "nada"], True)] if q and subj else []
                ru = ru_text([PERSONS[who]["ru"], "ничего не", ru_v(spec, who)], q)
                answer = answer_of(es)
                cands = stem_traps(v, who, answer, rng, 1 if subj else 2, safe=q)
                cands += pron_traps(who, rng, answer)[:1] if subj else []
                out.add(finish(ru, es, cands, who=who, verb=v, topics=["stem3"], alts=alts))


# ---------- te diré la verdad, no te haré daño ----------
NOT_WITH = {
    "me": {"yo", "nosotros", "nosotras"},
    "te": {"tú", "vosotros", "vosotras", "usted", "ustedes"},
    "nos": {"yo", "nosotros", "nosotras"},
    "os": set(WHO) - {"yo", "él", "ella", "nosotros", "ellos"},  # «вам (друзьям)»: у лица своей подсказки нет
    "le": set(),
    "les": {"ellos", "ellas", "ustedes"},
}
CL_DAT = {"me": "мне", "te": "тебе", "nos": "нам", "os": "вам", "les": "им"}
CL_ACC = {"me": "меня", "te": "тебя", "nos": "нас", "os": "вас", "les": "их"}
CL_TRAPS = {"me": ["te", "le"], "te": ["me", "le"], "nos": ["os", "les"], "os": ["nos", "les"], "le": ["te", "les"],
            "les": ["le", "nos"]}


def ru_cl(cl: str, case: str, rng: random.Random) -> str:
    if cl == "le":
        return rng.choice(["ему", "ей"]) if case == "dat" else rng.choice(["его", "её"])
    return (CL_DAT if case == "dat" else CL_ACC)[cl]


def cl_hint(cl: str, who: str) -> str | None:
    """Подсказка: у «вам» (os) — «друзьям», иначе — как у лица."""
    return "друзьям" if cl == "os" else PERSONS[who].get("hint")


DECIR_CL = [  # дополнение, русский глагол, русское дополнение, виды
    ("la verdad", "сказать", "правду", "ynq"),
    ("la noticia", "сказать", "новость", "ynq"),
    ("el resultado", "сказать", "результат", "yq"),
]


def fam_clitic_future(rng, out: Out) -> None:
    k = 0
    for obj, spec, ru_obj, kinds in DECIR_CL + [("daño", "причинить", "боль", "ynq")]:
        v = "hacer" if obj == "daño" else "decir"
        for j in range(14):
            who = WHO[k % len(WHO)]
            cl = ["te", "me", "le", "nos", "les", "os"][(k * 5 + j) % 6]
            k += 1
            if who in NOT_WITH[cl]:
                continue
            kind = {"y": "yes", "n": "no", "q": "q"}[kinds[(k + j) % len(kinds)]]
            if obj == "daño" and rng.random() < 0.5:
                kind = "no"
            if who == "yo" and kind == "q":
                kind = "no"
            neg, q = kind == "no", kind == "q"
            drop = who in DROP
            subj = None if drop else who
            form = fut(v, who)
            es = es_text([subj, "no" if neg else None, cl, form, obj], q)
            alts = [es_text(["no" if neg else None, cl, form, subj, obj], True)] if q and subj else []
            ru = ru_text([PERSONS[who]["ru"], "не" if neg else None, ru_v(spec, who), ru_cl(cl, "dat", rng), ru_obj], q)
            answer = answer_of(es)
            traps = stem_traps(v, who, answer, rng, 1 if subj else 2, safe=q)
            cands = traps[:1] + CL_TRAPS[cl][:1] + traps[1:]
            cands += pron_traps(who, rng, answer)[:1] if subj else []
            out.add(finish(ru, es, cands, who=who, verb=v, topics=["stem3"], alts=alts, hint=cl_hint(cl, who)))
    # «Они ничего нам не скажут.»
    for j, who in enumerate(WHO):
        cl = ["te", "me", "le", "nos", "les"][j % 5]
        if who in NOT_WITH[cl]:
            cl = "le"
        drop = who in DROP
        form = fut("decir", who)
        es = es_text([None if drop else who, "no", cl, form, "nada"])
        ru = ru_text([PERSONS[who]["ru"], "ничего", ru_cl(cl, "dat", rng), "не", ru_v("сказать", who)])
        answer = answer_of(es)
        traps = stem_traps("decir", who, answer, rng, 1)
        cands = traps[:1] + CL_TRAPS[cl][:1] + traps[1:]
        out.add(finish(ru, es, cands, who=who, verb="decir", topics=["stem3"]))


# ---------- Вопросы со словом ----------
QW = [  # слово (исп.), глагол, дополнение, слово (рус.), рус. глагол, рус. дополнение, ловушка-слово
    ("qué", "hacer", "", "Что", "~делать", "", "quién"),
    ("qué", "hacer", "mañana", "Что", "~делать", "завтра", "quién"),
    ("qué", "hacer", "el sábado", "Что", "~делать", "в субботу", "quién"),
    ("qué", "hacer", "el fin de semana", "Что", "~делать", "на выходных", "quién"),
    ("qué", "hacer", "con el dinero", "Что", "~делать", "с деньгами", "quién"),
    ("qué", "decir", "", "Что", "сказать", "", "quién"),
    ("cuándo", "venir", "", "Когда", "прийти", "", "dónde"),
    ("a qué hora", "venir", "", "Во сколько", "прийти", "", "cuándo"),
    ("a qué hora", "salir", "", "Во сколько", "выйти", "", "cuándo"),
    ("cuándo", "salir", "de la oficina", "Когда", "выйти", "из офиса", "dónde"),
    ("dónde", "poner", "el dinero", "Куда", "положить", "деньги", "cuándo"),
    ("dónde", "poner", "el coche", "Куда", "поставить", "машину", "cuándo"),
    ("dónde", "poner", "la llave", "Куда", "положить", "ключ", "cuándo"),
    ("cuándo", "saber", "el resultado", "Когда", "узнать", "результат", "dónde"),
    ("cuándo", "saber", "la verdad", "Когда", "узнать", "правду", "dónde"),
    ("cuándo", "poder", "venir", "Когда", "смочь", "прийти", "dónde"),
    ("cuándo", "poder", "pagar", "Когда", "смочь", "заплатить", "dónde"),
    ("cuándo", "hacer", "los deberes", "Когда", "сделать", "домашнюю работу", "dónde"),
    ("cuándo", "decir", "la verdad", "Когда", "сказать", "правду", "dónde"),
    ("dónde", "poner", "las maletas", "Куда", "положить", "чемоданы", "cuándo"),
]
POR_QUE = [  # «Почему ты не придёшь?»
    ("venir", "", "прийти"),
    ("poder", "venir", "смочь прийти"),
    ("querer", "venir", "захотеть прийти"),
    ("poder", "pagar", "смочь заплатить"),
    ("salir", "", "выйти"),
    ("hacer", "los deberes", "сделать домашнюю работу"),
    ("decir", "la verdad", "сказать правду"),
]
QUIEN = [  # «Кто приготовит ужин?»
    ("hacer", "la cena", "приготовить", "ужин"),
    ("decir", "la verdad", "сказать", "правду"),
    ("venir", "a la fiesta", "прийти", "на вечеринку"),
    ("saber", "la verdad", "узнать", "правду"),
    ("hacer", "los deberes", "сделать", "домашнюю работу"),
    ("querer", "venir", "захотеть", "прийти"),
    ("poder", "venir", "смочь", "прийти"),
    ("salir", "temprano", "выйти", "рано"),
    ("venir", "mañana", "прийти", "завтра"),
    ("poner", "el dinero en el banco", "положить", "деньги в банк"),
    ("hacer", "la maleta", "собрать", "чемодан"),
    ("poder", "pagar la cena", "смочь", "заплатить за ужин"),
    ("querer", "jugar al tenis", "захотеть", "играть в теннис"),
    ("tener", "hambre", "проголодаться", ""),
]


# Подлежащее — не местоимение: «Директор придёт завтра.», «Что скажет врач?»
NOUN_SUBJ = [("el director", "директор", "él"), ("el médico", "врач", "él"), ("María", "Мария", "ella"),
             ("José", "Хосе", "él")]
NOUN_ACTS = [  # глагол, дополнение, рус. глагол, рус. дополнение, можно ли с «no»
    ("venir", "mañana", "прийти", "завтра", True),
    ("venir", "tarde", "прийти", "поздно", True),
    ("venir", "a la fiesta", "прийти", "на вечеринку", True),
    ("poder", "venir", "смочь", "прийти", True),
    ("querer", "venir", "захотеть", "прийти", False),
    ("saber", "la verdad", "узнать", "правду", True),
    ("hacer", "la cena", "приготовить", "ужин", True),
    ("decir", "la verdad", "сказать", "правду", True),
    ("salir", "temprano", "выйти", "рано", True),
    ("poner", "la mesa", "накрыть", "на стол", True),
    ("tener", "que trabajar", None, "работать", True),
    ("tener", "hambre", "проголодаться", "", False),
]
NOUN_Q = [  # вопрос со словом: слово, глагол, дополнение, рус. слово, рус. глагол, рус. дополнение, ловушка
    ("qué", "decir", "", "Что", "сказать", "", "quién"),
    ("qué", "hacer", "", "Что", "~делать", "", "quién"),
    ("cuándo", "venir", "", "Когда", "прийти", "", "dónde"),
    ("a qué hora", "venir", "", "Во сколько", "прийти", "", "cuándo"),
    ("a qué hora", "salir", "", "Во сколько", "выйти", "", "cuándo"),
]


def fam_qword(rng, out: Out) -> None:
    k = 0
    for qw, v, obj, ru_q, spec, ru_obj, q_trap in QW:
        made = tries = 0
        while made < 6 and tries < 20:
            who = WHO[k % len(WHO)]
            k += 1
            tries += 1
            if who == "yo" and not (qw == "qué" and v in ("hacer", "decir")):
                continue  # «Что я буду делать?» — да, «Когда я приду?» — странно
            drop = who in DROP
            form = fut(v, who)
            es = es_text([qw, form, None if drop else who, obj], True)
            # ¿Cuándo vendrán ustedes? / ¿Cuándo ustedes vendrán? — как в основных фразах; с qué — нет
            alts = [] if drop or qw == "qué" else [es_text([qw, who, form, obj], True)]
            if not drop and obj and " " not in obj and obj.endswith(("ar", "er", "ir")):
                alts.append(es_text([qw, form, obj, who], True))  # ¿Cuándo podrá venir ella?
            ru = ru_text([ru_q, PERSONS[who]["ru"], ru_v(spec, who), ru_obj], True)
            if n_words(es) > 8:
                continue
            answer = answer_of(es)
            traps = stem_traps(v, who, answer, rng, 1 if not drop else 2, safe=True)
            cands = traps[:1] + [q_trap] + traps[1:] + (pron_traps(who, rng, answer)[:1] if not drop else [])
            cands += obj_traps(obj)
            out.add(finish(ru, es, cands, who=who, verb=v, topics=[VERBS[v]["topic"]], alts=alts))
            made += 1
    for v, obj, ru_rest in POR_QUE:
        for _ in range(5):
            who = WHO[k % len(WHO)]
            k += 1
            if who == "yo":
                continue
            drop = who in DROP
            form = fut(v, who)
            es = es_text(["por qué", "no", form, None if drop else who, obj], True)
            alts = []
            if not drop:  # ¿Por qué él no vendrá? ¿Por qué no podrá venir él?
                alts.append(es_text(["por qué", who, "no", form, obj], True))
                if obj:
                    alts.append(es_text(["por qué", "no", form, obj, who], True))
            parts = ru_rest.split(" ", 1)
            ru = ru_text(["Почему", PERSONS[who]["ru"], "не", ru_v(parts[0], who), parts[1] if len(parts) > 1 else None], True)
            answer = answer_of(es)
            traps = stem_traps(v, who, answer, rng, 1, safe=True)
            cands = traps[:1] + ["porque"] + traps[1:] + (pron_traps(who, rng, answer)[:1] if not drop else [])
            out.add(finish(ru, es, cands, who=who, verb=v, topics=[VERBS[v]["topic"]], alts=alts))
    for v, obj, spec, ru_obj in QUIEN:
        es = es_text(["quién", fut(v, "él"), obj], True)
        if v == "tener":
            ru = "Кто проголодается?"
        else:
            ru = ru_text(["Кто", ru_v(spec, "él"), ru_obj], True)
        answer = answer_of(es)
        cands = [form_of(v, "wrong", "él"), fut(v, "ellos"), "qué", form_of(v, "past", "él")]
        out.add(finish(ru, es, [c for c in cands if c not in answer], verb=v, topics=[VERBS[v]["topic"]]))
    # Подлежащее — существительное или имя
    for i, (v, obj, spec, ru_obj, can_neg) in enumerate(NOUN_ACTS):
        for j in range(2):
            s_es, s_ru, who = NOUN_SUBJ[(i * 2 + j) % len(NOUN_SUBJ)]
            neg = can_neg and j == 1
            form = fut(v, who)
            es = es_text([s_es, "no" if neg else None, form, obj])
            if v == "tener" and obj.startswith("que"):
                ru = ru_text([s_ru.replace("директор", "директору").replace("врач", "врачу").replace("Мария", "Марии"),
                              "не" if neg else None, "придётся", ru_obj])
            else:
                ru = ru_text([s_ru, "не" if neg else None, ru_v(spec, who), ru_obj])
            answer = answer_of(es)
            traps = stem_traps(v, who, answer, rng, 1, safe=True)
            cands = traps[:1] + [fut(v, "ellos")] + traps[1:] + obj_traps(obj)
            out.add(finish(ru, es, cands, who=who, verb=v, topics=[VERBS[v]["topic"]]))
    for qw, v, obj, ru_q, spec, ru_obj, q_trap in NOUN_Q:
        for s_es, s_ru, who in NOUN_SUBJ:
            es = es_text([qw, fut(v, who), obj, s_es], True)
            ru = ru_text([ru_q, ru_v(spec, who), ru_obj, s_ru], True)
            answer = answer_of(es)
            traps = stem_traps(v, who, answer, rng, 1, safe=True)
            cands = traps[:1] + [q_trap] + [fut(v, "ellos")] + traps[1:]
            out.add(finish(ru, es, cands, who=who, verb=v, topics=[VERBS[v]["topic"]]))


# ---------- ir a + глагол ----------
IRA = [  # инфинитив с дополнением, русское (утвердит.), русское после «не», группы времени
    ("comer", "поесть", "есть", "s"),
    ("ir al cine", "пойти в кино", "идти в кино", "d"),
    ("ir a la fiesta", "пойти на вечеринку", "идти на вечеринку", "d"),
    ("hacer los deberes", "сделать домашнюю работу", "делать домашнюю работу", "d"),
    ("hacer la cena", "приготовить ужин", "готовить ужин", "d"),
    ("tocar la guitarra", "играть на гитаре", "играть на гитаре", "d"),
    ("ahorrar dinero", "копить деньги", "копить деньги", "l"),
    ("nadar", "плавать", "плавать", "d"),
    ("nadar en el mar", "плавать в море", "плавать в море", "d"),
    ("vender el coche", "продать машину", "продавать машину", "l"),
    ("vender la casa", "продать дом", "продавать дом", "l"),
    ("trabajar", "работать", "работать", "d"),
    ("estudiar", "учиться", "учиться", "dl"),
    ("estudiar español", "изучать испанский", "изучать испанский", "l"),
    ("aprobar el examen", "сдать экзамен", None, ""),
    ("poner la mesa", "накрыть на стол", "накрывать на стол", "s"),
    ("jugar al tenis", "играть в теннис", "играть в теннис", "d"),
    ("comprar un coche", "купить машину", "покупать машину", "l"),
    ("llamar a María", "позвонить Марии", "звонить Марии", "s"),
    ("ver la película", "посмотреть фильм", "смотреть фильм", "d"),
    ("ver la televisión", "смотреть телевизор", "смотреть телевизор", "d"),
    ("escribir una carta", "написать письмо", "писать письмо", "d"),
    ("leer el artículo", "прочитать статью", "читать статью", "s"),
    ("viajar a España", "поехать в Испанию", "ехать в Испанию", "l"),
    ("descansar", "отдохнуть", "отдыхать", "d"),
    ("bailar", "потанцевать", "танцевать", "d"),
    ("salir de casa", "выйти из дома", "выходить из дома", "d"),
    ("venir", "прийти", "приходить", "d"),
    ("venir a la fiesta", "прийти на вечеринку", "приходить на вечеринку", "d"),
    ("decir la verdad", "сказать правду", "говорить правду", ""),
    ("pagar", "заплатить", "платить", ""),
    ("pagar la cuenta", "оплатить счёт", "оплачивать счёт", ""),
    ("alquilar un piso", "снять квартиру", "снимать квартиру", "l"),
    ("vivir en Madrid", "жить в Мадриде", "жить в Мадриде", "l"),
    ("dar una fiesta", "устроить вечеринку", "устраивать вечеринку", "d"),
    ("tomar un café", "выпить кофе", "пить кофе", "s"),
    ("cambiar de trabajo", "сменить работу", "менять работу", "l"),
    ("abrir la tienda", "открыть магазин", "открывать магазин", "d"),
    ("cerrar la ventana", "закрыть окно", "закрывать окно", ""),
    ("hablar con el director", "поговорить с директором", "говорить с директором", "d"),
    ("esperar", "подождать", "ждать", ""),
    ("volver a casa", "вернуться домой", "возвращаться домой", "s"),
]


def ira_traps(inf_phrase: str, who: str, answer: set[str], rng: random.Random, safe: bool = False) -> list[str]:
    """Ловушки к ir a: другое лицо ir, de вместо a, глагол в будущем или в настоящем.
    safe — вопрос или слово времени: тогда без настоящего («¿Vienes?», «Mañana como fuera» — почти то же)."""
    f = PERSONS[who]["form"]
    order = {0: [2, 1], 1: [2, 4], 2: [1, 5], 3: [4, 5], 4: [5, 3], 5: [4, 2]}[f]
    if who == "usted":
        order = [1, 5]
    elif who == "ustedes":
        order = [4, 2]
    ir_traps = [IR[i] for i in order]
    inf = inf_phrase.split()[0]
    pres_ok = not safe and inf not in ("ir", "venir", "salir", "volver", "viajar", "llamar")
    vf = form_of(inf, "pres" if pres_ok and rng.random() < 0.5 else "fut", who)
    return [x for x in [ir_traps[0], "de", vf, ir_traps[1]] if x.lower() not in answer]


def ira_phrase(inf, ru_yes, ru_no, who, kind, rng, mode="drop", time=None, front=True, topics=("ira",)) -> dict | None:
    neg, q = kind == "no", kind == "q"
    drop = drop_of(who, mode, rng)
    subj = None if drop else who
    irf = IR[PERSONS[who]["form"]]
    core = [subj, "no" if neg else None, irf, "a", inf]
    ru_core = [PERSONS[who]["ru"], "не" if neg else None, RU["собираться"][PERSONS[who]["ru_form"]], ru_no if neg else ru_yes]
    alts = []
    if time:
        if q:
            es = es_text(core + [time[0]], True)
            alts.append(es_text([time[0]] + core, True))
            ru = ru_timed(ru_core, time[1], False, True)
        elif front:
            es = es_text([time[0]] + core)
            alts.append(es_text(core + [time[0]]))
            ru = ru_timed(ru_core, time[1], True, False)
        else:
            es = es_text(core + [time[0]])
            alts.append(es_text([time[0]] + core))
            ru = ru_timed(ru_core, time[1], False, False)
    else:
        es = es_text(core, q)
        ru = ru_text(ru_core, q)
    if q and subj:  # ¿Va usted a vender el coche?
        alts.append(es_text(["no" if neg else None, irf, subj, "a", inf, time[0] if time else None], True))
    if n_words(es) > 8:
        return None
    answer = answer_of(es)
    cands = ira_traps(inf, who, answer, rng, safe=q or bool(time))
    if time:
        cands.insert(2, time[3])
    low = (pron_traps(who, rng, answer)[:1] if subj else []) + obj_traps(" ".join(inf.split()[1:]))
    rng.shuffle(low)
    if not neg and rng.random() < 0.2:
        low.append("no")
    v = inf.split()[0]
    return finish(ru, es, cands + low, who=who, verb=v, topics=list(topics), alts=alts)


IRA_Q = [  # вопрос со словом: «Что ты собираешься делать?»
    ("qué", "hacer", "", "Что", "делать", "quién"),
    ("qué", "comer", "", "Что", "есть", "quién"),
    ("qué", "comprar", "", "Что", "купить", "quién"),
    ("qué", "decir", "", "Что", "сказать", "quién"),
    ("cuándo", "venir", "", "Когда", "прийти", "dónde"),
    ("cuándo", "estudiar", "", "Когда", "учиться", "dónde"),
    ("dónde", "vivir", "", "Где", "жить", "cuándo"),
    ("dónde", "trabajar", "", "Где", "работать", "cuándo"),
    ("a qué hora", "salir", "", "Во сколько", "выйти", "cuándo"),
    ("adónde", "ir", "", "Куда", "пойти", "dónde"),
    ("cuándo", "vender", "el coche", "Когда", "продать машину", "dónde"),
    ("qué", "hacer", "mañana", "Что", "делать завтра", "quién"),
    ("qué", "hacer", "el sábado", "Что", "делать в субботу", "quién"),
    ("cuándo", "llamar", "a María", "Когда", "позвонить Марии", "dónde"),
]


def fam_ira(rng, out: Out) -> None:
    k = 0
    for inf, ru_yes, ru_no, tg in IRA:
        for j in range(7):
            who = WHO[k % len(WHO)]
            k += 1
            kind = KINDS[(k + j) % 3]
            if who == "yo" and kind == "q":
                kind = "yes"
            if kind == "no" and not ru_no:
                kind = "yes"
            out.add(ira_phrase(inf, ru_yes, ru_no, who, kind, rng, mode="mix"))
        # со словом времени
        if tg:
            for _ in range(2):
                who = WHO[k % len(WHO)]
                k += 1
                kind = rng.choice(["yes", "no", "q"]) if who != "yo" else "yes"
                if kind == "no" and not ru_no:
                    kind = "yes"
                base = 2 + (0 if who in DROP else 1) + (1 if kind == "no" else 0) + len(inf.split())
                time = pick_time(tg, 8 - base, rng, neg=kind == "no", avoid=("pronto",))
                if time:
                    out.add(ira_phrase(inf, ru_yes, ru_no, who, kind, rng, time=time, front=rng.random() < 0.6))
    for qw, inf, obj, ru_q, ru_inf, q_trap in IRA_Q:
        for _ in range(6):
            who = WHO[k % len(WHO)]
            k += 1
            if who == "yo":
                continue
            drop = who in DROP
            irf = IR[PERSONS[who]["form"]]
            if drop:
                es = es_text([qw, irf, "a", inf, obj], True)
                alts = []
            elif obj:  # ¿Cuándo va ella a vender el coche?
                es = es_text([qw, irf, who, "a", inf, obj], True)
                alts = [es_text([qw, irf, "a", inf, who, obj], True)]
            else:  # ¿Qué va a hacer ella?
                es = es_text([qw, irf, "a", inf, who], True)
                alts = [es_text([qw, irf, who, "a", inf], True)]
            if n_words(es) > 8:
                continue
            ru = ru_text([ru_q, PERSONS[who]["ru"], RU["собираться"][PERSONS[who]["ru_form"]], ru_inf], True)
            answer = answer_of(es)
            traps = ira_traps(inf, who, answer, rng, safe=True)
            cands = traps[:1] + [q_trap] + traps[1:]
            cands += pron_traps(who, rng, answer)[:1] if not drop else []
            out.add(finish(ru, es, cands, who=who, verb=inf, topics=["ira"], alts=alts))


# ---------- Местоимение в конце: llamarte, ayudarme, decírtelo ----------
CL_VERBS = [  # инфинитив, тип (d — me/te/nos/os; i — ещё le/les), падеж, дополнение, рус. (да), рус. (нет), рус. доп.
    ("llamar", "d", "dat", "", "позвонить", "звонить", ""),
    ("ayudar", "d", "dat", "", "помочь", "помогать", ""),
    ("acompañar", "d", "acc", "", "проводить", "провожать", ""),
    ("ver", "d", "acc", "", "увидеть", "видеть", ""),
    ("esperar", "d", "acc", "", "подождать", "ждать", ""),
    ("escuchar", "d", "acc", "", "послушать", "слушать", ""),
    ("decir", "i", "dat", "la verdad", "сказать", "говорить", "правду"),
    ("decir", "i", "dat", "la noticia", "сказать", "говорить", "новость"),
    ("escribir", "i", "dat", "una carta", "написать", "писать", "письмо"),
    ("dar", "i", "dat", "un regalo", "подарить", "дарить", "подарок"),
    ("dar", "i", "dat", "el dinero", "отдать", "отдавать", "деньги"),
    ("contar", "i", "dat", "una historia", "рассказать", "рассказывать", "историю"),
    ("contar", "i", "dat", "el secreto", "рассказать", "рассказывать", "тайну"),
    ("comprar", "i", "dat", "un regalo", "купить", "покупать", "подарок"),
    ("enviar", "i", "dat", "el paquete", "отправить", "отправлять", "посылку"),
    ("preguntar", "i", "acc", "", "спросить", "спрашивать", ""),
    ("hacer", "i", "dat", "daño", "причинить", "причинять", "боль"),
]
# Вспомогательный глагол: (испанские формы, «que» после, русские формы, тема, рус. инфинитив после «не» — да/нет)
AUX = {
    "ira": (IR, "a", "собираться", "ira"),
    "poder": (VERBS["poder"]["fut"], None, "смочь", "stem1"),
    "querer": (VERBS["querer"]["fut"], None, "захотеть", "stem1"),
    "tener": (VERBS["tener"]["fut"], "que", None, "stem2"),
    "quiero": ("quiero quieres quiere queremos queréis quieren".split(), None, "хотеть", None),
    "puedo": ("puedo puedes puede podemos podéis pueden".split(), None, "мочь", None),
}
AUX_VERB = {"ira": None, "poder": "poder", "querer": "querer", "tener": "tener", "quiero": "querer", "puedo": "poder"}


def accent_inf(inf: str) -> str:
    """decir → decír, contar → contár: перед двумя местоимениями нужен знак."""
    acc = {"a": "á", "e": "é", "i": "í"}
    return inf[:-2] + acc[inf[-2]] + inf[-1]


def aux_traps(aux: str, who: str, answer: set[str]) -> list[str]:
    forms = AUX[aux][0]
    conf = confused_forms(forms, who, 1, exclude=answer)
    out = []
    if aux in ("poder", "querer", "tener"):
        out.append(form_of(AUX_VERB[aux], "wrong", who))  # poderé, quereré, teneré
    if aux in ("quiero", "puedo"):
        out.append(fut(AUX_VERB[aux], who))  # хочу — quiero, не querré
    return [x for x in out + conf if x.lower() not in answer]


def pron_phrase(aux, cv, cl, who, kind, rng) -> dict | None:
    inf, typ, case, obj, ru_yes, ru_no, ru_obj = cv
    neg, q = kind == "no", kind == "q"
    drop = who in DROP
    subj = None if drop else who
    forms, link, ru_aux, topic = AUX[aux]
    af = forms[PERSONS[who]["form"]]
    word = inf + cl
    es = es_text([subj, "no" if neg else None, af, link, word, obj], q)
    alts = [es_text(["no" if neg else None, af, subj, link, word, obj], True)] if q and subj else []
    if n_words(es) > 8:
        return None
    # По-русски: «Я собираюсь позвонить тебе.», «Мне придётся тебе позвонить.»
    r_inf = ru_no if neg and aux in ("ira", "querer", "tener") else ru_yes
    r_cl = ru_cl(cl, case, rng)
    if aux == "tener":
        ru = ru_text([DAT[who], "не" if neg else None, "придётся", r_inf, r_cl, ru_obj], q)
    else:
        ru = ru_text([PERSONS[who]["ru"], "не" if neg else None, RU[ru_aux][PERSONS[who]["ru_form"]], r_inf, r_cl, ru_obj], q)
    answer = answer_of(es)
    wrong_cl = [inf + c for c in CL_TRAPS[cl]]
    cands = wrong_cl[:1] + aux_traps(aux, who, answer)[:1] + [cl] + aux_traps(aux, who, answer)[1:] + wrong_cl[1:]
    cands += pron_traps(who, rng, answer)[:1] if subj else []
    tps = ([topic] if topic else []) + ["pron"]
    verb = AUX_VERB[aux] or inf
    return finish(ru, es, cands, who=who, verb=verb, topics=tps, alts=alts, hint=cl_hint(cl, who))


def fam_pron(rng, out: Out) -> None:
    k = 0
    plan = [("ira", 5), ("poder", 4), ("querer", 2), ("tener", 2), ("quiero", 1), ("puedo", 1)]
    for cv in CL_VERBS:
        clitics = ["te", "me", "nos", "os"] + (["le", "les"] if cv[1] == "i" else [])
        for aux, n in plan:
            if aux == "tener" and cv[0] in ("ver", "escuchar"):
                continue  # «Ей придётся увидеть нас» — странно
            made = tries = 0
            while made < n and tries < 30:
                who = WHO[k % len(WHO)]
                cl = clitics[(k * 7 + tries) % len(clitics)]
                k += 1
                tries += 1
                if who in NOT_WITH[cl]:
                    continue
                kind = KINDS[(k + made) % 3]
                if aux in ("quiero", "puedo"):
                    kind = "q" if who in ("tú", "usted", "vosotros", "ustedes") else "yes"
                if who == "yo" and kind == "q":
                    kind = "yes"
                if cv[3] == "daño" and kind == "yes":
                    kind = "no"
                p = pron_phrase(aux, cv, cl, who, kind, rng)
                if p:
                    out.add(p)
                    made += 1
    # два местоимения: decírtelo, contármelo, dártelo
    double = [("decir", "сказать", "говорить"), ("contar", "рассказать", "рассказывать"), ("dar", "отдать", "отдавать"),
              ("enviar", "отправить", "отправлять"), ("comprar", "купить", "покупать")]
    for inf, ru_yes, ru_no in double:
        for j in range(8):
            who = WHO[k % len(WHO)]
            cl = ["te", "me", "nos", "os"][(k + j) % 4]
            k += 1
            if who in NOT_WITH[cl]:
                continue
            aux = "ira" if j % 3 else "poder"
            kind = KINDS[(k + j) % 3]
            if who == "yo" and kind == "q":
                kind = "no"
            neg, q = kind == "no", kind == "q"
            drop = who in DROP
            subj = None if drop else who
            forms, link, ru_aux, topic = AUX[aux]
            af = forms[PERSONS[who]["form"]]
            word = accent_inf(inf) + cl + "lo"
            es = es_text([subj, "no" if neg else None, af, link, word], q)
            alts = [es_text(["no" if neg else None, af, subj, link, word], True)] if q and subj else []
            r_inf = ru_no if neg and aux == "ira" else ru_yes
            ru = ru_text([PERSONS[who]["ru"], "не" if neg else None, RU[ru_aux][PERSONS[who]["ru_form"]], r_inf,
                          CL_DAT[cl], "это"], q)
            answer = answer_of(es)
            cands = [inf + cl + "lo", accent_inf(inf) + CL_TRAPS[cl][0] + "lo"] + aux_traps(aux, who, answer)
            cands += pron_traps(who, rng, answer)[:1] if subj else []
            verb = AUX_VERB[aux] or inf
            out.add(finish(ru, es, cands, who=who, verb=verb, topics=[topic, "pron"], alts=alts,
                           hint=cl_hint(cl, who)))


# ---------- Вероятность ----------
# Вводные: испанские слова, русское начало, кто «думает» (с ним в придаточном не совпадаем), ловушки, вопрос
LEADS = [
    ("probablemente", "Вероятно,", None, [], False),
    ("seguramente", None, None, [], False),  # «Он наверняка придёт»
    ("creo que", "Думаю,", "yo", ["creer"], False),
    ("creemos que", "Мы думаем, что", "nosotros", ["creer"], False),
    ("crees que", "Ты думаешь,", "tú", ["creer"], True),
    ("supongo que", "Полагаю,", "yo", ["supono"], False),
    ("estoy seguro de que", "Я уверен, что", "yo", ["segura"], False),
    ("estoy segura de que", "Я уверена, что", "yo", ["seguro"], False),
    ("estamos seguros de que", "Мы уверены, что", "nosotros", ["seguro"], False),
    ("estás seguro de que", "Ты уверен, что", "tú", ["seguros"], True),
    ("estás segura de que", "Ты уверена, что", "tú", ["seguro"], True),
]
SAME = {"yo": {"yo"}, "nosotros": {"yo", "nosotros", "nosotras"}, "tú": {"tú", "vosotros", "vosotras"}}
CLAUSES = [  # глагол, дополнение, русский глагол, русское дополнение
    ("venir", "", "прийти", ""),
    ("venir", "tarde", "прийти", "поздно"),
    ("venir", "temprano", "прийти", "рано"),
    ("venir", "a la fiesta", "прийти", "на вечеринку"),
    ("venir", "mañana", "прийти", "завтра"),
    ("tener", "hambre", "проголодаться", ""),
    ("tener", "problemas", None, "проблемы"),
    ("tener", "que trabajar", None, "работать"),
    ("poder", "venir", "смочь", "прийти"),
    ("poder", "ayudarnos", "смочь", "помочь нам"),
    ("querer", "venir", "захотеть", "прийти"),
    ("querer", "comer", "захотеть", "есть"),
    ("saber", "la verdad", "узнать", "правду"),
    ("saber", "el resultado", "узнать", "результат"),
    ("hacer", "los deberes", "сделать", "домашнюю работу"),
    ("hacer", "la cena", "приготовить", "ужин"),
    ("decir", "la verdad", "сказать", "правду"),
    ("salir", "temprano", "выйти", "рано"),
    ("poner", "la mesa", "накрыть", "на стол"),
    ("aprobar", "el examen", "сдать", "экзамен"),
]


def clause_ru(v, obj, spec, ru_obj, who, neg) -> list:
    """Русское придаточное: «он придёт поздно», «у него будут проблемы», «ему придётся работать»."""
    if v == "tener" and obj == "problemas":
        return [U[who], "не будет проблем" if neg else "будут проблемы"]
    if v == "tener" and obj.startswith("que"):
        return [DAT[who], "не" if neg else None, "придётся", ru_obj]
    return [PERSONS[who]["ru"], "не" if neg else None, ru_v(spec, who), ru_obj]


def fam_prob(rng, out: Out) -> None:
    k = 0
    for v, obj, spec, ru_obj in CLAUSES:
        for lead, ru_lead, thinker, lead_traps, q in LEADS:
            who = WHO[(k * 7) % len(WHO)]
            k += 1
            bad = set(SAME.get(thinker, ())) | {"nosotras"}  # «Creo que nosotras…» — неестественно
            if thinker == "tú":
                bad |= {"usted", "ustedes"}  # «Ты уверен, что Вы…» — на «ты» и на «Вы» сразу
            if thinker == "nosotros":
                bad |= {"ellas"}  # «Мы думаем…» с подсказкой «только женщины» — непонятно, про кого она
            if obj == "ayudarnos":
                bad |= {"yo", "nosotros", "nosotras"}
                if thinker == "nosotros":
                    continue
            tries = 0
            while who in bad and tries < 12:
                who = WHO[(WHO.index(who) + 5) % len(WHO)]
                tries += 1
            neg = v != "aprobar" and rng.random() < 0.25
            drop = who in DROP
            subj = None if drop else who
            form = fut(v, who) if v in VERBS else reg_forms(v)["fut"][PERSONS[who]["form"]]
            clause = [subj, "no" if neg else None, form, obj]
            es = es_text(lead.split() + clause, q)
            if n_words(es) > 8:
                continue
            alts = []
            if lead in ("probablemente", "seguramente") and subj:  # Él seguramente vendrá tarde.
                alts.append(es_text([subj, lead, "no" if neg else None, form, obj]))
            cr = clause_ru(v, obj, spec, ru_obj, who, neg)
            if lead == "seguramente":
                # «Он наверняка придёт поздно.», «Наверняка у него не будет денег.»
                if cr[0].startswith("у ") or cr[0] in DAT.values():
                    ru = ru_text(["Наверняка"] + cr)
                else:
                    ru = ru_text(cr[:1] + ["наверняка"] + cr[1:])
            else:
                ru = ru_text([ru_lead] + cr, q)
            answer = answer_of(es)
            if v in VERBS:
                traps = [form_of(v, "wrong", who)] + confused_forms(VERBS[v]["fut"], who, 2, exclude=answer)
            else:  # aprobar: aprobarás → aprobará, exámen
                traps = confused_forms(reg_forms(v)["fut"], who, 2, exclude=answer) + ["exámen"]
            cands = traps[:1] + lead_traps + traps[1:]
            cands += pron_traps(who, rng, answer)[:1] if subj else []
            cands += obj_traps(obj)
            tps = ["prob"] + ([VERBS[v]["topic"]] if v in VERBS else []) + (["pron"] if obj == "ayudarnos" else [])
            out.add(finish(ru, es, cands, who=who, verb=v, topics=tps, alts=alts))


def build() -> Out:
    rng = random.Random(SEED)
    out = Out()
    fam_stems(rng, out)
    fam_tener(rng, out)
    fam_haber(rng, out)
    fam_nada(rng, out)
    fam_clitic_future(rng, out)
    fam_qword(rng, out)
    fam_ira(rng, out)
    fam_pron(rng, out)
    fam_prob(rng, out)
    return out


if __name__ == "__main__":
    phrases = build()
    print(f"собрано {len(phrases)}; повторов выброшено {phrases.dup}, одинаковых подсказок {len(phrases.clash)}")
    for c in phrases.clash[:20]:
        print("   ", c)
    save(LESSON, list(phrases))
