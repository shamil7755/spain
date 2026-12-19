"""Урок 3: глаголы на -ir, «мы/вы» у -ir (vivimos, vivís), смесь -ar/-er/-ir, вопросы со словами.

Что строится (всё — в more; 100 основных фраз в phrases генератор не трогает):
  1. «кто + (no) + глагол на -ir + (дополнение)»: 11 глаголов × 12 лиц × утверждение, отрицание,
     вопрос (vivo en Madrid, abro la puerta, asisto a clase…); у «мы/вы» ловушка — vivemos, vivéis;
  2. «мы/вы» с глаголами на -er (урок 2) и -ar (урок 1): ловушки comimos, comís, hablemos;
  3. глагол на -ir вместе с -ar/-er: Ella lee y escribe. Ellos trabajan y viven aquí.;
  4. вопросы со словами: ¿Dónde vives? ¿Qué escribe él? ¿Por qué no asistes a clase? ¿Quién decide?
     — с глаголами на -ir, а «мы/вы» — и с -ar/-er (¿Qué estudiáis?);
  5. отдельные фразы: cumplir años (Hoy cumples años.), unir (¿La música une?), el médico permite.

Помощники и глаголы уроков 1–2 — из lesson_02.py.

    python -I -X utf8 tools/practice_gen/lesson_03.py
"""
from __future__ import annotations

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import PERSONS, WHO, P, save  # noqa: E402
from lesson_02 import (  # noqa: E402
    AGUA, APR_ES, AQUI, AR, AR_OBJ, BIEN, CAFE, COGER_BUS, DINERO, EL_DINERO, EL_LIBRO, ER, ESPANOL_PO, EXAMEN,
    IZUCH, LA_CASA, LA_MESA, LIBROS, MUCHO, NINOS, O, PAN, PQ_AR, PQ_ER, POS_CASA, Q, QW_AR, QW_ER, Q_WHO,
    REC_MESA, UN_LIBRO, V, VINO, both, conj_all, conj_some, dedupe, fill, lead, qword, qword_set, quien,
)

IR = {v["es"]: v for v in [
    V("vivir", "живу живёшь живёт живём живёте живут"),
    V("escribir", "пишу пишешь пишет пишем пишете пишут"),
    V("recibir", "получаю получаешь получает получаем получаете получают"),
    V("cumplir", "выполняю выполняешь выполняет выполняем выполняете выполняют"),
    V("abrir", "открываю открываешь открывает открываем открываете открывают"),
    V("permitir", "разрешаю разрешаешь разрешает разрешаем разрешаете разрешают"),
    V("asistir", "хожу ходишь ходит ходим ходите ходят"),  # asistir a clase — ходить на занятия
    V("admitir", "признаю признаёшь признаёт признаём признаёте признают"),
    V("decidir", "решаю решаешь решает решаем решаете решают"),
    V("describir", "описываю описываешь описывает описываем описываете описывают"),
    V("omitir", "пропускаю пропускаешь пропускает пропускаем пропускаете пропускают"),
    V("unir", "объединяю объединяешь объединяет объединяем объединяете объединяют"),
]}

# В уроке 3 «изучать» — estudiar (¿Qué estudiáis? — Что вы изучаете?), «учить что-то» — aprender
# (¿Qué aprendemos? — Что мы учим?). Поэтому aprender здесь только с дополнением.
AR3 = {**AR, "estudiar": V("estudiar", "учусь учишься учится учимся учитесь учатся")}
VERBS3 = {**ER, **AR3, **IR}
UCHU = "учу учишь учит учим учите учат".split()

EN_MADRID = O("en Madrid", "в Мадриде", traps=["a"])
EN_ESPANA = O("en España", "в Испании", traps=["a"])
EN_RUSIA = O("en Rusia", "в России", traps=["a"])
UNA_CARTA = O("una carta", "письмо", neg=False, traps=["un"])  # с «не» — cartas
LA_CARTA = O("la carta", "письмо", traps=["el"])
CARTAS = O("cartas", "письма")
LA_PROMESA = O("la promesa", "обещание", traps=["el"])
LA_PUERTA = O("la puerta", "дверь", traps=["el"])
LA_VENTANA = O("la ventana", "окно", traps=["el"])
TODO = O("todo", "всё", pos="before", neg=False)  # Ella permite todo. — Она всё разрешает.
EL_CAFE = O("el café", "кофе", traps=["la"])
A_CLASE = O("a clase", "на занятия", traps=["en"])
EL_ERROR = O("el error", "ошибку", traps=["la"])
UNA_PALABRA = O("una palabra", "слово", neg=False, traps=["un"])
PALABRAS = O("palabras", "слова")
EST_ES = O("español", "испанский", ru_forms="изучаю изучаешь изучает изучаем изучаете изучают")

