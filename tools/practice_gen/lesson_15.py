"""Урок 15: повелительное наклонение «Делай!» для tú, usted, vosotros, ustedes.

more строится так:
  * каждый глагол урока (и прошлых уроков, где просьба осмысленна) × 4 лица × подходящие
    дополнения: ¡Abre la ventana! ¡Escuche, por favor! ¡Volved a casa! ¡Paguen aquí!;
  * местоимение в конце, слитно и со знаком ударения: dime, tráigame, ayudadnos, dímelo;
  * обороты урока: con atención, otra vez, a mano, en original, haz el favor de…, ten cuidado,
    deja en paz, más bajo, claro, inmediatamente, tenazmente;
  * ser + прилагательное с родом и числом: ¡Sé buena! ¡Sed sinceras!

    python -I -X utf8 tools/practice_gen/lesson_15.py
"""
from __future__ import annotations

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import PERSONS, P, cap, present, save, uniq  # noqa: E402

CMD = ["tú", "usted", "vosotros", "ustedes"]
I = {"tú": 0, "usted": 1, "vosotros": 2, "ustedes": 3}  # номер формы «Делай!»
PRES = {"tú": 1, "usted": 2, "vosotros": 4, "ustedes": 5}  # то же лицо в настоящем времени
RU = {"tú": 0, "usted": 1, "vosotros": 1, "ustedes": 1}  # русская форма: «открой» / «откройте»
# Как часто добавлять «, por favor» (вежливым — чаще).
PF_PROB = {"tú": 0.12, "usted": 0.3, "vosotros": 0.12, "ustedes": 0.3}

# ---------- Ударение при слитном местоимении: escucha + me → escúchame ----------

VOWELS = "aeiouáéíóú"
STRONG = "aeoáéó"
ACUTE = {"a": "á", "e": "é", "i": "í", "o": "ó", "u": "ú"}
PLAIN = {v: k for k, v in ACUTE.items()}


def _vowel(w: str, i: int) -> bool:
    if w[i] not in VOWELS:
        return False
    # u в que, qui, gue, gui не читается.
    return not (w[i] == "u" and i > 0 and w[i - 1] in "qg" and i + 1 < len(w) and w[i + 1] in "eiéí")


def nuclei(w: str) -> list[tuple[int, int]]:
    """Слоги (гласные ядра): дифтонг — одно ядро, две сильные гласные или í, ú — два."""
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
    """Глагол + местоимения одним словом; если ударение ушло на третий слог с конца — знак."""
    word = form + "".join(prons)
    if any(ch in "áéíóú" for ch in form):
        return word
    nu = nuclei(form)
    k = _default_stress(form, len(nu))
    nu2 = nuclei(word)
    if _default_stress(word, len(nu2)) == k:
        return word
    a, b = nu2[k]
    seg = word[a:b]
    pos = next((t for t, ch in enumerate(seg) if ch in "aeo"), len(seg) - 1)
    i = a + pos
    return word[:i] + ACUTE[word[i]] + word[i + 1:]


def plain(w: str) -> str:
    return "".join(PLAIN.get(ch, ch) for ch in w)


for _f, _p, _r in [
    ("escucha", "me", "escúchame"), ("di", "me", "dime"), ("decid", "me", "decidme"), ("cree", "me", "créeme"),
    ("trae", "me", "tráeme"), ("traiga", "me", "tráigame"), ("haz", "me", "hazme"), ("ayuden", "me", "ayúdenme"),
    ("diga", "me", "dígame"), ("deja", "me", "déjame"), ("dejad", "me", "dejadme"), ("cuenta", "me", "cuéntame"),
    ("envía", "me", "envíame"), ("ayuden", "nos", "ayúdennos"), ("lee", "lo", "léelo"), ("lea", "lo", "léalo"),
    ("leed", "lo", "leedlo"), ("crea", "me", "créame"), ("creed", "me", "creedme"), ("busque", "me", "búsqueme"),
    ("piensa", "lo", "piénsalo"), ("pon", "lo", "ponlo"), ("haga", "lo", "hágalo"), ("hagan", "lo", "háganlo"),
]:
    assert attach(_f, _p) == _r, (_f, _p, attach(_f, _p))
assert attach("di", "me", "lo") == "dímelo" and attach("decid", "me", "lo") == "decídmelo"
assert attach("digan", "me", "lo") == "díganmelo" and attach("diga", "me", "lo") == "dígamelo"

# ---------- Глаголы ----------


def O(es: str, ru: str, v: str | None = None, tr: str = "", t: str = "", who: str | None = None,
      alt: str | None = None, pf: bool | str = True) -> dict:
    """Дополнение к просьбе.
    es, ru — дополнение по-испански и по-русски («la ventana», «окно»);
    v — своя русская форма глагола «ты/вы» («прочитай/прочитайте»), иначе — общая у глагола;
    tr — ловушки к дополнению; t — ещё темы; who — только этим лицам; alt — другой порядок
    слов после глагола; pf — можно ли добавить «por favor» ("force" — всегда)."""
    return {"es": es, "ru": ru, "v": tuple(v.split("/")) if v else None, "tr": tr.split(), "t": t.split(),
            "who": who.split() if who else CMD, "alt": alt, "pf": pf}


PF = O("", "", pf="force")  # «¡Ayúdame, por favor!» — без дополнения, только «пожалуйста»


