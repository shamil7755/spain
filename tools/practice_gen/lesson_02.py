"""Урок 2: глаголы на -er, контраст с -ar, вопросительные слова, ¿quién?, ¿por qué? и porque.

Что строится (всё — в more; 100 основных фраз в phrases генератор не трогает):
  1. «кто + (no) + глагол на -er + (дополнение)»: 15 глаголов урока × 12 лиц × утверждение,
     отрицание, вопрос; к каждому глаголу — свои подходящие дополнения (como pan, cojo el autobús);
  2. то же с глаголами на -ar из урока 1 (тема «-ar или -er»): ловушка — чужое окончание (hable, compre);
  3. -ar и -er в одной фразе: Él habla y come.;
  4. вопросы со словами qué, dónde, cuándo, cómo: ¿Qué comes? ¿Dónde corre él?;
  5. ¿Quién…? и ¿Quiénes…?: ¿Quién lee? ¿Quiénes venden libros?;
  6. ¿Por qué…?, «…porque…» и короткий ответ Porque trabajo.;
  7. que, cuando, donde без знака: Creo que sí. Leo cuando viajo. Como donde trabajo.

Здесь же — помощники для фраз из двух частей (их берёт и lesson_03.py).

    python -I -X utf8 tools/practice_gen/lesson_02.py
"""
from __future__ import annotations

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import PERSONS, TWIN, WHO, P, cap, confused_forms, present, pronoun_trap, save  # noqa: E402

# ---------- Данные: глаголы и дополнения ----------


def V(inf: str, ru: str, forms: str | None = None) -> dict:
    """Глагол: инфинитив, 6 русских форм (я, ты, он, мы, вы, они), 6 испанских (по умолчанию правильные)."""
    return {"es": inf, "ru": ru.split(), "forms": forms.split() if forms else present(inf), "group": inf[-2:]}


def O(es: str, ru: str, pos: str = "after", neg: bool = True, ru_forms: str | None = None, traps=()) -> dict:
    """Дополнение или наречие после глагола.

    pos="before" — по-русски перед глаголом: «много читаю», «хорошо понимаю»;
    neg=False — без отрицания (no lee mucho — не «не много читает»);
    ru_forms — русские формы глагола с этим дополнением: cojo el autobús — «сажусь на автобус»;
    traps — ловушки к дополнению: не тот род артикля, не тот предлог.
    """
    return {"es": es, "ru": ru, "pos": pos, "neg": neg, "ru_forms": ru_forms.split() if ru_forms else None,
            "traps": list(traps)}


# Общие дополнения (уроки 1–3 используют одни и те же слова).
AQUI = O("aquí", "здесь")
MUCHO = O("mucho", "много", pos="before", neg=False)
BIEN = O("bien", "хорошо", pos="before", neg=False)
PAN = O("pan", "хлеб")
AGUA = O("agua", "воду")
VINO = O("vino", "вино")
CAFE = O("café", "кофе")
LIBROS = O("libros", "книги")
CASAS = O("casas", "дома")
DINERO = O("dinero", "деньги")
UN_LIBRO = O("un libro", "книгу", neg=False, traps=["una"])  # no lee un libro — неестественно
EL_LIBRO = O("el libro", "книгу", traps=["la"])
LA_CASA = O("la casa", "дом", traps=["el"])
UNA_CASA = O("una casa", "дом", neg=False, traps=["un"])
LA_MESA = O("la mesa", "стол", traps=["el"])
EL_DINERO = O("el dinero", "деньги", traps=["la"])
EL_AUTOBUS = O("el autobús", "автобус", traps=["la"])
ESPANOL = O("español", "испанский")  # учу, практикую испанский
ESPANOL_PO = O("español", "по-испански")  # говорю, понимаю по-испански

# Дополнения со своими русскими формами глагола.
APR_ES = O("español", "испанский", ru_forms="учу учишь учит учим учите учат")
EXAMEN = O("el examen", "экзамена", traps=["la"])
OCHEN = O("mucho", "очень", pos="before", neg=False)  # temen mucho — очень боятся
COGER_BUS = O("el autobús", "на автобус", ru_forms="сажусь садишься садится садимся садитесь садятся",
              traps=["la"])
NINOS = O("a los niños", "детей", traps=["las"])  # recoger a los niños — забирать детей
REC_MESA = O("la mesa", "со стола", ru_forms="убираю убираешь убирает убираем убираете убирают", traps=["el"])
REC_LIBROS = O("los libros", "книги", ru_forms="собираю собираешь собирает собираем собираете собирают",
               traps=["las"])
P_LLAMAR = O("llamar", "позвонить", traps=["llamo"])
P_AYUDAR = O("ayudar", "помочь", traps=["ayudo"])
POS_CASA = O("una casa", "домом", neg=False, traps=["un"])
NINOS_DAT = O("a los niños", "детям", traps=["las"])  # ayudar a los niños — помогать детям
PAGO_CAFE = O("el café", "за кофе", traps=["la"])

# Русские формы «изучать» (¿Qué aprendes? — Что ты изучаешь?) и «думать» (Creo que sí).
IZUCH = "изучаю изучаешь изучает изучаем изучаете изучают".split()
DUMAT = "думаю думаешь думает думаем думаете думают".split()

