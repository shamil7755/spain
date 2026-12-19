"""Урок 11: me gusta — «(a + кто) + (no) + me/te/le… + глагол + что» по всем лицам и видам.

Строит поле more урока 11 (100 основных фраз лежат в phrases, их не трогаем):
  - gustar сейчас: Me gusta el café. / Me gustan las verduras. / Me gusta bailar.
  - encantar (Я обожаю…), interesar (Меня интересует…), apetecer (Мне хочется…),
    molestar (Мне мешает…), doler (У меня болит / болят…);
  - прошедшее: gustó / gustaron (понравился, -лась, -лось, -лись), encantó (очень понравился),
    dolió / dolieron (Вчера у меня болела…);
  - уточнение: A mí me gusta… (А мне нравится…), A José le…, A mi madre le…, Al vecino le…;
  - короткие ответы: A mí también. / A mí tampoco. / A mí no. / ¿Y a usted?;
  - вопросы: ¿Qué te gusta? ¿Dónde te duele? ¿Por qué no te gusta…? ¿A quién le gusta…?;
  - без «что»: Me gusta. / No me apetece. / ¿Te duele?

who — тот, КОМУ нравится (как в основных фразах). Ловушки: gusta/gustan, «yo gusto», не то
местоимение (le/les, me/mi, te/tú), лишнее yo, не тот артикль, mi вместо артикля при doler.

    python -I -X utf8 tools/practice_gen/lesson_11.py
"""
from __future__ import annotations

import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import LESSONS, PERSONS, WHO, P, cap, present, save, uniq  # noqa: E402

LESSON = 11
SEED = 20261111

# ---------- Глаголы урока: испанские формы ----------
# sg / pl — что нравится одно или много; psg / ppl — то же в прошедшем;
# agr — неверно «согласовали с тем, кому» (yo gusto, tú gustas…): ловушка.
V = {
    "gustar": dict(sg="gusta", pl="gustan", psg="gustó", ppl="gustaron",
                   agr=["gusto", "gustas", "gusta", "gustamos", "gustáis", "gustan"],
                   pagr=["gusté", "gustaste", "gustó", "gustamos", "gustasteis", "gustaron"]),
    "encantar": dict(sg="encanta", pl="encantan", psg="encantó", ppl="encantaron",
                     agr=["encanto", "encantas", "encanta", "encantamos", "encantáis", "encantan"],
                     pagr=["encanté", "encantaste", "encantó", "encantamos", "encantasteis", "encantaron"]),
    "interesar": dict(sg="interesa", pl="interesan",
                      agr=["intereso", "interesas", "interesa", "interesamos", "interesáis", "interesan"]),
    "apetecer": dict(sg="apetece", pl="apetecen",
                     agr=["apetezco", "apeteces", "apetece", "apetecemos", "apetecéis", "apetecen"]),
    "molestar": dict(sg="molesta", pl="molestan",
                     agr=["molesto", "molestas", "molesta", "molestamos", "molestáis", "molestan"]),
    # dole / dolen — забыли o → ue.
    "doler": dict(sg="duele", pl="duelen", psg="dolió", ppl="dolieron",
                  agr=["duelo", "dueles", "duele", "dolemos", "doléis", "duelen"], stem=["dole", "dolen"]),
}
OTHER_VERBS = ("encantar", "interesar", "apetecer", "molestar")

# Формы глаголов после «нравится»: для ловушки «Me gusta bailo».
IRREG = {
    "dormir": ["duermo", "duermes", "duerme", "dormimos", "dormís", "duermen"],
    "volar": ["vuelo", "vuelas", "vuela", "volamos", "voláis", "vuelan"],
    "jugar": ["juego", "juegas", "juega", "jugamos", "jugáis", "juegan"],
    "ver": ["veo", "ves", "ve", "vemos", "veis", "ven"],
    "ir": ["voy", "vas", "va", "vamos", "vais", "van"],
    "hacer": ["hago", "haces", "hace", "hacemos", "hacéis", "hacen"],
    "dar": ["doy", "das", "da", "damos", "dais", "dan"],
    "estar": ["estoy", "estás", "está", "estamos", "estáis", "están"],
    "volver": ["vuelvo", "vuelves", "vuelve", "volvemos", "volvéis", "vuelven"],
}


def forms_of(inf: str) -> list[str]:
    return IRREG.get(inf) or present(inf)


def vform(verb: str, tense: str, num: str) -> str:
    v = V[verb]
    if tense == "past":
        return v["psg"] if num == "sg" else v["ppl"]
    return v["sg"] if num == "sg" else v["pl"]


# ---------- Русские формы ----------
RU_PAST = {"m": "понравился", "f": "понравилась", "n": "понравилось", "pl": "понравились"}
RU_HURT_PAST = {"m": "болел", "f": "болела", "n": "болело", "pl": "болели"}
OBOZHAT = ["обожаю", "обожаешь", "обожает", "обожаем", "обожаете", "обожают"]
TIME_RU = {"ayer": "Вчера", "anteayer": "Позавчера"}

# ---------- Кому ----------
# Местоимение «кому» и по-русски: кому, у кого, кого, кто; после a — mí, ti, él…
EXP = {
    "yo": ("me", "мне", "у меня", "меня", "я", "mí"),
    "tú": ("te", "тебе", "у тебя", "тебя", "ты", "ti"),
    "él": ("le", "ему", "у него", "его", "он", "él"),
    "ella": ("le", "ей", "у неё", "её", "она", "ella"),
    "usted": ("le", "Вам", "у Вас", "Вас", "Вы", "usted"),
    "nosotros": ("nos", "нам", "у нас", "нас", "мы", "nosotros"),
    "nosotras": ("nos", "нам", "у нас", "нас", "мы", "nosotras"),
    "vosotros": ("os", "вам", "у вас", "вас", "вы", "vosotros"),
    "vosotras": ("os", "вам", "у вас", "вас", "вы", "vosotras"),
    "ellos": ("les", "им", "у них", "их", "они", "ellos"),
    "ellas": ("les", "им", "у них", "их", "они", "ellas"),
    "ustedes": ("les", "Вам", "у Вас", "Вас", "Вы", "ustedes"),
}
POLITE_VOS = {"usted", "ustedes", "vosotros", "vosotras"}

# Чужое «кому» (первое — самая частая путаница).
PRON_TRAP = {
    "yo": ["te", "mi", "le"],
    "tú": ["le", "ti", "me"],
    "él": ["les", "te"],
    "ella": ["les", "la", "te"],
    "usted": ["te", "os", "les"],
    "nosotros": ["os", "les"],
    "nosotras": ["os", "les"],
    "vosotros": ["les", "nos", "te"],
    "vosotras": ["les", "nos", "te"],
    "ellos": ["le", "los", "os"],
    "ellas": ["le", "las", "os"],
    "ustedes": ["os", "le", "te"],
}
# После a: a mi вместо a mí, a tú вместо a ti, чужое лицо. Другой род — только если по-русски видно
# (к «нам» не даём nosotras: «нам» может сказать и женщина).
A_TRAP = {
    "yo": ["mi", "yo"],
    "tú": ["tú", "mí"],
    "él": ["ella", "les"],
    "ella": ["él", "la", "les"],
    "usted": ["ti", "te", "os"],
    "nosotros": ["os", "vosotros"],
    "nosotras": ["nosotros", "os"],
    "vosotros": ["les", "nosotros"],
    "vosotras": ["vosotros", "les"],
    "ellos": ["le", "los"],
    "ellas": ["ellos", "le", "las"],
    "ustedes": ["os", "le", "vosotros"],
}