def regular_imp(inf: str) -> tuple[list[str], list[str], bool]:
    """Формы «Делай!» правильного глагола (tú, usted, vosotros, ustedes), те же формы без смены
    букв (ловушки page, coga) и меняются ли буквы."""
    stem, end = inf[:-2], inf[-2:]
    if end == "ar":
        soft = stem
        if stem.endswith("c"):
            soft = stem[:-1] + "qu"
        elif stem.endswith("g"):
            soft = stem[:-1] + "gu"
        elif stem.endswith("z"):
            soft = stem[:-1] + "c"
        return [stem + "a", soft + "e", stem + "ad", soft + "en"], [stem + "e", stem + "en"], soft != stem
    soft = stem[:-1] + "j" if stem.endswith("g") else stem
    vos = stem + ("ed" if end == "er" else "id")
    return [stem + "e", soft + "a", vos, soft + "an"], [stem + "a", stem + "an"], soft != stem


def V(inf: str, topic: str, ru: str, objs: list[dict], imp: str | None = None, pres: str | None = None,
      wrong: dict | None = None, spell: bool | None = None, confuse: dict | None = None) -> dict:
    """Глагол: инфинитив, тема (ar, erir, irr, stem), русская форма «ты/вы», дополнения.
    imp — 4 формы «Делай!» через пробел, pres — 6 форм настоящего (для неправильных);
    wrong — ошибочные формы-ловушки по лицам; spell — меняет буквы у usted, ustedes."""
    auto, naive, auto_spell = regular_imp(inf)
    forms = imp.split() if imp else auto
    w = dict(wrong or {})
    sp = auto_spell if spell is None else spell
    if sp and not imp:
        w.setdefault("usted", naive[0])
        w.setdefault("ustedes", naive[1])
    return {"es": inf, "topic": topic, "ru": tuple(ru.split("/")), "objs": objs, "imp": forms,
            "pres": pres.split() if pres else present(inf), "wrong": w, "spell": sp,
            "irr": topic == "irr", "confuse": confuse or {}}


