"""Урок 16: «Не делай!» — no + форма для tú, usted, vosotros, ustedes; tener miedo, prisa, frío,
calor; tan, tanto, tanta, tantos, tantas.

more строится так:
  * каждый глагол урока (и прошлых уроков, где запрет осмыслен) × 4 лица × подходящие дополнения:
    ¡No abras la ventana! ¡No fume aquí, por favor! ¡No volváis tarde! ¡No paguen la cuenta!;
  * местоимение перед глаголом, отдельно: ¡No me llames! ¡No le digas la verdad! ¡No lo hagas!;
  * ¡No tengas miedo! ¡No seas tan vago! ¡No bebas tanto café! ¡No comáis tanta carne!;
  * по всем 12 лицам, как обычные фразы: tener miedo, prisa, frío, calor (Tengo frío. ¿Tiene
    usted calor? Ella tiene mucha prisa. ¿Por qué tienes tanto miedo?) и tan, tanto
    (¿Por qué trabajas tanto? No bebo tanto café. ¡Ella es tan habladora! ¿Por qué hablas tan alto?).
    Как в основных фразах: yo, tú, nosotros, vosotros — без местоимения (Tengo frío. ¿Tenéis prisa?),
    остальные — с местоимением (Ella tiene miedo. ¿Tiene usted calor?).

    python -I -X utf8 tools/practice_gen/lesson_16.py
"""
from __future__ import annotations

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import PERSONS, TWIN, P, cap, confused_forms, present, save, uniq  # noqa: E402

CMD = ["tú", "usted", "vosotros", "ustedes"]
I = {"tú": 0, "usted": 1, "vosotros": 2, "ustedes": 3}  # номер формы «Не делай!» / «Делай!»
RU = {"tú": 0, "usted": 1, "vosotros": 1, "ustedes": 1}  # русская форма: «не открывай» / «не открывайте»
# Как часто добавлять «, por favor» (вежливым — чаще).
PF_PROB = {"tú": 0.08, "usted": 0.3, "vosotros": 0.08, "ustedes": 0.3}

# ---------- Ударение при слитном местоимении (для ловушек llámame, dígale) — как в уроке 15 ----------

VOWELS = "aeiouáéíóú"
STRONG = "aeoáéó"
ACUTE = {"a": "á", "e": "é", "i": "í", "o": "ó", "u": "ú"}


def _vowel(w: str, i: int) -> bool:
    if w[i] not in VOWELS:
        return False
    return not (w[i] == "u" and i > 0 and w[i - 1] in "qg" and i + 1 < len(w) and w[i + 1] in "eiéí")


def nuclei(w: str) -> list[tuple[int, int]]:
    out, i = [], 0
    while i < len(w):
        if not _vowel(w, i):
            i += 1
            continue
        j = i + 1
        while j < len(w) and _vowel(w, j):
            a, b = w[j - 1], w[j]
            if (a in STRONG and b in STRONG) or a in "íú" or b in "íú":
                break
            j += 1
        out.append((i, j))
        i = j
    return out


def _default_stress(w: str, n: int) -> int:
    if n == 1:
        return 0
    return n - 2 if w[-1] in "aeiouns" else n - 1


def attach(form: str, *prons: str) -> str:
    """Глагол + местоимение одним словом, со знаком, если ударение ушло: llama + me → llámame."""
    word = form + "".join(prons)
    if any(ch in "áéíóú" for ch in form):
        return word
    k = _default_stress(form, len(nuclei(form)))
    nu2 = nuclei(word)
    if _default_stress(word, len(nu2)) == k:
        return word
    a, b = nu2[k]
    seg = word[a:b]
    i = a + next((t for t, ch in enumerate(seg) if ch in "aeo"), len(seg) - 1)
    return word[:i] + ACUTE[word[i]] + word[i + 1:]


for _f, _p, _r in [("llama", "me", "llámame"), ("llame", "me", "llámeme"), ("espera", "me", "espérame"),
                   ("di", "le", "dile"), ("haz", "lo", "hazlo"), ("pide", "me", "pídeme"), ("pedid", "me", "pedidme"),
                   ("decid", "me", "decidme"), ("cree", "le", "créele"), ("crean", "les", "créanles"),
                   ("digan", "le", "díganle"), ("esperad", "nos", "esperadnos"), ("envía", "me", "envíame")]:
    assert attach(_f, _p) == _r, (_f, _p, attach(_f, _p))

# ---------- Глаголы ----------


def O(es: str, ru: str = "", v: str | None = None, tr: str = "", t: str = "", who: str | None = None,
      full: str | None = None, pf: bool | str = True) -> dict:
    """Дополнение к запрету.
    es, ru — дополнение по-испански и по-русски («la ventana», «окно»);
    v — своя русская форма глагола «ты/вы» без «не» («шуми/шумите»), иначе — общая у глагола;
    tr — ловушки к дополнению; t — ещё темы; who — только этим лицам;
    full — вся русская фраза «ты/вы» («Ничего не говори/Ничего не говорите»);
    pf — можно ли добавить «por favor» ("force" — всегда)."""
    return {"es": es, "ru": ru, "v": tuple(v.split("/")) if v else None, "tr": tr.split(), "t": t.split(),
            "who": who.split() if who else CMD, "full": tuple(full.split("/")) if full else None, "pf": pf}


def regular(inf: str) -> tuple[list[str], list[str], list[str]]:
    """Формы правильного глагола для tú, usted, vosotros, ustedes: «не делай» (no hables),
    «делай» (habla — ловушка) и «не делай» без смены букв (lleges, cogas — ловушка)."""
    stem, end = inf[:-2], inf[-2:]
    if end == "ar":
        soft = stem
        if stem.endswith("c"):
            soft = stem[:-1] + "qu"
        elif stem.endswith("g"):
            soft = stem[:-1] + "gu"
        elif stem.endswith("z"):
            soft = stem[:-1] + "c"
        return ([soft + "es", soft + "e", soft + "éis", soft + "en"],
                [stem + "a", soft + "e", stem + "ad", soft + "en"],
                [stem + "es", stem + "e", stem + "éis", stem + "en"])
    soft = stem[:-1] + "j" if stem.endswith("g") else stem
    vos = stem + ("ed" if end == "er" else "id")
    return ([soft + "as", soft + "a", soft + "áis", soft + "an"],
            [stem + "e", soft + "a", vos, soft + "an"],
            [stem + "as", stem + "a", stem + "áis", stem + "an"])


def V(inf: str, topics: str, ru: str, objs: list[dict], neg: str | None = None, imp: str | None = None,
      pres: str | None = None, wrong: dict | None = None) -> dict:
    """Глагол: инфинитив; темы (ar, erir, irr, stem; смена букв — «ar stem», «erir stem»);
    русская форма «не …» без «не» («открывай/открывайте»); дополнения.
    neg — 4 формы «Не делай!», imp — 4 формы «Делай!», pres — 6 форм настоящего (для неправильных
    и с чередованием); wrong — ошибочные формы-ловушки по лицам (volvas, vuelváis)."""
    a_neg, a_imp, naive = regular(inf)
    w = {}
    if not neg and naive != a_neg:  # смена букв: no lleges, no cogas
        w = {who: naive[I[who]] for who in CMD}
    w.update(wrong or {})
    return {"es": inf, "topics": topics.split(), "ru": tuple(ru.split("/")), "objs": objs,
            "neg": neg.split() if neg else a_neg, "imp": imp.split() if imp else a_imp,
            "pres": pres.split() if pres else present(inf), "wrong": w, "irr": "irr" in topics.split()}


T = "tanto"  # тема tan, tanto