# Притяжательные (ловушка при doler: «Me duele mi cabeza»): номер формы → м. ед., ж. ед., м. мн., ж. мн.
POSS = {
    0: ("mi", "mi", "mis", "mis"), 1: ("tu", "tu", "tus", "tus"), 2: ("su", "su", "sus", "sus"),
    3: ("nuestro", "nuestra", "nuestros", "nuestras"), 4: ("vuestro", "vuestra", "vuestros", "vuestras"),
    5: ("su", "su", "sus", "sus"),
}
ART_SWAP = {"el": ["la", "los"], "la": ["el", "las"], "los": ["las", "el"], "las": ["los", "la"],
            "un": ["una"], "una": ["un"]}


def table(text: str, ncols: int) -> list[list[str]]:
    rows = []
    for line in text.strip("\n").splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        cells = [c.strip() for c in s.split("|")]
        cells += [""] * (ncols - len(cells))
        rows.append(cells[:ncols])
    return rows


# ---------- Что нравится ----------
# es | по-русски (что?) | после «обожаю» | русский род: m f n pl | где годится:
#   g — нравится сейчас, p — понравился (gustó), x — очень понравился (encantó), e — обожаю (encantar),
#   i — интересует, m — мешает; N — только «не нравится», A — не для детей.
# Испанское число — по артиклю (los/las — много); русское — по роду (pl — много).
# Где не совпадает (las matemáticas — «математика», el dinero — «деньги»), это ловушка темы gusta.
NOUNS = """
el café         | кофе            | кофе            | m  | g p x e
la música       | музыка          | музыку          | f  | g p x e i m
el pescado      | рыба            | рыбу            | f  | g p e
la carne        | мясо            | мясо            | n  | g p e
el deporte      | спорт           | спорт           | m  | g e i
el fútbol       | футбол          | футбол          | m  | g e i
el jazz         | джаз            | джаз            | m  | g p e i
la salsa        | сальса          | сальсу          | f  | g e i
el cine         | кино            | кино            | n  | g e i
el teatro       | театр           | театр           | m  | g p e i
la película     | фильм           | фильм           | m  | g p x i
la excursión    | экскурсия       | экскурсию       | f  | g p x i
el concierto    | концерт         | концерт         | m  | g p x i
la fiesta       | вечеринка       | вечеринку       | f  | g p x m
el regalo       | подарок         | подарок         | m  | g p x
la cerveza      | пиво            | пиво            | n  | g p e A
el vino         | вино            | вино            | n  | g p x e A
la leche        | молоко          | молоко          | n  | g
el queso        | сыр             | сыр             | m  | g p e
el pan          | хлеб            | хлеб            | m  | g p
la física       | физика          | физику          | f  | g e i
la química      | химия           | химию           | f  | g e i
la biología     | биология        | биологию        | f  | g e i
el español      | испанский       | испанский       | m  | g e i
el inglés       | английский      | английский      | m  | g i
la casa         | дом             | дом             | m  | g p i
el piso         | квартира        | квартиру        | f  | g p i
el barrio       | район           | район           | m  | g p
la ciudad       | город           | город           | m  | g p
el parque       | парк            | парк            | m  | g p
el coche        | машина          | машину          | f  | g i
el perro        | собака          | собаку          | f  | g m
la novela       | роман           | роман           | m  | g p x
el libro        | книга           | книгу           | f  | g p x
el poema        | стихотворение   | стихотворение   | n  | g p
el invierno     | зима            | зиму            | f  | g e
el verano       | лето            | лето            | n  | g e
la primavera    | весна           | весну           | f  | g e
el otoño        | осень           | осень           | f  | g e
el hotel        | отель           | отель           | m  | g p
el restaurante  | ресторан        | ресторан        | m  | g p
el museo        | музей           | музей           | m  | g p i
la habitación   | комната         | комнату         | f  | g p
el bolso        | сумка           | сумку           | f  | g p
el anillo       | кольцо          | кольцо          | n  | g p
la pulsera      | браслет         | браслет         | m  | g p
Madrid          | Мадрид          | Мадрид          | m  | g p x e
Barcelona       | Барселона       | Барселону       | f  | g p x e
Sevilla         | Севилья         | Севилью         | f  | g p x e
España          | Испания         | Испанию         | f  | g p x e
el dinero       | деньги          | деньги          | pl | g i
la gente        | люди            | людей           | pl | g p
el ruido        | шум             | шум             | m  | m
la televisión   | телевизор       | телевизор       | m  | m
la radio        | радио           | радио           | n  | m
el vecino       | сосед           | соседа          | m  | m
el problema     | проблема        | проблему        | f  | i
la situación    | ситуация        | ситуацию        | f  | i
la verdad       | правда          | правду          | f  | i
las verduras    | овощи           | овощи           | pl | g p e
los pasteles    | пирожные        | пирожные        | pl | g p x e
las películas   | фильмы          | фильмы          | pl | g p e i
los conciertos  | концерты        | концерты        | pl | g p e i
las fiestas     | вечеринки       | вечеринки       | pl | g e
los regalos     | подарки         | подарки         | pl | g p x e
las novelas     | романы          | романы          | pl | g p e i
los libros      | книги           | книги           | pl | g p e i
los poemas      | стихи           | стихи           | pl | g p e
los coches      | машины          | машины          | pl | g e i m
los perros      | собаки          | собак           | pl | g e m
los niños       | дети            | детей           | pl | g e m
las excursiones | экскурсии       | экскурсии       | pl | g p e i
los museos      | музеи           | музеи           | pl | g e i
los domingos    | воскресенья     | воскресенья     | pl | g e
los vecinos     | соседи          | соседей         | pl | g m
los pendientes  | серьги          | серьги          | pl | g p
las noticias    | новости         | новости         | pl | i
las matemáticas | математика      | математику      | f  | g e i
los lunes       | понедельники    | понедельники    | pl | g N
los deberes     | домашняя работа | домашнюю работу | f  | g N
"""

# Что делать: es | по-русски (нравится / обожаю …) | где годится (как у NOUNS).
INFS = """
bailar               | танцевать            | g e p x
cantar               | петь                 | g e p
viajar               | путешествовать       | g e p x
pasear               | гулять               | g e p
leer                 | читать               | g e
escribir             | писать               | g
trabajar             | работать             | g
estudiar             | учиться              | g e
descansar            | отдыхать             | g e
dormir               | спать                | g e
correr               | бегать               | g e p
volar                | летать               | g e p
ayudar               | помогать             | g
esperar              | ждать                | g N
jugar al fútbol      | играть в футбол      | g e p x
tocar la guitarra    | играть на гитаре     | g e p
escuchar música      | слушать музыку       | g e
escuchar jazz        | слушать джаз         | g e
ver películas        | смотреть фильмы      | g e
ir al cine           | ходить в кино        | g e
ir al teatro         | ходить в театр       | g e
hacer deporte        | заниматься спортом   | g e
hablar español       | говорить по-испански | g e p
leer novelas         | читать романы        | g e
escribir cartas      | писать письма        | g
escribir poemas      | писать стихи         | g e
dar regalos          | дарить подарки       | g e
recibir regalos      | получать подарки     | g e
comprar regalos      | покупать подарки     | g
bailar salsa         | танцевать сальсу     | g e p x
estar en casa        | быть дома            | g e
vivir en Madrid      | жить в Мадриде       | g p x
vivir aquí           | жить здесь           | g p
trabajar aquí        | работать здесь       | g p
estudiar matemáticas | изучать математику   | g
"""