VERBS = [
    # ----- -ar -----
    V("hablar", "ar", "говори/говорите", [
        O("más bajo", "тише", t="expr", tr="alto"),
        O("más alto", "громче", tr="bajo"),
        O("claro", "ясно", t="expr"),
        O("español", "по-испански"),
        O("con el médico", "с врачом", v="поговори/поговорите"),
        O("con el director", "с директором", v="поговори/поговорите"),
    ]),
    V("trabajar", "ar", "работай/работайте", [
        O("tenazmente", "упорно", t="expr"),
        O("más", "больше", tr="menos"),
        O("menos", "меньше", tr="más"),
        O("en casa", "дома", tr="a"),
        O("con atención", "внимательно", t="expr"),
    ]),
    V("escuchar", "ar", "послушай/послушайте", [
        O("con atención", "внимательно", v="слушай/слушайте", t="expr"),
        O("al profesor", "преподавателя", v="слушай/слушайте", tr="el"),
        O("la música", "музыку"),
        O("las noticias", "новости"),
        O("otra vez", "ещё раз", t="expr", tr="otro"),
    ]),
    V("esperar", "ar", "подожди/подождите", [
        O("un momento", "минутку", tr="una"),
        O("aquí", "здесь"),
        O("en la calle", "на улице"),
        O("al médico", "врача", tr="el"),
        O("en el bar", "в баре"),
        O("en casa", "дома", tr="a"),
    ]),
    V("llamar", "ar", "позвони/позвоните", [
        O("al médico", "врачу", tr="el"),
        O("a María", "Марии"),
        O("mañana", "завтра"),
        O("más tarde", "позже"),
        O("a la farmacia", "в аптеку", tr="en"),
        O("al hotel", "в отель", tr="el"),
        O("inmediatamente", "немедленно", t="expr"),
        O("otra vez", "ещё раз", t="expr", tr="otro"),
    ]),
    V("comprar", "ar", "купи/купите", [
        O("pan", "хлеба"),
        O("dulces", "сладостей"),
        O("leche", "молока"),
        O("agua", "воды"),
        O("un regalo", "подарок", tr="una"),
        O("el diccionario", "словарь"),
    ]),
    V("tomar", "ar", "прими/примите", [
        O("la pastilla", "таблетку", tr="el"),
        O("las pastillas", "таблетки", tr="los"),
        O("un café", "кофе", v="выпей/выпейте", tr="una"),
        O("el dinero", "деньги", v="возьми/возьмите"),
        O("la llave", "ключ", v="возьми/возьмите", tr="el"),
    ]),
    V("cambiar", "ar", "смени/смените", [
        O("de tema", "тему"),
        O("el dinero", "деньги", v="поменяй/поменяйте"),
    ]),
    V("dejar", "ar", "оставь/оставьте", [
        O("la puerta abierta", "дверь открытой", tr="abierto"),
        O("la ventana abierta", "окно открытым", tr="abierto"),
        O("la maleta aquí", "чемодан здесь"),
        O("las llaves en la mesa", "ключи на столе"),
        O("el coche aquí", "машину здесь"),
        O("al bebé en paz", "ребёнка в покое", t="expr", tr="el", alt="en paz al bebé"),
        O("a los niños en paz", "детей в покое", t="expr", tr="con", alt="en paz a los niños"),
        O("a María en paz", "Марию в покое", t="expr", tr="con", alt="en paz a María"),
    ]),
    V("preguntar", "ar", "спроси/спросите", [
        O("otra vez", "ещё раз", t="expr", tr="otro"),
        O("al profesor", "преподавателя", tr="el"),
        O("la dirección", "адрес"),
        O("en la farmacia", "в аптеке"),
        O("a María", "Марию"),
    ]),
    V("contestar", "ar", "ответь/ответьте", [
        O("la pregunta", "на вопрос", tr="el"),
        O("en español", "по-испански"),
        O("la carta", "на письмо"),
    ]),
    V("ayudar", "ar", "помоги/помогите", [
        O("al niño", "ребёнку", tr="el"),
        O("a los niños", "детям"),
        O("a María", "Марии"),
        O("al profesor", "преподавателю", tr="el"),
        O("a Pedro", "Педро"),
    ]),
    V("estudiar", "ar", "учи/учите", [
        O("español", "испанский"),
        O("tenazmente", "упорно", v="учись/учитесь", t="expr"),
        O("física", "физику"),
        O("más", "больше", v="учись/учитесь", tr="menos"),
    ]),
    V("terminar", "ar", "закончи/закончите", [
        O("los deberes", "домашнее задание"),
        O("el trabajo", "работу"),
        O("la carta", "письмо"),
    ]),
    V("usar", "ar", "пользуйся/пользуйтесь", [
        O("el diccionario", "словарём"),
        O("el ordenador", "компьютером"),
    ]),
    V("viajar", "ar", "путешествуй/путешествуйте", [
        O("más", "больше", tr="menos"),
        O("en verano", "летом"),
    ]),
    V("guardar", "ar", "храни/храните", [
        O("el secreto", "тайну"),
        O("los documentos", "документы"),
        O("el dinero en el banco", "деньги в банке"),
    ]),
    V("alquilar", "ar", "арендуй/арендуйте", [
        O("un coche", "машину", tr="una"),
        O("un piso", "квартиру", v="сними/снимите", tr="una"),
    ]),
    V("entrar", "ar", "входи/входите", [
        O("en casa", "в дом", v="заходи/заходите"),
        O("en la habitación", "в комнату"),
        O("en la tienda", "в магазин", v="зайди/зайдите"),
    ]),
    V("pasear", "ar", "погуляй/погуляйте", [
        O("por el parque", "по парку"),
        O("con el bebé", "с ребёнком"),
    ]),
    V("descansar", "ar", "отдохни/отдохните", [
        O("un momento", "минутку", tr="una"),
        O("un poco", "немного"),
        O("en casa", "дома", tr="a"),
    ]),
    V("cantar", "ar", "спой/спойте", [
        O("otra vez", "ещё раз", t="expr", tr="otro"),
        O("más bajo", "тише", v="пой/пойте", t="expr", tr="alto"),
        O("en español", "по-испански", v="пой/пойте"),
        O("con nosotros", "с нами", v="пой/пойте"),
    ]),
    V("bailar", "ar", "потанцуй/потанцуйте", [
        O("conmigo", "со мной"),
        O("salsa", "сальсу", v="танцуй/танцуйте"),
        O("en la fiesta", "на вечеринке", v="танцуй/танцуйте"),
    ]),
    V("enviar", "ar", "отправь/отправьте", [
        O("la carta", "письмо"),
        O("el paquete", "посылку"),
        O("el documento", "документ"),
        O("la información", "информацию"),
    ], imp="envía envíe enviad envíen", pres="envío envías envía enviamos enviáis envían",
        wrong={"tú": "envia", "usted": "envie", "ustedes": "envien"}),
    V("ahorrar", "ar", "копи/копите", [
        O("dinero", "деньги"),
        O("para las vacaciones", "на отпуск"),
    ]),
    V("pagar", "ar", "оплати/оплатите", [
        O("la cuenta", "счёт"),
        O("aquí", "здесь", v="плати/платите"),
        O("el taxi", "за такси", v="заплати/заплатите"),
        O("la cena", "за ужин", v="заплати/заплатите"),
    ]),
    V("llegar", "ar", "приходи/приходите", [
        O("temprano", "рано", tr="tarde"),
        O("a las ocho", "в восемь", tr="en"),
    ]),
    V("buscar", "ar", "поищи/поищите", [
        O("la información", "информацию"),
        O("en el diccionario", "в словаре"),
        O("las llaves", "ключи"),
        O("un hotel", "отель", tr="una"),
        O("la dirección", "адрес"),
    ]),
    V("practicar", "ar", "практикуй/практикуйте", [
        O("el español", "испанский"),
        O("deporte", "спортом", v="занимайся/занимайтесь"),
        O("tenazmente", "упорно", v="тренируйся/тренируйтесь", t="expr"),
        O("más", "больше", v="практикуйся/практикуйтесь", tr="menos"),
    ]),
    V("tocar", "ar", "сыграй/сыграйте", [
        O("la guitarra", "на гитаре", tr="el"),
        O("otra vez", "ещё раз", t="expr", tr="otro"),
    ]),
    # ----- -er, -ir -----
    V("comer", "erir", "ешь/ешьте", [
        O("el postre", "десерт"),
        O("pan", "хлеб"),
        O("más verduras", "больше овощей", tr="mucho"),
        O("verduras", "овощи"),
        O("pescado", "рыбу"),
        O("más", "больше", tr="menos"),
    ]),
    V("beber", "erir", "пей/пейте", [
        O("agua", "воду"),
        O("mucha agua", "много воды", tr="mucho"),
        O("más agua", "больше воды", tr="menos"),
        O("leche", "молоко"),
    ]),
    V("leer", "erir", "прочитай/прочитайте", [
        O("la pregunta otra vez", "вопрос ещё раз", t="expr", tr="otro", alt="otra vez la pregunta"),
        O("con atención", "внимательно", v="читай/читайте", t="expr"),
        O("el libro en original", "книгу в подлиннике", v="читай/читайте", t="expr"),
        O("la novela en original", "роман в подлиннике", v="читай/читайте", t="expr", tr="el"),
        O("el libro", "книгу"),
        O("la carta", "письмо"),
        O("el poema", "стихотворение", tr="la"),
        O("las noticias", "новости", v="почитай/почитайте"),
        O("más", "больше", v="читай/читайте", tr="menos"),
    ]),
    V("correr", "erir", "беги/бегите", [
        O("a casa", "домой", tr="en"),
        O("en el parque", "в парке", v="бегай/бегайте"),
        O("un kilómetro", "километр", v="пробеги/пробегите", tr="una"),
    ]),
    V("aprender", "erir", "выучи/выучите", [
        O("el poema de memoria", "стихотворение наизусть", tr="la"),
        O("la dirección de memoria", "адрес наизусть"),
    ]),
    V("vender", "erir", "продай/продайте", [
        O("el coche viejo", "старую машину", tr="vieja"),
        O("la casa", "дом"),
        O("el piso", "квартиру"),
        O("el ordenador viejo", "старый компьютер", tr="vieja"),
    ]),
    V("esconder", "erir", "спрячь/спрячьте", [
        O("el dinero", "деньги"),
        O("las llaves", "ключи"),
        O("el regalo", "подарок"),
        O("los dulces", "сладости"),
    ]),
    V("coger", "erir", "возьми/возьмите", [
        O("un taxi", "такси", tr="una"),
        O("el autobús", "на автобус", v="садись/садитесь"),
        O("la maleta", "чемодан"),
    ]),
    V("recoger", "erir", "забери/заберите", [
        O("la maleta", "чемодан"),
        O("al niño", "ребёнка", tr="el"),
        O("el paquete", "посылку"),
        O("la habitación", "комнату", v="убери/уберите"),
    ]),
    V("escribir", "erir", "напиши/напишите", [
        O("la dirección", "адрес"),
        O("a mano", "от руки", v="пиши/пишите", t="expr", tr="en"),
        O("la carta a mano", "письмо от руки", t="expr", tr="en", alt="a mano la carta"),
        O("una carta", "письмо", tr="un"),
        O("en español", "по-испански", v="пиши/пишите"),
        O("otra vez", "ещё раз", t="expr", tr="otro"),
    ]),
    V("abrir", "erir", "открой/откройте", [
        O("la ventana", "окно"),
        O("la puerta", "дверь"),
        O("los ojos", "глаза", tr="las"),
        O("el libro", "книгу"),
        O("la maleta", "чемодан"),
        O("el regalo", "подарок"),
    ]),
    V("describir", "erir", "опиши/опишите", [
        O("la situación", "ситуацию"),
        O("la casa", "дом"),
        O("la exposición", "выставку"),
    ]),
    V("asistir", "erir", "ходи/ходите", [
        O("a clase", "на занятия", tr="en"),
    ]),
    # ----- неправильные -----
    V("decir", "irr", "скажи/скажите", [
        O("la verdad", "правду"),
        O("gracias", "спасибо", who="tú vosotros"),
        O("la dirección", "адрес"),
    ], imp="di diga decid digan", pres="digo dices dice decimos decís dicen"),
    V("hacer", "irr", "сделай/сделайте", [
        O("una pregunta", "вопрос", v="задай/задайте", tr="un"),
        O("los deberes", "домашнее задание"),
        O("la cena", "ужин", v="приготовь/приготовьте"),
        O("la cama", "кровать", v="заправь/заправьте"),
        O("las maletas", "чемоданы", v="собери/соберите"),
    ], imp="haz haga haced hagan", pres="hago haces hace hacemos hacéis hacen"),
    V("poner", "irr", "положи/положите", [
        O("la mesa", "на стол", v="накрой/накройте"),
        O("el libro aquí", "книгу сюда"),
        O("el pan en la mesa", "хлеб на стол"),
        O("las llaves en la mesa", "ключи на стол"),
        O("la maleta aquí", "чемодан сюда", v="поставь/поставьте"),
        O("la televisión", "телевизор", v="включи/включите"),
        O("música", "музыку", v="включи/включите"),
    ], imp="pon ponga poned pongan", pres="pongo pones pone ponemos ponéis ponen"),
    V("salir", "irr", "выйди/выйдите", [
        O("de casa", "из дома"),
        O("de aquí", "отсюда"),
        O("de la habitación", "из комнаты"),
        O("del coche", "из машины", tr="de"),
        O("a la calle", "на улицу", tr="en"),
        O("inmediatamente", "немедленно", t="expr"),
    ], imp="sal salga salid salgan", pres="salgo sales sale salimos salís salen"),
    V("tener", "irr", "будь осторожен/будьте осторожны", [
        O("cuidado", "", t="expr"),
        O("mucho cuidado", "", v="будь очень осторожен/будьте очень осторожны", t="expr", tr="muy"),
        O("cuidado en la calle", "на улице", t="expr"),
        O("paciencia", "", v="наберись терпения/наберитесь терпения"),
    ], imp="ten tenga tened tengan", pres="tengo tienes tiene tenemos tenéis tienen"),
    V("venir", "irr", "приходи/приходите", [
        O("aquí", "сюда", v="иди/идите"),
        O("a la fiesta", "на вечеринку"),
        O("mañana", "завтра"),
        O("conmigo", "со мной", v="иди/идите"),
        O("inmediatamente", "немедленно", t="expr"),
        O("a casa", "домой"),
        O("al concierto", "на концерт"),
        O("otra vez", "ещё раз", t="expr", tr="otro"),
    ], imp="ven venga venid vengan", pres="vengo vienes viene venimos venís vienen",
        confuse={"tú": "ve"}),
    V("ir", "irr", "сходи/сходите", [
        O("a la farmacia", "в аптеку"),
        O("al médico", "к врачу", tr="el"),
        O("a la exposición", "на выставку"),
        O("a casa", "домой", v="иди/идите", tr="en"),
        O("al supermercado", "в супермаркет"),
        O("al banco", "в банк"),
        O("al cine", "в кино"),
        O("en taxi", "на такси", v="поезжай/поезжайте"),
        O("al parque", "в парк", v="иди/идите"),
    ], imp="ve vaya id vayan", pres="voy vas va vamos vais van", confuse={"tú": "ven"}),
    V("traer", "irr", "принеси/принесите", [
        O("el diccionario", "словарь"),
        O("agua", "воды"),
        O("la cuenta", "счёт"),
        O("pan", "хлеба"),
        O("una silla", "стул", tr="un"),
        O("las llaves", "ключи"),
    ], imp="trae traiga traed traigan", pres="traigo traes trae traemos traéis traen"),
    # ----- чередование -----
    V("volver", "stem", "возвращайся/возвращайтесь", [
        O("pronto", "скорее"),
        O("mañana", "завтра", v="вернись/вернитесь"),
        O("a casa", "домой", tr="en"),
        O("temprano", "рано", tr="tarde"),
        O("al hotel", "в отель", tr="el"),
        O("inmediatamente", "немедленно", v="вернись/вернитесь", t="expr"),
        O("aquí", "сюда", v="вернись/вернитесь"),
    ], imp="vuelve vuelva volved vuelvan", pres="vuelvo vuelves vuelve volvemos volvéis vuelven",
        wrong={"tú": "volve", "vosotros": "vuelved"}),
    V("contar", "stem", "расскажи/расскажите", [
        O("un chiste", "анекдот", tr="una"),
        O("la historia", "историю"),
        O("el dinero", "деньги", v="посчитай/посчитайте"),
        O("hasta diez", "до десяти", v="посчитай/посчитайте"),
        O("las noticias", "новости"),
        O("el chiste otra vez", "анекдот ещё раз", t="expr", tr="otro", alt="otra vez el chiste"),
    ], imp="cuenta cuente contad cuenten", pres="cuento cuentas cuenta contamos contáis cuentan",
        wrong={"tú": "conta", "vosotros": "cuentad"}),
    V("dormir", "stem", "спи/спите", [
        O("ocho horas", "восемь часов"),
        O("un poco", "немного", v="поспи/поспите"),
        O("en el sofá", "на диване"),
        O("más", "больше", tr="menos"),
    ], imp="duerme duerma dormid duerman", pres="duermo duermes duerme dormimos dormís duermen",
        wrong={"tú": "dorme", "vosotros": "duermid"}),
    V("jugar", "stem", "играй/играйте", [
        O("con el bebé", "с ребёнком", v="поиграй/поиграйте"),
        O("al tenis", "в теннис", tr="el"),
        O("al fútbol", "в футбол", tr="el"),
        O("en el parque", "в парке", v="поиграй/поиграйте"),
        O("con los niños", "с детьми", v="поиграй/поиграйте"),
    ], imp="juega juegue jugad jueguen", pres="juego juegas juega jugamos jugáis juegan",
        wrong={"tú": "juga", "usted": "juege", "vosotros": "juegad", "ustedes": "juegen"}, spell=True),
    V("cerrar", "stem", "закрой/закройте", [
        O("los ojos", "глаза", tr="las"),
        O("la ventana", "окно"),
        O("los libros", "книги"),
        O("la puerta", "дверь"),
        O("la maleta", "чемодан"),
        O("el libro", "книгу"),
    ], imp="cierra cierre cerrad cierren", pres="cierro cierras cierra cerramos cerráis cierran",
        wrong={"tú": "cerra", "vosotros": "cierrad"}),
    V("empezar", "stem", "начни/начните", [
        O("otra vez", "ещё раз", t="expr", tr="otro"),
        O("mañana", "завтра"),
        O("el trabajo", "работу"),
    ], imp="empieza empiece empezad empiecen", pres="empiezo empiezas empieza empezamos empezáis empiezan",
        wrong={"tú": "empeza", "usted": "empieze", "vosotros": "empiezad", "ustedes": "empiezen"}, spell=True),
    V("pensar", "stem", "подумай/подумайте", [
        O("un momento", "минутку", tr="una"),
        O("bien", "хорошенько"),
        O("en los niños", "о детях"),
        O("otra vez", "ещё раз", t="expr", tr="otro"),
    ], imp="piensa piense pensad piensen", pres="pienso piensas piensa pensamos pensáis piensan",
        wrong={"tú": "pensa", "vosotros": "piensad"}),
    V("pedir", "stem", "попроси/попросите", [
        O("la cuenta", "счёт"),
        O("el postre", "десерт", v="закажи/закажите"),
        O("un taxi", "такси", v="вызови/вызовите", tr="una"),
        O("un café", "кофе", v="закажи/закажите", tr="una"),
        O("información", "информацию"),
    ], imp="pide pida pedid pidan", pres="pido pides pide pedimos pedís piden",
        wrong={"tú": "pede", "vosotros": "pidid"}),
    V("elegir", "stem", "выбери/выберите", [
        O("un tema", "тему", tr="una"),
        O("un regalo", "подарок", tr="una"),
        O("un postre", "десерт", tr="una"),
        O("una película", "фильм", tr="un"),
        O("un libro", "книгу", tr="una"),
    ], imp="elige elija elegid elijan", pres="elijo eliges elige elegimos elegís eligen",
        wrong={"tú": "elege", "usted": "eliga", "vosotros": "eligid", "ustedes": "eligan"}, spell=True),
    V("repetir", "stem", "повтори/повторите", [
        O("la pregunta", "вопрос"),
        O("otra vez", "ещё раз", t="expr", tr="otro"),
        O("la dirección", "адрес"),
        O("conmigo", "за мной", v="повторяй/повторяйте"),
    ], imp="repite repita repetid repitan", pres="repito repites repite repetimos repetís repiten",
        wrong={"tú": "repete", "vosotros": "repitid"}),
    V("aprobar", "stem", "сдай/сдайте", [
        O("el examen", "экзамен"),
    ], imp="aprueba apruebe aprobad aprueben", pres="apruebo apruebas aprueba aprobamos aprobáis aprueban",
        wrong={"tú": "aproba", "vosotros": "apruebad"}),
]
VERB = {v["es"]: v for v in VERBS}
for _inf, _ru in [("creer", "поверь/поверьте")]:  # только с местоимением: ¡Créeme!
    VERB[_inf] = V(_inf, "erir", _ru, [])