IR_OBJ = {
    "vivir": [AQUI, EN_MADRID, EN_ESPANA, EN_RUSIA],
    "escribir": [None, UNA_CARTA, CARTAS, BIEN, MUCHO, LIBROS],
    "recibir": [CARTAS, UNA_CARTA, LIBROS, DINERO],
    "cumplir": [LA_PROMESA],
    "abrir": [LA_PUERTA, LA_VENTANA, EL_LIBRO],
    "permitir": [TODO, EL_CAFE],
    "asistir": [A_CLASE],
    "admitir": [EL_ERROR],
    "decidir": [None],
    "describir": [LA_CASA, BIEN, EL_LIBRO],
    "omitir": [UNA_PALABRA, PALABRAS],
}

# «Мы/вы» с глаголами на -er: дополнения как в уроке 2 (aprender — только «учу испанский»).
MIX_ER_OBJ = {
    "comer": [None, PAN, AQUI, MUCHO],
    "beber": [AGUA, VINO, CAFE],
    "leer": [None, LIBROS, MUCHO, UN_LIBRO],
    "correr": [None, MUCHO, AQUI],
    "aprender": [APR_ES],
    "romper": [LA_MESA],
    "temer": [None, EXAMEN],
    "creer": [None],
    "coger": [COGER_BUS, EL_LIBRO],
    "recoger": [NINOS, REC_MESA],
    "prometer": [None, MUCHO],
    "comprender": [None, BIEN, ESPANOL_PO],
    "vender": [LA_CASA, LIBROS, PAN],
    "esconder": [EL_DINERO],
    "poseer": [POS_CASA],
}
MIX_AR_OBJ = {**AR_OBJ, "estudiar": [None, AQUI, EN_MADRID, EST_ES]}

NOSVOS = ["nosotros", "nosotras", "vosotros", "vosotras"]
NOSVOS_KINDS = [(w, k) for w in NOSVOS for k in ("yes", "no", "q")]

QW_IR = [
    Q("qué", "escribir"), Q("qué", "recibir"), Q("qué", "describir"), Q("qué", "decidir"),
    Q("qué", "omitir"), Q("qué", "abrir"), Q("qué", "permitir"),
    Q("dónde", "vivir"), Q("dónde", "escribir"),
    Q("cuándo", "escribir"), Q("cuándo", "recibir", CARTAS), Q("cuándo", "asistir", A_CLASE),
    Q("cuándo", "decidir"),
    Q("cómo", "vivir"), Q("cómo", "escribir"), Q("cómo", "describir", LA_CASA),
]
# ¿Por qué…? с глаголами на -ir: (глагол, дополнение, с «не»).
PQ_IR = [
    ("abrir", LA_VENTANA, False), ("abrir", LA_PUERTA, True), ("abrir", LA_VENTANA, True),
    ("asistir", A_CLASE, True),
    ("escribir", None, True), ("escribir", CARTAS, True), ("escribir", MUCHO, False),
    ("vivir", AQUI, False), ("vivir", AQUI, True), ("vivir", EN_MADRID, False), ("vivir", EN_ESPANA, False),
    ("omitir", PALABRAS, False), ("admitir", EL_ERROR, True), ("cumplir", LA_PROMESA, True),
    ("permitir", TODO, False), ("recibir", CARTAS, True), ("decidir", None, True),
]
QUIEN_IR = [
    ("vivir", AQUI, False), ("vivir", EN_MADRID, False), ("vivir", EN_ESPANA, False),
    ("escribir", None, False), ("escribir", CARTAS, False), ("escribir", BIEN, False), ("escribir", None, True),
    ("decidir", None, False), ("abrir", LA_PUERTA, False), ("abrir", LA_VENTANA, False),
    ("admitir", EL_ERROR, False), ("admitir", EL_ERROR, True), ("recibir", CARTAS, False),
    ("recibir", DINERO, False), ("asistir", A_CLASE, False), ("asistir", A_CLASE, True),
    ("describir", LA_CASA, False), ("describir", BIEN, False), ("omitir", UNA_PALABRA, False),
    ("cumplir", LA_PROMESA, False), ("cumplir", LA_PROMESA, True), ("permitir", TODO, False),
]
QUIENES_IR = [
    ("vivir", AQUI, False), ("vivir", EN_MADRID, False), ("asistir", A_CLASE, False),
    ("escribir", CARTAS, False), ("recibir", CARTAS, False), ("decidir", None, False),
]