# Чего хочется (apetecer): es | «хочется …» | «не хочется …» | P — только «хочется», A — не для детей.
APETECE = """
un café           | кофе               | кофе               |
una cerveza       | пива               | пива               | A
un vino           | вина               | вина               | A
un café con leche | кофе с молоком     | кофе с молоком     |
una taza de café  | чашку кофе         |                    | P
un vaso de agua   | стакан воды        |                    | P
un vaso de leche  | стакан молока      |                    | P
un pastel         | пирожного          | пирожного          |
pasear            | погулять           | гулять             |
bailar            | потанцевать        | танцевать          |
cantar            | петь               | петь               |
descansar         | отдохнуть          | отдыхать           |
dormir            | спать              | спать              |
comer             | есть               | есть               |
trabajar          | работать           | работать           |
estudiar          | учиться            | учиться            |
leer              | почитать           | читать             |
viajar            | путешествовать     | путешествовать     |
correr            | побегать           | бегать             |
hablar            | поговорить         | говорить           |
ir al cine        | пойти в кино       | идти в кино        |
ir al teatro      | пойти в театр      | идти в театр       |
escuchar música   | послушать музыку   | слушать музыку     |
ver una película  | посмотреть фильм   | смотреть фильм     |
jugar al fútbol   | поиграть в футбол  | играть в футбол    |
tocar la guitarra | поиграть на гитаре | играть на гитаре   |
volver a casa     | вернуться домой    | возвращаться домой |
bailar salsa      | потанцевать сальсу | танцевать сальсу   |
"""

# Что болит: es | по-русски | род (для «болел, болела, болело, болели»).
PARTS = """
la cabeza    | голова | f
la garganta  | горло  | n
la espalda   | спина  | f
el estómago  | живот  | m
la pierna    | нога   | f
las piernas  | ноги   | pl
la rodilla   | колено | n
las rodillas | колени | pl
las muelas   | зубы   | pl
la mano      | рука   | f
las manos    | руки   | pl
"""

# Кому — по имени или словом: es (после a) | кто | кому | у кого | кого | who | где:
#   s — в утверждениях, q — в вопросах, c — ребёнок (без пива и вина).
PEOPLE = """
José            | Хосе            | Хосе             | Хосе             | Хосе             | él    | s q
María           | Мария           | Марии            | Марии            | Марию            | ella  | s q
Pedro           | Педро           | Педро            | Педро            | Педро            | él    | s q
Ana             | Анна            | Анне             | Анны             | Анну             | ella  | s q
Carlos          | Карлос          | Карлосу          | Карлоса          | Карлоса          | él    | s q
Juan            | Хуан            | Хуану            | Хуана            | Хуана            | él    | s q
Marta           | Марта           | Марте            | Марты            | Марту            | ella  | s q
Laura           | Лаура           | Лауре            | Лауры            | Лауру            | ella  | s q
Luis            | Луис            | Луису            | Луиса            | Луиса            | él    | s q
Pablo           | Пабло           | Пабло            | Пабло            | Пабло            | él    | s q
mi madre        | моя мама        | моей маме        | моей мамы        | мою маму         | ella  | s
mi padre        | мой папа        | моему папе       | моего папы       | моего папу       | él    | s
mis padres      | мои родители    | моим родителям   | моих родителей   | моих родителей   | ellos | s
mi hermana      | моя сестра      | моей сестре      | моей сестры      | мою сестру       | ella  | s
mi amigo        | мой друг        | моему другу      | моего друга      | моего друга      | él    | s
mi amiga        | моя подруга     | моей подруге     | моей подруги     | мою подругу      | ella  | s
mis amigos      | мои друзья      | моим друзьям     | моих друзей      | моих друзей      | ellos | s
mis amigas      | мои подруги     | моим подругам    | моих подруг      | моих подруг      | ellas | s
tu madre        | твоя мама       | твоей маме       | твоей мамы       | твою маму        | ella  | q
tu padre        | твой папа       | твоему папе      | твоего папы      | твоего папу      | él    | q
tus padres      | твои родители   | твоим родителям  | твоих родителей  | твоих родителей  | ellos | q
tu hermana      | твоя сестра     | твоей сестре     | твоей сестры     | твою сестру      | ella  | q
tus amigos      | твои друзья     | твоим друзьям    | твоих друзей     | твоих друзей     | ellos | q
el niño         | ребёнок         | ребёнку          | ребёнка          | ребёнка          | él    | s q c
los niños       | дети            | детям            | детей            | детей            | ellos | s q c
el vecino       | сосед           | соседу           | соседа           | соседа           | él    | s q
los vecinos     | соседи          | соседям          | соседей          | соседей          | ellos | s q
nuestro vecino  | наш сосед       | нашему соседу    | нашего соседа    | нашего соседа    | él    | s
el profesor     | преподаватель   | преподавателю    | преподавателя    | преподавателя    | él    | s q
el médico       | врач            | врачу            | врача            | врача            | él    | s q
el director     | директор        | директору        | директора        | директора        | él    | s q
los estudiantes | студенты        | студентам        | студентов        | студентов        | ellos | s q
"""


class Obj:
    """Что нравится: существительное (с артиклем или имя), инфинитив или часть тела."""

    def __init__(self, es, ru, acc="", g="m", uses="", inf=False, neg_ru=""):
        self.es = es
        self.words = es.split()
        self.ru = ru
        self.acc = acc or ru
        self.neg_ru = neg_ru or ru
        self.g = g
        self.uses = set(uses.split())
        self.inf = inf
        first = self.words[0]
        self.art = first if first in ART_SWAP else None
        self.num = "pl" if self.art in ("los", "las") else "sg"
        self.mismatch = not inf and (self.num == "pl") != (g == "pl")
        self.proper = first[:1].isupper()

    def kind_ok(self, kind: str) -> bool:
        if "N" in self.uses and kind in ("yes", "q"):
            return False
        if "P" in self.uses and kind in ("no", "qno"):
            return False
        return True

    @property
    def head(self) -> str:
        return self.words[-1]


NOUN_OBJS = [Obj(es, ru, acc, g, uses) for es, ru, acc, g, uses in table(NOUNS, 5)]
INF_OBJS = [Obj(es, ru, ru, "n", uses, inf=True) for es, ru, uses in table(INFS, 3)]
APE_OBJS = [Obj(es, ru, ru, "n", flags, inf=es.split()[0] not in ("un", "una"), neg_ru=neg)
            for es, ru, neg, flags in table(APETECE, 4)]