ER = {v["es"]: v for v in [
    V("comer", "ем ешь ест едим едите едят"),
    V("beber", "пью пьёшь пьёт пьём пьёте пьют"),
    V("leer", "читаю читаешь читает читаем читаете читают"),
    V("correr", "бегаю бегаешь бегает бегаем бегаете бегают"),
    V("aprender", "учусь учишься учится учимся учитесь учатся"),
    V("romper", "ломаю ломаешь ломает ломаем ломаете ломают"),
    V("temer", "боюсь боишься боится боимся боитесь боятся"),
    V("creer", "верю веришь верит верим верите верят"),
    V("coger", "беру берёшь берёт берём берёте берут", "cojo coges coge cogemos cogéis cogen"),
    V("recoger", "забираю забираешь забирает забираем забираете забирают",
      "recojo recoges recoge recogemos recogéis recogen"),
    V("prometer", "обещаю обещаешь обещает обещаем обещаете обещают"),
    V("comprender", "понимаю понимаешь понимает понимаем понимаете понимают"),
    V("vender", "продаю продаёшь продаёт продаём продаёте продают"),
    V("esconder", "прячу прячешь прячет прячем прячете прячут"),
    V("poseer", "владею владеешь владеет владеем владеете владеют"),
]}

# Глаголы на -ar из урока 1. Без tomar (в уроке 2 «брать» — coger) и estudiar («учиться» — aprender).
AR = {v["es"]: v for v in [
    V("hablar", "говорю говоришь говорит говорим говорите говорят"),
    V("trabajar", "работаю работаешь работает работаем работаете работают"),
    V("descansar", "отдыхаю отдыхаешь отдыхает отдыхаем отдыхаете отдыхают"),
    V("cantar", "пою поёшь поёт поём поёте поют"),
    V("bailar", "танцую танцуешь танцует танцуем танцуете танцуют"),
    V("ayudar", "помогаю помогаешь помогает помогаем помогаете помогают"),
    V("llamar", "звоню звонишь звонит звоним звоните звонят"),
    V("llegar", "прихожу приходишь приходит приходим приходите приходят"),
    V("terminar", "заканчиваю заканчиваешь заканчивает заканчиваем заканчиваете заканчивают"),
    V("buscar", "ищу ищешь ищет ищем ищете ищут"),
    V("pasear", "гуляю гуляешь гуляет гуляем гуляете гуляют"),
    V("usar", "использую используешь использует используем используете используют"),
    V("preguntar", "спрашиваю спрашиваешь спрашивает спрашиваем спрашиваете спрашивают"),
    V("contestar", "отвечаю отвечаешь отвечает отвечаем отвечаете отвечают"),
    V("escuchar", "слушаю слушаешь слушает слушаем слушаете слушают"),
    V("pagar", "плачу платишь платит платим платите платят"),
    V("comprar", "покупаю покупаешь покупает покупаем покупаете покупают"),
    V("esperar", "жду ждёшь ждёт ждём ждёте ждут"),
    V("viajar", "путешествую путешествуешь путешествует путешествуем путешествуете путешествуют"),
    V("dejar", "оставляю оставляешь оставляет оставляем оставляете оставляют"),
    V("cambiar", "меняю меняешь меняет меняем меняете меняют"),
    V("guardar", "храню хранишь хранит храним храните хранят"),
    V("andar", "хожу ходишь ходит ходим ходите ходят"),
    V("alquilar", "арендую арендуешь арендует арендуем арендуете арендуют"),
    V("entrar", "вхожу входишь входит входим входите входят"),
    V("practicar", "практикую практикуешь практикует практикуем практикуете практикуют"),
]}

# ---------- Ловушки-формы ----------

ENDS = {
    "ar": ["o", "as", "a", "amos", "áis", "an"],
    "er": ["o", "es", "e", "emos", "éis", "en"],
    "ir": ["o", "es", "e", "imos", "ís", "en"],
}


def stem(verb: dict) -> str:
    return verb["es"][:-2]


def swap_ar_er(verb: dict, i: int) -> str | None:
    """Окончание другой группы: habla → hable, come → coma. Где меняется буква (busque, coja) — нет."""
    s, g = stem(verb), verb["group"]
    if i == 0 or g not in ("ar", "er") or s[-1] in "cgz":
        return None
    return s + ENDS["er" if g == "ar" else "ar"][i]


def ir_as_er(verb: dict, i: int) -> str | None:
    """«Мы/вы» у -ir с окончанием -er: vivemos, vivéis."""
    if verb["group"] != "ir" or i not in (3, 4):
        return None
    return stem(verb) + ENDS["er"][i]


def er_as_ir(verb: dict, i: int) -> str | None:
    """«Мы/вы» у -er с окончанием -ir: comimos, comís (leímos — со знаком)."""
    if verb["group"] != "er" or i not in (3, 4):
        return None
    s = stem(verb)
    if i == 3:
        return s + ("ímos" if s[-1] in "aeo" else "imos")
    return s + "ís"


def single_e(verb: dict, i: int) -> str | None:
    """leer, creer, poseer: одна e вместо двух — len, lemos, léis."""
    f = verb["forms"][i]
    if i in (3, 4, 5) and ("ee" in f or "eé" in f):
        return f.replace("ee", "e").replace("eé", "é")
    return None


def cogo(verb: dict, i: int) -> str | None:
    """coger, recoger: у «я» — j (cojo), ловушка — cogo."""
    if i == 0 and verb["es"].endswith("coger"):
        return stem(verb) + "o"
    return None