# Глагол на -ir вместе с -ar/-er: (первый, второй, дополнение в конце).
MIX_PAIRS = [
    ("leer", "escribir", None), ("escribir", "leer", None), ("trabajar", "vivir", AQUI),
    ("vivir", "trabajar", AQUI), ("vivir", "trabajar", EN_MADRID), ("vivir", "estudiar", EN_MADRID),
    ("hablar", "escribir", BIEN), ("leer", "escribir", BIEN), ("recibir", "leer", CARTAS),
    ("abrir", "leer", LA_CARTA), ("escuchar", "escribir", None), ("decidir", "pagar", None),
    ("describir", "vender", LA_CASA), ("escribir", "hablar", ESPANOL_PO), ("leer", "escribir", ESPANOL_PO),
]

# Вопросы со словами с глаголами на -ar/-er (для «мы/вы»): как в уроке 2, но «изучать» — estudiar.
QW_MIX = [c for c in QW_ER if not (c["inf"] == "aprender" and c["qw"] == "qué")] + [
    Q("qué", "aprender", ru_forms=UCHU), Q("qué", "estudiar", ru_forms=IZUCH), Q("dónde", "estudiar"),
    Q("cuándo", "estudiar"),
] + QW_AR


def t3(verbs: list[dict], who: str = "") -> list[str]:
    """Темы урока 3: ir — есть глагол на -ir (nosvos — если он в форме «мы/вы»), mix — есть -ar/-er."""
    groups = [v["group"] for v in verbs]
    out = []
    if "ir" in groups:
        out.append("ir")
        if who in NOSVOS:
            out.append("nosvos")
    if "er" in groups or "ar" in groups:
        out.append("mix")
    return out


def special(rng: random.Random) -> list[dict]:
    """Фразы, которые не собрать по шаблону: cumplir años, unir, el médico."""
    out = []
    cumple = IR["cumplir"]["forms"]

    def birthday(ru, es, alt, who, extra, topics=("ir",), hint=None):
        out.append(P(ru, es, extra, who=who, verb="cumplir", topics=list(topics), hint=hint, alt=alt))

    birthday("Сегодня у тебя день рождения.", "Hoy cumples años.", ["Cumples años hoy."], "tú",
             ["cumple", "cumplís", "año"])
    birthday("У тебя сегодня день рождения?", "¿Hoy cumples años?", ["¿Cumples años hoy?"], "tú",
             ["cumple", "cumplo", "año"])
    for who, ru_who in (("él", "у него"), ("ella", "у неё"), ("usted", "у Вас")):
        hint = PERSONS[who].get("hint")
        trap_who = {"él": "ella", "ella": "él", "usted": "ustedes"}[who]
        birthday(f"Сегодня {ru_who} день рождения.", f"Hoy {who} cumple años.", [f"{who.capitalize()} cumple años hoy."],
                 who, ["cumples", "cumplen", trap_who], hint=hint)
        birthday(f"Когда {ru_who} день рождения?", f"¿Cuándo cumple {who} años?",
                 [f"¿Cuándo {who} cumple años?", f"¿Cuándo cumple años {who}?"], who,
                 ["cumples", "dónde", "año"], topics=("ir", "qwords"), hint=hint)
    birthday("Сегодня у Марии день рождения.", "Hoy María cumple años.", ["María cumple años hoy."], "ella",
             ["cumples", "cumplen", "año"])
    birthday("Когда у Марии день рождения?", "¿Cuándo cumple años María?", ["¿Cuándo cumple María años?"], "ella",
             ["cumples", "cómo", "año"], topics=("ir", "qwords"))
    out.append(P("У кого сегодня день рождения?", "¿Quién cumple años hoy?", [cumple[1], cumple[5], "qué"],
                 verb="cumplir", topics=["ir", "qwords"]))

    out.append(P("Музыка объединяет?", "¿La música une?", ["unen", "unes", "el"], verb="unir", topics=["ir"]))
    out.append(P("Деньги объединяют?", "¿El dinero une?", ["unen", "unes", "la"], verb="unir", topics=["ir"]))

    perm = IR["permitir"]["forms"]
    doc = [  # (ru, es, alt, темы)
        ("Врач разрешает кофе.", "El médico permite el café.", None, ["ir"]),
        ("Врач разрешает кофе?", "¿El médico permite el café?", None, ["ir"]),
        ("Врач не разрешает вино.", "El médico no permite el vino.", None, ["ir"]),
        ("Врач разрешает вино?", "¿El médico permite el vino?", None, ["ir"]),
        ("Врач всё разрешает.", "El médico permite todo.", None, ["ir"]),
        ("Что разрешает врач?", "¿Qué permite el médico?", None, ["ir", "qwords"]),
        ("Что не разрешает врач?", "¿Qué no permite el médico?", None, ["ir", "qwords"]),
        ("Почему врач не разрешает кофе?", "¿Por qué el médico no permite el café?",
         ["¿Por qué no permite el médico el café?"], ["ir", "qwords"]),
    ]
    for ru, es, alt, topics in doc:
        words = es.strip("¿?.").lower().split()
        traps = [perm[5], perm[1]] + (["porque"] if "por" in words else ["dónde"] if "qué" in words else [])
        out.append(P(ru, es, fill(words, traps, [], rng), who="él", verb="permitir", topics=topics, alt=alt))
    return out