# ---------- Местоимение в конце: dime, tráigame, ayudadnos ----------

PRON = [
    ("decir", "me", "скажи мне/скажите мне", [O("la verdad", "правду"), O("la dirección", "адрес")]),
    ("decir", "nos", "скажи нам/скажите нам", [O("la verdad", "правду"), O("la dirección", "адрес")]),
    ("decir", "le", "скажи ему/скажите ему", [O("la verdad", "правду"), O("la dirección", "адрес")]),
    ("decir", "les", "скажи им/скажите им", [O("la verdad", "правду")]),
    ("decir", "melo", "скажи мне это/скажите мне это", [O("otra vez", "ещё раз", t="expr", tr="otro")]),
    ("decir", "lo", "скажи это/скажите это", [O("otra vez", "ещё раз", t="expr"), O("claro", "ясно", t="expr")]),
    ("contar", "me", "расскажи мне/расскажите мне", [
        O("un chiste", "анекдот", tr="una"), O("la historia", "историю"), O("las noticias", "новости"),
        O("un secreto", "секрет", tr="una")]),
    ("contar", "nos", "расскажи нам/расскажите нам", [O("un chiste", "анекдот", tr="una"), O("la historia", "историю")]),
    ("contar", "le", "расскажи ему/расскажите ему", [O("un chiste", "анекдот", tr="una"), O("las noticias", "новости")]),
    ("traer", "me", "принеси мне/принесите мне", [
        O("agua", "воды"), O("el diccionario", "словарь"), O("la cuenta", "счёт"),
        O("un café", "кофе", tr="una"), O("el libro", "книгу")]),
    ("traer", "nos", "принеси нам/принесите нам", [O("la cuenta", "счёт"), O("agua", "воды"), O("pan", "хлеба")]),
    ("traer", "le", "принеси ему/принесите ему", [O("agua", "воды")]),
    ("ayudar", "me", "помоги мне/помогите мне", [PF, O("con la maleta", "с чемоданом"),
                                                 O("con los deberes", "с домашним заданием")]),
    ("ayudar", "nos", "помоги нам/помогите нам", [PF, O("con las maletas", "с чемоданами")]),
    ("escuchar", "me", "послушай меня/послушайте меня", [
        PF, O("con atención", "внимательно", v="слушай меня/слушайте меня", t="expr"),
        O("un momento", "минутку", tr="una")]),
    ("escuchar", "nos", "послушай нас/послушайте нас", [PF]),
    ("llamar", "me", "позвони мне/позвоните мне", [
        O("mañana", "завтра"), O("más tarde", "позже"), O("el lunes", "в понедельник", tr="en"),
        O("inmediatamente", "немедленно", t="expr")]),
    ("llamar", "nos", "позвони нам/позвоните нам", [O("mañana", "завтра"), O("más tarde", "позже")]),
    ("esperar", "me", "подожди меня/подождите меня", [
        O("aquí", "здесь"), O("en el bar", "в баре"), O("en la calle", "на улице"), O("en casa", "дома")]),
    ("esperar", "nos", "подожди нас/подождите нас", [O("aquí", "здесь"), O("en el hotel", "в отеле")]),
    ("dejar", "me", "оставь меня/оставьте меня", [O("en paz", "в покое", t="expr", tr="con")]),
    ("dejar", "nos", "оставь нас/оставьте нас", [O("en paz", "в покое", t="expr", tr="con")]),
    ("creer", "me", "поверь мне/поверьте мне", [PF, O(", es la verdad", ", это правда", tr="eres", pf=False)]),
    ("hacer", "me", "сделай мне/сделайте мне", [
        O("un favor", "одолжение", t="expr", tr="una", pf=False),
        O("una pregunta", "вопрос", v="задай мне/задайте мне", tr="un")]),
    ("hacer", "lo", "сделай это/сделайте это", [
        O("otra vez", "ещё раз", t="expr", tr="otro"), O("inmediatamente", "немедленно", t="expr"),
        O("bien", "хорошо")]),
    ("preguntar", "me", "спроси меня/спросите меня", [O("otra vez", "ещё раз", t="expr", tr="otro"),
                                                      O("mañana", "завтра")]),
    ("contestar", "me", "ответь мне/ответьте мне", [PF, O("en español", "по-испански")]),
    ("escribir", "me", "напиши мне/напишите мне", [O("una carta", "письмо", tr="un"), O("pronto", "скорее"),
                                                   O("mañana", "завтра")]),
    ("escribir", "le", "напиши ему/напишите ему", [O("una carta", "письмо", tr="un")]),
    ("escribir", "lo", "запиши это/запишите это", [
        PF, O("a mano", "от руки", v="напиши это/напишите это", t="expr", tr="en")]),
    ("enviar", "me", "отправь мне/отправьте мне", [
        O("la dirección", "адрес"), O("la información", "информацию"), O("el documento", "документ")]),
    ("enviar", "le", "отправь ему/отправьте ему", [O("la carta", "письмо"), O("el paquete", "посылку")]),
    ("comprar", "me", "купи мне/купите мне", [O("un regalo", "подарок", tr="una"), O("dulces", "сладостей"),
                                             O("un café", "кофе", tr="una")]),
    ("comprar", "le", "купи ему/купите ему", [O("un regalo", "подарок", tr="una")]),
    ("leer", "lo", "прочитай это/прочитайте это", [
        O("otra vez", "ещё раз", t="expr", tr="otro"), O("con atención", "внимательно", t="expr")]),
    ("leer", "me", "прочитай мне/прочитайте мне", [O("la carta", "письмо"), O("el poema", "стихотворение", tr="la")]),
    ("repetir", "lo", "повтори это/повторите это", [PF, O("otra vez", "ещё раз", t="expr", tr="otro")]),
    ("pensar", "lo", "подумай об этом/подумайте об этом", [PF, O("bien", "хорошенько")]),
    ("poner", "lo", "положи это/положите это", [O("aquí", "сюда"), O("en la mesa", "на стол")]),
]
# Отдельное местоимение — ловушка (его ставят отдельно или перед глаголом).
PRON_WORD = {"me": "me", "nos": "nos", "le": "le", "les": "les", "lo": "lo", "melo": "me"}
# С кем путают: Вы одному ↔ ты, Вы нескольким ↔ Вы одному, друзьям ↔ Вы нескольким.
OTHER = {"tú": "usted", "usted": "tú", "vosotros": "ustedes", "ustedes": "usted"}