def verb_traps(verb: dict, who: str, rng: random.Random, mode: str) -> list[str]:
    """Две неверные формы глагола, самая полезная первой.

    mode "l2" (урок 2): -ar — чужое окончание (hable); -er — cogo, len или иногда coma;
    mode "l3" (урок 3): -ir «мы/вы» — vivemos, vivéis; -er «мы/вы» — comimos, comís; -ar — hable.
    Остальное — формы того же глагола, которые путают с нужной (comes → come, coméis).
    """
    i = PERSONS[who]["form"]
    right = verb["forms"][i]
    g = verb["group"]
    special = []
    if mode == "l2":
        if g == "ar":
            special.append(swap_ar_er(verb, i))
        else:
            special += [cogo(verb, i), single_e(verb, i) if rng.random() < 0.6 else None]
            if not any(special) and rng.random() < 0.35:
                special.append(swap_ar_er(verb, i))
    else:
        if g == "ir":
            special.append(ir_as_er(verb, i))
        elif g == "er":
            special += [er_as_ir(verb, i), cogo(verb, i)]
        elif rng.random() < 0.6:
            special.append(swap_ar_er(verb, i))
    out = []
    for f in [x for x in special if x] + confused_forms(verb["forms"], who, 3):
        if f != right and f not in out:
            out.append(f)
    return out[:2]


def fill(answer: list[str], must, maybe, rng: random.Random, n: int = 4) -> list[str]:
    """Ловушки: сначала обязательные, потом часть необязательных (с вероятностью); не больше n,
    без слов ответа и без повторов."""
    ans = {w.lower() for w in answer}
    out: list[str] = []

    def add(x):
        if x and x.lower() not in ans and x not in out and len(out) < n:
            out.append(x)

    for x in must:
        add(x)
    opts = [x for x, pr in maybe if x and rng.random() < pr]
    rng.shuffle(opts)
    for x in opts:
        add(x)
    return out


# ---------- Сборка фраз ----------

# В вопросе со словом без местоимения — как в основных фразах: ¿Qué comes? ¿Cuándo vendéis la casa?
# Остальным (él, usted, nosotras…) местоимение нужно: ¿Qué come él? — второй вариант ¿Qué él come?
NO_PRON_Q = ("tú", "nosotros", "vosotros")
# Во фразе с porque, cuando, donde — как в курсе: No como porque trabajo. Él aprende porque viaja.
NO_PRON_LINK = ("yo", "tú", "nosotros", "vosotros")
Q_WHO = [w for w in WHO if w != "yo"]

QW_RU = {"qué": "что", "dónde": "где", "cuándo": "когда", "cómo": "как", "por qué": "почему"}
QW_TRAPS = {
    "qué": ["dónde", "cómo", "quién", "que"],
    "dónde": ["cuándo", "cómo", "donde", "qué"],
    "cuándo": ["dónde", "cómo", "cuando", "qué"],
    "cómo": ["dónde", "cuándo", "como", "qué"],
    "por qué": ["porque"],
}


def es_form(verb: dict, who: str) -> str:
    return verb["forms"][PERSONS[who]["form"]]


def ru_verb(verb: dict, who: str, obj: dict | None = None, ru_forms=None) -> str:
    forms = ru_forms or (obj or {}).get("ru_forms") or verb["ru"]
    return forms[PERSONS[who]["ru_form"]]


def es_part(verb: dict, who: str, obj=None, neg=False) -> list[str]:
    if neg and obj and not obj["neg"]:
        raise SystemExit(f"{verb['es']} {obj['es']!r}: с этим дополнением «не» не ставим")
    return (["no"] if neg else []) + [es_form(verb, who)] + (obj["es"].split() if obj else [])


def ru_part(verb: dict, who: str, obj=None, neg=False, ru_forms=None) -> list[str]:
    core = (["не"] if neg else []) + [ru_verb(verb, who, obj, ru_forms)]
    if not obj or not obj["ru"]:
        return core
    return [obj["ru"]] + core if obj["pos"] == "before" else core + [obj["ru"]]


def text_es(words: list[str], q: bool = False) -> str:
    body = cap(" ".join(words))
    return f"¿{body}?" if q else f"{body}."


def text_ru(words: list[str], q: bool = False) -> str:
    return cap(" ".join(words)) + ("?" if q else ".")


def kind_ok(obj, kind: str, who: str = "") -> bool:
    if who == "yo" and kind == "q":
        return False
    return not (kind == "no" and obj and not obj["neg"])


def simple(verb, who, kind, obj, rng, topics, mode) -> dict:
    """«кто + (no) + глагол + (дополнение)»: Yo como pan. / Él no come pan. / ¿Tú comes pan?"""
    neg, q = kind == "no", kind == "q"
    es_w = [who] + es_part(verb, who, obj, neg)
    ru_w = [PERSONS[who]["ru"]] + ru_part(verb, who, obj, neg)
    vt = verb_traps(verb, who, rng, mode)
    twin = TWIN.get(who)
    maybe = [(pronoun_trap(who, rng, exclude=es_w), 0.5), (None if neg else "no", 0.3)]
    maybe += [(t, 0.6) for t in (obj or {}).get("traps", [])]
    extra = fill(es_w, vt + ([twin] if twin else []), maybe, rng)
    return P(text_ru(ru_w, q), text_es(es_w, q), extra, who=who, verb=verb["es"], topics=topics,
             hint=PERSONS[who].get("hint"))