VERBS = [
    # ----- -ar -----
    V("hablar", "ar", "говори/говорите", [
        O("tan alto", "так громко", tr="tanto", t=T),
        O("tan bajo", "так тихо", tr="tanto", t=T),
        O("tanto", "так много", tr="tan", t=T),
        O("en clase", "на уроке", v="разговаривай/разговаривайте"),
        O("de trabajo", "о работе", tr="del"),
        O("por el móvil", "по мобильному", tr="en"),
        O("con el director", "с директором", v="разговаривай/разговаривайте"),
    ]),
    V("trabajar", "ar", "работай/работайте", [
        O("tanto", "так много", tr="tan", t=T),
        O("tantas horas", "так много часов", tr="tantos", t=T),
        O("de noche", "ночью", tr="en"),
        O("en vacaciones", "в отпуске"),
        O("el domingo", "в воскресенье", tr="en"),
        O("en casa", "дома", tr="a"),
    ]),
    V("fumar", "ar", "кури/курите", [
        O("aquí", "здесь"),
        O("en casa", "дома", tr="a"),
        O("en el coche", "в машине"),
        O("en la habitación", "в комнате"),
        O("en la cocina", "на кухне", tr="a"),
        O("tanto", "так много", tr="tan", t=T),
    ]),
    V("comprar", "ar", "покупай/покупайте", [
        O("dulces", "сладости"),
        O("tantos dulces", "столько сладостей", tr="tantas", t=T),
        O("nada", full="Ничего не покупай/Ничего не покупайте"),
        O("pan", "хлеб"),
        O("tanto pan", "столько хлеба", tr="tanta", t=T),
        O("tantos regalos", "столько подарков", tr="tantas", t=T),
        O("tantos libros", "столько книг", tr="tantas", t=T),
        O("tanta cerveza", "столько пива", tr="tanto", t=T),
        O("vino", "вино"),
        O("un coche", "машину", tr="una"),
    ]),
    V("esperar", "ar", "жди/ждите", [
        O("el autobús", "автобус"),
        O("aquí", "здесь"),
        O("en la calle", "на улице"),
        O("tanto", "так долго", tr="tan", t=T),
        O("al médico", "врача", tr="el"),
    ]),
    V("llamar", "ar", "звони/звоните", [
        O("tarde", "поздно"),
        O("de noche", "ночью", tr="en"),
        O("tan tarde", "так поздно", tr="tanto", t=T),
        O("tan temprano", "так рано", tr="tanto", t=T),
        O("tanto", "так часто", tr="tan", t=T),
        O("al médico", "врачу", tr="el"),
        O("al director", "директору", tr="el"),
        O("a María", "Марии"),
    ]),
    V("cambiar", "ar", "меняй/меняйте", [
        O("de tema", "тему"),
        O("de piso", "квартиру"),
        O("el dinero", "деньги"),
        O("nada", full="Ничего не меняй/Ничего не меняйте"),
    ]),
    V("usar", "ar", "пользуйся/пользуйтесь", [
        O("el móvil aquí", "здесь мобильным"),
        O("el móvil en clase", "мобильным на уроке"),
        O("el ordenador", "компьютером"),
        O("el diccionario", "словарём"),
        O("el coche", "машиной"),
    ]),
    V("dejar", "ar", "оставляй/оставляйте", [
        O("la maleta aquí", "чемодан здесь"),
        O("las maletas en la calle", "чемоданы на улице"),
        O("la puerta abierta", "дверь открытой", tr="abierto"),
        O("la ventana abierta", "окно открытым", tr="abierto"),
        O("el móvil en el coche", "мобильный в машине"),
        O("las llaves en el coche", "ключи в машине"),
        O("el dinero en la mesa", "деньги на столе"),
        O("al perro en casa", "собаку дома", tr="el"),
        O("el trabajo", "работу", v="бросай/бросайте"),
    ]),
    V("cantar", "ar", "пой/пойте", [
        O("tan alto", "так громко", tr="tanto", t=T),
        O("en clase", "на уроке"),
        O("de noche", "ночью", tr="en"),
        O("en la calle", "на улице"),
    ]),
    V("bailar", "ar", "танцуй/танцуйте", [
        O("en la mesa", "на столе"),
        O("en la calle", "на улице"),
        O("tanto", "так много", tr="tan", t=T),
    ]),
    V("estudiar", "ar", "учись/учитесь", [
        O("tanto", "так много", tr="tan", t=T),
        O("de noche", "ночью", tr="en"),
    ]),
    V("preguntar", "ar", "спрашивай/спрашивайте", [
        O("tanto", "так много", tr="tan", t=T),
        O("nada", full="Ни о чём не спрашивай/Ни о чём не спрашивайте"),
        O("al profesor", "преподавателя", tr="el"),
        O("la dirección", "адрес"),
    ]),
    V("contestar", "ar", "отвечай/отвечайте", [
        O("la pregunta", "на вопрос", tr="el"),
        O("la carta", "на письмо"),
        O("en ruso", "по-русски"),
        O("nada", full="Ничего не отвечай/Ничего не отвечайте"),
    ]),
    V("escuchar", "ar", "слушай/слушайте", [
        O("las noticias", "новости"),
        O("música en clase", "музыку на уроке"),
        O("música de noche", "музыку ночью"),
    ]),
    V("tomar", "ar", "принимай/принимайте", [
        O("la pastilla", "таблетку", tr="el"),
        O("las pastillas", "таблетки", tr="los"),
        O("tantas pastillas", "столько таблеток", tr="tantos", t=T),
    ]),
    V("viajar", "ar", "путешествуй/путешествуйте", [
        O("en invierno", "зимой"),
        O("tanto", "так много", tr="tan", t=T),
    ]),
    V("guardar", "ar", "храни/храните", [
        O("el dinero en casa", "деньги дома"),
        O("las llaves en el bolso", "ключи в сумке"),
        O("los documentos en el coche", "документы в машине"),
    ]),
    V("entrar", "ar", "входи/входите", [
        O("aquí", "сюда"),
        O("en la habitación", "в комнату"),
        O("en la cocina", "на кухню", v="заходи/заходите", tr="a"),
        O("en la tienda", "в магазин", v="заходи/заходите"),
    ]),
    V("enviar", "ar", "отправляй/отправляйте", [
        O("la carta", "письмо"),
        O("el paquete", "посылку"),
        O("dinero", "деньги"),
        O("el documento", "документ"),
    ], neg="envíes envíe enviéis envíen", imp="envía envíe enviad envíen",
        pres="envío envías envía enviamos enviáis envían",
        wrong={"tú": "envies", "usted": "envie", "ustedes": "envien"}),
    V("nadar", "ar", "плавай/плавайте", [
        O("aquí", "здесь"),
        O("en el mar", "в море"),
        O("de noche", "ночью", tr="en"),
    ]),
    V("pasear", "ar", "гуляй/гуляйте", [
        O("de noche", "ночью", tr="en"),
        O("por el parque de noche", "по парку ночью"),
        O("por la calle", "по улице", tr="en"),
    ]),
    V("descansar", "ar", "отдыхай/отдыхайте", [
        O("tanto", "так много", tr="tan", t=T),
        O("en el trabajo", "на работе"),
    ]),
    V("alquilar", "ar", "снимай/снимайте", [
        O("ese piso", "эту квартиру", tr="esa"),
        O("un coche", "машину", v="арендуй/арендуйте", tr="una"),
    ]),
    V("molestar", "ar", "мешай/мешайте", [
        O("a los vecinos", "соседям"),
        O("al profesor", "преподавателю", tr="el"),
        O("", v="беспокой/беспокойте", who="usted ustedes", pf="force"),
    ]),
    # смена букв: no llegues, no pagues, no busques — во всех четырёх формах
    V("llegar", "ar stem", "опаздывай/опаздывайте", [
        O("tarde"),
        O("tarde a clase", "на урок", tr="en"),
        O("tarde al trabajo", "на работу", tr="el"),
        O("tarde a la fiesta", "на вечеринку", tr="en"),
        O("tarde al concierto", "на концерт", tr="el"),
        O("tarde mañana", "завтра"),
    ]),
    V("pagar", "ar stem", "плати/платите", [
        O("la cuenta", "счёт", v="оплачивай/оплачивайте"),
        O("aquí", "здесь"),
        O("tanto", "так много", tr="tan", t=T),
        O("el taxi", "за такси"),
        O("la cena", "за ужин"),
        O("nada", full="Ничего не плати/Ничего не платите"),
    ]),
    V("buscar", "ar stem", "ищи/ищите", [
        O("el móvil", "мобильный"),
        O("las llaves", "ключи"),
        O("un hotel", "отель", tr="una"),
        O("en el armario", "в шкафу"),
        O("al perro", "собаку", tr="el"),
    ]),
    V("practicar", "ar stem", "занимайся/занимайтесь", [
        O("tanto deporte", "столько спортом", tr="tanta", t=T),
        O("deporte hoy", "спортом сегодня"),
        O("deporte de noche", "спортом ночью"),
    ]),
    V("tocar", "ar stem", "играй/играйте", [
        O("la guitarra", "на гитаре", tr="el"),
        O("la guitarra de noche", "на гитаре ночью"),
        O("la guitarra en clase", "на гитаре на уроке"),
        O("la guitarra tan alto", "на гитаре так громко", tr="tanto", t=T),
    ]),
    # ----- -er, -ir -----
    V("comer", "erir", "ешь/ешьте", [
        O("grasas", "жирного"),
        O("dulces", "сладости", who="tú vosotros ustedes"),
        O("tanta carne", "столько мяса", tr="tanto", t=T),
        O("tanto", "так много", tr="tan", t=T),
        O("tanto pan", "столько хлеба", tr="tanta", t=T),
        O("tantos dulces", "столько сладостей", tr="tantas", t=T),
        O("en la cama", "в кровати"),
        O("en el sofá", "на диване"),
        O("carne", "мясо"),
        O("nada", full="Ничего не ешь/Ничего не ешьте"),
    ]),
    V("beber", "erir", "пей/пейте", [
        O("tanto café", "столько кофе", tr="tanta", t=T),
        O("tanta cerveza", "столько пива", tr="tanto", t=T),
        O("tanto vino", "столько вина", tr="tanta", t=T),
        O("tanta agua", "столько воды", tr="tanto", t=T),
        O("tanto", "так много", tr="tan", t=T),
        O("esa agua", "эту воду", tr="ese"),
        O("cerveza", "пиво"),
        O("vino", "вино"),
        O("café de noche", "кофе ночью"),
    ]),
    V("leer", "erir", "читай/читайте", [
        O("en la cama", "в кровати"),
        O("la carta", "письмо"),
        O("tanto", "так много", tr="tan", t=T),
        O("de noche", "ночью", tr="en"),
        O("en el autobús", "в автобусе"),
    ]),
    V("escribir", "erir", "пиши/пишите", [
        O("en el libro", "в книге"),
        O("a mano", "от руки", tr="en"),
        O("en la pared", "на стене"),
        O("en la mesa", "на столе"),
        O("tantas cartas", "столько писем", tr="tantos", t=T),
        O("en ruso", "по-русски"),
    ]),
    V("correr", "erir", "бегай/бегайте", [
        O("tanto", "так много", tr="tan", t=T),
        O("en la calle", "по улице"),
        O("en casa", "дома", tr="a"),
        O("por el parque de noche", "по парку ночью"),
    ]),
    V("romper", "erir", "разбей/разбейте", [  # предостережение — совершенный вид: «не разбей»
        O("la botella", "бутылку"),
        O("la taza", "чашку"),
        O("la ventana", "окно"),
        O("la silla", "стул", v="сломай/сломайте"),
        O("el móvil", "мобильный", v="сломай/сломайте"),
        O("el ordenador", "компьютер", v="сломай/сломайте"),
    ]),
    V("coger", "erir stem", "бери/берите", [
        O("el móvil", "мобильный"),
        O("un taxi", "такси", tr="una"),
        O("el dinero", "деньги"),
        O("la maleta", "чемодан"),
        O("el autobús", "на автобус", v="садись/садитесь"),
    ], pres="cojo coges coge cogemos cogéis cogen"),
    V("recoger", "erir stem", "забирай/забирайте", [
        O("al niño", "ребёнка", tr="el"),
        O("la maleta", "чемодан"),
        O("el paquete", "посылку"),
    ], pres="recojo recoges recoge recogemos recogéis recogen"),
    V("vender", "erir", "продавай/продавайте", [
        O("la casa", "дом"),
        O("el coche", "машину"),
        O("el piso", "квартиру"),
        O("la guitarra", "гитару"),
    ]),
    V("esconder", "erir", "прячь/прячьте", [
        O("el dinero", "деньги"),
        O("las llaves", "ключи"),
        O("el móvil", "мобильный"),
        O("los dulces", "сладости"),
    ]),
    V("abrir", "erir", "открывай/открывайте", [
        O("la ventana", "окно"),
        O("la puerta", "дверь"),
        O("las maletas", "чемоданы"),
        O("la botella", "бутылку"),
        O("el regalo", "подарок"),
        O("los ojos", "глаза", tr="las"),
        O("la carta", "письмо"),
    ]),
    V("prometer", "erir", "обещай/обещайте", [
        O("nada", full="Ничего не обещай/Ничего не обещайте"),
        O("tanto", "так много", tr="tan", t=T),
    ]),
    V("decidir", "erir", "решай/решайте", [
        O("nada", full="Ничего не решай/Ничего не решайте"),
        O("nada hoy", full="Ничего не решай сегодня/Ничего не решайте сегодня"),
        O("hoy", "сегодня"),
    ]),
    # ----- неправильные: от формы «я» (digo → no digas); ser и ir — свои -----
    V("decir", "irr", "говори/говорите", [
        O("nada", full="Ничего не говори/Ничего не говорите"),
        O("lo que pasó", "о том, что произошло"),
        O("la verdad", "правду"),
        O("la dirección", "адрес"),
    ], neg="digas diga digáis digan", imp="di diga decid digan", pres="digo dices dice decimos decís dicen"),
    V("hacer", "irr", "делай/делайте", [
        O("ruido", v="шуми/шумите"),
        O("tanto ruido", v="шуми так/шумите так", tr="tanta", t=T),
        O("fotos", v="фотографируй/фотографируйте"),
        O("fotos aquí", "здесь", v="фотографируй/фотографируйте"),
        O("tantas fotos", "столько фотографий", tr="tantos", t=T),
        O("tantas preguntas", "столько вопросов", v="задавай/задавайте", tr="tantos", t=T),
        O("nada", full="Ничего не делай/Ничего не делайте"),
        O("la cena", "ужин", v="готовь/готовьте"),
        O("las maletas", "чемоданы", v="собирай/собирайте"),
    ], neg="hagas haga hagáis hagan", imp="haz haga haced hagan", pres="hago haces hace hacemos hacéis hacen"),
    V("poner", "irr", "клади/кладите", [
        O("los pies en la mesa", "ноги на стол"),
        O("la maleta aquí", "чемодан сюда", v="ставь/ставьте"),
        O("el móvil en la mesa", "мобильный на стол"),
        O("el dinero aquí", "деньги сюда"),
        O("las llaves en el bolso", "ключи в сумку"),
        O("la televisión", "телевизор", v="включай/включайте"),
        O("música", "музыку", v="включай/включайте"),
    ], neg="pongas ponga pongáis pongan", imp="pon ponga poned pongan", pres="pongo pones pone ponemos ponéis ponen"),
    V("salir", "irr", "выходи/выходите", [
        O("de casa", "из дома"),
        O("de noche", "ночью", tr="en"),
        O("a la calle", "на улицу", tr="en"),
        O("del coche", "из машины", tr="de"),
        O("de la habitación", "из комнаты"),
        O("tan tarde", "так поздно", tr="tanto", t=T),
        O("tan temprano", "так рано", tr="tanto", t=T),
    ], neg="salgas salga salgáis salgan", imp="sal salga salid salgan", pres="salgo sales sale salimos salís salen"),
    V("tener", "irr", "имей/имейте", [
        O("miedo", v="бойся/бойтесь", t="tener"),
        O("prisa", v="торопись/торопитесь", t="tener"),
        O("tanto miedo", v="бойся так/бойтесь так", tr="tanta", t="tener " + T),
        O("tanta prisa", v="торопись так/торопитесь так", tr="tanto", t="tener " + T),
    ], neg="tengas tenga tengáis tengan", imp="ten tenga tened tengan", pres="tengo tienes tiene tenemos tenéis tienen"),
    V("venir", "irr", "приходи/приходите", [
        O("tarde", "поздно"),
        O("tan tarde", "так поздно", tr="tanto", t=T),
        O("tan temprano", "так рано", tr="tanto", t=T),
        O("mañana", "завтра"),
        O("a la fiesta", "на вечеринку", tr="en"),
        O("con el perro", "с собакой"),
    ], neg="vengas venga vengáis vengan", imp="ven venga venid vengan", pres="vengo vienes viene venimos venís vienen"),
    V("ir", "irr", "ходи/ходите", [
        O("a la fiesta", "на вечеринку", tr="en"),
        O("al bar", "в бар", tr="el"),
        O("al parque de noche", "в парк ночью", tr="el"),
        O("al cine", "в кино", tr="el"),
        O("al concierto", "на концерт", tr="el"),
        O("al médico", "к врачу", tr="el"),
        O("en taxi", "на такси", v="езди/ездите"),
    ], neg="vayas vaya vayáis vayan", imp="ve vaya id vayan", pres="voy vas va vamos vais van"),
    V("traer", "irr", "приноси/приносите", [
        O("dulces", "сладостей"),
        O("vino", "вина"),
        O("tanta cerveza", "столько пива", tr="tanto", t=T),
        O("nada", full="Ничего не приноси/Ничего не приносите"),
        O("el móvil a clase", "мобильный на урок"),
        O("al perro", "собаку", v="приводи/приводите", tr="el"),
        O("a los niños", "детей", v="приводи/приводите"),
        O("tantas maletas", "столько чемоданов", v="привози/привозите", tr="tantos", t=T),
    ], neg="traigas traiga traigáis traigan", imp="trae traiga traed traigan",
        pres="traigo traes trae traemos traéis traen"),
    # ----- чередование: кроме vosotros (у e → i и dormir — везде) -----
    V("volver", "stem", "возвращайся/возвращайтесь", [
        O("tarde", "поздно"),
        O("tan tarde", "так поздно", tr="tanto", t=T),
        O("a casa tarde", "домой поздно", tr="en"),
        O("a casa tan tarde", "домой так поздно", tr="tanto", t=T),
        O("a ese hotel", "в этот отель", tr="esa"),
    ], neg="vuelvas vuelva volváis vuelvan", imp="vuelve vuelva volved vuelvan",
        pres="vuelvo vuelves vuelve volvemos volvéis vuelven",
        wrong={"tú": "volvas", "usted": "volva", "vosotros": "vuelváis", "ustedes": "volvan"}),
    V("contar", "stem", "рассказывай/рассказывайте", [
        O("lo que pasó", full="Не рассказывай, что произошло/Не рассказывайте, что произошло"),
        O("el chiste", "анекдот"),
        O("el secreto", "секрет"),
        O("chistes en clase", "анекдоты на уроке"),
        O("tantos chistes", "столько анекдотов", tr="tantas", t=T),
        O("nada", full="Ничего не рассказывай/Ничего не рассказывайте"),
        O("el dinero", "деньги", v="считай/считайте"),
    ], neg="cuentes cuente contéis cuenten", imp="cuenta cuente contad cuenten",
        pres="cuento cuentas cuenta contamos contáis cuentan",
        wrong={"tú": "contes", "usted": "conte", "vosotros": "cuentéis", "ustedes": "conten"}),
    V("dormir", "stem", "спи/спите", [
        O("en el sofá", "на диване"),
        O("en clase", "на уроке"),
        O("en el coche", "в машине"),
        O("con el perro", "с собакой"),
        O("tanto", "так много", tr="tan", t=T),
    ], neg="duermas duerma durmáis duerman", imp="duerme duerma dormid duerman",
        pres="duermo duermes duerme dormimos dormís duermen",
        wrong={"tú": "dormas", "usted": "dorma", "vosotros": "dormáis", "ustedes": "dorman"}),
    V("cerrar", "stem", "закрывай/закрывайте", [
        O("la puerta", "дверь"),
        O("las ventanas", "окна"),
        O("la ventana", "окно"),
        O("los ojos", "глаза", tr="las"),
        O("el libro", "книгу"),
        O("la maleta", "чемодан"),
    ], neg="cierres cierre cerréis cierren", imp="cierra cierre cerrad cierren",
        pres="cierro cierras cierra cerramos cerráis cierran",
        wrong={"tú": "cerres", "usted": "cerre", "vosotros": "cierréis", "ustedes": "cerren"}),
    V("empezar", "stem", "начинай/начинайте", [
        O("otra vez", "опять", tr="otro"),
        O("el artículo", "статью", tr="la"),
        O("el trabajo", "работу"),
        O("mañana", "завтра"),
    ], neg="empieces empiece empecéis empiecen", imp="empieza empiece empezad empiecen",
        pres="empiezo empiezas empieza empezamos empezáis empiezan",
        wrong={"tú": "empiezes", "usted": "empieze", "vosotros": "empezéis", "ustedes": "empiezen"}),
    V("pensar", "stem", "думай/думайте", [
        O("en el trabajo", "о работе"),
        O("en el examen", "об экзамене"),
        O("en el dinero", "о деньгах"),
        O("tanto", "так много", tr="tan", t=T),
    ], neg="pienses piense penséis piensen", imp="piensa piense pensad piensen",
        pres="pienso piensas piensa pensamos pensáis piensan",
        wrong={"tú": "penses", "usted": "pense", "vosotros": "pienséis", "ustedes": "pensen"}),
    V("pedir", "stem", "проси/просите", [
        O("dinero", "денег"),
        O("tanto", "так много", tr="tan", t=T),
        O("nada", full="Ничего не проси/Ничего не просите"),
        O("el postre", "десерт", v="заказывай/заказывайте"),
        O("pescado", "рыбу", v="заказывай/заказывайте"),
        O("vino", "вино", v="заказывай/заказывайте"),
        O("un taxi", "такси", v="вызывай/вызывайте", tr="una"),
    ], neg="pidas pida pidáis pidan", imp="pide pida pedid pidan", pres="pido pides pide pedimos pedís piden",
        wrong={"tú": "pedas", "usted": "peda", "vosotros": "pedáis", "ustedes": "pedan"}),
    V("elegir", "stem", "выбирай/выбирайте", [
        O("ese hotel", "этот отель", tr="esa"),
        O("ese tema", "эту тему", tr="esa"),
        O("ese vestido", "это платье", tr="esa"),
        O("esa película", "этот фильм", tr="ese"),
    ], neg="elijas elija elijáis elijan", imp="elige elija elegid elijan",
        pres="elijo eliges elige elegimos elegís eligen",
        wrong={"tú": "eligas", "usted": "eliga", "vosotros": "eligáis", "ustedes": "eligan"}),
    V("repetir", "stem", "повторяй/повторяйте", [
        O("la pregunta", "вопрос"),
        O("el chiste", "анекдот"),
        O("la dirección", "адрес"),
    ], neg="repitas repita repitáis repitan", imp="repite repita repetid repitan",
        pres="repito repites repite repetimos repetís repiten",
        wrong={"tú": "repetas", "usted": "repeta", "vosotros": "repetáis", "ustedes": "repetan"}),
    V("jugar", "stem", "играй/играйте", [
        O("con el perro", "с собакой"),
        O("en la calle", "на улице"),
        O("al fútbol en casa", "в футбол дома", tr="el"),
        O("con el móvil", "с мобильным"),
        O("en clase", "на уроке"),
        O("tanto", "так много", tr="tan", t=T),
    ], neg="juegues juegue juguéis jueguen", imp="juega juegue jugad jueguen",
        pres="juego juegas juega jugamos jugáis juegan",
        wrong={"tú": "jueges", "usted": "juege", "vosotros": "jueguéis", "ustedes": "juegen"}),
    V("perder", "stem", "теряй/теряйте", [
        O("la paciencia", "терпения"),
        O("el tiempo", "времени"),
        O("las llaves", "ключи", v="потеряй/потеряйте"),
        O("el móvil", "мобильный", v="потеряй/потеряйте"),
        O("el dinero", "деньги", v="потеряй/потеряйте"),
        O("el autobús", v="опоздай на автобус/опоздайте на автобус"),
    ], neg="pierdas pierda perdáis pierdan", imp="pierde pierda perded pierdan",
        pres="pierdo pierdes pierde perdemos perdéis pierden",
        wrong={"tú": "perdas", "usted": "perda", "vosotros": "pierdáis", "ustedes": "perdan"}),
]
VERB = {v["es"]: v for v in VERBS}
for _inf, _t, _ru in [("creer", "erir", "верь/верьте"), ("ayudar", "ar", "помогай/помогайте")]:
    VERB[_inf] = V(_inf, _t, _ru, [])  # только с местоимением: ¡No le creas! ¡No me ayudes!