# ---------- ser + прилагательное: ¡Sé bueno! ¡Sed sinceras! ----------

SER = [
    # он, она, они (м.), они (ж.); по-русски: м., ж., мн.; usted — «Вы» одному: по-русски
    # «Будьте вежливы!» род не показывает, поэтому только с прилагательным без рода (cortés, fuerte).
    ("bueno buena buenos buenas", "хорошим хорошей хорошими", None),
    ("cortés cortés corteses corteses", "вежлив вежлива вежливы", "вежливы"),
    ("sincero sincera sinceros sinceras", "откровенен откровенна откровенны", None),
    ("fuerte fuerte fuertes fuertes", "сильным сильной сильными", "сильным"),
    ("trabajador trabajadora trabajadores trabajadoras", "трудолюбивым трудолюбивой трудолюбивыми", None),
]

# ---------- Haz el favor de + инфинитив ----------

FAVOR = [
    ("esperar", "подожди/подождите"),
    ("cerrar la puerta", "закрой дверь/закройте дверь"),
    ("abrir la ventana", "открой окно/откройте окно"),
    ("hablar más bajo", "говори тише/говорите тише"),
    ("repetir la pregunta", "повтори вопрос/повторите вопрос"),
    ("venir mañana", "приходи завтра/приходите завтра"),
    ("llamar más tarde", "позвони позже/позвоните позже"),
]