def qword(qw, verb, who, obj, neg, rng, topics, mode, ru_qw=None, ru_forms=None) -> dict:
    """Вопрос со словом: ¿Qué comes? / ¿Dónde corre él? (и ¿Dónde él corre?) / ¿Por qué no lee él?"""
    head, tail = qw.split(), (obj["es"].split() if obj else [])
    v, negw = es_form(verb, who), (["no"] if neg else [])
    pron = who not in NO_PRON_Q
    if pron:
        es_w = head + negw + [v, who] + tail
        alt = [text_es(head + [who] + negw + [v] + tail, True)]
    else:
        es_w = head + negw + [v] + tail
        alt = None
    ru_w = [ru_qw or QW_RU[qw], PERSONS[who]["ru"]] + ru_part(verb, who, obj, neg, ru_forms)
    vt = verb_traps(verb, who, rng, mode)
    qt = QW_TRAPS[qw]
    must = vt[:1] + [qt[0] if len(qt) == 1 else rng.choice(qt)]
    maybe = [(vt[1] if len(vt) > 1 else None, 0.7)]
    if pron:
        maybe += [(TWIN.get(who), 0.8), (pronoun_trap(who, rng, exclude=es_w), 0.4)]
    maybe += [(t, 0.3) for t in (obj or {}).get("traps", [])]
    extra = fill(es_w, must, maybe, rng)
    return P(text_ru(ru_w, True), text_es(es_w, True), extra, who=who, verb=verb["es"], topics=topics,
             hint=PERSONS[who].get("hint"), alt=alt)


def quien(verb, obj, neg, plural, rng, topics) -> dict:
    """¿Quién lee? (глагол как у «он») / ¿Quiénes venden libros? (о нескольких — как у «они»)."""
    who = "ellos" if plural else "él"
    es_w = ["quiénes" if plural else "quién"] + es_part(verb, who, obj, neg)
    if obj and obj["es"] == "aquí":  # Кто здесь бегает?
        ru_w = ["кто", "здесь"] + ru_part(verb, "él", None, neg)
    else:
        ru_w = ["кто"] + ru_part(verb, "él", obj, neg)
    f = verb["forms"]
    if plural:
        must = ["quién", f[4]]
        maybe = [(f[1], 0.4), (rng.choice(["qué", "cómo"]), 0.4)]
    else:
        must = [f[1], f[5]]
        maybe = [(rng.choice(["qué", "cómo", "dónde", "quien"]), 0.8)]
    maybe += [(t, 0.4) for t in (obj or {}).get("traps", [])]
    extra = fill(es_w, must, maybe, rng)
    return P(text_ru(ru_w, True), text_es(es_w, True), extra, verb=verb["es"], topics=topics,
             hint="о нескольких" if plural else None)


def both(v1, v2, who, obj, q, rng, topics, mode, main=None) -> dict:
    """Два глагола одного лица: Él habla y come. / Usted habla y escribe bien. Дополнение — в конце."""
    es_w = [who, es_form(v1, who), "y", es_form(v2, who)] + (obj["es"].split() if obj else [])
    r1, r2 = ru_verb(v1, who), ru_verb(v2, who, obj)
    pr = PERSONS[who]["ru"]
    if obj and obj["pos"] == "before":
        ru_w = [pr, obj["ru"], r1, "и", r2]
    else:
        ru_w = [pr, r1, "и", r2] + ([obj["ru"]] if obj else [])
    t1, t2 = verb_traps(v1, who, rng, mode), verb_traps(v2, who, rng, mode)
    maybe = [(TWIN.get(who), 0.8), (pronoun_trap(who, rng, exclude=es_w), 0.4), (t1[1], 0.3), (t2[1], 0.3)]
    maybe += [(t, 0.3) for t in (obj or {}).get("traps", [])]
    extra = fill(es_w, [t1[0], t2[0]], maybe, rng)
    return P(text_ru(ru_w, q), text_es(es_w, q), extra, who=who, verb=(main or v2)["es"], topics=topics,
             hint=PERSONS[who].get("hint"))


LINK_RU = {"porque": ", потому что ", "cuando": ", когда ", "donde": " там, где "}
LINK_TRAPS = {"porque": ["por", "qué"], "cuando": ["cuándo"], "donde": ["dónde"]}


def link(word, c1, c2, who, rng, topics, mode, main=None) -> dict:
    """Две части с одним подлежащим: No como porque trabajo. / Leo cuando viajo. / Como donde trabajo.
    c1, c2 — (глагол, дополнение, отрицание)."""
    (v1, o1, n1), (v2, o2, n2) = c1, c2
    pron = who not in NO_PRON_LINK
    es_w = ([who] if pron else []) + es_part(v1, who, o1, n1) + [word] + es_part(v2, who, o2, n2)
    ru1 = " ".join([PERSONS[who]["ru"]] + ru_part(v1, who, o1, n1))
    ru = cap(ru1) + LINK_RU[word] + " ".join(ru_part(v2, who, o2, n2)) + "."
    t1, t2 = verb_traps(v1, who, rng, mode), verb_traps(v2, who, rng, mode)
    maybe = [(t2[0], 0.5)]
    if pron:
        maybe += [(TWIN.get(who), 0.7), (pronoun_trap(who, rng, exclude=es_w), 0.3)]
    extra = fill(es_w, LINK_TRAPS[word] + t1[:1], maybe, rng)
    return P(ru, text_es(es_w), extra, who=who, verb=(main or v1)["es"], topics=topics,
             hint=PERSONS[who].get("hint"))


def porque_answer(verb, obj, neg, who, rng, topics, mode) -> dict:
    """Короткий ответ: Porque trabajo. — Потому что я работаю. / Porque él viaja mucho."""
    pron = who not in NO_PRON_LINK
    es_w = ["porque"] + ([who] if pron else []) + es_part(verb, who, obj, neg)
    ru_w = ["потому", "что", PERSONS[who]["ru"]] + ru_part(verb, who, obj, neg)
    vt = verb_traps(verb, who, rng, mode)
    maybe = [(vt[1], 0.4)] + ([(TWIN.get(who), 0.6)] if pron else [])
    extra = fill(es_w, ["por", "qué", vt[0]], maybe, rng)
    return P(text_ru(ru_w), text_es(es_w), extra, who=who, verb=verb["es"], topics=topics,
             hint=PERSONS[who].get("hint"))