VERB_SER = V("ser", "irr", "будь/будьте", [], neg="seas sea seáis sean", imp="sé sea sed sean",
             pres="soy eres es somos sois son")

# ---------- Местоимение перед глаголом: no me llames, no le digas, no lo hagas ----------

PRON = [
    ("llamar", "me", "звони мне/звоните мне", [
        O(""), O("tarde", "поздно"), O("mañana", "завтра"), O("de noche", "ночью", tr="en"),
        O("al trabajo", "на работу", tr="el"), O("tan tarde", "так поздно", tr="tanto", t=T),
        O("más", full="Больше мне не звони/Больше мне не звоните")]),
    ("llamar", "nos", "звони нам/звоните нам", [O(""), O("tarde", "поздно"), O("mañana", "завтра")]),
    ("esperar", "me", "жди меня/ждите меня", [
        O(""), O("aquí", "здесь"), O("en la calle", "на улице"), O("en el bar", "в баре")]),
    ("esperar", "nos", "жди нас/ждите нас", [O(""), O("aquí", "здесь")]),
    ("decir", "me", "говори мне/говорите мне", [O("nada", full="Ничего мне не говори/Ничего мне не говорите")]),
    ("decir", "nos", "говори нам/говорите нам", [O("nada", full="Ничего нам не говори/Ничего нам не говорите")]),
    ("decir", "le", "говори ему/говорите ему", [
        O("la verdad", "правду"), O("lo que pasó", "о том, что произошло"), O("la dirección", "адрес"),
        O("nada", full="Ничего ему не говори/Ничего ему не говорите")]),
    ("decir", "les", "говори им/говорите им", [
        O("la verdad", "правду"), O("lo que pasó", "о том, что произошло"),
        O("nada", full="Ничего им не говори/Ничего им не говорите")]),
    ("decir", "lo", "говори этого/говорите этого", [
        O(""), O("más", full="Больше этого не говори/Больше этого не говорите")]),
    ("contar", "me", "рассказывай мне/рассказывайте мне", [
        O("chistes", "анекдоты"),
        O("lo que pasó", full="Не рассказывай мне, что произошло/Не рассказывайте мне, что произошло")]),
    ("contar", "le", "рассказывай ему/рассказывайте ему", [
        O("el secreto", "секрет"), O("nada", full="Ничего ему не рассказывай/Ничего ему не рассказывайте"),
        O("lo que pasó", full="Не рассказывай ему, что произошло/Не рассказывайте ему, что произошло")]),
    ("contar", "les", "рассказывай им/рассказывайте им", [
        O("el secreto", "секрет"), O("nada", full="Ничего им не рассказывай/Ничего им не рассказывайте")]),
    ("creer", "le", "верь ему/верьте ему", [O("")]),
    ("creer", "les", "верь им/верьте им", [O("")]),
    ("creer", "me", "верь мне/верьте мне", [O("")]),
    ("creer", "lo", "верь этому/верьте этому", [O("")]),
    ("pedir", "me", "проси у меня/просите у меня", [
        O("dinero", "денег"), O("nada", full="Ничего у меня не проси/Ничего у меня не просите")]),
    ("pedir", "le", "проси у него/просите у него", [
        O("dinero", "денег"), O("nada", full="Ничего у него не проси/Ничего у него не просите")]),
    ("pedir", "les", "проси у них/просите у них", [O("dinero", "денег")]),
    ("hacer", "lo", "делай этого/делайте этого", [
        O(""), O("otra vez", "снова", tr="otro"), O("más", full="Больше этого не делай/Больше этого не делайте")]),
    ("dejar", "me", "оставляй меня/оставляйте меня", [O(""), O("aquí", "здесь"), O("en casa", "дома", tr="a")]),
    ("dejar", "nos", "оставляй нас/оставляйте нас", [O(""), O("aquí", "здесь")]),
    ("escribir", "me", "пиши мне/пишите мне", [
        O(""), O("de noche", "ночью", tr="en"), O("cartas", "писем"),
        O("más", full="Больше мне не пиши/Больше мне не пишите")]),
    ("escribir", "le", "пиши ему/пишите ему", [O(""), O("tanto", "так много", tr="tan", t=T)]),
    ("comprar", "me", "покупай мне/покупайте мне", [
        O("dulces", "сладостей"), O("tantos regalos", "столько подарков", tr="tantas", t=T),
        O("nada", full="Ничего мне не покупай/Ничего мне не покупайте")]),
    ("comprar", "le", "покупай ему/покупайте ему", [
        O("dulces", "сладостей"), O("tantos dulces", "столько сладостей", tr="tantas", t=T),
        O("un regalo", "подарок", tr="una")]),
    ("traer", "me", "приноси мне/приносите мне", [
        O("dulces", "сладостей"), O("nada", full="Ничего мне не приноси/Ничего мне не приносите")]),
    ("traer", "nos", "приноси нам/приносите нам", [
        O("el postre", "десерт", who="usted ustedes"), O("vino", "вина", who="usted ustedes")]),
    ("molestar", "me", "мешай мне/мешайте мне", [O(""), O("en el trabajo", "на работе")]),
    ("molestar", "nos", "мешай нам/мешайте нам", [O("")]),
    ("preguntar", "me", "спрашивай меня/спрашивайте меня", [
        O(""), O("nada", full="Ни о чём меня не спрашивай/Ни о чём меня не спрашивайте")]),
    ("preguntar", "le", "спрашивай его/спрашивайте его", [
        O(""), O("nada", full="Ни о чём его не спрашивай/Ни о чём его не спрашивайте")]),
    ("preguntar", "les", "спрашивай их/спрашивайте их", [O("")]),
    ("contestar", "le", "отвечай ему/отвечайте ему", [O("")]),
    ("abrir", "le", "открывай ему/открывайте ему", [O("la puerta", "дверь")]),
    ("abrir", "les", "открывай им/открывайте им", [O("la puerta", "дверь")]),
    ("abrir", "lo", "открывай это/открывайте это", [O("")]),
    ("enviar", "me", "присылай мне/присылайте мне", [
        O("cartas", "писем"), O("dinero", "денег"), O("el paquete", "посылку")]),
    ("enviar", "le", "отправляй ему/отправляйте ему", [O("dinero", "денег"), O("la carta", "письмо")]),
    ("repetir", "lo", "повторяй этого/повторяйте этого", [
        O(""), O("más", full="Больше этого не повторяй/Больше этого не повторяйте")]),
    ("poner", "lo", "клади это/кладите это", [O("aquí", "сюда"), O("en la mesa", "на стол")]),
    ("escuchar", "me", "слушай меня/слушайте меня", [O("")]),
    ("escuchar", "nos", "слушай нас/слушайте нас", [O("")]),
    ("ayudar", "me", "помогай мне/помогайте мне", [O("")]),
    ("ayudar", "nos", "помогай нам/помогайте нам", [O("")]),
    ("buscar", "me", "ищи меня/ищите меня", [O("")]),
]
# Ловушки к местоимению: подлежащее вместо дополнения (mi, él) или «не тот» падеж (lo ↔ le).
# lo, los вместо le, les — только когда есть дополнение (no lo digas la verdad — ошибка), а без него
# «no lo contestes», «no lo creas» — уже другая верная фраза («не отвечай на это»).
PRON_TRAP = {"me": ["mi"], "nos": ["nosotros"], "le": ["él"], "les": ["ellos"], "lo": ["le"]}
PRON_TRAP_OBJ = {"le": ["él", "lo"], "les": ["ellos", "los"]}