PART_OBJS = [Obj(es, ru, ru, g) for es, ru, g in table(PARTS, 3)]
# Одна из пары — только у одного человека: «у нас болит нога» звучит как одна нога на всех.
PAIRED = {"la pierna", "la rodilla", "la mano"}
TODO = Obj("todo", "всё", "всё", "n")


def objs(use: str, infs: bool = True) -> list[Obj]:
    out = [o for o in NOUN_OBJS if use in o.uses]
    if infs:
        out += [o for o in INF_OBJS if use in o.uses]
    return out


class Exp:
    """Кому: местоимение (me, te…), «a mí / a ti…» для уточнения или «a José / al vecino»."""

    def __init__(self, who, pron, dat, gen, acc, nom, ru_form, a_words=(), lead="", hint=None,
                 a_traps=(), people=False, child=False, es=""):
        self.who, self.pron = who, pron
        self.dat, self.gen, self.acc, self.nom = dat, gen, acc, nom
        self.ru_form = ru_form
        self.a_words = list(a_words)
        self.lead = lead
        self.hint = hint
        self.a_traps = list(a_traps)
        self.people = people
        self.child = child
        self.es = es

    @property
    def form(self) -> int:
        return PERSONS[self.who]["form"] if self.who else 2  # «a quién» — как él


def plain(who: str) -> Exp:
    pr, dat, gen, acc, nom, _ = EXP[who]
    p = PERSONS[who]
    return Exp(who, pr, dat, gen, acc, nom, p["ru_form"], hint=p.get("hint"))


def contrast(who: str) -> Exp:
    """«А мне нравится…» — A mí me gusta…"""
    pr, dat, gen, acc, nom, a = EXP[who]
    p = PERSONS[who]
    return Exp(who, pr, dat, gen, acc, nom, p["ru_form"], ["a", a], "А ", p.get("hint"), A_TRAP[who])


def people_traps(es: str, who: str, pron: str) -> list[str]:
    other = "les" if pron == "le" else "le"
    first = es.split()[0]
    t = [other]
    t += {"mi": ["mí", "mis"], "mis": ["mi"], "tu": ["tú", "tus"], "tus": ["tu"], "el": ["a"],
          "los": ["al"], "nuestro": ["nuestra"]}.get(first, ["al"])
    if who == "ella":
        t.append("la")
    if who == "ellas":
        t.append("las")
    return t


def person(row) -> Exp:
    es, nom, dat, gen, acc, who, where = row
    words = es.split()
    a_words = ["al"] + words[1:] if words[0] == "el" else ["a"] + words
    pron = "les" if who in ("ellos", "ellas") else "le"
    ru_form = 5 if pron == "les" else 2
    e = Exp(who, pron, dat, "у " + gen, acc, nom, ru_form, a_words, "", None,
            people_traps(es, who, pron), people=True, child="c" in where.split(), es=es)
    e.where = set(where.split())
    return e


PEOPLE_EXPS = [person(r) for r in table(PEOPLE, 7)]

# ---------- Сборка фразы ----------
CORE = json.loads((LESSONS / f"lesson-{LESSON:02d}" / "practice.json").read_text(encoding="utf-8"))["phrases"]
CORE_PROMPTS = {(p["ru"].strip(), (p.get("hint") or "").strip()): p["es"] for p in CORE}


def ru_text(verb: str, tense: str, e: Exp, obj: Obj | None, kind: str, time: str | None = None) -> str:
    neg = kind in ("no", "qno")
    q = kind in ("q", "qno")
    ne = "не " if neg else ""
    g = obj.g if obj is not None and not obj.inf else "n"
    pl = obj is not None and not obj.inf and obj.g == "pl"
    tail = ""
    if obj is not None:
        tail = obj.ru
        if verb == "encantar" and tense == "pres":
            tail = obj.acc
        # «Мне не хочется гулять», но «Тебе не хочется погулять?»; «не хочется пирожного».
        if verb == "apetecer" and (kind == "no" or (kind == "qno" and not obj.inf)):
            tail = obj.neg_ru
    if verb == "gustar":
        head = f"{e.dat} {ne}{RU_PAST[g] if tense == 'past' else ('нравятся' if pl else 'нравится')}"
    elif verb == "encantar":
        head = f"{e.dat} {ne}очень {RU_PAST[g]}" if tense == "past" else f"{e.nom} {ne}{OBOZHAT[e.ru_form]}"
    elif verb == "interesar":
        head = f"{e.dat} {ne}интересно" if obj is None else f"{e.acc} {ne}{'интересуют' if pl else 'интересует'}"
    elif verb == "apetecer":
        head = f"{e.dat} {ne}хочется"
    elif verb == "molestar":
        head = f"{e.dat} {ne}{'мешают' if pl else 'мешает'}"
    else:  # doler
        hurt = RU_HURT_PAST[g] if tense == "past" else ("болят" if pl else "болит")
        if obj is TODO:
            head, tail = f"{e.gen} {ne}всё {hurt}", ""
        else:
            head = f"{e.gen} {ne}{hurt}"
    s = head + (" " + tail if tail else "")
    if time:
        s = TIME_RU[time] + " " + s
    return cap(e.lead + s) + ("?" if q else ".")


def es_words(verb: str, tense: str, e: Exp, obj: Obj | None, kind: str, time: str | None = None) -> list[str]:
    num = obj.num if obj is not None else "sg"
    w = [time] if time else []
    w += e.a_words
    if kind in ("no", "qno"):
        w.append("no")
    w += [e.pron, vform(verb, tense, num)]
    if obj is not None:
        w += obj.words
    return w


def sentence(words: list[str], q: bool) -> str:
    body = cap(" ".join(words))
    return f"¿{body}?" if q else f"{body}."


def poss_traps(obj: Obj | None, form: int) -> list[str]:
    if obj is None or obj.art is None:
        return []
    fem = obj.art in ("la", "las")
    pl = obj.num == "pl"
    return [POSS[form][(2 if pl else 0) + (1 if fem else 0)]]


def art_traps(obj: Obj | None) -> list[str]:
    if obj is None or obj.inf or obj.art is None:
        return []
    if obj.es == "los lunes":  # lunes не меняется: «el lunes» — тоже слово
        return ["las"]
    return list(ART_SWAP[obj.art])


def pick_traps(rng: random.Random, words: list[str], must: list[list[str]], opt: list[str], n: int | None = None) -> list[str]:
    """Сначала по одной из каждой группы must, потом случайные из opt; всего 3 (у коротких — 4)."""
    keys = {w.lower() for w in words}
    extra: list[str] = []

    def ok(t: str) -> bool:
        return bool(t) and t.lower() not in keys and t not in extra

    for group in must:
        for t in group:
            if ok(t):
                extra.append(t)
                break
    if n is None:
        n = 4 if len(words) <= 3 else 3
    n = min(n, 12 - len(words))
    pool = [t for t in uniq(opt) if ok(t)]
    rng.shuffle(pool)
    for t in pool:
        if len(extra) >= n:
            break
        if ok(t):
            extra.append(t)
    return extra