# ---------- Сборка фраз ----------

def keys_of(words: list[str]) -> set[str]:
    return {w.strip(",").lower() for w in words}


def verb_traps(v: dict, who: str, rng: random.Random) -> list[str]:
    """Три формы-ловушки: другое лицо, настоящее время («hablas» вместо «habla»), ошибка в букве."""
    imp, pres, wrong = v["imp"], v["pres"], v["wrong"].get(who)
    if who == "tú":
        second = rng.choice([pres[1], pres[2]]) if v["irr"] else pres[1]
        c = [imp[1], wrong or second, imp[2]]
    elif who == "usted":
        third = rng.choice([pres[2], imp[2]]) if v["irr"] else imp[2]
        c = [imp[0], imp[3], wrong or third]
    elif who == "vosotros":
        c = [imp[3], pres[4], wrong or imp[0]]
    else:
        c = [pres[5], wrong or imp[2], imp[1]]
    if v["confuse"].get(who):
        c.append(v["confuse"][who])
    out = [x for x in uniq(c) if x != imp[I[who]]]
    # Если формы совпали (trae — и «принеси», и «он приносит»), добираем до трёх другими формами.
    for x in [pres[PRES[who]], imp[2], imp[1], imp[3], imp[0]]:
        if len(out) >= 3:
            break
        if x != imp[I[who]] and x not in out:
            out.append(x)
    return out