# ---------- ser + tan: ¡No seas tan vago! ----------

SER_CMD = [
    # м., ж., мн. м., мн. ж.; по-русски «таким …м», «такой …й», «такими …ми»
    ("vago vaga vagos vagas", "ленивым ленивой ленивыми"),
    ("hablador habladora habladores habladoras", "болтливым болтливой болтливыми"),
    ("aburrido aburrida aburridos aburridas", "скучным скучной скучными"),
    ("sincero sincera sinceros sinceras", "откровенным откровенной откровенными"),
    ("cortés cortés corteses corteses", "вежливым вежливой вежливыми"),
]

# ---------- 12 лиц: tener miedo, prisa, frío, calor ----------

TENER = "tengo tienes tiene tenemos tenéis tienen".split()
TENER_NEG = {"tú": "tengas", "usted": "tenga", "él": "tenga", "ella": "tenga", "yo": "tenga",
             "vosotros": "tengáis", "vosotras": "tengáis", "ellos": "tengan", "ellas": "tengan", "ustedes": "tengan"}
ESTAR = "estoy estás está estamos estáis están".split()
SER = "soy eres es somos sois son".split()
DROP = {"yo", "tú", "nosotros", "vosotros"}  # как в основных фразах: Tengo frío. ¿Tenéis prisa?
SHORT_OK = {"usted", "ustedes", "nosotras", "vosotras"}  # с местоимением, но верно и без него
TWIN2 = dict(TWIN, usted="ustedes", ustedes="usted")  # ловушка-местоимение, которое по-русски видно
DAT = {"yo": "мне", "tú": "тебе", "él": "ему", "ella": "ей", "usted": "Вам", "nosotros": "нам", "nosotras": "нам",
       "vosotros": "вам", "vosotras": "вам", "ellos": "им", "ellas": "им", "ustedes": "Вам"}