def traps(rng: random.Random, verb: str, tense: str, e: Exp, obj: Obj | None, kind: str, words: list[str]) -> list[str]:
    num = obj.num if obj is not None else "sg"
    other = vform(verb, tense, "pl" if num == "sg" else "sg")
    f = e.form
    pron_t = [("les" if e.pron == "le" else "le")] if e.people else list(PRON_TRAP[e.who])
    subj_t = [] if (e.people or e.a_words) else [e.who]
    agr = []
    if not e.people:
        if tense == "pres":
            agr = [V[verb]["agr"][f]]
        elif "pagr" in V[verb]:
            agr = [V[verb]["pagr"][f]]
    tense_t = [vform(verb, "pres", num)] if tense == "past" else []
    inf_t = [forms_of(obj.words[0])[f]] if obj is not None and obj.inf else []
    poss_t = poss_traps(obj, f) if verb == "doler" and obj is not TODO else []
    stem_t = [V["doler"]["stem"][0 if num == "sg" else 1]] if verb == "doler" and tense == "pres" else []
    art_t = art_traps(obj) if verb != "doler" else []
    if obj is TODO:
        art_t = ["todos"]

    if e.a_words:
        second = e.a_traps
    elif e.who in POLITE_VOS:
        second = pron_t
    elif verb == "doler" and tense == "pres":
        second = rng.choice([poss_t or stem_t, stem_t])
    elif tense == "past":
        second = rng.choice([tense_t, agr or tense_t])
    elif verb == "gustar":
        second = rng.choice([pron_t, subj_t or pron_t])
    else:
        second = rng.choice([agr or pron_t, subj_t or pron_t, pron_t])
    must = [[other], second]
    if inf_t and rng.random() < 0.5:
        must.append(inf_t)
    opt = pron_t[:2] + subj_t + agr + tense_t + art_t[:1] + inf_t + poss_t + stem_t + e.a_traps
    if kind == "yes" and rng.random() < 0.2:
        opt.append("no")
    return pick_traps(rng, words, must, opt)


def topics_of(verb: str | None, tense: str, e: Exp | None, obj: Obj | None, neg: bool) -> list[str]:
    t = []
    a = bool(e and e.a_words)
    if e and e.who in POLITE_VOS:
        t.append("pron")
    if verb == "gustar" and tense == "pres" and not a and (obj is None or (not obj.inf and obj.num == "sg" and not obj.mismatch)):
        t.append("pron")
    if verb and verb != "doler" and tense == "pres" and obj is not None and (
            (not obj.inf and (obj.num == "pl" or obj.mismatch)) or (obj.inf and verb == "gustar")):
        t.append("gusta")
    if verb in OTHER_VERBS:
        t.append("verbs")
    if verb == "doler":
        t.append("doler")
    if a:
        t.append("a")
    if neg:
        t.append("neg")
    if tense == "past":
        t.append("past")
    return t


def stem(word: str) -> str:
    return word[:-1] if word.endswith("s") else word


def lower_ru(text: str, who: str | None) -> str:
    """Первая буква — маленькая (для «Почему …»), но вежливое «Вам», «Вас» — с большой."""
    return text if who in ("usted", "ustedes") and text.split()[0] in ("Вам", "Вас", "Вы") else text[:1].lower() + text[1:]


def phrase(rng: random.Random, verb: str, tense: str, e: Exp, obj: Obj | None, kind: str,
           time: str | None = None) -> dict | None:
    """Фраза «(a + кто) + (no) + me/te/le… + глагол + (что)»; None — если не годится."""
    if obj is not None and not obj.kind_ok(kind):
        return None
    if obj is not None and e.child and "A" in obj.uses:
        return None
    if obj is not None and e.people and stem(obj.head) in {stem(w) for w in e.es.split()}:
        return None  # «Al vecino le molestan los vecinos»
    if verb == "doler" and obj is not None and obj.es in PAIRED and e.form >= 3:
        return None  # «Nos duele la pierna» — только «nos duelen las piernas»
    words = es_words(verb, tense, e, obj, kind, time)
    if len(words) > 8:
        return None
    q = kind in ("q", "qno")
    es = sentence(words, q)
    alt = [sentence(words[1:] + [time], q)] if time else None
    ru = ru_text(verb, tense, e, obj, kind, time)
    return P(ru, es, traps(rng, verb, tense, e, obj, kind, words), who=e.who, verb=verb,
             topics=topics_of(verb, tense, e, obj, kind in ("no", "qno")), hint=e.hint, alt=alt)


def clashes(p: dict) -> bool:
    prompt = (p["ru"], p.get("hint") or "")
    return prompt in CORE_PROMPTS and CORE_PROMPTS[prompt] != p["es"]


# ---------- Кто и какой вид: по кругу, чтобы всех было поровну ----------
# (кому, вид); le и les — разные лица с одним испанским ответом: выбираем одно.
# «Тебе / вам …» — вопросом: «У тебя болит голова.», «Тебе понравилось.» звучат странно.
SHAPES_Q = [("yo", "yes"), ("yo", "no"), ("tú", "q"), ("tú", "qno"),
            ("le", "yes"), ("le", "no"), ("le", "q"), ("le", "qno"), ("nosotros", "yes"), ("nosotros", "no"),
            ("vosotros", "q"), ("vosotros", "qno"), ("les", "yes"), ("les", "no"), ("les", "q"), ("les", "qno")]
# «Тебе не нравится рыба.», «Тебя интересует спорт.», «Тебе мешает шум.» — можно и утверждением.
SHAPES = SHAPES_Q + [("tú", "yes"), ("tú", "no")]
# «Я обожаю…», «Мне очень понравился…» — без отрицания.
SHAPES_LOVE = [("yo", "yes"), ("tú", "q"), ("le", "yes"), ("le", "q"), ("nosotros", "yes"),
               ("vosotros", "q"), ("les", "yes"), ("les", "q")]
SHAPES_PAST_HURT = [("yo", "yes"), ("yo", "no"), ("tú", "q"), ("le", "yes"), ("le", "no"), ("le", "q"),
                    ("nosotros", "yes"), ("vosotros", "q"), ("les", "yes"), ("les", "q")]
WHO_OF = {("le", "yes"): ["él", "ella"], ("le", "no"): ["él", "ella"],
          ("le", "q"): ["él", "ella", "usted"], ("le", "qno"): ["él", "ella", "usted"],
          ("les", "yes"): ["ellos"], ("les", "no"): ["ellos"],
          ("les", "q"): ["ellos", "ustedes"], ("les", "qno"): ["ellos", "ustedes"]}
# «А мне нравится…» — все 12 лиц.
SHAPES_A = [("yo", "yes"), ("yo", "no"), ("tú", "q"), ("él", "yes"), ("él", "no"), ("él", "q"),
            ("ella", "yes"), ("ella", "no"), ("ella", "q"), ("usted", "q"), ("nosotros", "yes"),
            ("nosotros", "no"), ("nosotras", "yes"), ("nosotras", "no"), ("vosotros", "q"), ("vosotras", "q"),
            ("ellos", "yes"), ("ellos", "no"), ("ellas", "yes"), ("ellas", "no"), ("ustedes", "q")]


class Wheel:
    """Бесконечный круг: берёт по очереди подходящие элементы, чтобы все шли поровну."""

    def __init__(self, items, rng: random.Random):
        self.items = list(items)
        rng.shuffle(self.items)
        self.i = 0

    def take(self, n: int, valid=lambda x: True) -> list:
        out, tries = [], 0
        while len(out) < n and tries < len(self.items):
            x = self.items[self.i % len(self.items)]
            self.i += 1
            tries += 1
            if valid(x):
                out.append(x)
        return out