def build() -> list[dict]:
    rng = random.Random(20261223)
    out: list[dict] = []
    # 1. -ir: все глаголы × все лица × три вида.
    out += conj_all(IR, IR_OBJ, rng, t3, "l3")
    # 2. «Мы/вы» у -er и -ar.
    out += conj_all(ER, MIX_ER_OBJ, rng, t3, "l3", p2=0.0, kinds=NOSVOS_KINDS)
    out += conj_some(AR3, MIX_AR_OBJ, rng, t3, "l3", n_who=2, persons=NOSVOS)
    # 3. -ir вместе с -ar/-er.
    for a, b, obj in MIX_PAIRS:
        v1, v2 = VERBS3[a], VERBS3[b]
        main = lead(v1, v2, group="ir")
        for who in rng.sample(WHO, 7):
            out.append(both(v1, v2, who, obj, False, rng, t3([v1, v2], who), "l3", main))
        for who in rng.sample(Q_WHO, 3):
            out.append(both(v1, v2, who, obj, True, rng, t3([v1, v2], who), "l3", main))
    # 4. Вопросы со словами.
    out += qword_set(QW_IR, VERBS3, rng, t3, ["qwords"], "l3", n_who=9)
    for inf, obj, neg in PQ_IR:
        v = VERBS3[inf]
        for who in rng.sample(Q_WHO, 6):
            out.append(qword("por qué", v, who, obj, neg, rng, t3([v], who) + ["qwords"], "l3"))
    for inf, obj, neg in QUIEN_IR:
        v = VERBS3[inf]
        out.append(quien(v, obj, neg, False, rng, t3([v]) + ["qwords"]))
    for inf, obj, neg in QUIENES_IR:
        v = VERBS3[inf]
        out.append(quien(v, obj, neg, True, rng, t3([v]) + ["qwords"]))
    #    …и с -ar/-er: «мы/вы» и по одному другому лицу.
    out += qword_set(QW_MIX, VERBS3, rng, t3, ["qwords"], "l3", n_who=1, persons=NOSVOS)
    others = [w for w in Q_WHO if w not in NOSVOS]
    out += qword_set(rng.sample(QW_MIX, len(QW_MIX) // 2), VERBS3, rng, t3, ["qwords"], "l3", n_who=1,
                     persons=others)
    for inf, obj, neg in PQ_ER + PQ_AR:
        v = VERBS3[inf]
        who = rng.choice(NOSVOS)
        out.append(qword("por qué", v, who, obj, neg, rng, t3([v], who) + ["qwords"], "l3"))
    # 5. Отдельные фразы.
    out += special(rng)
    return dedupe(out)


if __name__ == "__main__":
    save(3, build())