GEN = {"yo": "у меня", "tú": "у тебя", "él": "у него", "ella": "у неё", "usted": "у Вас", "nosotros": "у нас",
       "nosotras": "у нас", "vosotros": "у вас", "vosotras": "у вас", "ellos": "у них", "ellas": "у них",
       "ustedes": "у Вас"}
# существительное: (по-русски «мне …» или None, по-русски глагол по лицам или None, противоположное, ловушка-глагол)
FEEL = {
    "frío": ("холодно", None, "calor", ESTAR),
    "calor": ("жарко", None, "frío", ESTAR),
    "miedo": ("страшно", "боюсь боишься боится боимся боитесь боятся", "prisa", SER),
    "prisa": (None, "тороплюсь торопишься торопится торопимся торопитесь торопятся", "miedo", ESTAR),
}
GENDER = {"frío": "m", "calor": "m", "miedo": "m", "prisa": "f"}
# Существительное вместо местоимения: Los niños tienen calor. — Детям жарко.
SUBJ = [("Los niños", "ellos", "дети", "детям"), ("El perro", "él", "собака", "собаке"),
        ("María", "ella", "Мария", "Марии"), ("Pedro", "él", "Педро", "Педро")]

# ---------- 12 лиц: tan, tanto ----------

# После глагола — tanto: ¿Por qué trabajas tanto? Испанские формы — для неправильных и с чередованием.
TANTO_VERBS = [
    ("trabajar", None, "работаю работаешь работает работаем работаете работают"),
    ("hablar", None, "говорю говоришь говорит говорим говорите говорят"),
    ("comer", None, "ем ешь ест едим едите едят"),
    ("beber", None, "пью пьёшь пьёт пьём пьёте пьют"),
    ("dormir", "duermo duermes duerme dormimos dormís duermen", "сплю спишь спит спим спите спят"),
    ("correr", None, "бегаю бегаешь бегает бегаем бегаете бегают"),
    ("estudiar", None, "учусь учишься учится учимся учитесь учатся"),
    ("fumar", None, "курю куришь курит курим курите курят"),
    ("leer", None, "читаю читаешь читает читаем читаете читают"),
    ("viajar", None, "путешествую путешествуешь путешествует путешествуем путешествуете путешествуют"),
    ("pensar", "pienso piensas piensa pensamos pensáis piensan", "думаю думаешь думает думаем думаете думают"),
    ("preguntar", None, "спрашиваю спрашиваешь спрашивает спрашиваем спрашиваете спрашивают"),
    ("escribir", None, "пишу пишешь пишет пишем пишете пишут"),
    ("comprar", None, "покупаю покупаешь покупает покупаем покупаете покупают"),
    ("cantar", None, "пою поёшь поёт поём поёте поют"),
    ("pagar", None, "плачу платишь платит платим платите платят"),
    ("jugar", "juego juegas juega jugamos jugáis juegan", "играю играешь играет играем играете играют"),
]
RU_PRES = {inf: ru.split() for inf, _, ru in TANTO_VERBS}
ES_PRES = {inf: (es.split() if es else present(inf)) for inf, es, _ in TANTO_VERBS}
ES_PRES.update({
    "hacer": "hago haces hace hacemos hacéis hacen".split(),
    "tener": TENER,
    "tomar": present("tomar"),
    "contar": "cuento cuentas cuenta contamos contáis cuentan".split(),
    "volver": "vuelvo vuelves vuelve volvemos volvéis vuelven".split(),
    "salir": "salgo sales sale salimos salís salen".split(),
    "llamar": present("llamar"),
})
RU_PRES.update({
    "tomar": "принимаю принимаешь принимает принимаем принимаете принимают".split(),
    "contar": "рассказываю рассказываешь рассказывает рассказываем рассказываете рассказывают".split(),
    "volver": "возвращаюсь возвращаешься возвращается возвращаемся возвращаетесь возвращаются".split(),
    "salir": "выхожу выходишь выходит выходим выходите выходят".split(),
    "llamar": "звоню звонишь звонит звоним звоните звонят".split(),
})
# tanto + существительное: (глагол, существительное, род/число, по-русски, русский глагол по лицам или None — «у тебя»)
TANTO_NOUNS = [
    ("beber", "café", "m", "кофе", None),
    ("beber", "cerveza", "f", "пива", None),
    ("beber", "agua", "f", "воды", None),
    ("beber", "vino", "m", "вина", None),
    ("comer", "carne", "f", "мяса", None),
    ("comer", "dulces", "mp", "сладостей", None),
    ("comer", "pan", "m", "хлеба", None),
    ("comprar", "libros", "mp", "книг", None),
    ("comprar", "regalos", "mp", "подарков", None),
    ("hacer", "fotos", "fp", "фотографий", "делаю делаешь делает делаем делаете делают"),
    ("hacer", "preguntas", "fp", "вопросов", "задаю задаёшь задаёт задаём задаёте задают"),
    ("trabajar", "horas", "fp", "часов", None),
    ("escribir", "cartas", "fp", "писем", None),
    ("tomar", "pastillas", "fp", "таблеток", None),
    ("contar", "chistes", "mp", "анекдотов", None),
    ("tener", "dinero", "m", "денег", "GEN"),
    ("tener", "maletas", "fp", "чемоданов", "GEN"),
    ("tener", "amigos", "mp", "друзей", "GEN"),
    ("tener", "libros", "mp", "книг", "GEN"),
]
TANTO_FORM = {"m": "tanto", "f": "tanta", "mp": "tantos", "fp": "tantas"}
TANTO_WRONG = {"m": ["tanta", "tan"], "f": ["tanto", "tan"], "mp": ["tantas", "tanto"], "fp": ["tantos", "tanto"]}
# tan + наречие после глагола: ¿Por qué hablas tan alto?
TAN_ADV = [("hablar", "alto", "громко"), ("hablar", "bajo", "тихо"), ("cantar", "alto", "громко"),
           ("volver", "tarde", "поздно"), ("salir", "temprano", "рано"), ("llamar", "tarde", "поздно")]