class Rotor:
    """Для le/les: кому из нескольких лиц отдать фразу — тоже по кругу."""

    def __init__(self, rng: random.Random):
        self.rng = rng
        self.state: dict = {}

    def order(self, key, options: list[str]) -> list[str]:
        lst = self.state.get(key)
        if not lst:
            lst = list(options)
            self.rng.shuffle(lst)
            self.state[key] = lst
        first = lst.pop()
        return [first] + [o for o in options if o != first]


def pron_block(rng, rot, verb, tense, items, n, shapes, times=None) -> list[dict]:
    """Все предметы × n сочетаний (кому, вид) — по кругу."""
    out = []
    wheel = Wheel(shapes, rng)
    for obj in items:
        def valid(s, obj=obj):
            return any(phrase(random.Random(0), verb, tense, plain(w), obj, s[1], times[0] if times else None)
                       for w in WHO_OF.get(s, [s[0]]))
        for pr, kind in wheel.take(n, valid):
            time = rng.choice(times) if times else None
            for who in rot.order((verb, tense, pr, kind), WHO_OF.get((pr, kind), [pr])):
                p = phrase(rng, verb, tense, plain(who), obj, kind, time)
                if p and not clashes(p):
                    out.append(p)
                    break
    return out


def a_block(rng, verb, tense, items, n, kinds, times=None) -> list[dict]:
    """«A José le gusta…», «A mi madre le duele…»: по n человек на каждый предмет."""
    out = []
    combos = [(e, k) for e in PEOPLE_EXPS for k in kinds if ("q" if k in ("q", "qno") else "s") in e.where]
    wheel = Wheel(combos, rng)
    for obj in items:
        def valid(c, obj=obj):
            e, k = c
            return phrase(random.Random(0), verb, tense, e, obj, k, "ayer" if times else None) is not None
        for e, kind in wheel.take(n, valid):
            p = phrase(rng, verb, tense, e, obj, kind, rng.choice(times) if times else None)
            if p:
                out.append(p)
    return out


def contrast_block(rng, verb, tense, items, n, shapes=SHAPES_A) -> list[dict]:
    """«А мне нравится…» — A mí me gusta…: по n лиц на каждый предмет."""
    out = []
    wheel = Wheel(shapes, rng)
    for obj in items:
        def valid(s, obj=obj):
            return phrase(random.Random(0), verb, tense, contrast(s[0]), obj, s[1]) is not None
        for who, kind in wheel.take(n, valid):
            p = phrase(rng, verb, tense, contrast(who), obj, kind)
            if p:
                out.append(p)
    return out


def some(items: list, rng: random.Random, share: float) -> list:
    """Детерминированная выборка доли предметов (для блоков, где всех много)."""
    k = max(1, round(len(items) * share))
    return rng.sample(items, k)


# ---------- Короткие ответы ----------
def short_replies(rng: random.Random) -> list[dict]:
    out = []
    q_who = {"tú", "usted", "vosotros", "vosotras", "ustedes"}  # им «тоже?» — вопросом
    for who in WHO:
        e = contrast(who)
        q = who in q_who
        aw = e.a_words
        dat = e.dat
        hint = e.hint
        base_traps = A_TRAP[who] + ([who] if who in ("yo", "tú") else [])
        # Мне тоже. / Тебе тоже?
        for word, ru_tail, other in (("también", "тоже", "tampoco"), ("tampoco", "тоже нет", "también")):
            words = aw + [word]
            ru = cap(f"{dat} {ru_tail}") + ("?" if q else ".")
            out.append(P(ru, sentence(words, q), pick_traps(rng, words, [base_traps], base_traps + [other, e.pron]),
                         who=who, topics=topics_of(None, "pres", e, None, False), hint=hint))
        # А мне нет. / А мне да. / А тебе нет?
        for word, ru_tail, other in (("no", "нет", "sí"), ("sí", "да", "no")):
            if q and word == "sí":
                continue
            words = aw + [word]
            ru = cap(f"А {dat} {ru_tail}") + ("?" if q else ".")
            out.append(P(ru, sentence(words, q), pick_traps(rng, words, [base_traps], base_traps + [other, e.pron]),
                         who=who, topics=topics_of(None, "pres", e, None, word == "no"), hint=hint))
        # А тебе? — ¿Y a ti?
        words = ["y"] + aw
        out.append(P(cap(f"А {dat}?"), sentence(words, True), pick_traps(rng, words, [base_traps], base_traps + [e.pron]),
                     who=who, topics=topics_of(None, "pres", e, None, False), hint=hint))
    # Люди: «Марии тоже.», «А твоей маме?»
    for e in PEOPLE_EXPS:
        if e.es in ("José", "Pedro", "Pablo"):  # «Хосе тоже» — не видно, что «Хосе» — кому
            continue
        if "s" in e.where:
            word, ru_tail = rng.choice([("también", "тоже"), ("tampoco", "тоже нет")])
            words = e.a_words + [word]
            out.append(P(cap(f"{e.dat} {ru_tail}."), sentence(words, False),
                         pick_traps(rng, words, [e.a_traps],
                                    e.a_traps + [e.pron, "también" if word == "tampoco" else "tampoco"]),
                         who=e.who, topics=["a"]))
        if "q" in e.where:
            words = ["y"] + e.a_words
            out.append(P(cap(f"А {e.dat}?"), sentence(words, True),
                         pick_traps(rng, words, [e.a_traps], e.a_traps + [e.pron]),
                         who=e.who, topics=["a"]))
    # С глаголом: «Мне тоже нравится.» — A mí también me gusta.
    verbs = [  # глагол, прошедшее?, «тоже …», «тоже не …»
        ("gustar", "pres", "нравится", "не нравится"),
        ("gustar", "past", "понравилось", "не понравилось"),
        ("apetecer", "pres", "хочется", "не хочется"),
        ("interesar", "pres", "интересно", "не интересно"),
        ("doler", "pres", "болит", "не болит"),
        ("molestar", "pres", "мешает", "не мешает"),
    ]
    wheel = Wheel(WHO, rng)
    for verb, tense, yes_ru, no_ru in verbs:
        for who in wheel.take(6):
            e = contrast(who)
            q = who in q_who
            for word, ru_v in (("también", yes_ru), ("tampoco", no_ru)):
                words = e.a_words + [word, e.pron, vform(verb, tense, "sg")]
                head = e.gen if verb == "doler" else e.dat
                ru = cap(f"{head} тоже {ru_v}") + ("?" if q else ".")
                alt = [sentence(e.a_words + [e.pron, vform(verb, tense, "sg"), "también"], q)] if word == "también" else None
                must = [e.a_traps, [vform(verb, tense, "pl")]]
                opt = e.a_traps + ["tampoco" if word == "también" else "también", "no"]
                if tense == "past":
                    opt.append(vform(verb, "pres", "sg"))
                out.append(P(ru, sentence(words, q), pick_traps(rng, words, must, opt), who=who, verb=verb,
                             topics=topics_of(verb, tense, e, None, False), hint=e.hint, alt=alt))
    return out