# ---------- Наборы фраз ----------

KINDS = [(w, k) for w in WHO for k in ("yes", "no", "q") if not (w == "yo" and k == "q")]


def conj_all(verbs: dict, objs: dict, rng, topics_fn, mode, p2: float = 0.4, kinds=KINDS) -> list[dict]:
    """Каждый глагол × все лица × утверждение, отрицание, вопрос (у «я» вопроса нет).
    Дополнение — по кругу из списка глагола; с вероятностью p2 ещё одна фраза с другим дополнением.
    kinds — пары (лицо, вид), по умолчанию все."""
    out = []
    for inf, variants in objs.items():
        verb = verbs[inf]
        k0 = rng.randrange(len(variants))
        for j, (who, kind) in enumerate(kinds):
            allowed = [o for o in variants if kind_ok(o, kind)]
            if not allowed:  # poseer una casa — без отрицания
                continue
            first = allowed[(k0 + j) % len(allowed)]
            picks = [first]
            if len(allowed) > 1 and rng.random() < p2:
                picks.append(rng.choice([o for o in allowed if o is not first]))
            for o in picks:
                out.append(simple(verb, who, kind, o, rng, topics_fn([verb], who), mode))
    return out


def conj_some(verbs: dict, objs: dict, rng, topics_fn, mode, n_who: int, persons=WHO) -> list[dict]:
    """Каждый глагол с каждым дополнением × n_who случайных лиц; вид фразы — случайный."""
    out = []
    for inf, variants in objs.items():
        verb = verbs[inf]
        for o in variants:
            for who in rng.sample(list(persons), min(n_who, len(persons))):
                kinds = [k for k in ("yes", "no", "q") if kind_ok(o, k, who)]
                out.append(simple(verb, who, rng.choice(kinds), o, rng, topics_fn([verb], who), mode))
    return out


def Q(qw, inf, obj=None, neg=False, ru_qw=None, ru_forms=None) -> dict:
    """Вопрос со словом. neg: False — без «не», True — только с «не», "both" — и так, и так."""
    return {"qw": qw, "inf": inf, "obj": obj, "neg": neg, "ru_qw": ru_qw, "ru_forms": ru_forms}


def qword_set(combos, verbs: dict, rng, topics_fn, extra_topics, mode, n_who: int, persons=Q_WHO) -> list[dict]:
    out = []
    for c in combos:
        verb = verbs[c["inf"]]
        for who in rng.sample(list(persons), min(n_who, len(persons))):
            negs = [False, True] if c["neg"] == "both" else [bool(c["neg"])]
            if c["neg"] == "both" and rng.random() < 0.5:
                negs = [rng.choice(negs)]
            for neg in negs:
                out.append(qword(c["qw"], verb, who, c["obj"], neg, rng,
                                 topics_fn([verb], who) + extra_topics, mode, c["ru_qw"], c["ru_forms"]))
    return out


# ---------- Урок 2 ----------

ER_OBJ = {
    "comer": [None, PAN, AQUI, MUCHO],
    "beber": [None, AGUA, VINO, CAFE],
    "leer": [None, UN_LIBRO, LIBROS, MUCHO, BIEN],
    "correr": [None, MUCHO, AQUI, BIEN],
    "aprender": [None, APR_ES],
    "romper": [LA_MESA],
    "temer": [None, EXAMEN, OCHEN],
    "creer": [None],
    "coger": [COGER_BUS, EL_LIBRO, EL_DINERO],
    "recoger": [NINOS, REC_MESA, REC_LIBROS],
    "prometer": [None, MUCHO, P_LLAMAR, P_AYUDAR],
    "comprender": [None, BIEN, ESPANOL_PO],
    "vender": [LA_CASA, LIBROS, PAN, CASAS, CAFE],
    "esconder": [EL_DINERO, EL_LIBRO],
    "poseer": [POS_CASA],
}

AR_OBJ = {
    "hablar": [ESPANOL_PO, BIEN, MUCHO],
    "trabajar": [AQUI, MUCHO],
    "descansar": [AQUI],
    "cantar": [BIEN],
    "bailar": [BIEN],
    "ayudar": [NINOS_DAT, MUCHO],
    "buscar": [EL_LIBRO, EL_DINERO],
    "pasear": [AQUI],
    "preguntar": [MUCHO],
    "contestar": [BIEN],
    "pagar": [PAGO_CAFE, MUCHO],
    "comprar": [PAN, LIBROS, UNA_CASA, CAFE, VINO, AGUA],
    "esperar": [EL_AUTOBUS],
    "viajar": [MUCHO],
    "dejar": [EL_DINERO, EL_LIBRO],
    "cambiar": [DINERO],
    "guardar": [EL_DINERO],
    "andar": [MUCHO],
    "alquilar": [UNA_CASA],
    "practicar": [ESPANOL],
}