# ser + tan + прилагательное: ¡Eres tan vago! (м., ж., мн. м., мн. ж.; по-русски м., ж., мн.)
SER_ADJ = [
    ("vago vaga vagos vagas", "ленивый ленивая ленивые"),
    ("hablador habladora habladores habladoras", "болтливый болтливая болтливые"),
    ("aburrido aburrida aburridos aburridas", "скучный скучная скучные"),
    ("trabajador trabajadora trabajadores trabajadoras", "трудолюбивый трудолюбивая трудолюбивые"),
    ("alto alta altos altas", "высокий высокая высокие"),
    ("fuerte fuerte fuertes fuertes", "сильный сильная сильные"),
    ("inteligente inteligente inteligentes inteligentes", "умный умная умные"),
]
SUCH = {"m": "такой", "f": "такая", "p": "такие"}


# ---------- Сборка: запреты ----------

def keys_of(words: list[str]) -> set[str]:
    return {w.strip(",").lower() for w in words}


def verb_traps(v: dict, who: str, rng: random.Random) -> list[str]:
    """Три формы-ловушки: настоящее время (hablas вместо hables), «Делай!» (habla, hablad),
    другое лицо (habléis, hablen) или ошибка в букве (lleges, volvas, vuelváis)."""
    neg, imp, pres, wrong = v["neg"], v["imp"], v["pres"], v["wrong"].get(who)
    if who == "tú":
        c = [pres[1], imp[0], wrong or rng.choice([neg[2], imp[2]])]
    elif who == "usted":
        second = imp[0] if v["irr"] and imp[0] != pres[2] else neg[0]
        c = [pres[2], second, wrong or neg[3]]
    elif who == "vosotros":
        c = [pres[4], imp[2], wrong or neg[3]]
    else:
        c = [pres[5], wrong or rng.choice([neg[2], imp[2]]), neg[1]]
    right = neg[I[who]]
    out = [x for x in uniq(c) if x != right]
    for x in [neg[0], neg[3], neg[1], imp[2], imp[1]]:  # формы совпали (trae) — добираем до трёх
        if len(out) >= 3:
            break
        if x != right and x not in out:
            out.append(x)
    return out


def add_obj_trap(extra: list[str], tr: list[str], answer: set[str], n_words: int, rng: random.Random) -> None:
    tr = [x for x in tr if x not in answer and x not in extra]
    if tr and len(extra) < 4 and n_words + len(extra) < 12:
        extra.append(rng.choice(tr))


def ru_line(text: str, pf: bool) -> str:
    return cap(text) + (", пожалуйста" if pf else "") + "!"


def use_pf(o: dict, who: str, n_words: int, rng: random.Random) -> bool:
    return o["pf"] == "force" or (o["pf"] is True and n_words <= 5 and rng.random() < PF_PROB[who])


def command(v: dict, who: str, o: dict, rng: random.Random) -> dict:
    body = f"no {v['neg'][I[who]]} {o['es']}".strip()
    words = body.split()
    pf = use_pf(o, who, len(words), rng)
    es = f"¡{cap(body)}{', por favor' if pf else ''}!"
    alts = [f"¡Por favor, {body}!"] if pf else []
    if o["full"]:
        text = o["full"][RU[who]]
    else:
        text = " ".join(x for x in ("не " + (o["v"] or v["ru"])[RU[who]], o["ru"]) if x)
    all_words = words + (["por", "favor"] if pf else [])
    answer = keys_of(all_words)
    extra = [x for x in verb_traps(v, who, rng) if x not in answer]
    add_obj_trap(extra, o["tr"], answer, len(all_words), rng)
    return P(ru_line(text, pf), es, extra, who=who, verb=v["es"], topics=v["topics"] + o["t"],
             hint=PERSONS[who].get("hint"), alt=alts)