# ---------- Без «что»: Me gusta. / ¿Te duele? ----------
def bare(rng: random.Random, rot: Rotor) -> list[dict]:
    out = []
    plan = [  # глагол, время, сочетания (кому, вид)
        ("gustar", "pres", [("yo", "yes"), ("yo", "no"), ("tú", "q"), ("tú", "qno"), ("le", "yes"), ("le", "no"),
                            ("le", "q"), ("nosotros", "yes"), ("nosotros", "no"), ("vosotros", "q"), ("les", "yes"),
                            ("les", "no"), ("les", "q")]),
        ("gustar", "past", [("yo", "yes"), ("yo", "no"), ("tú", "q"), ("tú", "qno"), ("le", "yes"), ("le", "no"),
                            ("le", "q"), ("nosotros", "yes"), ("nosotros", "no"), ("vosotros", "q"), ("les", "yes"),
                            ("les", "q")]),
        ("encantar", "past", [("yo", "yes"), ("tú", "q"), ("le", "yes"), ("nosotros", "yes"), ("vosotros", "q"),
                              ("les", "yes"), ("les", "q")]),
        ("interesar", "pres", [("yo", "yes"), ("yo", "no"), ("tú", "q"), ("le", "no"), ("le", "q"), ("nosotros", "no"),
                               ("vosotros", "q"), ("les", "no"), ("les", "q")]),
        ("apetecer", "pres", [("yo", "no"), ("tú", "q"), ("tú", "qno"), ("le", "no"), ("le", "q"), ("nosotros", "no"),
                              ("vosotros", "q"), ("les", "no"), ("les", "q")]),
        ("molestar", "pres", [("yo", "no"), ("tú", "qno"), ("le", "no"), ("le", "qno"), ("nosotros", "no"),
                              ("vosotros", "qno"), ("les", "qno")]),
        ("doler", "pres", [("yo", "yes"), ("yo", "no"), ("tú", "q"), ("le", "yes"), ("le", "q"), ("nosotros", "no"),
                           ("vosotros", "q"), ("les", "yes"), ("les", "q")]),
    ]
    for verb, tense, shapes in plan:
        for pr, kind in shapes:
            for who in rot.order(("bare", verb, tense, pr, kind), WHO_OF.get((pr, kind), [pr])):
                p = phrase(rng, verb, tense, plain(who), None, kind)
                if p and not clashes(p):
                    out.append(p)
                    break
    # Мне совсем не нравится. — No me gusta nada.  У меня сильно болит. — Me duele mucho.
    for pr, kind in [("yo", "no"), ("tú", "qno"), ("le", "no"), ("nosotros", "no"), ("les", "no")]:
        who = rot.order(("nada", pr, kind), WHO_OF.get((pr, kind), [pr]))[0]
        e = plain(who)
        words = ["no", e.pron, "gusta", "nada"]
        ru = cap(f"{e.dat} совсем не нравится") + ("?" if kind == "qno" else ".")
        out.append(P(ru, sentence(words, kind == "qno"),
                     pick_traps(rng, words, [["gustan"], PRON_TRAP[who][:1] + [who]], [who, V["gustar"]["agr"][e.form]]),
                     who=who, verb="gustar", topics=topics_of("gustar", "pres", e, None, True), hint=e.hint))
    for pr, kind in [("yo", "yes"), ("tú", "q"), ("le", "yes"), ("le", "q"), ("les", "yes")]:
        who = rot.order(("mucho", pr, kind), WHO_OF.get((pr, kind), [pr]))[0]
        e = plain(who)
        words = [e.pron, "duele", "mucho"]
        ru = cap(f"{e.gen} сильно болит") + ("?" if kind == "q" else ".")
        out.append(P(ru, sentence(words, kind == "q"),
                     pick_traps(rng, words, [["duelen"], ["dole"]], PRON_TRAP[who][:2] + [who, "muy"]),
                     who=who, verb="doler", topics=topics_of("doler", "pres", e, None, False), hint=e.hint))
    out.append(P("Обожаю!", "¡Me encanta!", ["encanto", "yo", "encantan"], who="yo", verb="encantar",
                 topics=["verbs"]))
    return out


# ---------- Вопросы со словом ----------
def wh(rng: random.Random, rot: Rotor) -> list[dict]:
    out = []
    shapes = [("tú", "q"), ("le", "q"), ("vosotros", "q"), ("les", "q")]
    # глагол, время, начало (испанское), «что ещё в конце», русский шаблон, ловушка-слово, вид предмета для тем
    plan = [
        ("gustar", "pres", ["qué"], [], "Что {dat} нравится", ["quién", "cómo"], None),
        ("gustar", "pres", ["qué"], ["hacer"], "Что {dat} нравится делать", ["quién", "cómo"], "inf"),
        ("gustar", "past", ["qué"], [], "Что {dat} понравилось", ["quién", "cómo"], None),
        ("encantar", "pres", ["qué"], [], "Что {nom} {love}", ["quién", "cómo"], None),
        ("encantar", "pres", ["qué"], ["hacer"], "Что {nom} {love} делать", ["quién", "cómo"], "inf"),
        ("interesar", "pres", ["qué"], [], "Что {acc} интересует", ["quién", "cómo"], None),
        ("apetecer", "pres", ["qué"], [], "Чего {dat} хочется", ["quién", "cómo"], None),
        ("apetecer", "pres", ["qué"], ["hacer"], "Что {dat} хочется делать", ["quién", "cómo"], "inf"),
        ("molestar", "pres", ["qué"], [], "Что {dat} мешает", ["quién", "cómo"], None),
        ("doler", "pres", ["qué"], [], "Что {gen} болит", ["quién", "cómo"], None),
        ("doler", "pres", ["dónde"], [], "Где {gen} болит", ["cuándo", "cómo"], None),
        ("gustar", "pres", ["por", "qué", "no"], [], "Почему {dat} не нравится", ["porque"], None),
    ]
    hacer = Obj("hacer", "делать", inf=True)
    for verb, tense, lead, tail, ru_t, wh_t, objk in plan:
        for pr, kind in shapes:
            for who in rot.order(("wh", verb, tense, " ".join(lead + tail), pr), WHO_OF.get((pr, kind), [pr])):
                e = plain(who)
                words = lead + [e.pron, vform(verb, tense, "sg")] + tail
                ru = cap(ru_t.format(dat=e.dat, gen=e.gen, acc=e.acc, nom=e.nom, love=OBOZHAT[e.ru_form])) + "?"
                opt = PRON_TRAP[who][:2] + [who] + wh_t
                if tail:
                    opt.append(forms_of("hacer")[e.form])
                opt.append(V[verb]["agr"][e.form] if tense == "pres" else vform(verb, "pres", "sg"))
                p = P(ru, sentence(words, True),
                      pick_traps(rng, words, [wh_t, [vform(verb, tense, "pl")]], opt),
                      who=who, verb=verb, hint=e.hint,
                      topics=topics_of(verb, tense, e, hacer if objk else None, "no" in lead))
                if not clashes(p):
                    out.append(p)
                    break
    # ¿Por qué (no) te gusta el pescado? / ¿Por qué te duele la cabeza?
    wheel = Wheel([("tú", "q"), ("tú", "qno"), ("le", "q"), ("le", "qno"), ("vosotros", "qno"), ("les", "qno")], rng)
    for obj in some(objs("g"), rng, 0.35):
        for pr, kind in wheel.take(1, lambda s: obj.kind_ok(s[1])):
            who = rot.order(("porque", pr, kind), WHO_OF.get((pr, kind), [pr]))[0]
            base = phrase(rng, "gustar", "pres", plain(who), obj, kind)
            if not base or len(base["es"].split()) > 6:
                continue
            words = ["por", "qué"] + base["es"].strip("¿?").split()
            words[2] = words[2].lower()
            ru = "Почему " + lower_ru(base["ru"], who)
            out.append(P(ru, sentence(words, True), pick_traps(rng, words, [["porque"], base["extra"][:1]], base["extra"]),
                         who=who, verb="gustar", topics=base["topics"], hint=base.get("hint")))
    for obj in PART_OBJS:
        who = rot.order(("porque-duele",), ["yo", "tú", "él", "ella"])[0]
        e = plain(who)
        words = ["por", "qué", e.pron, vform("doler", "pres", obj.num)] + obj.words
        ru = "Почему " + lower_ru(ru_text("doler", "pres", e, obj, "q"), who)
        out.append(P(ru, sentence(words, True),
                     pick_traps(rng, words, [["porque"], [vform("doler", "pres", "pl" if obj.num == "sg" else "sg")]],
                                PRON_TRAP[who][:2] + [who] + poss_traps(obj, e.form)),
                     who=who, verb="doler", topics=topics_of("doler", "pres", e, obj, False), hint=e.hint))
    # ¿A quién le gusta el café? — Кому нравится кофе?
    quien = Exp(None, "le", "кому", "у кого", "кого", "кто", 2, ["a", "quién"], "", None, ["qué", "les"])
    plan_q = [("gustar", "pres", objs("g"), 0.3), ("gustar", "past", objs("p"), 0.2),
              ("encantar", "pres", objs("e"), 0.15), ("interesar", "pres", objs("i"), 0.3),
              ("apetecer", "pres", APE_OBJS, 0.3), ("molestar", "pres", objs("m"), 0.5),
              ("doler", "pres", PART_OBJS, 0.6)]
    for verb, tense, items, share in plan_q:
        for obj in some(items, rng, share):
            kind = "q" if rng.random() < 0.75 or not obj.kind_ok("qno") else "qno"
            if not obj.kind_ok(kind):
                continue
            words = es_words(verb, tense, quien, obj, kind)
            if len(words) > 8:
                continue
            ru = ru_text(verb, tense, quien, obj, kind)
            num = obj.num
            must = [["qué"], [vform(verb, tense, "pl" if num == "sg" else "sg")]]
            opt = ["les", "qué"] + art_traps(obj)[:1] + (poss_traps(obj, 2) if verb == "doler" else [])
            if tense == "past":
                opt.append(vform(verb, "pres", num))
            out.append(P(ru, sentence(words, True), pick_traps(rng, words, must, opt), verb=verb,
                         topics=topics_of(verb, tense, quien, obj, kind == "qno")))
    return out