QW_ER = [
    Q("qué", "comer", neg="both"), Q("dónde", "comer"), Q("cuándo", "comer"),
    Q("qué", "beber", neg="both"), Q("dónde", "beber", CAFE), Q("cuándo", "beber", CAFE), Q("cuándo", "beber", VINO),
    Q("qué", "leer"), Q("dónde", "leer"), Q("cuándo", "leer"), Q("cómo", "leer"),
    Q("dónde", "correr"), Q("cuándo", "correr"), Q("cómo", "correr"),
    Q("qué", "aprender", ru_forms=IZUCH), Q("dónde", "aprender", APR_ES), Q("cómo", "aprender", APR_ES),
    Q("qué", "romper"),
    Q("qué", "temer", ru_qw="чего"),
    Q("qué", "coger"), Q("dónde", "coger", COGER_BUS), Q("cuándo", "coger", COGER_BUS),
    Q("qué", "recoger"), Q("dónde", "recoger", NINOS), Q("cuándo", "recoger", NINOS),
    Q("qué", "prometer"),
    Q("qué", "comprender", neg=True),
    Q("qué", "vender"), Q("dónde", "vender", LIBROS), Q("dónde", "vender", PAN), Q("cuándo", "vender", LA_CASA),
    Q("qué", "esconder"), Q("dónde", "esconder", EL_DINERO),
    Q("qué", "poseer", ru_qw="чем"),
]

QW_AR = [
    Q("dónde", "trabajar"), Q("cuándo", "trabajar"),
    Q("qué", "comprar"), Q("dónde", "comprar", PAN), Q("cuándo", "comprar", PAN),
    Q("cuándo", "llegar"),
    Q("qué", "buscar"),
    Q("dónde", "bailar"), Q("cómo", "bailar"), Q("cuándo", "bailar"),
    Q("dónde", "descansar"), Q("cuándo", "descansar"), Q("cómo", "descansar"),
    Q("dónde", "hablar", ESPANOL_PO), Q("cuándo", "hablar", ESPANOL_PO),
    Q("qué", "cantar"), Q("dónde", "cantar"), Q("cómo", "cantar"),
    Q("cuándo", "pagar"), Q("cómo", "pagar"),
    Q("qué", "esperar", ru_qw="чего"), Q("dónde", "esperar", EL_AUTOBUS),
    Q("qué", "escuchar"),
    Q("cuándo", "viajar"), Q("cómo", "viajar"),
    Q("dónde", "pasear"), Q("cuándo", "pasear"),
    Q("cuándo", "llamar"),
    Q("qué", "preguntar"), Q("qué", "contestar"),
    Q("cómo", "ayudar"),
    Q("qué", "usar"),
    Q("cuándo", "terminar"),
    Q("qué", "guardar"), Q("dónde", "guardar", EL_DINERO),
    Q("qué", "cambiar"), Q("qué", "alquilar"),
    Q("qué", "dejar"), Q("dónde", "dejar", EL_DINERO),
    Q("cuándo", "practicar", ESPANOL),
]

# ¿Por qué…? — (глагол, дополнение, с «не»).
PQ_ER = [
    ("comer", None, True), ("comer", PAN, True), ("comer", AQUI, False), ("comer", MUCHO, False),
    ("beber", VINO, True), ("beber", CAFE, False), ("beber", CAFE, True), ("beber", MUCHO, False),
    ("leer", None, True), ("leer", MUCHO, False), ("leer", LIBROS, True),
    ("correr", None, False), ("correr", None, True), ("correr", MUCHO, False),
    ("aprender", APR_ES, False), ("aprender", APR_ES, True),
    ("romper", LA_MESA, False),
    ("temer", None, False), ("temer", EXAMEN, False), ("temer", None, True),
    ("creer", None, True),
    ("coger", COGER_BUS, True), ("coger", EL_DINERO, False),
    ("recoger", NINOS, True), ("recoger", REC_MESA, True),
    ("prometer", MUCHO, False), ("prometer", P_LLAMAR, False),
    ("comprender", None, True),
    ("vender", LA_CASA, False), ("vender", LA_CASA, True), ("vender", LIBROS, False),
    ("esconder", EL_DINERO, False),
]
PQ_AR = [
    ("hablar", None, True), ("hablar", ESPANOL_PO, True), ("hablar", MUCHO, False),
    ("trabajar", None, True), ("trabajar", MUCHO, False), ("trabajar", AQUI, False),
    ("descansar", None, True), ("cantar", None, True), ("bailar", None, True),
    ("pagar", None, True), ("llamar", None, True), ("contestar", None, True), ("escuchar", None, True),
    ("llegar", None, True), ("viajar", MUCHO, False), ("ayudar", None, True), ("comprar", PAN, True),
    ("entrar", None, True), ("esperar", EL_AUTOBUS, False), ("preguntar", MUCHO, False),
]