def pron_command(inf: str, pron: str, ru_pair: str, o: dict, who: str, rng: random.Random) -> dict:
    v = VERB[inf]
    neg, imp, pres, wrong = v["neg"], v["imp"], v["pres"], v["wrong"].get(who)
    body = f"no {pron} {neg[I[who]]} {o['es']}".strip()
    words = body.split()
    pf = use_pf(o, who, len(words), rng)
    es = f"¡{cap(body)}{', por favor' if pf else ''}!"
    alts = [f"¡Por favor, {body}!"] if pf else []
    if o["full"]:
        text = o["full"][RU[who]]
    else:
        text = " ".join(x for x in ("не " + (o["v"] or tuple(ru_pair.split("/")))[RU[who]], o["ru"]) if x)
    all_words = words + (["por", "favor"] if pf else [])
    answer = keys_of(all_words)
    att = attach(imp[I[who]], pron)  # «Делай!» со слитным местоимением: llámame, dígale
    pool = PRON_TRAP_OBJ.get(pron, PRON_TRAP[pron]) if o["es"] else PRON_TRAP[pron]
    pool = [x for x in pool if x not in answer] or PRON_TRAP[pron]
    pw = rng.choice(pool)
    if who == "tú":
        c = [pres[1], att, wrong or pw]
    elif who == "usted":
        c = [pres[2], neg[0], att]
    elif who == "vosotros":
        c = [pres[4], att, wrong or pw]
    else:
        c = [pres[5], neg[2], att]
    if rng.random() < 0.4:
        c.append(pw)
    extra = [x for x in uniq(c) if x not in answer]
    for x in [pw, neg[3] if who != "ustedes" else neg[1]]:  # меньше трёх — добираем
        if len(extra) >= 3:
            break
        if x not in answer and x not in extra:
            extra.append(x)
    extra = extra[:4]
    add_obj_trap(extra, o["tr"], answer, len(all_words), rng)
    return P(ru_line(text, pf), es, extra, who=who, verb=inf, topics=v["topics"] + ["pron"] + o["t"],
             hint=PERSONS[who].get("hint"), alt=alts)


def ser_commands(rng: random.Random) -> list[dict]:
    """¡No seas tan vago! ¡No sea tan vaga! ¡No seáis tan habladoras!"""
    v = VERB_SER
    out = []
    for es_forms, ru_forms in SER_CMD:
        m, f, mp, fp = es_forms.split()
        rm, rf, rp = ru_forms.split()
        cases = [("tú", m, "таким " + rm, f), ("tú", f, "такой " + rf, m),
                 ("usted", m, "таким " + rm, f), ("usted", f, "такой " + rf, m),
                 ("vosotros", mp, "такими " + rp, fp), ("vosotras", fp, "такими " + rp, mp),
                 ("ustedes", mp, "такими " + rp, fp)]
        seen = set()
        for who, adj, ru_adj, wrong_adj in cases:
            form_who = "vosotros" if who == "vosotras" else who
            body = f"no {v['neg'][I[form_who]]} tan {adj}"
            if body in seen:  # cortés — одна форма на оба рода
                continue
            seen.add(body)
            ru = ru_line(("не будь " if who == "tú" else "не будьте ") + ru_adj, False)
            answer = keys_of(body.split())
            extra = [x for x in verb_traps(v, form_who, rng) if x not in answer][:2]
            extra += [x for x in [wrong_adj if wrong_adj != adj else None, rng.choice(["tanto", "muy"])]
                      if x and x not in answer]
            out.append(P(ru, f"¡{cap(body)}!", uniq(extra), who=who, verb="ser", topics=["irr", T],
                         hint=PERSONS[who].get("hint")))
    return out


# ---------- Сборка: 12 лиц ----------

def subject(who: str) -> list[str]:
    return [] if who in DROP else [who]


def short_alt(words: list[str], who: str, open_: str, close: str) -> list[str]:
    """Без местоимения тоже верно (usted, ustedes, nosotras, vosotras): Tiene calor."""
    if who in SHORT_OK and who in words:
        rest = [w for w in words if w != who]
        return [open_ + cap(" ".join(rest)) + close]
    return []


def pron_traps(who: str, answer: set[str]) -> list[str]:
    t = TWIN2.get(who)
    return [t] if t and who not in DROP and t not in answer else []


def statement(words: list[str], kind: str) -> tuple[str, str, str]:
    """Знаки по виду фразы: yes/no — «.», q — «¿?», excl — «¡!»."""
    if kind == "q":
        return "¿", "?", f"¿{cap(' '.join(words))}?"
    if kind == "excl":
        return "¡", "!", f"¡{cap(' '.join(words))}!"
    return "", ".", f"{cap(' '.join(words))}."


def question_words(who: str, form: str, tail: list[str], why: bool) -> tuple[list[str], list[list[str]]]:
    """Вопрос: ¿Tienes frío? ¿Él tiene frío? (¿Tiene él frío?) ¿Tiene usted frío? (¿Usted tiene…? ¿Tiene…?)
    С por qué: ¿Por qué tienes frío? ¿Por qué tiene él frío? (¿Por qué él tiene frío?)."""
    head = ["por", "qué"] if why else []
    if who in DROP:
        return head + [form] + tail, []
    if who in ("usted", "ustedes"):
        main = head + [form, who] + tail
        alts = [head + [who, form] + tail, head + [form] + tail]
    elif why:
        main = head + [form, who] + tail
        alts = [head + [who, form] + tail]
    else:
        main = [who, form] + tail
        alts = [[form, who] + tail]
        if who in SHORT_OK:
            alts.append([form] + tail)
    return main, alts


def feel_ru(who: str, noun: str, neg: bool = False, mod: str = "", nom: str | None = None,
            dat: str | None = None) -> str:
    """Мне (не) (очень) холодно / Я (не) (очень) боюсь."""
    dat_word, verb, _, _ = FEEL[noun]
    no = ["не"] if neg else []
    md = [mod] if mod else []
    if verb is None or (mod and dat_word):
        return " ".join([dat or DAT[who]] + no + md + [dat_word])
    return " ".join([nom or PERSONS[who]["ru"]] + no + md + [verb.split()[PERSONS[who]["ru_form"]]])


def tener_phrase(who: str, noun: str, kind: str, rng: random.Random, subj: tuple | None = None) -> dict | None:
    """kind: yes, no, q, why, mucho, tanto (¡Tengo tanto frío!), tanto_why (¿Por qué tienes tanto miedo?)."""
    form = TENER[PERSONS[who]["form"]]
    g = GENDER[noun]
    mucho = "mucho" if g == "m" else "mucha"
    tanto = "tanto" if g == "m" else "tanta"
    s_es, s_nom, s_dat = (subj[0], subj[2], subj[3]) if subj else (None, None, None)
    sw = s_es.lower().split() if subj and s_es.split()[0] in ("Los", "El") else ([s_es] if subj else subject(who))
    alts_w: list[list[str]] = []
    topics = ["tener"]
    if kind in ("yes", "no", "mucho", "tanto"):
        mid = {"yes": [form], "no": ["no", form], "mucho": [form, mucho], "tanto": [form, tanto]}[kind]
        words = sw + mid + [noun]
        if not subj and who in SHORT_OK:
            alts_w.append(mid + [noun])
        mk = "excl" if kind == "tanto" else "yes"
        mod = {"mucho": "очень", "tanto": "так"}.get(kind, "")
        ru_core = feel_ru(who, noun, neg=kind == "no", mod=mod, nom=s_nom, dat=s_dat)
    elif kind in ("q", "why", "tanto_why"):
        tail = ([tanto] if kind == "tanto_why" else []) + [noun]
        why = kind != "q"
        if subj:
            head = ["por", "qué"] if why else []
            if why:
                words, alts_w = head + [form] + tail + sw, [head + sw + [form] + tail]
            else:  # ¿El perro tiene frío? (¿Tiene frío el perro?)
                words, alts_w = sw + [form] + tail, [[form] + tail + sw]
        else:
            words, alts_w = question_words(who, form, tail, why)
        mk = "q"
        mod = "так" if kind == "tanto_why" else ""
        ru_core = ("почему " if why else "") + feel_ru(who, noun, mod=mod, nom=s_nom, dat=s_dat)
    else:
        raise ValueError(kind)
    if kind in ("tanto", "tanto_why"):
        topics.append(T)
    open_, close, es = statement(words, mk)
    alts = [open_ + cap(" ".join(a)) + close for a in alts_w]
    ru = cap(ru_core) + {"yes": ".", "q": "?", "excl": "!"}[mk]
    answer = keys_of(words)
    opp, aux = FEEL[noun][2], FEEL[noun][3][PERSONS[who]["form"]]
    form_trap = confused_forms(TENER, who, 1, exclude=answer)
    if kind == "mucho":
        c = ["muy", "mucha" if mucho == "mucho" else "mucho"] + form_trap
    elif kind == "tanto":
        c = ["tan", "tanta" if tanto == "tanto" else "tanto"] + form_trap
    elif kind == "tanto_why":
        c = ["porque", rng.choice(["tan", "tanta" if tanto == "tanto" else "tanto"])] + form_trap
    elif kind == "why":
        c = ["porque", TENER_NEG.get(who) or form_trap[0], opp]
    else:
        c = form_trap + [aux, opp]
        if kind == "yes" and rng.random() < 0.3:
            c.append("no")
    if not subj:
        c += pron_traps(who, answer)
    extra = [x for x in uniq(c) if x and x not in answer][:4]
    return P(ru, es, extra, who=who, verb="tener", topics=topics, hint=None if subj else PERSONS[who].get("hint"),
             alt=[a for a in alts if a != es])