def finish(ru_verb: str, ru_obj: str, pf: bool, comma_obj: bool = False) -> str:
    if comma_obj:  # «Поверь мне, это правда!»
        text = ru_verb + ru_obj
    else:
        text = " ".join(x for x in (ru_verb, ru_obj) if x)
    return cap(text) + (", пожалуйста" if pf else "") + "!"


def topics_for(v: dict, who: str, extra=()) -> list[str]:
    t = [v["topic"]]
    if v["spell"] and who in ("usted", "ustedes"):
        t.append("spell")
    return t + list(extra)


def command(v: dict, who: str, o: dict, rng: random.Random) -> dict:
    form = v["imp"][I[who]]
    body = f"{form} {o['es']}".strip()
    pf = o["pf"] is True and not o["alt"] and len(body.split()) <= 6 and rng.random() < PF_PROB[who]
    es = f"¡{cap(body)}{', por favor' if pf else ''}!"
    alts = []
    if o["alt"]:
        alts.append(f"¡{cap(form + ' ' + o['alt'])}!")
    if pf:
        alts.append(f"¡Por favor, {body}!")
    ru = finish((o["v"] or v["ru"])[RU[who]], o["ru"], pf)
    answer = keys_of(body.split() + (["por", "favor"] if pf else []))
    extra = [x for x in verb_traps(v, who, rng) if x not in answer]
    tr = [x for x in o["tr"] if x not in answer and x not in extra]
    if tr and len(extra) < 4:
        extra.append(rng.choice(tr))
    return P(ru, es, extra, who=who, verb=v["es"], topics=topics_for(v, who, o["t"]),
             hint=PERSONS[who].get("hint"), alt=alts)