# ¿Quién…? — (глагол, дополнение, с «не»); QUIENES — то же о нескольких.
QUIEN_ER = [
    ("comer", None, False), ("comer", PAN, False), ("comer", AQUI, False), ("comer", MUCHO, False),
    ("comer", None, True),
    ("beber", VINO, False), ("beber", CAFE, False), ("beber", AGUA, False), ("beber", MUCHO, False),
    ("beber", VINO, True), ("beber", CAFE, True),
    ("leer", None, False), ("leer", LIBROS, False), ("leer", UN_LIBRO, False), ("leer", MUCHO, False),
    ("leer", BIEN, False), ("leer", None, True),
    ("correr", None, False), ("correr", AQUI, False), ("correr", MUCHO, False), ("correr", BIEN, False),
    ("aprender", None, False), ("aprender", APR_ES, False),
    ("romper", LA_MESA, False),
    ("temer", None, False), ("temer", EXAMEN, False), ("temer", OCHEN, False),
    ("creer", None, False), ("creer", None, True),
    ("coger", EL_DINERO, False), ("coger", EL_LIBRO, False), ("coger", COGER_BUS, False),
    ("recoger", NINOS, False), ("recoger", REC_MESA, False), ("recoger", REC_LIBROS, False),
    ("prometer", MUCHO, False), ("prometer", P_LLAMAR, False), ("prometer", P_AYUDAR, False),
    ("comprender", None, False), ("comprender", None, True), ("comprender", BIEN, False),
    ("comprender", ESPANOL_PO, False),
    ("vender", LA_CASA, False), ("vender", LIBROS, False), ("vender", PAN, False), ("vender", CAFE, False),
    ("esconder", EL_DINERO, False), ("esconder", EL_LIBRO, False),
    ("poseer", POS_CASA, False),
]
QUIEN_AR = [
    ("pagar", None, False), ("pagar", None, True), ("pagar", PAGO_CAFE, False),
    ("hablar", ESPANOL_PO, False), ("hablar", BIEN, False), ("hablar", MUCHO, False),
    ("trabajar", AQUI, False), ("trabajar", MUCHO, False), ("trabajar", None, True),
    ("descansar", AQUI, False), ("cantar", None, False), ("cantar", BIEN, False),
    ("bailar", None, False), ("bailar", BIEN, False), ("bailar", None, True),
    ("llamar", None, False), ("llegar", None, False), ("entrar", None, False), ("escuchar", None, False),
    ("ayudar", None, False), ("ayudar", NINOS_DAT, False), ("buscar", EL_LIBRO, False),
    ("buscar", EL_DINERO, False), ("pasear", AQUI, False), ("preguntar", None, False),
    ("preguntar", MUCHO, False), ("contestar", None, False), ("contestar", BIEN, False),
    ("comprar", PAN, False), ("comprar", LIBROS, False), ("comprar", VINO, False),
    ("esperar", None, False), ("esperar", EL_AUTOBUS, False), ("viajar", MUCHO, False),
    ("guardar", EL_DINERO, False), ("cambiar", DINERO, False), ("andar", MUCHO, False),
    ("alquilar", UNA_CASA, False), ("practicar", ESPANOL, False),
]
QUIENES = [
    ("comer", AQUI, False), ("beber", VINO, False), ("beber", CAFE, False), ("leer", LIBROS, False),
    ("leer", MUCHO, False), ("correr", AQUI, False), ("correr", MUCHO, False), ("aprender", APR_ES, False),
    ("vender", LIBROS, False), ("vender", PAN, False), ("comprender", None, True), ("creer", None, True),
    ("trabajar", AQUI, False), ("hablar", ESPANOL_PO, False), ("bailar", None, False), ("cantar", None, False),
    ("viajar", MUCHO, False), ("comprar", PAN, False), ("esperar", EL_AUTOBUS, False), ("pagar", None, False),
]

# -ar и -er вместе: (первый глагол, второй, дополнение в конце).
AR_ER = [
    ("hablar", "comer", None), ("trabajar", "aprender", None), ("comprar", "vender", None),
    ("bailar", "beber", None), ("escuchar", "aprender", None), ("escuchar", "comprender", None),
    ("hablar", "comprender", ESPANOL_PO), ("leer", "descansar", None), ("comer", "descansar", None),
    ("cantar", "beber", None), ("viajar", "aprender", APR_ES), ("esperar", "leer", None),
    ("trabajar", "comer", AQUI), ("comprar", "beber", CAFE),
]

# «…porque…»: (главная часть, причина) — части (глагол, дополнение, с «не»).
BECAUSE = [
    (("comer", None, True), ("trabajar", None, False)),
    (("beber", AGUA, False), ("correr", MUCHO, False)),
    (("leer", MUCHO, False), ("aprender", APR_ES, False)),
    (("aprender", APR_ES, False), ("viajar", MUCHO, False)),
    (("vender", LA_CASA, False), ("viajar", MUCHO, False)),
    (("beber", VINO, True), ("trabajar", None, False)),
    (("beber", CAFE, False), ("trabajar", MUCHO, False)),
    (("comprender", None, True), ("hablar", ESPANOL_PO, True)),
    (("comer", AQUI, False), ("trabajar", AQUI, False)),
    (("correr", None, False), ("comer", MUCHO, False)),
    (("leer", None, True), ("trabajar", MUCHO, False)),
    (("beber", AGUA, False), ("correr", None, False)),
    (("descansar", None, False), ("trabajar", MUCHO, False)),
    (("comprender", None, False), ("leer", MUCHO, False)),
    (("aprender", APR_ES, False), ("trabajar", AQUI, False)),
    (("vender", LIBROS, False), ("leer", None, True)),
    (("comer", MUCHO, False), ("correr", MUCHO, False)),
]
# Короткий ответ «Porque…»: (глагол, дополнение, с «не»).
ANSWERS = [
    ("trabajar", None, False), ("aprender", APR_ES, False), ("viajar", MUCHO, False), ("correr", MUCHO, False),
    ("comprender", None, True), ("trabajar", MUCHO, False), ("hablar", ESPANOL_PO, True), ("leer", MUCHO, False),
    ("comer", MUCHO, False), ("beber", VINO, True),
]
ANSWER_WHO = ["yo", "tú", "él", "ella", "nosotros", "ellos", "ellas"]

# cuando, donde без знака: (часть 1, часть 2).
WHEN = [
    (("leer", None, False), ("viajar", None, False)),
    (("leer", None, False), ("descansar", None, False)),
    (("beber", AGUA, False), ("correr", None, False)),
    (("beber", CAFE, False), ("leer", None, False)),
    (("hablar", ESPANOL_PO, False), ("viajar", None, False)),
    (("leer", None, False), ("esperar", EL_AUTOBUS, False)),
    (("leer", None, False), ("comer", None, False)),
]
WHERE = [
    (("comer", None, False), ("trabajar", None, False)),
    (("beber", CAFE, False), ("trabajar", None, False)),
    (("leer", None, False), ("descansar", None, False)),
]