def tener_phrases(rng: random.Random) -> list[dict]:
    out = []
    kinds_by_who = {
        "yo": ["yes", "no", "mucho", "tanto"],
        "nosotros": ["yes", "no", "mucho", "why"],
        "nosotras": ["yes", "no", "mucho"],
        "vosotras": ["yes", "no", "q"],
    }
    default = ["yes", "no", "q", "why", "mucho", "tanto_why", "tanto"]
    for who in PERSONS:
        kinds = kinds_by_who.get(who, default)
        for noun in FEEL:
            for kind in rng.sample(kinds, min(3, len(kinds))):
                out.append(tener_phrase(who, noun, kind, rng))
    for s in SUBJ:
        for noun in rng.sample(list(FEEL), 3):
            out.append(tener_phrase(s[1], noun, rng.choice(["yes", "no", "q", "why"]), rng, subj=s))
    # ¿Quién tiene frío? — Кому холодно?
    for noun in FEEL:
        dat_word, verb, opp, _ = FEEL[noun]
        ru = ("Кому " + dat_word) if verb is None else ("Кто " + verb.split()[2])
        out.append(P(ru + "?", f"¿Quién tiene {noun}?", ["quien", "tienen", opp], who="él", verb="tener",
                     topics=["tener"]))
    return [p for p in out if p]


def tanto_after_verb(rng: random.Random) -> list[dict]:
    """¿Por qué trabajas tanto? No trabajo tanto. ¡Ella habla tanto!"""
    out = []
    plan = {
        "why": ["tú", "él", "ella", "usted", "nosotros", "vosotros", "ellos", "ellas", "ustedes"],
        "no": list(PERSONS),
        "excl": ["tú", "él", "ella", "usted", "vosotros", "vosotras", "ellos", "ellas", "ustedes"],
    }
    for inf, _, _ in TANTO_VERBS:
        for kind, people in plan.items():
            for who in rng.sample(people, 2):
                out.append(tanto_phrase(inf, who, kind, ["tanto"], "так много", ["tan"], rng))
    return out


def tanto_phrase(inf: str, who: str, kind: str, tail: list[str], ru_mod: str, traps: list[str],
                 rng: random.Random, order: str = "mod", ru_verbs: list[str] | None = None) -> dict:
    """Фраза «кто + глагол + хвост» в трёх видах: why — ¿Por qué…?, no — «… no …», excl — ¡…!
    order — порядок по-русски: mod — «ты так много работаешь», verb — «ты пьёшь столько кофе»,
    gen — «у тебя столько денег»."""
    pres = ES_PRES[inf]
    form = pres[PERSONS[who]["form"]]
    if kind == "why":
        words, alts_w = question_words(who, form, tail, True)
        mk = "q"
    else:
        mid = (["no"] if kind == "no" else []) + [form] + tail
        words = subject(who) + mid
        alts_w = [mid] if who in SHORT_OK else []
        mk = "excl" if kind == "excl" else "yes"
    open_, close, es = statement(words, mk)
    alts = [open_ + cap(" ".join(a)) + close for a in alts_w]
    no = "не " if kind == "no" else ""
    if order == "gen":
        core = f"{GEN[who]} {'нет ' if kind == 'no' else ''}{ru_mod}"
    else:
        rv = (ru_verbs or RU_PRES[inf])[PERSONS[who]["ru_form"]]
        nom = PERSONS[who]["ru"]
        core = f"{nom} {no}{rv} {ru_mod}" if order == "verb" else f"{nom} {no}{ru_mod} {rv}"
    ru = cap(("почему " if kind == "why" else "") + core) + {"yes": ".", "q": "?", "excl": "!"}[mk]
    answer = keys_of(words)
    c = confused_forms(pres, who, 2, exclude=answer) + list(traps)
    if kind == "why" and rng.random() < 0.3:
        c.insert(0, "porque")
    c += pron_traps(who, answer)
    extra = [x for x in uniq(c) if x not in answer][:4]
    return P(ru, es, extra, who=who, verb=inf, topics=[T], hint=PERSONS[who].get("hint"),
             alt=[a for a in alts if a != es])


def tanto_nouns(rng: random.Random) -> list[dict]:
    """¿Por qué bebes tanto café? No bebo tanto café. ¡Tienes tantos amigos!"""
    out = []
    people = {
        "why": ["tú", "él", "ella", "usted", "vosotros", "ellos", "ellas", "ustedes"],
        "no": list(PERSONS),
        "excl": ["tú", "él", "ella", "usted", "vosotros", "vosotras", "ellos", "ellas", "ustedes"],
    }
    for inf, noun, g, ru_noun, ru_v in TANTO_NOUNS:
        order = "gen" if ru_v == "GEN" else "verb"
        ru_verbs = ru_v.split() if ru_v and order == "verb" else None
        for kind in rng.sample(list(people), 2):
            who = rng.choice(people[kind])
            out.append(tanto_phrase(inf, who, kind, [TANTO_FORM[g], noun], f"столько {ru_noun}",
                                    TANTO_WRONG[g][:1], rng, order=order, ru_verbs=ru_verbs))
    return out


def tan_adverbs(rng: random.Random) -> list[dict]:
    """¿Por qué hablas tan alto? ¡Vuelves tan tarde! No hablo tan alto."""
    out = []
    people = ["tú", "él", "ella", "usted", "vosotros", "ellos", "ellas", "ustedes"]
    for inf, adv, ru_adv in TAN_ADV:
        for kind in ["why", "why", "excl", "no"]:
            who = rng.choice(people if kind != "no" else list(PERSONS))
            out.append(tanto_phrase(inf, who, kind, ["tan", adv], f"так {ru_adv}", ["tanto"], rng))
    return out


def ser_tan(rng: random.Random) -> list[dict]:
    """¡Eres tan vago! Ella no es tan habladora. ¿Por qué sois tan aburridos?"""
    out = []
    # лицо, род (m/f/p), прилагательное (0 м., 1 ж., 2 мн. м., 3 мн. ж.)
    cases = [("yo", "m", 0), ("yo", "f", 1), ("tú", "m", 0), ("tú", "f", 1), ("él", "m", 0), ("ella", "f", 1),
             ("usted", "m", 0), ("usted", "f", 1), ("nosotros", "p", 2), ("nosotras", "p", 3),
             ("vosotros", "p", 2), ("vosotras", "p", 3), ("ellos", "p", 2), ("ellas", "p", 3), ("ustedes", "p", 2)]
    kinds = {"yo": ["no"], "nosotros": ["no"], "nosotras": ["no"], "vosotras": ["excl", "no"]}
    for es_forms, ru_forms in SER_ADJ:
        adjs = es_forms.split()
        ru_adj = dict(zip("mfp", ru_forms.split()))
        seen = set()
        for who, g, k in rng.sample(cases, 7):
            kind = rng.choice(kinds.get(who, ["why", "excl", "no"]))
            adj = adjs[k]
            form = SER[PERSONS[who]["form"]]
            if kind == "why":
                words, alts_w = question_words(who, form, ["tan", adj], True)
                mk = "q"
            else:
                mid = (["no"] if kind == "no" else []) + [form, "tan", adj]
                words = subject(who) + mid
                alts_w = [mid] if who in SHORT_OK else []
                mk = "excl" if kind == "excl" else "yes"
            open_, close, es = statement(words, mk)
            if es in seen:
                continue
            seen.add(es)
            nom = PERSONS[who]["ru"]
            core = f"{nom} {'не ' if kind == 'no' else ''}{SUCH[g]} {ru_adj[g]}"
            ru = cap(("почему " if kind == "why" else "") + core) + {"yes": ".", "q": "?", "excl": "!"}[mk]
            answer = keys_of(words)
            wrong_adj = adjs[{0: 1, 1: 0, 2: 3, 3: 2}[k]]
            if wrong_adj == adj:
                wrong_adj = adjs[{0: 2, 1: 3, 2: 0, 3: 1}[k]]
            c = confused_forms(SER, who, 2, exclude=answer) + [wrong_adj, rng.choice(["tanto", "muy"])]
            c += pron_traps(who, answer)
            extra = [x for x in uniq(c) if x not in answer][:4]
            out.append(P(ru, es, extra, who=who, verb="ser", topics=[T], hint=PERSONS[who].get("hint"),
                         alt=[open_ + cap(" ".join(a)) + close for a in alts_w]))
    return out


def build() -> list[dict]:
    rng = random.Random(1616)
    out = []
    for v in VERBS:
        for o in v["objs"]:
            for who in o["who"]:
                out.append(command(v, who, o, rng))
    for inf, pron, ru_pair, objs in PRON:
        for o in objs:
            for who in o["who"]:
                out.append(pron_command(inf, pron, ru_pair, o, who, rng))
    out += ser_commands(rng)
    out += tener_phrases(rng)
    out += tanto_after_verb(rng)
    out += tanto_nouns(rng)
    out += tan_adverbs(rng)
    out += ser_tan(rng)
    return out


if __name__ == "__main__":
    save(16, build())