def pron_command(inf: str, pron: str, ru_pair: str, o: dict, who: str, rng: random.Random) -> dict:
    v = VERB[inf]
    base = v["imp"][I[who]]
    form = attach(base, pron)
    tail_es = o["es"]
    comma = tail_es.startswith(",")
    body = form + tail_es if comma else f"{form} {tail_es}".strip()
    pf = o["pf"] == "force" or (o["pf"] is True and tail_es and not comma and len(body.split()) <= 6
                                and rng.random() < PF_PROB[who])
    es = f"¡{cap(body)}{', por favor' if pf else ''}!"
    alts = [f"¡Por favor, {body}!"] if pf else []
    ru_v = (o["v"] or tuple(ru_pair.split("/")))[RU[who]]
    ru = finish(ru_v, o["ru"], pf, comma_obj=comma)
    answer = keys_of(body.replace(",", " ").split() + (["por", "favor"] if pf else []))
    other = OTHER[who]
    c = [attach(v["imp"][I[other]], pron)]
    if who == "vosotros":
        c.append(base)  # «dejad» + «me» отдельно
    elif plain(form) != form:
        c.append(plain(form))  # без знака: «escuchame»
    else:
        c.append(v["pres"][PRES[who]])  # «dice»
    c.append(PRON_WORD[pron])
    extra = [x for x in uniq(c) if x not in answer]
    tr = [x for x in o["tr"] if x not in answer and x not in extra]
    if tr and len(extra) < 4:
        extra.append(rng.choice(tr))
    return P(ru, es, extra, who=who, verb=inf, topics=["pron"] + topics_for(v, who, o["t"]),
             hint=PERSONS[who].get("hint"), alt=alts)


def ser_phrases(rng: random.Random) -> list[dict]:
    v = VERB_SER
    out = []
    for es_forms, ru_forms, usted_ru in SER:
        m, f, mp, fp = es_forms.split()
        rm, rf, rp = ru_forms.split()
        cases = [("tú", m, rm, f), ("tú", f, rf, m)]
        if usted_ru:
            cases.append(("usted", m, usted_ru, None))
        cases += [("vosotros", mp, rp, m), ("vosotras", fp, rp, f), ("ustedes", mp, rp, m)]
        seen = set()
        for who, adj, ru_adj, wrong_adj in cases:
            form_who = "vosotros" if who == "vosotras" else who
            es = f"¡{cap(v['imp'][I[form_who]])} {adj}!"
            if es in seen:
                continue
            seen.add(es)
            ru = cap(("будь" if who == "tú" else "будьте") + " " + ru_adj) + "!"
            extra = [x for x in verb_traps(v, form_who, rng) if x not in (adj,)]
            if wrong_adj and wrong_adj != adj:
                extra = extra[:2] + [wrong_adj]
            out.append(P(ru, es, uniq(extra), who=who, verb="ser", topics=["irr"], hint=PERSONS[who].get("hint")))
    return out


VERB_SER = V("ser", "irr", "будь/будьте", [], imp="sé sea sed sean", pres="soy eres es somos sois son")


def favor_phrases(rng: random.Random) -> list[dict]:
    hacer = VERB["hacer"]
    out = []
    for inf_obj, ru in FAVOR:
        inf = inf_obj.split()[0]
        conj = VERB[inf]["imp"]
        ru_pair = ru.split("/")
        for who in CMD:
            form = hacer["imp"][I[who]]
            es = f"¡{cap(form)} el favor de {inf_obj}!"
            ru_text = ("Сделай одолжение, " if who == "tú" else "Сделайте одолжение, ") + ru_pair[RU[who]] + "!"
            answer = keys_of(es.strip("¡!").split())
            c = [hacer["imp"][I[OTHER[who]]], conj[I[who]], rng.choice(["un", "a"])]
            if who == "usted" and rng.random() < 0.5:
                c.append("hace")
            extra = [x for x in uniq(c) if x not in answer]
            out.append(P(ru_text, es, extra, who=who, verb="hacer", topics=["irr", "expr"],
                         hint=PERSONS[who].get("hint")))
    return out


def build() -> list[dict]:
    rng = random.Random(1515)
    out = []
    for v in VERBS:
        for o in v["objs"]:
            for who in o["who"]:
                out.append(command(v, who, o, rng))
    for inf, pron, ru_pair, objs in PRON:
        for o in objs:
            for who in o["who"]:
                out.append(pron_command(inf, pron, ru_pair, o, who, rng))
    out += ser_phrases(rng)
    out += favor_phrases(rng)
    return out


if __name__ == "__main__":
    save(15, build())