VERBS2 = {**ER, **AR}


def t2(verbs: list[dict], who: str = "") -> list[str]:
    """Темы урока 2 по глаголам фразы: er — есть глагол на -er, ar — есть глагол на -ar."""
    groups = [v["group"] for v in verbs]
    return [g for g in ("er", "ar") if g in groups]


def lead(*verbs: dict, group: str = "er") -> dict:
    """Главный глагол фразы (поле verb): первый глагол этого урока, иначе первый."""
    return next((v for v in verbs if v["group"] == group), verbs[0])


def part(c):
    inf, obj, neg = c
    return (VERBS2[inf], obj, neg)


def creo_que(who: str, yes: bool, q: bool, rng) -> dict:
    """Creo que sí. — Думаю, что да. / ¿Usted cree que no? — Вы думаете, что нет?"""
    v = ER["creer"]
    pron = who != "yo"
    es_w = ([who] if pron else []) + [es_form(v, who), "que", "sí" if yes else "no"]
    ru = ((PERSONS[who]["ru"] + " ") if pron else "") + ru_verb(v, who, ru_forms=DUMAT)
    ru = cap(ru) + ", что " + ("да" if yes else "нет") + ("?" if q else ".")
    vt = verb_traps(v, who, rng, "l2")
    maybe = [(vt[1], 0.4), ("no" if yes else "sí", 0.3)]
    if pron:
        maybe.append((TWIN.get(who), 0.7))
    extra = fill(es_w, ["qué", vt[0]], maybe, rng)
    return P(ru, text_es(es_w, q), extra, who=who, verb="creer", topics=["er", "qwords"],
             hint=PERSONS[who].get("hint"))


def build() -> list[dict]:
    rng = random.Random(20261221)
    out: list[dict] = []
    # 1. -er: все глаголы × все лица × три вида.
    out += conj_all(ER, ER_OBJ, rng, t2, "l2")
    # 2. -ar из урока 1 с дополнениями: ловушка — окончание -er (hable, compre).
    out += conj_some(AR, AR_OBJ, rng, t2, "l2", n_who=8)
    # 3. -ar и -er вместе.
    for a, b, obj in AR_ER:
        v1, v2 = VERBS2[a], VERBS2[b]
        main = lead(v1, v2)
        for who in rng.sample(WHO, 8):
            out.append(both(v1, v2, who, obj, False, rng, ["ar", "er"], "l2", main))
        for who in rng.sample(Q_WHO, 4):
            out.append(both(v1, v2, who, obj, True, rng, ["ar", "er"], "l2", main))
    # 4. Вопросы со словами.
    out += qword_set(QW_ER, VERBS2, rng, t2, ["qwords"], "l2", n_who=9)
    out += qword_set(QW_AR, VERBS2, rng, t2, ["qwords"], "l2", n_who=4)
    # 5. ¿Quién? / ¿Quiénes?
    for inf, obj, neg in QUIEN_ER + QUIEN_AR:
        v = VERBS2[inf]
        out.append(quien(v, obj, neg, False, rng, t2([v]) + ["quien"]))
    for inf, obj, neg in QUIENES:
        v = VERBS2[inf]
        out.append(quien(v, obj, neg, True, rng, t2([v]) + ["quien"]))
    # 6. ¿Por qué…? и porque.
    for inf, obj, neg in PQ_ER + PQ_AR:
        v = VERBS2[inf]
        for who in rng.sample(Q_WHO, 4 if v["group"] == "er" else 3):
            out.append(qword("por qué", v, who, obj, neg, rng, t2([v]) + ["porque"], "l2"))
    for c1, c2 in BECAUSE:
        p1, p2 = part(c1), part(c2)
        main = lead(p1[0], p2[0])
        for who in rng.sample(WHO, 7):
            out.append(link("porque", p1, p2, who, rng, t2([p1[0], p2[0]]) + ["porque"], "l2", main))
    for inf, obj, neg in ANSWERS:
        v = VERBS2[inf]
        for who in rng.sample(ANSWER_WHO, 3):
            out.append(porque_answer(v, obj, neg, who, rng, t2([v]) + ["porque"], "l2"))
    # 7. que, cuando, donde без знака.
    for who in WHO:
        for yes in (True, False):
            out.append(creo_que(who, yes, False, rng))
            if who in ("tú", "usted", "vosotros", "ustedes", "él", "ella") and rng.random() < 0.6:
                out.append(creo_que(who, yes, True, rng))
    for word, pairs in (("cuando", WHEN), ("donde", WHERE)):
        for c1, c2 in pairs:
            p1, p2 = part(c1), part(c2)
            main = lead(p1[0], p2[0])
            for who in rng.sample(WHO, 6):
                out.append(link(word, p1, p2, who, rng, t2([p1[0], p2[0]]) + ["qwords"], "l2", main))
    return dedupe(out)


def dedupe(phrases: list[dict]) -> list[dict]:
    """Убирает повторы (тот же испанский ответ) и печатает фразы, где один русский текст с подсказкой
    ведёт к разным ответам: такие нужно исправлять в генераторе."""
    seen, prompts, out = set(), {}, []
    for p in phrases:
        if p["es"] in seen:
            continue
        key = (p["ru"], p.get("hint", ""))
        if key in prompts and prompts[key] != p["es"]:
            print("  !! один русский текст, разные ответы:", key, prompts[key], "|", p["es"])
            continue
        seen.add(p["es"])
        prompts[key] = p["es"]
        out.append(p)
    return out


if __name__ == "__main__":
    save(2, build())