# ---------- Всё вместе ----------
def build() -> list[dict]:
    rng = random.Random(SEED)
    rot = Rotor(rng)
    out: list[dict] = []
    sizes = Counter()

    def add(name: str, items: list[dict]) -> None:
        sizes[name] += len(items)
        out.extend(items)

    # кому + глагол + что (местоимением)
    add("gustar сейчас", pron_block(rng, rot, "gustar", "pres", objs("g", infs=False), 5, SHAPES))
    add("gustar + инфинитив", pron_block(rng, rot, "gustar", "pres", [o for o in INF_OBJS if "g" in o.uses], 5, SHAPES))
    add("encantar", pron_block(rng, rot, "encantar", "pres", objs("e"), 3, SHAPES_LOVE))
    add("interesar", pron_block(rng, rot, "interesar", "pres", objs("i"), 5, SHAPES))
    add("apetecer", pron_block(rng, rot, "apetecer", "pres", APE_OBJS, 5, SHAPES_Q))
    add("molestar", pron_block(rng, rot, "molestar", "pres", objs("m"), 9, SHAPES))
    add("doler", pron_block(rng, rot, "doler", "pres", PART_OBJS, 11, SHAPES_Q))
    add("doler", pron_block(rng, rot, "doler", "pres", [TODO], 6,
                            [s for s in SHAPES_LOVE if s[0] != "vosotros"]))
    add("gustó", pron_block(rng, rot, "gustar", "past", objs("p"), 4, SHAPES_Q))
    add("encantó", pron_block(rng, rot, "encantar", "past", objs("x"), 3, SHAPES_LOVE))
    add("dolió", pron_block(rng, rot, "doler", "past", PART_OBJS, 5, SHAPES_PAST_HURT, times=["ayer", "anteayer"]))

    # a José le…, a mi madre le…
    yes_no_q = ["yes", "no", "q", "qno"]
    add("a + человек", a_block(rng, "gustar", "pres", objs("g"), 1, yes_no_q))
    add("a + человек", a_block(rng, "encantar", "pres", some(objs("e"), rng, 0.6), 1, ["yes", "q"]))
    add("a + человек", a_block(rng, "interesar", "pres", objs("i"), 2, yes_no_q))
    add("a + человек", a_block(rng, "apetecer", "pres", APE_OBJS, 2, yes_no_q))
    add("a + человек", a_block(rng, "molestar", "pres", objs("m"), 4, yes_no_q))
    add("a + человек", a_block(rng, "doler", "pres", PART_OBJS, 5, yes_no_q))
    add("a + человек", a_block(rng, "doler", "pres", [TODO], 3, ["yes", "q"]))
    add("a + человек", a_block(rng, "gustar", "past", objs("p"), 1, yes_no_q))
    add("a + человек", a_block(rng, "encantar", "past", objs("x"), 1, ["yes", "q"]))
    add("a + человек", a_block(rng, "doler", "past", PART_OBJS, 2, ["yes", "no", "q"], times=["ayer", "anteayer"]))

    # А мне нравится… — A mí me gusta…
    add("a mí, a ti…", contrast_block(rng, "gustar", "pres", some(objs("g"), rng, 0.5), 1))
    add("a mí, a ti…", contrast_block(rng, "encantar", "pres", some(objs("e"), rng, 0.4), 1,
                                      [s for s in SHAPES_A if s[1] in ("yes", "q")]))
    add("a mí, a ti…", contrast_block(rng, "interesar", "pres", some(objs("i"), rng, 0.5), 1))
    add("a mí, a ti…", contrast_block(rng, "apetecer", "pres", some(APE_OBJS, rng, 0.5), 1))
    add("a mí, a ti…", contrast_block(rng, "molestar", "pres", objs("m"), 1))
    add("a mí, a ti…", contrast_block(rng, "doler", "pres", PART_OBJS, 2))
    add("a mí, a ti…", contrast_block(rng, "gustar", "past", some(objs("p"), rng, 0.4), 1))

    add("короткие ответы", short_replies(rng))
    add("без «что»", bare(rng, rot))
    add("вопросы со словом", wh(rng, rot))

    print("Конструкции:", dict(sizes))
    rng.shuffle(out)
    return out


if __name__ == "__main__":
    save(LESSON, build())
