"""Урок 12: прилагательные и сравнение — фразы практики сверх 100 основных (поле more).

Шаблоны по темам урока:
  agree  — что/кто + es/son + какое: La falda es corta. Yo soy alta. Ellas son inglesas.
  place  — прилагательное после слова: Es un traje elegante. Compro una camisa blanca.
           La camisa blanca es cara. En mi barrio hay un parque bonito. muy + прилагательное.
  colors — цвета и одежда; ¿De qué color es tu coche?
  comp   — más / menos … que: Esta falda es más bonita que aquella. Busco una falda más corta.
  tan    — tan … como: Ana es tan alta como Laura.
  irreg  — mejor, peor, mayor, menor: Mi hermano es mayor que yo.
  super  — el más … de: Es la falda más cara de la tienda. Ana es la mayor de sus hermanas.

У существительного — испанский род и число и русские формы (им., род., вин. падеж и род),
у прилагательного — 4 испанские формы, русские по роду и падежу, сравнительная степень (дороже)
и форма «подороже». Для каждого существительного свой список подходящих прилагательных.
Где русский не показывает род («Я выше тебя»), берём только прилагательные с одной формой
на оба рода (fuerte, inteligente) или mayor/menor.

    python -I -X utf8 tools/practice_gen/lesson_12.py
    python -I -X utf8 tools/check_lessons.py 12 --stats
"""
from __future__ import annotations

import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import LESSONS, PERSONS, TWIN, P, cap, confused_forms, present, pronoun_trap, save  # noqa: E402

LESSON = 12
GN_I = {"m": 0, "f": 1, "mp": 2, "fp": 3}
PL_OF = {"m": "mp", "f": "fp", "mp": "mp", "fp": "fp"}
SWAP_G = {"m": "f", "f": "m", "mp": "fp", "fp": "mp"}
MUCHO = {"m": "mucho", "f": "mucha", "mp": "muchos", "fp": "muchas"}
SER = ["soy", "eres", "es", "somos", "sois", "son"]


def is_pl(gn: str) -> bool:
    return gn in ("mp", "fp")


def ser3(gn: str) -> str:
    return "son" if is_pl(gn) else "es"


# ---------- Прилагательные ----------

def ru_adj(m: str) -> dict:
    """Русское прилагательное по форме «какой?»: белый, синий, большой, высокий."""
    stem, end = m[:-2], m[-2:]
    if end == "ий" and stem.endswith("н"):  # синий
        return dict(m=m, f=stem + "яя", n=stem + "ее", pl=stem + "ие", acc_f=stem + "юю", gen_m=stem + "его",
                    gen_f=stem + "ей", gen_pl=stem + "их", prep_m=stem + "ем", prep_f=stem + "ей")
    i = "и" if stem[-1] in "гкхжшщч" else "ы"
    return dict(m=m, f=stem + "ая", n=stem + "ое", pl=stem + i + "е", acc_f=stem + "ую", gen_m=stem + "ого",
                gen_f=stem + "ой", gen_pl=stem + i + "х", prep_m=stem + "ом", prep_f=stem + "ой")


class Adj:
    def __init__(self, line: str):
        parts = [x.strip() for x in line.split("|")]
        self.es = parts[0].split()
        self.key = self.es[0]
        self.ru = ru_adj(parts[1])
        self.comp = parts[2] if len(parts) > 2 and parts[2] != "-" else None
        self.po = parts[3] if len(parts) > 3 and parts[3] != "-" else None
        flags = parts[4].split() if len(parts) > 4 else []
        self.less = "less" in flags
        self.color = "color" in flags

    def f(self, gn: str) -> str:
        return self.es[GN_I[gn]]

    def wrong(self, gn: str, no_fem: bool = False) -> list[str]:
        """Другие формы: сначала другой род, потом другое число. no_fem — без женских (ustedes)."""
        order = {"m": ["f", "mp", "fp"], "f": ["m", "fp", "mp"], "mp": ["fp", "m", "f"], "fp": ["mp", "f", "m"]}[gn]
        right = self.f(gn)
        out = []
        for o in order:
            if no_fem and o in ("f", "fp"):
                continue
            x = self.f(o)
            if x != right and x not in out:
                out.append(x)
        return out

    def r(self, rg: str, case: str = "nom") -> str:
        """Русская форма: rg — m, f, n, pl; case — nom, acc, gen, prep (вещи — неодушевлённые)."""
        if case == "nom" or (case == "acc" and rg != "f"):
            return self.ru["m" if rg == "m" else rg]
        if case == "acc":
            return self.ru["acc_f"]
        key = {"m": "m", "n": "m", "f": "f", "pl": "pl"}[rg]
        return self.ru[f"{case}_{key}"]


ADJ_LINES = """
grande grande grandes grandes | большой | больше | побольше
pequeño pequeña pequeños pequeñas | маленький | меньше | поменьше
caro cara caros caras | дорогой | дороже | подороже | less
barato barata baratos baratas | дешёвый | дешевле | подешевле
bonito bonita bonitos bonitas | красивый | красивее | покрасивее | less
feo fea feos feas | некрасивый | - | -
cómodo cómoda cómodos cómodas | удобный | удобнее | поудобнее | less
incómodo incómoda incómodos incómodas | неудобный | - | -
ancho ancha anchos anchas | широкий | шире | пошире
estrecho estrecha estrechos estrechas | узкий | - | поуже
elegante elegante elegantes elegantes | элегантный | элегантнее | - | less
corto corta cortos cortas | короткий | короче | покороче
largo larga largos largas | длинный | длиннее | подлиннее
interesante interesante interesantes interesantes | интересный | интереснее | поинтереснее | less
aburrido aburrida aburridos aburridas | скучный | скучнее | - | less
difícil difícil difíciles difíciles | трудный | труднее | - | less
fácil fácil fáciles fáciles | лёгкий | легче | полегче
delgado delgada delgados delgadas | худой | худее | -
gordo gorda gordos gordas | толстый | толще | -
alto alta altos altas | высокий | выше | повыше
bajo baja bajos bajas | низкий | ниже | пониже
guapo guapa guapos guapas | красивый | красивее | -
fuerte fuerte fuertes fuertes | сильный | сильнее | - | less
hablador habladora habladores habladoras | болтливый | болтливее | - | less
trabajador trabajadora trabajadores trabajadoras | трудолюбивый | трудолюбивее | - | less
vago vaga vagos vagas | ленивый | ленивее | - | less
inteligente inteligente inteligentes inteligentes | умный | умнее | -
blanco blanca blancos blancas | белый | - | - | color
negro negra negros negras | чёрный | - | - | color
rojo roja rojos rojas | красный | - | - | color
verde verde verdes verdes | зелёный | - | - | color
azul azul azules azules | синий | - | - | color
gris gris grises grises | серый | - | - | color
marrón marrón marrones marrones | коричневый | - | - | color
"""
ADJ = {a.key: a for a in (Adj(x) for x in ADJ_LINES.strip().splitlines())}
COLORS = [k for k, a in ADJ.items() if a.color]
# О людях. С одной формой на оба рода — их можно и там, где по-русски род не виден («Я сильнее тебя»).
PERSON_ADJ = "alto bajo delgado gordo guapo fuerte hablador trabajador vago inteligente elegante".split()
UNISEX = [k for k in PERSON_ADJ if ADJ[k].f("m") == ADJ[k].f("f")]
# «Девочка низкая» — о человеке так почти не говорят, говорят «невысокая»; «ниже», «самый низкий» — обычно.
RU_NEVYSOKIY = ru_adj("невысокий")


def ru_pers(a: Adj, rg: str) -> str:
    """Прилагательное о человеке по-русски (им. падеж): bajo — «невысокий»."""
    return RU_NEVYSOKIY[rg] if a.key == "bajo" else a.r(rg)


# ---------- Существительные-вещи ----------

# «Мои кольца», «мои книги» — во множественном «мой» только у того, чего у человека бывает несколько
# («мои районы», «мои машины», «мои кровати» — странно).
POSS_PL = {"taza", "silla", "anillo", "pulsera", "cadena", "pendientes", "libro", "carta", "bolso", "maleta",
           "regalo"}


class Noun:
    def __init__(self, sg, pl, g, ru, ru_pl, cat, adjs, cmp, where="", loc=""):
        self.key = sg or pl
        self.es_sg, self.es_pl, self.g = sg, pl, g
        nom, gen, acc, rg = ru.split()
        self.ru_sg = dict(nom=nom, gen=gen, acc=acc, rg=rg)
        self.ru_pl = dict(zip(("nom", "gen", "acc"), ru_pl.split()), rg="pl") if ru_pl else None
        self.cat = cat
        self.adjs = adjs.split()
        self.cmp = cmp.split()
        self.where = where.split()
        self.loc = tuple(loc.split()) if loc else None  # ("в", "доме")
        # «Эта физика», «твой рынок» — так не говорят: у предметов в школе нет «этот»,
        # «мой, твой, наш» — только у своих вещей, дома и района, улицы, города.
        self.dem = cat != "subject"
        self.poss = cat in ("clothes", "house", "furn", "thing") or (sg or pl) in (
            "barrio", "calle", "ciudad", "libro", "carta")
        self.poss_pl = cat == "clothes" or self.key in POSS_PL

    def nps(self) -> list["NP"]:
        out = []
        if self.es_sg:
            out.append(NP(self, False))
        if self.es_pl:
            out.append(NP(self, True))
        return out

    @property
    def clothes(self) -> bool:
        return self.cat == "clothes"


class NP:
    """Существительное в одном числе."""

    def __init__(self, noun: Noun, plural: bool):
        self.noun = noun
        self.es = noun.es_pl if plural else noun.es_sg
        self.gn = noun.g + ("p" if plural else "")
        ru = (noun.ru_pl or noun.ru_sg) if plural else noun.ru_sg
        self.nom, self.gen, self.acc, self.rg = ru["nom"], ru["gen"], ru["acc"], ru["rg"]
        # «Пальто дороже»: одно пальто или несколько — без слова рядом по-русски не видно.
        self.bare_ok = not (plural and noun.ru_pl and noun.ru_pl["nom"] == noun.ru_sg["nom"])
        self.key = self.es

    @property
    def mismatch(self) -> bool:
        """Род по-русски другой, чем по-испански: el coche — машина."""
        sp = {"m": "m", "f": "f", "mp": "pl", "fp": "pl"}[self.gn]
        return sp != self.rg and not (self.rg == "n" and sp == "m")


COL = "blanco negro rojo verde azul gris marrón "
NOUNS = [
    # одежда
    Noun("falda", "faldas", "f", "юбка юбки юбку f", "юбки юбок юбки", "clothes",
         COL + "caro barato bonito feo largo corto ancho estrecho cómodo elegante",
         "caro barato bonito largo corto cómodo elegante ancho", "tienda"),
    Noun("camisa", "camisas", "f", "рубашка рубашки рубашку f", "рубашки рубашек рубашки", "clothes",
         COL + "caro barato bonito feo largo ancho estrecho cómodo elegante",
         "caro barato bonito cómodo elegante ancho largo", "tienda"),
    Noun("vestido", "vestidos", "m", "платье платья платье n", "платья платьев платья", "clothes",
         COL + "caro barato bonito feo largo corto elegante cómodo estrecho",
         "caro barato bonito largo corto elegante cómodo", "tienda"),
    Noun("traje", "trajes", "m", "костюм костюма костюм m", "костюмы костюмов костюмы", "clothes",
         COL + "caro barato elegante bonito feo cómodo estrecho ancho",
         "caro barato elegante bonito cómodo", "tienda"),
    Noun("jersey", None, "m", "свитер свитера свитер m", None, "clothes",
         COL + "caro barato bonito feo grande pequeño cómodo ancho largo",
         "caro barato bonito grande pequeño cómodo ancho largo", "tienda"),
    Noun("abrigo", "abrigos", "m", "пальто пальто пальто n", "пальто пальто пальто", "clothes",
         COL + "caro barato bonito feo largo corto cómodo elegante grande",
         "caro barato bonito largo corto elegante cómodo grande", "tienda"),
    Noun(None, "pantalones", "m", "брюки брюк брюки pl", "брюки брюк брюки", "clothes",
         COL + "caro barato cómodo incómodo ancho estrecho largo corto elegante bonito feo",
         "caro barato cómodo ancho largo corto elegante bonito", "tienda"),
    Noun(None, "zapatos", "m", "туфли туфель туфли pl", "туфли туфель туфли", "clothes",
         COL + "caro barato cómodo incómodo bonito feo elegante grande pequeño",
         "caro barato cómodo bonito elegante grande pequeño", "tienda"),
    # дом
    Noun("casa", "casas", "f", "дом дома дом m", "дома домов дома", "house",
         "grande pequeño bonito feo caro barato blanco alto", "grande pequeño bonito caro barato alto",
         "calle barrio", "в доме"),
    Noun("piso", "pisos", "m", "квартира квартиры квартиру f", "квартиры квартир квартиры", "house",
         "grande pequeño caro barato bonito feo cómodo", "grande pequeño caro barato bonito cómodo",
         "barrio", "в квартире"),
    Noun("habitación", "habitaciones", "f", "комната комнаты комнату f", "комнаты комнат комнаты", "house",
         "grande pequeño bonito feo", "grande pequeño bonito", "casa", "в комнате"),
    Noun("cocina", None, "f", "кухня кухни кухню f", None, "house",
         "grande pequeño bonito blanco", "grande pequeño", "", "на кухне"),
    Noun("salón", None, "m", "гостиная гостиной гостиную f", None, "house",
         "grande pequeño bonito", "grande pequeño bonito", "", "в гостиной"),
    Noun("dormitorio", None, "m", "спальня спальни спальню f", None, "house",
         "grande pequeño bonito", "grande pequeño", ""),
    # мебель
    Noun("cama", "camas", "f", "кровать кровати кровать f", "кровати кроватей кровати", "furn",
         "grande pequeño cómodo incómodo ancho estrecho caro barato alto bajo blanco",
         "grande pequeño cómodo ancho caro barato alto bajo", "casa tienda"),
    Noun("mesa", "mesas", "f", "стол стола стол m", "столы столов столы", "furn",
         "grande pequeño caro barato alto bajo blanco negro marrón bonito", "grande pequeño caro barato alto bajo",
         "casa"),
    Noun("silla", "sillas", "f", "стул стула стул m", "стулья стульев стулья", "furn",
         "cómodo incómodo caro barato alto bajo blanco negro rojo bonito", "cómodo caro barato alto bajo", "casa"),
    Noun("sofá", "sofás", "m", "диван дивана диван m", "диваны диванов диваны", "furn",
         "cómodo incómodo grande pequeño caro barato gris rojo azul verde marrón blanco negro",
         "cómodo grande pequeño caro barato", "casa tienda"),
    Noun("sillón", "sillones", "m", "кресло кресла кресло n", "кресла кресел кресла", "furn",
         "cómodo incómodo grande caro barato rojo marrón gris verde azul", "cómodo grande caro barato", "casa"),
    Noun("armario", "armarios", "m", "шкаф шкафа шкаф m", "шкафы шкафов шкафы", "furn",
         "grande pequeño alto bajo caro barato blanco marrón", "grande pequeño alto caro barato", "casa"),
    Noun("ventana", "ventanas", "f", "окно окна окно n", "окна окон окна", "furn",
         "grande pequeño", "grande pequeño", "casa"),
    Noun("puerta", "puertas", "f", "дверь двери дверь f", "двери дверей двери", "furn",
         "ancho estrecho alto bajo rojo verde azul blanco marrón negro", "ancho alto", ""),
    # город
    Noun("calle", "calles", "f", "улица улицы улицу f", "улицы улиц улицы", "city",
         "ancho estrecho largo corto bonito feo", "ancho largo corto bonito", "barrio ciudad", "на улице"),
    Noun("hotel", "hoteles", "m", "отель отеля отель m", "отели отелей отели", "city",
         "caro barato grande pequeño bonito feo cómodo", "caro barato grande pequeño bonito cómodo",
         "barrio ciudad calle", "в отеле"),
    Noun("restaurante", "restaurantes", "m", "ресторан ресторана ресторан m", "рестораны ресторанов рестораны",
         "city", "caro barato grande pequeño bonito elegante", "caro barato grande pequeño elegante",
         "barrio ciudad calle", "в ресторане"),
    Noun("tienda", "tiendas", "f", "магазин магазина магазин m", "магазины магазинов магазины", "city",
         "caro barato grande pequeño", "caro barato grande pequeño", "barrio calle ciudad", "в магазине"),
    Noun("barrio", "barrios", "m", "район района район m", "районы районов районы", "city",
         "bonito feo caro barato grande pequeño", "bonito caro barato grande", "ciudad", "в районе"),
    Noun("parque", "parques", "m", "парк парка парк m", "парки парков парки", "city",
         "grande pequeño bonito", "grande pequeño bonito", "barrio ciudad"),
    Noun("ciudad", "ciudades", "f", "город города город m", "города городов города", "city",
         "grande pequeño bonito feo caro", "grande bonito caro", "", "в городе"),
    Noun("museo", "museos", "m", "музей музея музей m", "музеи музеев музеи", "city",
         "interesante aburrido grande pequeño", "interesante grande", "ciudad"),
    Noun("plaza", "plazas", "f", "площадь площади площадь f", "площади площадей площади", "city",
         "grande pequeño bonito", "grande bonito", "ciudad"),
    Noun("supermercado", None, "m", "супермаркет супермаркета супермаркет m", None, "city",
         "grande caro barato", "grande caro barato", "barrio"),
    Noun("mercado", None, "m", "рынок рынка рынок m", None, "city",
         "grande pequeño caro barato", "grande caro barato", "ciudad"),
    Noun("hospital", None, "m", "больница больницы больницу f", None, "city",
         "grande pequeño", "grande", "ciudad", "в больнице"),
    Noun("universidad", None, "f", "университет университета университет m", None, "city",
         "grande pequeño", "grande", "ciudad", "в университете"),
    # книги, фильмы, предметы
    Noun("libro", "libros", "m", "книга книги книгу f", "книги книг книги", "media",
         "interesante aburrido fácil difícil caro barato largo corto",
         "interesante aburrido fácil difícil caro barato largo corto", "año"),
    Noun("película", "películas", "f", "фильм фильма фильм m", "фильмы фильмов фильмы", "media",
         "interesante aburrido largo corto", "interesante aburrido largo corto", "año"),
    Noun("novela", "novelas", "f", "роман романа роман m", "романы романов романы", "media",
         "interesante aburrido largo corto fácil difícil", "interesante aburrido largo corto fácil difícil", "año"),
    Noun("concierto", "conciertos", "m", "концерт концерта концерт m", "концерты концертов концерты", "media",
         "interesante aburrido largo corto caro", "interesante aburrido largo corto caro", "año"),
    Noun("excursión", "excursiones", "f", "экскурсия экскурсии экскурсию f", "экскурсии экскурсий экскурсии",
         "media", "interesante aburrido largo corto caro barato", "interesante largo corto caro barato"),
    Noun("carta", "cartas", "f", "письмо письма письмо n", "письма писем письма", "media",
         "largo corto interesante", "largo corto"),
    Noun("física", None, "f", "физика физики физику f", None, "subject",
         "fácil difícil interesante aburrido", "fácil difícil interesante aburrido"),
    Noun("química", None, "f", "химия химии химию f", None, "subject",
         "fácil difícil interesante aburrido", "fácil difícil interesante aburrido"),
    Noun("biología", None, "f", "биология биологии биологию f", None, "subject",
         "fácil difícil interesante aburrido", "fácil difícil interesante aburrido"),
    # las matemáticas — по-испански много, по-русски одна «математика»
    Noun(None, "matemáticas", "f", "математика математики математику f", None, "subject",
         "fácil difícil interesante aburrido", "fácil difícil interesante aburrido"),
    Noun("maleta", "maletas", "f", "чемодан чемодана чемодан m", "чемоданы чемоданов чемоданы", "thing",
         "grande pequeño caro barato negro rojo azul gris marrón verde", "grande pequeño caro barato", "tienda"),
    Noun("bolso", "bolsos", "m", "сумка сумки сумку f", "сумки сумок сумки", "thing",
         "grande pequeño caro barato bonito feo elegante negro rojo marrón blanco azul",
         "grande pequeño caro barato bonito elegante", "tienda"),
    Noun("anillo", "anillos", "m", "кольцо кольца кольцо n", "кольца колец кольца", "thing",
         "caro barato bonito grande pequeño elegante", "caro barato bonito grande elegante", "tienda"),
    Noun("pulsera", "pulseras", "f", "браслет браслета браслет m", "браслеты браслетов браслеты", "thing",
         "caro barato bonito elegante", "caro barato bonito elegante", "tienda"),
    Noun("cadena", "cadenas", "f", "цепочка цепочки цепочку f", "цепочки цепочек цепочки", "thing",
         "caro barato bonito largo corto", "caro barato largo corto", "tienda"),
    Noun(None, "pendientes", "m", "серьги серёг серьги pl", "серьги серёг серьги", "thing",
         "caro barato bonito largo elegante grande pequeño", "caro barato bonito largo elegante", "tienda"),
    Noun("ordenador", "ordenadores", "m", "компьютер компьютера компьютер m", "компьютеры компьютеров компьютеры",
         "thing", "caro barato grande pequeño negro blanco gris", "caro barato grande pequeño", "tienda"),
    Noun("regalo", "regalos", "m", "подарок подарка подарок m", "подарки подарков подарки", "thing",
         "caro barato bonito grande pequeño interesante", "caro bonito grande"),
    Noun("taza", "tazas", "f", "чашка чашки чашку f", "чашки чашек чашки", "thing",
         "grande pequeño blanco rojo azul verde negro bonito feo", "grande pequeño bonito", "tienda"),
    Noun("monedero", None, "m", "кошелёк кошелька кошелёк m", None, "thing",
         "pequeño grande negro marrón rojo caro barato", "pequeño grande caro barato", "tienda"),
    Noun("coche", "coches", "m", "машина машины машину f", "машины машин машины", "thing",
         "blanco negro rojo gris azul verde caro barato grande pequeño bonito feo cómodo incómodo",
         "caro barato grande pequeño bonito cómodo"),
]
NOUN = {n.key: n for n in NOUNS}
NPS = [np for n in NOUNS for np in n.nps()]

# «Самый … в магазине / в районе / года»: испанский и русский хвост.
WHERE = {
    "tienda": ("de la tienda", "в магазине"),
    "casa": ("de la casa", "в доме"),
    "barrio": ("del barrio", "в районе"),
    "ciudad": ("de la ciudad", "в городе"),
    "calle": ("de la calle", "на улице"),
    "año": ("del año", "года"),
}


def where_of(n: Noun) -> list[tuple]:
    """Хвосты для «Эта юбка самая дешёвая в магазине»: без «года» («Этот роман самый короткий года» — нет;
    «года» — только в «Это самый короткий роман года»)."""
    return [WHERE[w] for w in n.where if w in WHERE and w != "año"]
# mejor / peor — о чём говорят «лучше», «хуже»
GOOD_BAD = set(
    "coche piso casa hotel restaurante barrio libro película novela ordenador sofá cama bolso maleta falda camisa "
    "vestido traje jersey abrigo pantalones zapatos tienda supermercado mercado parque museo concierto excursión "
    "ciudad".split()
)


# ---------- Люди ----------

RU_PRON = {"yo": "я", "tú": "ты", "él": "он", "ella": "она", "usted": "Вы", "nosotros": "мы", "nosotras": "мы",
           "vosotros": "вы", "vosotras": "вы", "ellos": "они", "ellas": "они", "ustedes": "Вы"}
# Род-число прилагательного у лица. У yo, tú, usted — по-русски видно по прилагательному.
PERS_GN = {"yo": "mf", "tú": "mf", "él": "m", "ella": "f", "usted": "mf", "nosotros": "mp", "nosotras": "fp",
           "vosotros": "mp", "vosotras": "fp", "ellos": "mp", "ellas": "fp", "ustedes": "mp"}
# Сравниваем с кем: родительный («выше меня»), именительный («как я»), ловушки.
OBJ = {
    "yo": ("меня", "я", ["mí", "me"]),
    "tú": ("тебя", "ты", ["ti", "te"]),
    "él": ("него", "он", []),
    "ella": ("неё", "она", []),
}
RU_HAVE = {"yo": "у меня", "tú": "у тебя", "él": "у него", "ella": "у неё", "usted": "у Вас", "nosotros": "у нас",
           "nosotras": "у нас", "vosotros": "у вас", "vosotras": "у вас", "ellos": "у них", "ellas": "у них",
           "ustedes": "у Вас"}
RU_DAT = {"yo": "мне", "tú": "тебе", "él": "ему", "ella": "ей", "usted": "Вам", "nosotros": "нам", "nosotras": "нам",
          "vosotros": "вам", "vosotras": "вам", "ellos": "им", "ellas": "им", "ustedes": "Вам"}
NUZHEN = {"m": "нужен", "f": "нужна", "n": "нужно", "pl": "нужны"}
# «Свой брат»: чей — по лицу
POSS_OF = {"yo": "mi", "tú": "tu", "él": "su", "ella": "su", "usted": "su"}

NAMES = [  # имя, по-русски, родительный, род
    ("Ana", "Анна", "Анны", "f"), ("Laura", "Лаура", "Лауры", "f"), ("María", "Мария", "Марии", "f"),
    ("Marta", "Марта", "Марты", "f"), ("Lucía", "Лусия", "Лусии", "f"), ("Elena", "Елена", "Елены", "f"),
    ("Carmen", "Кармен", "Кармен", "f"), ("Clara", "Клара", "Клары", "f"), ("Paula", "Паула", "Паулы", "f"),
    ("Pedro", "Педро", "Педро", "m"), ("Juan", "Хуан", "Хуана", "m"), ("Carlos", "Карлос", "Карлоса", "m"),
    ("José", "Хосе", "Хосе", "m"), ("Pablo", "Пабло", "Пабло", "m"), ("Luis", "Луис", "Луиса", "m"),
    ("Miguel", "Мигель", "Мигеля", "m"), ("Javier", "Хавьер", "Хавьера", "m"), ("Jorge", "Хорхе", "Хорхе", "m"),
]
# Кто-то по-испански с определителем: слова, род-число, лицо, по-русски им. и род. падеж
PEOPLE = [
    ("mi hermano", "m", "мой брат", "моего брата"), ("mi hermana", "f", "моя сестра", "моей сестры"),
    ("mis hermanos", "mp", "мои братья", "моих братьев"), ("mis hermanas", "fp", "мои сёстры", "моих сестёр"),
    ("tu hermano", "m", "твой брат", "твоего брата"), ("tu hermana", "f", "твоя сестра", "твоей сестры"),
    ("mi amigo", "m", "мой друг", "моего друга"), ("mi amiga", "f", "моя подруга", "моей подруги"),
    ("mis amigos", "mp", "мои друзья", "моих друзей"), ("mis amigas", "fp", "мои подруги", "моих подруг"),
    ("tu amigo", "m", "твой друг", "твоего друга"), ("tu amiga", "f", "твоя подруга", "твоей подруги"),
    ("mi padre", "m", "мой папа", "моего папы"), ("mi madre", "f", "моя мама", "моей мамы"),
    ("mi vecino", "m", "мой сосед", "моего соседа"), ("mi vecina", "f", "моя соседка", "моей соседки"),
    ("nuestro vecino", "m", "наш сосед", "нашего соседа"), ("nuestra vecina", "f", "наша соседка", "нашей соседки"),
    ("el chico", "m", "мальчик", "мальчика"), ("la chica", "f", "девочка", "девочки"),
    ("los chicos", "mp", "мальчики", "мальчиков"), ("las chicas", "fp", "девочки", "девочек"),
]
PAIRS = [("Pedro y Ana", "mp", "Педро и Анна"), ("Ana y Laura", "fp", "Анна и Лаура"),
         ("Juan y Carlos", "mp", "Хуан и Карлос"), ("María y Marta", "fp", "Мария и Марта"),
         ("Clara y Jorge", "mp", "Клара и Хорхе"), ("Luis y Elena", "mp", "Луис и Елена")]
WHO_OF_GN = {"m": "él", "f": "ella", "mp": "ellos", "fp": "ellas"}
DET_SWAP_WORD = {"mi": "mis", "mis": "mi", "tu": "tus", "tus": "tu", "nuestro": "nuestra", "nuestra": "nuestro",
                 "el": "la", "la": "el", "los": "las", "las": "los", "su": "sus", "sus": "su"}
RU_SVOY = {  # «своего брата» — по роду того, с кем сравниваем
    "hermano": ("брата", "своего брата", "свой брат"), "hermana": ("сестры", "своей сестры", "своя сестра")}


class Subj:
    """Подлежащее-человек: испанские слова, род-число, лицо (who), русский им. и род. падеж."""

    def __init__(self, es, gn, who, ru, ru_gen=None, kind="np", hint=None, rg=None):
        self.es = es.split() if isinstance(es, str) else list(es)
        self.gn, self.who, self.ru, self.ru_gen, self.kind, self.hint = gn, who, ru, ru_gen, kind, hint
        self.rg = rg or ("pl" if is_pl(gn) else gn)
        self.key = " ".join(self.es) + "/" + gn

    @property
    def verb_i(self) -> int:
        return PERSONS[self.who]["form"] if self.kind == "pron" else (5 if is_pl(self.gn) else 2)

    @property
    def ser(self) -> str:
        return SER[self.verb_i]


def pron_subjects(unisex_only_mf: bool = False) -> list[Subj]:
    """Все 12 лиц; у yo, tú, usted — мужской и женский варианты."""
    out = []
    for who in PERSONS:
        for gn in (["m", "f"] if PERS_GN[who] == "mf" else [PERS_GN[who]]):
            out.append(Subj([who], gn, who, RU_PRON[who], kind="pron", hint=PERSONS[who].get("hint")))
    return out


def noun_subjects() -> list[Subj]:
    out = [Subj(es, gn, WHO_OF_GN[gn], ru, gen) for es, gn, ru, gen in PEOPLE]
    out += [Subj([es], g, WHO_OF_GN[g], ru, gen, kind="name") for es, ru, gen, g in NAMES]
    return out


def pair_subjects() -> list[Subj]:
    return [Subj(es, gn, WHO_OF_GN[gn], ru, kind="pair") for es, gn, ru in PAIRS]


# ---------- Сборка фразы ----------

def es_sent(words: list[str], q: bool = False) -> str:
    body = cap(" ".join(w for w in words if w))
    return f"¿{body}?" if q else f"{body}."


def ru_sent(words: list[str], q: bool = False) -> str:
    text = " ".join(w for w in words if w).replace(" ,", ",")
    return cap(text) + ("?" if q else ".")


def traps(words: list[str], cands, n: int = 3) -> list[str]:
    """Первые n ловушек из кандидатов, которых нет в ответе."""
    ans = {w.lower() for w in words}
    out = []
    for c in cands:
        if isinstance(c, (list, tuple)):
            c = c[0] if c else None
        if c and c.lower() not in ans and c not in out:
            out.append(c)
        if len(out) >= n:
            break
    return out


def phrase(ru, es_words, q, extra, topics, who=None, verb="ser", hint=None, alts=(), keys=()):
    es = es_sent(es_words, q)
    alt = [es_sent(a, q) for a in alts if a != es_words]
    p = P(ru, es, extra, who=who, verb=verb, topics=topics, hint=hint, alt=alt or None)
    return p, tuple(keys)


def kind_of(rng, yes=45, no=25, q=30) -> str:
    return rng.choices(["yes", "no", "q"], [yes, no, q])[0]


def colors_topic(*things) -> list[str]:
    for t in things:
        if isinstance(t, NP) and t.noun.clothes:
            return ["colors"]
        if isinstance(t, Adj) and t.color:
            return ["colors"]
    return []


def agree_topic(adj_form_gn: str, adj: Adj | None = None, np: NP | None = None, force=False) -> list[str]:
    """agree — если прилагательное меняется (не «как в словаре») или род по-русски другой."""
    if force:
        return ["agree"]
    if adj is not None and adj.f(adj_form_gn) != adj.f("m"):
        return ["agree"]
    if np is not None and (np.mismatch or is_pl(np.gn)):
        return ["agree"]
    return []


def pron_traps(subj: Subj, words, rng) -> list[str]:
    """Чужая форma ser и чужое местоимение (для местоимения-подлежащего)."""
    out = confused_forms(SER, subj.who, 1, exclude={w.lower() for w in words}) if subj.kind == "pron" else []
    if subj.kind == "pron":
        twin = TWIN.get(subj.who)
        t = twin if twin and rng.random() < 0.5 else pronoun_trap(subj.who, rng, exclude={w.lower() for w in words})
        out.append(t)
    else:
        out.append("son" if subj.ser == "es" else "es")
        if subj.kind == "np" and subj.es[0] in DET_SWAP_WORD:
            out.append(DET_SWAP_WORD[subj.es[0]])
        out.append("eres" if subj.ser == "es" else "sois")
    return out


def polite_ok(s: Subj, a: Adj) -> bool:
    """«Вы толстый (вежливо)» — вежливо и обидно сразу не говорят."""
    return not (s.who in ("usted", "ustedes") and a.key in ("gordo", "vago"))


# ---------- agree: что + es/son + какое ----------

RU_DET_NOM = {
    "def": dict(m="", f="", n="", pl=""),
    "este": dict(m="этот", f="эта", n="это", pl="эти"),
    "mi": dict(m="мой", f="моя", n="моё", pl="мои"),
    "tu": dict(m="твой", f="твоя", n="твоё", pl="твои"),
    "nuestro": dict(m="наш", f="наша", n="наше", pl="наши"),
}
RU_TOT = {"nom": dict(m="тот", f="та", n="то", pl="те"), "gen": dict(m="того", f="той", n="того", pl="тех")}
RU_TAKOY = dict(m="такой", f="такая", n="такое", pl="такие")
RU_SAMY = dict(m="самый", f="самая", n="самое", pl="самые")
RU_KAKOY = dict(m="какой", f="какая", n="какое", pl="какие")
ES_DET = {
    "def": ("el", "la", "los", "las"),
    "un": ("un", "una", "unos", "unas"),
    "este": ("este", "esta", "estos", "estas"),
    "aquel": ("aquel", "aquella", "aquellos", "aquellas"),
    "mi": ("mi", "mi", "mis", "mis"),
    "tu": ("tu", "tu", "tus", "tus"),
    "nuestro": ("nuestro", "nuestra", "nuestros", "nuestras"),
}


def det(d: str, gn: str) -> str:
    return ES_DET[d][GN_I[gn]]


def det_traps(d: str, gn: str) -> list[str]:
    """Ловушки к определителю: другой род (la → el), другое число у mi, «tú» к tu, «esto» к este."""
    f = ES_DET[d]
    if d in ("mi", "tu"):
        out = [f[2] if not is_pl(gn) else f[0]]
        if d == "tu" and not is_pl(gn):
            out.insert(0, "tú")
        return out
    out = [f[GN_I[SWAP_G[gn]]]]
    if d == "este" and gn == "m":
        out.append("esto")
    return out


def dets_for(np: NP, dets: list[str], q: bool = False) -> list[str]:
    """Какие определители можно: «этот» — не у предметов в школе; «мой, твой, наш» — у своих вещей,
    во множественном — только у того, чего бывает несколько; в вопросе — не «мой, наш» (о своём не спрашивают)."""
    n = np.noun
    out = []
    for d in dets:
        if d == "este" and not n.dem:
            continue
        if d in ("mi", "tu", "nuestro"):
            if not n.poss or (is_pl(np.gn) and not n.poss_pl) or (q and d != "tu"):
                continue
            if d == "nuestro" and n.key in PERSONAL:
                continue  # «наша юбка» — нет
        out.append(d)
    return out


def t_desc_things(rng) -> list:
    """La falda es corta. / Nuestra casa no es grande. / ¿El abrigo es caro? / La falda es muy bonita."""
    out = []
    for np in NPS:
        n = np.noun
        for ak in n.adjs:
            a = ADJ[ak]
            kind = kind_of(rng)
            d = rng.choice(dets_for(np, ["def", "def", "def", "def", "este", "este", "mi", "tu", "nuestro"],
                                    kind == "q"))
            muy = not a.color and ak not in ("feo", "incómodo") and rng.random() < 0.14
            subj = [det(d, np.gn), np.es]
            verb = ser3(np.gn)
            pred = (["muy"] if muy else []) + [a.f(np.gn)]
            words = subj + (["no"] if kind == "no" else []) + [verb] + pred
            alts = [[verb] + pred + subj, [verb] + subj + pred] if kind == "q" else []
            ru = ru_sent([RU_DET_NOM[d][np.rg], np.nom, "не" if kind == "no" else "", "очень" if muy else "",
                          a.r(np.rg)], kind == "q")
            wrong = a.wrong(np.gn)
            other = [det_traps(d, np.gn)[0], "son" if verb == "es" else "es"]
            rng.shuffle(other)
            cands = [wrong[0]] + other[:1] + (wrong[1:2] if len(wrong) > 1 else []) + other[1:]
            extra = traps(words, cands, 3)
            if muy:
                extra.append(MUCHO[np.gn])
            topics = ["agree"] + colors_topic(np, a) + (["place"] if muy else [])
            out.append(phrase(ru, words, kind == "q", extra, topics, alts=alts, keys=(np.key, ak, d)))
    return out


def unisex_pick(rng, chosen: dict, s: Subj, a: Adj) -> bool:
    """«Я сильный» и «Я сильная» — одна испанская фраза (Yo soy fuerte): берём только один род."""
    if s.kind != "pron" or PERS_GN[s.who] != "mf" or a.f("m") != a.f("f"):
        return True
    g = chosen.setdefault((s.who, a.key), rng.choice(["m", "f"]))
    return s.gn == g


def t_desc_people(rng) -> list:
    """Yo soy alta. / Mi hermano no es vago. / ¿Ana es habladora? / Pedro y Ana son altos."""
    out = []
    chosen: dict = {}
    subjects = pron_subjects() + noun_subjects() + pair_subjects()
    for s in subjects:
        for ak in PERSON_ADJ:
            a = ADJ[ak]
            if not unisex_pick(rng, chosen, s, a) or not polite_ok(s, a):
                continue
            kind = kind_of(rng)
            if ak == "bajo" and kind == "no":
                kind = "yes"  # «не невысокий» — нет
            muy = ak not in ("gordo", "bajo") and rng.random() < 0.15
            pred = (["muy"] if muy else []) + [a.f(s.gn)]
            words = s.es + (["no"] if kind == "no" else []) + [s.ser] + pred
            alts = []
            if kind == "q":
                alts = [[s.ser] + s.es + pred, [s.ser] + pred + s.es] if s.kind != "pair" else [[s.ser] + s.es + pred]
            ru = ru_sent([s.ru, "не" if kind == "no" else "", "очень" if muy else "", ru_pers(a, s.rg)], kind == "q")
            wrong = a.wrong(s.gn, no_fem=s.who == "ustedes")
            cands = [wrong[0]] + pron_traps(s, words, rng) + wrong[1:2]
            extra = traps(words, cands, 4 if s.kind == "pron" else 3)
            if muy:
                extra.append(MUCHO[s.gn])
            topics = ["agree"] + (["place"] if muy else [])
            out.append(phrase(ru, words, kind == "q", extra, topics, who=s.who, hint=s.hint, alts=alts,
                              keys=(s.key, ak, s.kind)))
    return out


NATS = [
    (("ruso", "rusa", "rusos", "rusas"), ("русский", "русская", "русские", "русские"), True),
    (("español", "española", "españoles", "españolas"), ("испанец", "испанка", "испанцы", "испанки"), False),
    (("inglés", "inglesa", "ingleses", "inglesas"), ("англичанин", "англичанка", "англичане", "англичанки"), False),
    (("francés", "francesa", "franceses", "francesas"), ("француз", "француженка", "французы", "француженки"), False),
    (("alemán", "alemana", "alemanes", "alemanas"), ("немец", "немка", "немцы", "немки"), False),
    (("italiano", "italiana", "italianos", "italianas"), ("итальянец", "итальянка", "итальянцы", "итальянки"), False),
]


def t_nations(rng) -> list:
    """Yo soy española. / Mis amigos no son ingleses. / ¿Clara y Jorge son alemanes?"""
    out = []
    subjects = pron_subjects() + noun_subjects() + pair_subjects()
    for s in subjects:
        for es4, ru4, same_pl in NATS:
            i = GN_I[s.gn]
            if s.who == "ustedes" and same_pl and s.gn == "fp":
                continue
            kind = kind_of(rng, 45, 25, 30)
            words = s.es + (["no"] if kind == "no" else []) + [s.ser, es4[i]]
            dash = s.kind != "pron" and kind != "no"
            ru = ru_sent([s.ru + (" —" if dash else ""), "не" if kind == "no" else "", ru4[i]], kind == "q")
            order = {0: [1, 2, 3], 1: [0, 3, 2], 2: [3, 0, 1], 3: [2, 1, 0]}[i]
            others = [es4[j] for j in order if es4[j] != es4[i] and not (s.who == "ustedes" and j in (1, 3))]
            art = ES_DET["un"][i]
            cands = [others[0], art] + pron_traps(s, words, rng)[:1] + others[1:2]
            extra = traps(words, cands, 3)
            alts = [[s.ser] + s.es + [es4[i]]] if kind == "q" else []
            out.append(phrase(ru, words, kind == "q", extra, ["agree"], who=s.who, hint=s.hint, alts=alts,
                              keys=(s.key, es4[0])))
    return out


# Два прилагательных через y (второе — не на i-: перед ним y → e, этого в курсе нет).
TWO_THINGS = [
    ("falda", "corto", "bonito"), ("falda", "negro", "largo"), ("vestido", "largo", "elegante"),
    ("vestido", "rojo", "corto"), ("zapatos", "bonito", "cómodo"), ("zapatos", "negro", "cómodo"),
    ("pantalones", "ancho", "cómodo"), ("abrigo", "largo", "caro"), ("jersey", "grande", "cómodo"),
    ("camisa", "blanco", "elegante"), ("traje", "negro", "elegante"), ("traje", "gris", "barato"),
    ("piso", "pequeño", "bonito"), ("piso", "grande", "caro"), ("casa", "grande", "bonito"),
    ("casa", "pequeño", "barato"), ("coche", "pequeño", "barato"), ("coche", "grande", "cómodo"),
    ("sofá", "grande", "cómodo"), ("cama", "ancho", "cómodo"), ("película", "largo", "aburrido"),
    ("película", "interesante", "corto"), ("libro", "interesante", "fácil"), ("novela", "largo", "aburrido"),
    ("calle", "largo", "estrecho"), ("calle", "ancho", "bonito"), ("hotel", "barato", "cómodo"),
    ("restaurante", "pequeño", "barato"), ("bolso", "negro", "elegante"), ("habitación", "grande", "bonito"),
    ("física", "interesante", "difícil"), ("matemáticas", "difícil", "aburrido"), ("química", "interesante", "fácil"),
    ("maleta", "grande", "barato"), ("anillo", "pequeño", "elegante"),
]
TWO_PEOPLE = [("alto", "delgado"), ("alto", "fuerte"), ("inteligente", "trabajador"), ("guapo", "elegante"),
              ("fuerte", "trabajador"), ("delgado", "elegante"), ("inteligente", "guapo"), ("alto", "guapo"),
              ("bajo", "fuerte"), ("vago", "hablador")]


def t_two_adj(rng) -> list:
    """La falda es corta y bonita. / Mi amiga es alta y delgada."""
    out = []
    for nk, a1k, a2k in TWO_THINGS:
        n = NOUN[nk]
        np = n.nps()[0] if n.es_sg else n.nps()[0]
        if n.es_pl and n.es_sg and rng.random() < 0.3:
            np = n.nps()[1]
        a1, a2 = ADJ[a1k], ADJ[a2k]
        q = rng.random() < 0.3
        subj = [det("def", np.gn), np.es]
        verb = ser3(np.gn)
        pred = [a1.f(np.gn), "y", a2.f(np.gn)]
        words = subj + [verb] + pred
        ru = ru_sent([np.nom, a1.r(np.rg), "и", a2.r(np.rg)], q)
        extra = traps(words, [a1.wrong(np.gn)[0], a2.wrong(np.gn)[0], "son" if verb == "es" else "es"], 3)
        alts = [[verb] + pred + subj] if q else []
        out.append(phrase(ru, words, q, extra, ["agree"] + colors_topic(np, a1, a2), alts=alts, keys=(np.key,)))
    subjects = noun_subjects() + [s for s in pron_subjects() if s.who in ("yo", "tú", "él", "ella")]
    for s in subjects:
        for a1k, a2k in TWO_PEOPLE:
            if rng.random() < 0.6:
                continue
            a1, a2 = ADJ[a1k], ADJ[a2k]
            if s.kind == "pron" and PERS_GN[s.who] == "mf" and a1.f("m") == a1.f("f") and a2.f("m") == a2.f("f"):
                continue
            q = rng.random() < 0.3
            pred = [a1.f(s.gn), "y", a2.f(s.gn)]
            words = s.es + [s.ser] + pred
            ru = ru_sent([s.ru, ru_pers(a1, s.rg), "и", ru_pers(a2, s.rg)], q)
            w1, w2 = a1.wrong(s.gn), a2.wrong(s.gn)
            extra = traps(words, [w1[0] if w1 else None, w2[0] if w2 else None] + pron_traps(s, words, rng), 3)
            alts = [[s.ser] + s.es + pred] if q else []
            out.append(phrase(ru, words, q, extra, ["agree"], who=s.who, hint=s.hint, alts=alts, keys=(s.key,)))
    return out


# ---------- place: прилагательное после слова ----------

def t_es_un(rng) -> list:
    """Es un traje elegante. / No es una falda barata. / ¿Es un libro interesante? / Son zapatos caros."""
    out = []
    for np in NPS:
        if not np.noun.dem:
            continue  # «Это трудная физика» — так не говорят
        for ak in np.noun.adjs:
            a = ADJ[ak]
            kind = kind_of(rng, 50, 20, 30)
            pl = is_pl(np.gn)
            muy = not a.color and ak not in ("feo", "incómodo") and rng.random() < 0.15
            verb = ser3(np.gn)
            pred = [np.es] + (["muy"] if muy else []) + [a.f(np.gn)]
            words = (["no"] if kind == "no" else []) + [verb] + ([] if pl else [det("un", np.gn)]) + pred
            ru_np = ["очень" if muy else "", a.r(np.rg), np.nom]
            ru = ru_sent(["Это", "не" if kind == "no" else ""] + ru_np, kind == "q")
            wrong = a.wrong(np.gn)
            cands = [wrong[0], det("un", SWAP_G[np.gn]) if not pl else None, "es" if pl else "son"] + wrong[1:2]
            extra = traps(words, cands, 3)
            if muy:
                extra.append(MUCHO[np.gn])
            topics = ["place"] + agree_topic(np.gn, a, np) + colors_topic(np, a)
            out.append(phrase(ru, words, kind == "q", extra, topics, keys=(np.key, ak)))
    return out


VERB_RU = {
    "comprar": "покупаю покупаешь покупает покупаем покупаете покупают",
    "buscar": "ищу ищешь ищет ищем ищете ищут",
    "querer": "хочу хочешь хочет хотим хотите хотят",
    "vender": "продаю продаёшь продаёт продаём продаёте продают",
    "alquilar": "арендую арендуешь арендует арендуем арендуете арендуют",
    "leer": "читаю читаешь читает читаем читаете читают",
    "ver": "смотрю смотришь смотрит смотрим смотрите смотрят",
    "escribir": "пишу пишешь пишет пишем пишете пишут",
    "vivir": "живу живёшь живёт живём живёте живут",
    "trabajar": "работаю работаешь работает работаем работаете работают",
}
VERB_ES = {
    "querer": "quiero quieres quiere queremos queréis quieren".split(),
    "ver": "veo ves ve vemos veis ven".split(),
    "tener": "tengo tienes tiene tenemos tenéis tienen".split(),
}


def vforms(v: str) -> list[str]:
    return VERB_ES.get(v) or present(v)


CLOTHES = "falda camisa vestido traje jersey abrigo pantalones zapatos".split()
PLURAL_WHO = ("nosotros", "nosotras", "vosotros", "vosotras", "ellos", "ellas", "ustedes")
SINGLE_WHO = ["yo", "tú", "él", "ella", "usted"]
# Личные вещи: «Мы покупаем дорогую рубашку», «Им нужно большое пальто» — странно (дом, машина, диван — можно).
PERSONAL = set(CLOTHES) | {"bolso", "anillo", "pulsera", "cadena", "pendientes", "taza", "monedero"}
# Женские вещи: «Ему нужна юбка», «У него есть серьги», «его платья» — нет (купить в подарок — можно).
FEM_ITEMS = {"falda", "vestido", "pendientes", "pulsera", "cadena"}
MALE_WHO = ("él", "ellos", "nosotros", "vosotros", "ustedes")
VERB_OBJ = {
    "comprar": CLOTHES + "bolso maleta anillo pulsera cadena pendientes ordenador taza coche sofá mesa armario cama "
                         "piso casa monedero regalo".split(),
    "buscar": CLOTHES + "piso casa hotel restaurante bolso maleta sofá".split(),
    "querer": CLOTHES + "coche casa piso bolso sofá ordenador anillo".split(),
    "tener": CLOTHES + "coche casa piso bolso maleta sofá ordenador".split(),
    "vender": "coche casa piso sofá mesa armario ordenador bolso cama".split(),
    "alquilar": "coche piso casa habitación".split(),
    "necesitar": "maleta bolso mesa cama sofá coche piso ordenador abrigo traje jersey zapatos pantalones".split(),
    "leer": ["libro", "novela"],
    "ver": ["película"],
    "escribir": ["carta", "novela"],
    "vivir": "casa piso calle barrio ciudad".split(),
    "trabajar": "tienda hotel restaurante hospital universidad".split(),
}
VERB_ADJ = {  # прилагательные к дополнению, если не все подходят
    "leer": "interesante aburrido largo corto fácil difícil".split(),
    "ver": "interesante aburrido largo corto".split(),
    "escribir": "largo corto interesante".split(),
    "vivir": "grande pequeño bonito caro barato ancho estrecho largo blanco".split(),
    "trabajar": "grande pequeño caro barato elegante".split(),
}
WANT = ("comprar", "buscar", "querer", "necesitar", "alquilar")  # «хочу некрасивую рубашку» — нет


def self_q_ok(who: str, verb: str) -> bool:
    """«Я покупаю…?», «Мы пишем…?» — так себя не спрашивают; «Нам нужна…?» — можно."""
    return who != "yo" and (who not in ("nosotros", "nosotras") or verb == "necesitar")


def obj_ru(np: NP, a: Adj, case: str) -> list[str]:
    noun = {"acc": np.acc, "gen": np.gen, "nom": np.nom}[case]
    return [a.r(np.rg, case), noun]


def t_verb_obj(rng) -> list:
    """Yo compro una camisa blanca. / ¿Tú tienes un coche rojo? / Nosotros vivimos en una casa pequeña."""
    out = []
    for v, nouns in VERB_OBJ.items():
        forms = vforms(v)
        for nk in nouns:
            n = NOUN[nk]
            for np in n.nps():
                pl = is_pl(np.gn)
                if pl and n.es_sg and (v in ("leer", "ver", "escribir", "vivir", "trabajar", "alquilar")
                                       or rng.random() < 0.7):
                    continue
                if pl and v in ("vivir", "trabajar"):
                    continue
                for ak in VERB_ADJ.get(v, n.adjs):
                    if ak not in n.adjs:
                        continue
                    a = ADJ[ak]
                    kind = kind_of(rng, 50, 20, 30)
                    if v in ("leer", "ver", "escribir", "alquilar", "vender") and kind == "no":
                        kind = "yes"
                    if v in WANT and kind != "no" and ak in ("feo", "incómodo"):
                        continue
                    who = rng.choice(list(PERSONS))
                    if nk in PERSONAL and not pl and who in PLURAL_WHO:
                        who = rng.choice(SINGLE_WHO)
                    if nk in FEM_ITEMS and v in ("tener", "necesitar", "querer") and who in MALE_WHO:
                        women = ["nosotras", "vosotras", "ellas"] if pl else []
                        who = rng.choice(["yo", "tú", "ella", "usted"] + women)
                    if kind == "q" and not self_q_ok(who, v):
                        kind = "yes"
                    if kind == "no" and who in ("tú", "usted", "vosotros", "vosotras", "ustedes"):
                        kind = "yes"  # «Ты не хочешь узкий костюм.» — за собеседника так не говорят
                    p = PERSONS[who]
                    vf = forms[p["form"]]
                    obj = ([] if pl else [det("un", np.gn)]) + [np.es, a.f(np.gn)]
                    pre = ["en"] if v in ("vivir", "trabajar") else []
                    words = [who] + (["no"] if kind == "no" else []) + [vf] + pre + obj
                    neg = "не" if kind == "no" else ""
                    if v == "tener":
                        if kind == "no":
                            ru_w = [RU_HAVE[who], "нет"] + obj_ru(np, a, "gen")
                        else:
                            ru_w = [RU_HAVE[who], "есть"] + obj_ru(np, a, "nom")
                    elif v == "necesitar":
                        ru_w = [RU_DAT[who], neg, NUZHEN[np.rg]] + obj_ru(np, a, "nom")
                    elif v in ("vivir", "trabajar"):
                        prep, noun_prep = n.loc
                        ru_w = [RU_PRON[who], neg, VERB_RU[v].split()[p["ru_form"]], prep, a.r(np.rg, "prep"), noun_prep]
                    else:
                        ru_w = [RU_PRON[who], neg, VERB_RU[v].split()[p["ru_form"]]] + obj_ru(np, a, "acc")
                    ru = ru_sent(ru_w, kind == "q")
                    ans = {w.lower() for w in words}
                    vt = confused_forms(forms, who, 1, exclude=ans)
                    pt = pronoun_trap(who, rng, exclude=ans)
                    twin = TWIN.get(who)
                    wrong = a.wrong(np.gn)
                    cands = [vt[0] if vt else None, None if pl else det("un", SWAP_G[np.gn]), wrong[0],
                             twin if twin and rng.random() < 0.5 else pt] + wrong[1:2]
                    extra = traps(words, cands, 4)
                    alts = [[vf, who] + pre + obj] if kind == "q" else []
                    topics = ["place"] + agree_topic(np.gn, a, np) + colors_topic(np, a)
                    out.append(phrase(ru, words, kind == "q", extra, topics, who=who, verb=v,
                                      hint=p.get("hint"), alts=alts, keys=(v, np.key, ak, who)))
    return out


def t_noun_color_adj(rng) -> list:
    """La camisa blanca es cara. / Mi coche rojo no es caro. / ¿Este vestido verde es bonito?"""
    out = []
    for np in NPS:
        n = np.noun
        cols = [c for c in n.adjs if ADJ[c].color]
        others = [x for x in n.adjs if not ADJ[x].color]
        for c in cols:
            for ak in others:
                if rng.random() < 0.55:
                    continue
                col, a = ADJ[c], ADJ[ak]
                kind = kind_of(rng)
                d = rng.choice(dets_for(np, ["def", "def", "def", "mi", "este", "tu"], kind == "q"))
                subj = [det(d, np.gn), np.es, col.f(np.gn)]
                verb = ser3(np.gn)
                words = subj + (["no"] if kind == "no" else []) + [verb, a.f(np.gn)]
                ru = ru_sent([RU_DET_NOM[d][np.rg], col.r(np.rg), np.nom, "не" if kind == "no" else "",
                              a.r(np.rg)], kind == "q")
                cw, aw = col.wrong(np.gn), a.wrong(np.gn)
                other = [det_traps(d, np.gn)[0], "son" if verb == "es" else "es"]
                rng.shuffle(other)
                extra = traps(words, [cw[0], aw[0]] + other, 3)
                alts = [[verb, a.f(np.gn)] + subj, [verb] + subj + [a.f(np.gn)]] if kind == "q" else []
                out.append(phrase(ru, words, kind == "q", extra, ["place", "agree", "colors"], alts=alts,
                                  keys=(np.key, c, ak)))
    return out


HAY = [  # где: испанский, определители, русский предлог, носитель рода по-русски, что там бывает
    ("tienda", ["def"], CLOTHES + ["bolso", "maleta"]),
    ("barrio", ["mi", "tu", "nuestro"], "parque tienda restaurante hotel museo mercado supermercado plaza".split()),
    ("calle", ["mi", "tu"], "tienda restaurante hotel casa".split()),
    ("salón", ["def", "mi"], "sofá sillón mesa armario".split()),
    ("habitación", ["mi", "tu"], "cama armario mesa silla sofá ventana".split()),
    ("ciudad", ["def", "mi", "tu"], "museo parque universidad hospital plaza hotel".split()),
]
RU_POSS_PREP = {"def": dict(m="", f="", n=""), "mi": dict(m="моём", f="моей", n="моём"),
                "tu": dict(m="твоём", f="твоей", n="твоём"), "nuestro": dict(m="нашем", f="нашей", n="нашем")}


def t_hay(rng) -> list:
    """En mi barrio hay un parque bonito. / ¿En tu calle hay una tienda grande?"""
    out = []
    for where, dets, things in HAY:
        wn = NOUN[where]
        prep, noun_prep = wn.loc
        for d in dets:
            for tk in things:
                t = NOUN[tk]
                for np in t.nps():
                    pl = is_pl(np.gn)
                    if pl and t.es_sg:
                        continue
                    for ak in t.adjs:
                        if ak in ("feo", "incómodo") or rng.random() < 0.55:
                            continue
                        a = ADJ[ak]
                        q = rng.random() < 0.3 and d not in ("mi", "nuestro")  # о своём районе не спрашивают
                        place_es = ["en", det(d, wn.g), wn.es_sg]
                        obj = ([] if pl else [det("un", np.gn)]) + [np.es, a.f(np.gn)]
                        words = place_es + ["hay"] + obj
                        ru_place = [prep, RU_POSS_PREP[d][wn.ru_sg["rg"]], noun_prep]
                        ru = ru_sent(ru_place + ["есть", a.r(np.rg), np.nom], q)
                        wrong = a.wrong(np.gn)
                        cands = ["está" if not pl else "están", None if pl else det("un", SWAP_G[np.gn]), wrong[0],
                                 "es"] + wrong[1:2]
                        extra = traps(words, cands, 3)
                        alts = [["hay"] + obj + place_es]
                        topics = ["place"] + agree_topic(np.gn, a, np) + colors_topic(np, a)
                        out.append(phrase(ru, words, q, extra, topics, verb="haber", alts=alts,
                                          keys=(where + d, np.key, ak)))
    return out


def t_what_color(rng) -> list:
    """¿De qué color es la falda? / ¿De qué color son tus zapatos?"""
    out = []
    for np in NPS:
        if not any(ADJ[x].color for x in np.noun.adjs) or not np.bare_ok:
            continue
        for d in ("def", "tu", "su"):
            if d != "def" and is_pl(np.gn) and not np.noun.poss_pl:
                continue  # «Какого цвета твои машины?»
            verb = ser3(np.gn)
            if d == "su":
                es_det = "sus" if is_pl(np.gn) else "su"
                owner = "её" if np.noun.key in FEM_ITEMS else rng.choice(["его", "её"])
                ru = ru_sent(["Какого цвета", owner, np.nom], True)
                dt = ["tu" if not is_pl(np.gn) else "tus", DET_SWAP_WORD[es_det]]
            else:
                es_det = det(d, np.gn)
                ru = ru_sent(["Какого цвета", RU_DET_NOM[d][np.rg], np.nom], True)
                dt = det_traps(d, np.gn)
                if d == "def":  # los → el: другое число
                    dt.append(det("def", {"m": "mp", "f": "fp", "mp": "m", "fp": "f"}[np.gn]))
            words = ["de", "qué", "color", verb, es_det, np.es]
            extra = traps(words, ["son" if verb == "es" else "es"] + dt, 3)
            out.append(phrase(ru, words, True, extra, ["colors"], keys=(np.key, d)))
    return out


# ---------- comp: más / menos … que ----------

def q_alt(subj: list[str], rest: list[str], verb: str) -> list[list[str]]:
    """¿Esta falda es más cara…? → ¿Es esta falda más cara…?"""
    return [[verb] + subj + rest]


def t_comp_dem(rng) -> list:
    """Esta falda es más bonita que aquella. / ¿Estos zapatos son más cómodos que aquellos?
    И menos: Este jersey es menos caro que aquel. — Этот свитер менее дорогой, чем тот."""
    out = []
    for np in NPS:
        if not np.noun.dem:
            continue
        for ak in np.noun.cmp:
            a = ADJ[ak]
            for less in (False, True):
                if less and (not a.less or rng.random() < 0.5):
                    continue
                kind = kind_of(rng, 50, 20, 30) if not less else rng.choice(["yes", "yes", "q"])
                subj = [det("este", np.gn), np.es]
                verb = ser3(np.gn)
                rest = ["menos" if less else "más", a.f(np.gn), "que", det("aquel", np.gn)]
                neg = ["no"] if kind == "no" else []
                words = subj + neg + [verb] + rest
                ru_subj = [RU_DET_NOM["este"][np.rg], np.nom, "не" if kind == "no" else ""]
                if less:
                    ru = ru_sent(ru_subj + ["менее", a.r(np.rg) + ",", "чем", RU_TOT["nom"][np.rg]], kind == "q")
                else:
                    ru = ru_sent(ru_subj + [a.comp, RU_TOT["gen"][np.rg]], kind == "q")
                wrong = a.wrong(np.gn)
                dem = [det_traps("aquel", np.gn)[0], det_traps("este", np.gn)[-1]]
                rng.shuffle(dem)
                cands = ["como", wrong[0], dem[0]] if not less else ["más", "como", wrong[0], dem[0]]
                extra = traps(words, cands, 3 if not less else 4)
                alts = [[verb] + subj + rest] if kind == "q" else []
                topics = ["comp"] + agree_topic(np.gn, a, np) + colors_topic(np, a)
                out.append(phrase(ru, words, kind == "q", extra, topics, alts=alts, keys=(np.key, ak, less)))
    return out


CMP_PAIRS = [  # что, с чем, прилагательные
    ("abrigo", "jersey", "caro largo elegante grande"), ("jersey", "abrigo", "barato cómodo corto"),
    ("traje", "jersey", "caro elegante"), ("jersey", "traje", "cómodo barato"),
    ("vestido", "falda", "caro largo elegante bonito"), ("falda", "vestido", "barato corto cómodo"),
    ("pantalones", "falda", "cómodo"), ("falda", "pantalones", "elegante bonito"),
    ("abrigo", "traje", "caro cómodo"), ("camisa", "jersey", "elegante barato"),
    ("casa", "piso", "grande caro cómodo bonito"), ("piso", "casa", "pequeño barato"),
    ("salón", "dormitorio", "grande bonito"), ("dormitorio", "salón", "pequeño"), ("cocina", "salón", "pequeño"),
    ("sofá", "sillón", "grande cómodo caro"), ("sillón", "silla", "cómodo caro grande"),
    ("cama", "sofá", "cómodo grande"), ("mesa", "silla", "alto grande caro"), ("armario", "mesa", "alto grande"),
    ("libro", "película", "interesante largo"), ("película", "libro", "aburrido corto"),
    ("novela", "película", "interesante largo"), ("física", "química", "difícil interesante"),
    ("química", "física", "fácil aburrido"), ("matemáticas", "física", "difícil interesante"),
    ("física", "matemáticas", "fácil"), ("biología", "química", "fácil interesante"),
    ("química", "biología", "difícil"), ("supermercado", "mercado", "caro grande"),
    ("mercado", "supermercado", "barato"), ("anillo", "pulsera", "caro bonito elegante"),
    ("pulsera", "anillo", "barato"), ("cadena", "pulsera", "largo caro"), ("concierto", "película", "largo caro"),
    ("bolso", "maleta", "pequeño elegante caro"), ("maleta", "bolso", "grande"),
    ("hotel", "piso", "caro"), ("coche", "piso", "barato"),
]


def sg_np(key: str) -> NP:
    n = NOUN[key]
    return NP(n, n.es_sg is None)


def t_comp_pairs(rng) -> list:
    """El abrigo es más caro que el jersey. / La casa no es más grande que el piso."""
    out = []
    for k1, k2, adjs in CMP_PAIRS:
        for ak in adjs.split():
            a = ADJ[ak]
            for less in (False, True):
                if less and (not a.less or rng.random() < 0.6):
                    continue
                # «Пальто дороже свитера» = «Свитер менее дорогой, чем пальто»: у menos — наоборот.
                n1, n2 = (sg_np(k2), sg_np(k1)) if less else (sg_np(k1), sg_np(k2))
                kind = kind_of(rng, 55, 15, 30) if not less else rng.choice(["yes", "q"])
                subj = [det("def", n1.gn), n1.es]
                verb = ser3(n1.gn)
                rest = ["menos" if less else "más", a.f(n1.gn), "que", det("def", n2.gn), n2.es]
                words = subj + (["no"] if kind == "no" else []) + [verb] + rest
                ru_subj = [n1.nom, "не" if kind == "no" else ""]
                if less:
                    ru = ru_sent(ru_subj + ["менее", a.r(n1.rg) + ",", "чем", n2.nom], kind == "q")
                else:
                    ru = ru_sent(ru_subj + [a.comp, n2.gen], kind == "q")
                wrong = a.wrong(n1.gn)
                cands = (["más"] if less else []) + ["como", wrong[0], "de", det_traps("def", n1.gn)[0]]
                extra = traps(words, cands, 3)
                alts = [[verb] + subj + rest] if kind == "q" else []
                topics = ["comp"] + agree_topic(n1.gn, a, n1) + colors_topic(n1, n2)
                out.append(phrase(ru, words, kind == "q", extra, topics, alts=alts, keys=(n1.key, n2.key, ak, less)))
    return out


def t_comp_colors(rng) -> list:
    """Esta camisa es más cara que la roja. / Mi vestido es más bonito que el verde. — артикль остаётся."""
    out = []
    for np in NPS:
        n = np.noun
        cols = [c for c in n.adjs if ADJ[c].color]
        if not cols:
            continue
        for ak in n.cmp:
            a = ADJ[ak]
            for c in cols:
                if rng.random() < 0.5:
                    continue
                col = ADJ[c]
                q = rng.random() < 0.3
                d = rng.choice(dets_for(np, ["este", "este", "mi", "tu"], q))
                subj = [det(d, np.gn), np.es]
                verb = ser3(np.gn)
                rest = ["más", a.f(np.gn), "que", det("def", np.gn), col.f(np.gn)]
                words = subj + [verb] + rest
                ru = ru_sent([RU_DET_NOM[d][np.rg], np.nom, a.comp, col.r(np.rg, "gen")], q)
                cands = [col.wrong(np.gn)[0], det_traps("def", np.gn)[0], "como", a.wrong(np.gn)[0]]
                extra = traps(words, cands, 3)
                alts = [[verb] + subj + rest] if q else []
                out.append(phrase(ru, words, q, extra, ["comp", "colors", "agree"], alts=alts, keys=(np.key, ak, c)))
    return out


# Нельзя: «Мы выше меня», «Вы (друзьям) выше тебя», «Вы (вежливо) выше тебя».
NO_OBJ = {"nosotros": {"yo"}, "nosotras": {"yo"}, "vosotros": {"tú"}, "vosotras": {"tú"}, "usted": {"tú"},
          "ustedes": {"tú"}}
# «как мой брат» — чей брат по-русски в именительном (в родительном — «своего брата»)
RU_REL_NOM = {"yo": ("мой", "моя"), "tú": ("твой", "твоя"), "él": ("его", "его"), "ella": ("её", "её"),
              "usted": ("Ваш", "Ваша")}


def person_objects(s: Subj, rng) -> list[tuple]:
    """С кем сравниваем: (испанские слова, родительный, именительный, ловушки)."""
    out = []
    for o, (gen, nom, tr) in OBJ.items():
        if o == s.who or o in NO_OBJ.get(s.who, ()):
            continue
        if s.kind != "pron" and o in ("él", "ella") and rng.random() < 0.5:
            continue
        out.append(([o], gen, nom, tr))
    for es, ru, gen, g in rng.sample(NAMES, 3):
        if es in s.es:
            continue
        out.append(([es], gen, ru, []))
    if s.kind == "pron" and s.who in POSS_OF:
        poss = POSS_OF[s.who]
        m, f = RU_REL_NOM[s.who]
        rels = [("hermano", "своего брата", f"{m} брат"), ("hermana", "своей сестры", f"{f} сестра")]
        for rel, gen, nom in rels:
            out.append(([poss, rel], gen, nom, [DET_SWAP_WORD[poss], "tú" if poss == "tu" else None]))
    return out


def comp_person_ok(s: Subj, a: Adj) -> bool:
    """«Я выше тебя» — род не виден: только прилагательные с одной формой на оба рода."""
    unisex = a.f("m") == a.f("f")
    if s.kind == "pron" and PERS_GN[s.who] == "mf":
        return unisex and s.gn == "m"
    if s.who == "ustedes":
        return unisex
    return True


def t_comp_people(rng) -> list:
    """Ana es más alta que Laura. / Mi hermano es más fuerte que yo. / Yo soy más inteligente que tú."""
    out = []
    subjects = pron_subjects() + noun_subjects()
    for s in subjects:
        for ak in PERSON_ADJ:
            a = ADJ[ak]
            if not comp_person_ok(s, a) or not polite_ok(s, a):
                continue
            objs = person_objects(s, rng)
            o_es, o_gen, o_nom, o_tr = rng.choice(objs)
            kind = kind_of(rng, 55, 15, 30)
            rest = ["más", a.f(s.gn), "que"] + o_es
            words = s.es + (["no"] if kind == "no" else []) + [s.ser] + rest
            ru = ru_sent([s.ru, "не" if kind == "no" else "", a.comp, o_gen], kind == "q")
            wrong = a.wrong(s.gn, no_fem=s.who == "ustedes")
            cands = o_tr[:1] + ["como", wrong[0] if wrong else None] + pron_traps(s, words, rng) + o_tr[1:]
            extra = traps(words, cands, 4 if len(words) <= 6 else 3)
            alts = [[s.ser] + s.es + rest] if kind == "q" else []
            topics = ["comp"] + agree_topic(s.gn, a)
            out.append(phrase(ru, words, kind == "q", extra, topics, who=s.who, hint=s.hint, alts=alts,
                              keys=(s.key, ak, s.kind)))
    return out


LESS_PEOPLE = "hablador trabajador elegante fuerte vago".split()


def t_less_people(rng) -> list:
    """Mi hermano es menos hablador que yo. — Мой брат менее болтливый, чем я."""
    out = []
    chosen: dict = {}
    for s in pron_subjects() + noun_subjects():
        for ak in LESS_PEOPLE:
            a = ADJ[ak]
            if not unisex_pick(rng, chosen, s, a) or not polite_ok(s, a) or rng.random() < 0.55:
                continue
            if s.who == "ustedes" and a.f("m") != a.f("f"):
                continue
            objs = [o for o in person_objects(s, rng) if len(o[0]) == 1]
            o_es, o_gen, o_nom, o_tr = rng.choice(objs)
            q = rng.random() < 0.25
            rest = ["menos", a.f(s.gn), "que"] + o_es
            words = s.es + [s.ser] + rest
            ru = ru_sent([s.ru, "менее", a.r(s.rg) + ",", "чем", o_nom], q)
            wrong = a.wrong(s.gn, no_fem=s.who == "ustedes")
            cands = ["más", wrong[0] if wrong else None] + o_tr[:1] + ["como"] + pron_traps(s, words, rng)
            extra = traps(words, cands, 4 if len(words) <= 6 else 3)
            alts = [[s.ser] + s.es + rest] if q else []
            topics = ["comp"] + agree_topic(s.gn, a)
            out.append(phrase(ru, words, q, extra, topics, who=s.who, hint=s.hint, alts=alts, keys=(s.key, ak)))
    return out


PO_VERBS = ("buscar", "querer", "necesitar", "tener")
PO_NOUNS = "falda camisa vestido traje jersey abrigo piso casa coche habitación mesa cama sofá maleta bolso " \
           "libro película hotel".split()


def t_comp_po(rng) -> list:
    """Busco una falda más corta. — Я ищу юбку покороче. / ¿Usted tiene un jersey más grande?"""
    out = []
    for nk in PO_NOUNS:
        n = NOUN[nk]
        np = NP(n, False)
        for ak in n.cmp + [x for x in n.adjs if x == "estrecho"]:
            a = ADJ[ak]
            if not a.po:
                continue
            for v in PO_VERBS:
                if rng.random() < 0.55:
                    continue
                if nk in ("libro", "película", "hotel") and v in ("tener", "necesitar"):
                    continue
                if v == "tener":
                    # «У Вас есть квартира подешевле?» — продавцу, агенту; «У тебя есть дом подешевле?» — нет.
                    who = rng.choice(["usted", "usted", "ustedes"] +
                                     ([] if nk in ("piso", "casa", "coche", "habitación") else ["tú"]))
                    kind = "q"
                else:
                    who = rng.choice(list(PERSONS))
                    if nk in PERSONAL and who in PLURAL_WHO:
                        who = rng.choice(SINGLE_WHO)
                    if nk in FEM_ITEMS and v in ("necesitar", "querer") and who in MALE_WHO:
                        who = rng.choice(["yo", "tú", "ella", "usted"])
                    # «Он не ищет рубашку покрасивее» — с «по-» так не говорят: только да и вопрос.
                    kind = "q" if rng.random() < 0.3 else "yes"
                    if kind == "q" and not self_q_ok(who, v):
                        kind = "yes"
                p = PERSONS[who]
                forms = vforms(v)
                vf = forms[p["form"]]
                obj = [det("un", np.gn), np.es, "más", a.f(np.gn)]
                words = [who] + (["no"] if kind == "no" else []) + [vf] + obj
                neg = "не" if kind == "no" else ""
                if v == "tener":
                    ru_w = [RU_HAVE[who], "есть", np.nom, a.po]
                elif v == "necesitar":
                    ru_w = [RU_DAT[who], neg, NUZHEN[np.rg], np.nom, a.po]
                else:
                    ru_w = [RU_PRON[who], neg, VERB_RU[v].split()[p["ru_form"]], np.acc, a.po]
                ru = ru_sent(ru_w, kind == "q")
                ans = {w.lower() for w in words}
                vt = confused_forms(forms, who, 1, exclude=ans)
                cands = [a.wrong(np.gn)[0], det("un", SWAP_G[np.gn]), rng.choice(["que", "tan"]),
                         vt[0] if vt else None, TWIN.get(who) or pronoun_trap(who, rng, exclude=ans)]
                extra = traps(words, cands, 4)
                alts = [[vf, who] + obj] if kind == "q" else []
                topics = ["comp"] + agree_topic(np.gn, a, np) + colors_topic(np, a)
                out.append(phrase(ru, words, kind == "q", extra, topics, who=who, verb=v, hint=p.get("hint"),
                                  alts=alts, keys=(nk, ak, v)))
    return out


def t_comp_questions(rng) -> list:
    """¿Quién es más fuerte? / ¿Quién es más alto que Pedro? / ¿Qué falda es más bonita?"""
    out = []
    for ak in PERSON_ADJ:
        a = ADJ[ak]
        for with_name in (False, True, True):
            words = ["quién", "es", "más", a.f("m")]
            ru_w = ["Кто", a.comp]
            if with_name:
                es_n, ru_n, gen, g = rng.choice(NAMES)
                words += ["que", es_n]
                ru_w += [gen]
            extra = traps(words, ["qué", "como", a.f("mp")], 3)
            out.append(phrase(ru_sent(ru_w, True), words, True, extra, ["comp"], keys=("quién", ak)))
    for np in NPS:
        if not np.noun.dem:
            continue
        for ak in np.noun.cmp:
            if rng.random() < 0.7:
                continue
            a = ADJ[ak]
            verb = ser3(np.gn)
            words = ["qué", np.es, verb, "más", a.f(np.gn)]
            ru = ru_sent([RU_KAKOY[np.rg], np.nom, a.comp], True)
            extra = traps(words, [a.wrong(np.gn)[0], "quién", "son" if verb == "es" else "es", "como"], 3)
            topics = ["comp"] + agree_topic(np.gn, a, np) + colors_topic(np, a)
            out.append(phrase(ru, words, True, extra, topics, keys=(np.key, ak)))
    return out


# ---------- tan … como ----------

def tan_ru(kind: str, rg: str, word: str) -> list[str]:
    """«такой же высокий» / «не такой высокий» (word — прилагательное по-русски)."""
    if kind == "no":
        return ["не", RU_TAKOY[rg], word + ","]
    return [RU_TAKOY[rg], "же", word + ","]


def t_tan_things(rng) -> list:
    """Esta falda es tan corta como aquella. / El jersey no es tan caro como el abrigo."""
    out = []
    for np in NPS:
        if not np.noun.dem:
            continue
        for ak in np.noun.cmp:
            if rng.random() < 0.45:
                continue
            a = ADJ[ak]
            kind = kind_of(rng, 45, 30, 25)
            subj = [det("este", np.gn), np.es]
            verb = ser3(np.gn)
            rest = ["tan", a.f(np.gn), "como", det("aquel", np.gn)]
            words = subj + (["no"] if kind == "no" else []) + [verb] + rest
            ru = ru_sent([RU_DET_NOM["este"][np.rg], np.nom] + tan_ru(kind, np.rg, a.r(np.rg)) + ["как",
                                                                                         RU_TOT["nom"][np.rg]], kind == "q")
            dem = [det_traps("aquel", np.gn)[0], det_traps("este", np.gn)[-1]]
            rng.shuffle(dem)
            extra = traps(words, ["que", a.wrong(np.gn)[0], dem[0]], 3)
            alts = [[verb] + subj + rest] if kind == "q" else []
            topics = ["tan"] + agree_topic(np.gn, a, np) + colors_topic(np, a)
            out.append(phrase(ru, words, kind == "q", extra, topics, alts=alts, keys=(np.key, ak)))
    for k1, k2, adjs in CMP_PAIRS:
        n1, n2 = sg_np(k1), sg_np(k2)
        for ak in adjs.split():
            a = ADJ[ak]
            kind = kind_of(rng, 50, 25, 25)
            subj = [det("def", n1.gn), n1.es]
            verb = ser3(n1.gn)
            rest = ["tan", a.f(n1.gn), "como", det("def", n2.gn), n2.es]
            words = subj + (["no"] if kind == "no" else []) + [verb] + rest
            ru = ru_sent([n1.nom] + tan_ru(kind, n1.rg, a.r(n1.rg)) + ["как", n2.nom], kind == "q")
            extra = traps(words, ["que", a.wrong(n1.gn)[0], "de", det_traps("def", n1.gn)[0]], 3)
            alts = [[verb] + subj + rest] if kind == "q" else []
            topics = ["tan"] + agree_topic(n1.gn, a, n1) + colors_topic(n1, n2)
            out.append(phrase(ru, words, kind == "q", extra, topics, alts=alts, keys=(k1, k2, ak)))
    # Mi camisa es tan cara como la roja.
    for np in NPS:
        cols = [c for c in np.noun.adjs if ADJ[c].color]
        for c in cols:
            if rng.random() < 0.8:
                continue
            ak = rng.choice(np.noun.cmp)
            a, col = ADJ[ak], ADJ[c]
            q = rng.random() < 0.3
            d = rng.choice(dets_for(np, ["este", "mi", "tu"], q))
            subj = [det(d, np.gn), np.es]
            verb = ser3(np.gn)
            rest = ["tan", a.f(np.gn), "como", det("def", np.gn), col.f(np.gn)]
            words = subj + [verb] + rest
            ru = ru_sent([RU_DET_NOM[d][np.rg], np.nom] + tan_ru("yes", np.rg, a.r(np.rg))
                         + ["как", col.r(np.rg)], q)
            extra = traps(words, ["que", col.wrong(np.gn)[0], det_traps("def", np.gn)[0]], 3)
            alts = [[verb] + subj + rest] if q else []
            out.append(phrase(ru, words, q, extra, ["tan", "colors", "agree"], alts=alts, keys=(np.key, c)))
    return out


def t_tan_people(rng) -> list:
    """Ana es tan alta como Laura. / Yo no soy tan fuerte como tú. / ¿Tú eres tan alta como tu hermana?"""
    out = []
    chosen: dict = {}
    for s in pron_subjects() + noun_subjects():
        for ak in PERSON_ADJ:
            a = ADJ[ak]
            unisex = a.f("m") == a.f("f")
            if s.who == "ustedes" and not unisex and rng.random() < 0.5:
                continue
            if not unisex_pick(rng, chosen, s, a):
                continue  # «такой же сильный» / «такая же сильная» → одна испанская фраза
            if not polite_ok(s, a) or rng.random() < 0.35:
                continue
            o_es, o_gen, o_nom, o_tr = rng.choice(person_objects(s, rng))
            kind = kind_of(rng, 45, 30, 25)
            if ak == "bajo" and kind == "no":
                kind = "yes"  # «не такой невысокий» — нет
            rest = ["tan", a.f(s.gn), "como"] + o_es
            words = s.es + (["no"] if kind == "no" else []) + [s.ser] + rest
            ru = ru_sent([s.ru] + tan_ru(kind, s.rg, ru_pers(a, s.rg)) + ["как", o_nom], kind == "q")
            wrong = a.wrong(s.gn, no_fem=s.who == "ustedes")
            cands = ["que", wrong[0] if wrong else None] + o_tr[:1] + pron_traps(s, words, rng)
            extra = traps(words, cands, 4 if len(words) <= 6 else 3)
            alts = [[s.ser] + s.es + rest] if kind == "q" else []
            topics = ["tan"] + agree_topic(s.gn, a)
            out.append(phrase(ru, words, kind == "q", extra, topics, who=s.who, hint=s.hint, alts=alts,
                              keys=(s.key, ak)))
    return out


# ---------- irreg: mejor, peor, mayor, menor ----------

IRR = {  # форма, по-русски, другие ловушки
    "mayor": ("старше", "mejor"),
    "menor": ("младше", "mayor"),
    "mejor": ("лучше", "mayor"),
    "peor": ("хуже", "menor"),
}


def irr_form(w: str, gn: str) -> str:
    return w + "es" if is_pl(gn) else w


def irr_traps(w: str, gn: str) -> list[str]:
    other_num = w if is_pl(gn) else w + "es"
    return ["más", other_num, irr_form(IRR[w][1], gn), "como"]


def t_age(rng) -> list:
    """Mi hermano es mayor que yo. / Ella no es menor que él. / ¿Ana es mayor que Pedro?"""
    out = []
    subjects = [s for s in pron_subjects() if not (PERS_GN[s.who] == "mf" and s.gn == "f")]
    subjects += noun_subjects() + pair_subjects()
    for s in subjects:
        for w in ("mayor", "menor"):
            objs = person_objects(s, rng)
            for o_es, o_gen, o_nom, o_tr in rng.sample(objs, min(2, len(objs))):
                kind = kind_of(rng, 55, 20, 25)
                rest = [irr_form(w, s.gn), "que"] + o_es
                words = s.es + (["no"] if kind == "no" else []) + [s.ser] + rest
                ru = ru_sent([s.ru, "не" if kind == "no" else "", IRR[w][0], o_gen], kind == "q")
                it = irr_traps(w, s.gn)
                cands = [it[0], it[1]] + o_tr[:1] + [it[2]] + pron_traps(s, words, rng)[:1] + [it[3]]
                extra = traps(words, cands, 4 if len(words) <= 6 else 3)
                alts = [[s.ser] + s.es + rest] if kind == "q" else []
                out.append(phrase(ru, words, kind == "q", extra, ["irreg"], who=s.who, hint=s.hint, alts=alts,
                                  keys=(s.key, w)))
    return out


GOOD_PAIRS = [("libro", "película"), ("película", "libro"), ("novela", "película"), ("piso", "casa"),
              ("casa", "piso"), ("mercado", "supermercado"), ("supermercado", "mercado"), ("hotel", "piso"),
              ("sofá", "cama"), ("abrigo", "jersey"), ("concierto", "película"), ("excursión", "concierto")]


def t_good_bad(rng) -> list:
    """Este coche es mejor que aquel. / El libro es mejor que la película. / ¿Qué hotel es mejor?"""
    out = []
    for np in NPS:
        if np.noun.key not in GOOD_BAD:
            continue
        for w in ("mejor", "peor"):
            kind = kind_of(rng, 50, 25, 25)
            subj = [det("este", np.gn), np.es]
            verb = ser3(np.gn)
            rest = [irr_form(w, np.gn), "que", det("aquel", np.gn)]
            words = subj + (["no"] if kind == "no" else []) + [verb] + rest
            ru = ru_sent([RU_DET_NOM["este"][np.rg], np.nom, "не" if kind == "no" else "", IRR[w][0],
                          RU_TOT["gen"][np.rg]], kind == "q")
            it = irr_traps(w, np.gn)
            extra = traps(words, [it[0], it[1], det_traps("aquel", np.gn)[0], it[2]], 3)
            alts = [[verb] + subj + rest] if kind == "q" else []
            topics = ["irreg"] + colors_topic(np)
            out.append(phrase(ru, words, kind == "q", extra, topics, alts=alts, keys=(np.key, w)))
            # ¿Qué coche es mejor?
            if np.bare_ok and rng.random() < 0.5:
                words = ["qué", np.es, verb, irr_form(w, np.gn)]
                ru = ru_sent([RU_KAKOY[np.rg], np.nom, IRR[w][0]], True)
                extra = traps(words, [it[0], it[1], "quién", "son" if verb == "es" else "es"], 3)
                out.append(phrase(ru, words, True, extra, ["irreg"] + colors_topic(np), keys=(np.key, w, "qué")))
    for k1, k2 in GOOD_PAIRS:
        n1, n2 = sg_np(k1), sg_np(k2)
        for w in ("mejor", "peor"):
            kind = kind_of(rng, 55, 20, 25)
            subj = [det("def", n1.gn), n1.es]
            verb = ser3(n1.gn)
            rest = [irr_form(w, n1.gn), "que", det("def", n2.gn), n2.es]
            words = subj + (["no"] if kind == "no" else []) + [verb] + rest
            ru = ru_sent([n1.nom, "не" if kind == "no" else "", IRR[w][0], n2.gen], kind == "q")
            it = irr_traps(w, n1.gn)
            extra = traps(words, [it[0], it[1], it[2], "de"], 3)
            alts = [[verb] + subj + rest] if kind == "q" else []
            out.append(phrase(ru, words, kind == "q", extra, ["irreg"] + colors_topic(n1, n2), alts=alts,
                              keys=(k1, k2, w)))
    # El vestido rojo es mejor que el verde.
    for np in NPS:
        if np.noun.key not in GOOD_BAD:
            continue
        cols = [c for c in np.noun.adjs if ADJ[c].color]
        if len(cols) < 2:
            continue
        for _ in range(2):
            c1, c2 = rng.sample(cols, 2)
            w = rng.choice(["mejor", "mejor", "peor"])
            q = rng.random() < 0.3
            col1, col2 = ADJ[c1], ADJ[c2]
            subj = [det("def", np.gn), np.es, col1.f(np.gn)]
            verb = ser3(np.gn)
            rest = [irr_form(w, np.gn), "que", det("def", np.gn), col2.f(np.gn)]
            words = subj + [verb] + rest
            ru = ru_sent([col1.r(np.rg), np.nom, IRR[w][0], col2.r(np.rg, "gen")], q)
            it = irr_traps(w, np.gn)
            extra = traps(words, [it[0], col2.wrong(np.gn)[0], it[1], det_traps("def", np.gn)[0]], 3)
            alts = [[verb] + subj + rest] if q else []
            out.append(phrase(ru, words, q, extra, ["irreg", "colors", "agree"], alts=alts, keys=(np.key, c1, c2)))
    return out


# ---------- super: el más … de ----------

GROUPS = [  # испанский хвост, русский хвост, для кого
    (["de", "la", "clase"], "в классе", "class"),
    (["de", "la", "familia"], "в семье", "family"),
]


def super_groups(s: Subj) -> list[tuple]:
    """Где самый: «в классе», «в семье», «из братьев» / «из сестёр» — смотря кто."""
    out = []
    family = s.kind == "np" and s.es[-1] in ("hermano", "hermana", "hermanos", "hermanas", "padre", "madre")
    school = s.kind == "np" and s.es[-1] in ("chico", "chica", "chicos", "chicas", "amigo", "amiga")
    if s.kind in ("pron", "name") or school:
        out.append((["de", "la", "clase"], "в классе"))
    if s.kind in ("pron", "name") or family:
        out.append((["de", "la", "familia"], "в семье"))
    if s.kind == "name" or (s.kind == "pron" and s.who in ("yo", "tú", "él", "ella")):
        poss = {"yo": "mis", "tú": "tus"}.get(s.who, "sus")
        if s.gn == "m":
            out.append((["de", poss, "hermanos"], "из братьев"))
        else:
            out.append((["de", poss, "hermanas"], "из сестёр"))
    return out


def t_super_people(rng) -> list:
    """Laura es la más guapa de la clase. / Yo soy el más alto de mis hermanos. / José es el menos vago…"""
    out = []
    for s in pron_subjects() + noun_subjects():
        if s.kind == "np" and s.es[0] in ("tu",) and rng.random() < 0.5:
            continue
        groups = super_groups(s)
        if not groups:
            continue
        for ak in PERSON_ADJ:
            if rng.random() < 0.5:
                continue
            a = ADJ[ak]
            if not polite_ok(s, a):
                continue
            less = ak in LESS_PEOPLE and s.kind == "name" and rng.random() < 0.3
            # «Лаура не самая высокая» — без «в классе», иначе 9 слов.
            kind = rng.choices(["yes", "no", "q"], [60, 15, 25])[0]
            g_es, g_ru = ([], "") if kind == "no" else rng.choice(groups)
            art = det("def", s.gn)
            rest = [art, "menos" if less else "más", a.f(s.gn)] + g_es
            words = s.es + (["no"] if kind == "no" else []) + [s.ser] + rest
            if less:
                ru_pred = ["наименее", a.r(s.rg)]
            else:
                ru_pred = [RU_SAMY[s.rg], a.r(s.rg)]
            ru = ru_sent([s.ru, "не" if kind == "no" else ""] + ru_pred + [g_ru], kind == "q")
            wrong = a.wrong(s.gn, no_fem=s.who == "ustedes")
            art_wrong = None if s.who == "ustedes" else det_traps("def", s.gn)[0]
            cands = [art_wrong, wrong[0] if wrong else None, "que"] + pron_traps(s, words, rng)[:1]
            extra = traps(words, cands, 3)
            alts = [[s.ser] + s.es + rest] if kind == "q" else []
            topics = ["super"] + agree_topic(s.gn, a)
            out.append(phrase(ru, words, kind == "q", extra, topics, who=s.who, hint=s.hint, alts=alts,
                              keys=(s.key, ak)))
    return out


def t_super_things(rng) -> list:
    """Esta falda es la más barata de la tienda. / La camisa roja es la más cara. / Este abrigo no es el más caro."""
    out = []
    for np in NPS:
        n = np.noun
        for ak in n.cmp:
            if rng.random() < 0.45:
                continue
            a = ADJ[ak]
            wh = where_of(n)
            g_es, g_ru = rng.choice(wh) if wh and rng.random() < 0.6 else ("", "")
            g_es = g_es.split()
            cols = [c for c in n.adjs if ADJ[c].color]
            col = ADJ[rng.choice(cols)] if cols and not g_es and rng.random() < 0.35 else None
            if col:
                subj = [det("def", np.gn), np.es, col.f(np.gn)]
                ru_subj = [col.r(np.rg), np.nom]
            elif not n.dem:
                subj = [det("def", np.gn), np.es]
                ru_subj = [np.nom]
            else:
                subj = [det("este", np.gn), np.es]
                ru_subj = [RU_DET_NOM["este"][np.rg], np.nom]
            kind = "yes" if g_es else kind_of(rng, 50, 25, 25)
            if g_es and rng.random() < 0.25:
                kind = "q"
            verb = ser3(np.gn)
            rest = [det("def", np.gn), "más", a.f(np.gn)] + g_es
            words = subj + (["no"] if kind == "no" else []) + [verb] + rest
            ru = ru_sent(ru_subj + ["не" if kind == "no" else "", RU_SAMY[np.rg], a.r(np.rg), g_ru], kind == "q")
            cands = [det_traps("def", np.gn)[0], a.wrong(np.gn)[0], "que" if g_es else None,
                     col.wrong(np.gn)[0] if col else det_traps("este", np.gn)[-1]]
            extra = traps(words, cands, 3)
            alts = [[verb] + subj + rest] if kind == "q" else []
            topics = ["super"] + agree_topic(np.gn, a, np) + colors_topic(np, col or a)
            out.append(phrase(ru, words, kind == "q", extra, topics, alts=alts, keys=(np.key, ak)))
    return out


def t_super_noun(rng) -> list:
    """Es la falda más cara de la tienda. / No es el sofá más cómodo. / ¿Es el libro más interesante del año?"""
    out = []
    items = [(np, ak) for np in NPS for ak in np.noun.cmp]
    items += [(NP(Noun("día", None, "m", "день дня день m", None, "time", "largo corto", "largo corto", "año"),
                  False), ak) for ak in ("largo", "corto")]
    items += [(NP(Noun("mes", None, "m", "месяц месяца месяц m", None, "time", "largo corto", "largo corto", "año"),
                  False), "corto")]
    for np, ak in items:
        if (rng.random() < 0.4 and np.noun.cat != "time") or not np.noun.dem:
            continue
        n = np.noun
        a = ADJ[ak]
        wh = [WHERE[w] for w in n.where if w in WHERE]
        g_es, g_ru = rng.choice(wh) if wh and rng.random() < 0.65 else ("", "")
        g_es = g_es.split()
        kind = "yes" if g_es else kind_of(rng, 45, 30, 25)
        if g_es and rng.random() < 0.25:
            kind = "q"
        verb = ser3(np.gn)
        words = (["no"] if kind == "no" else []) + [verb, det("def", np.gn), np.es, "más", a.f(np.gn)] + g_es
        ru = ru_sent(["Это", "не" if kind == "no" else "", RU_SAMY[np.rg], a.r(np.rg), np.nom, g_ru], kind == "q")
        cands = [det_traps("def", np.gn)[0], a.wrong(np.gn)[0], "que" if g_es else "de",
                 "es" if verb == "son" else "son"]
        extra = traps(words, cands, 3)
        topics = ["super"] + agree_topic(np.gn, a, np) + colors_topic(np, a)
        out.append(phrase(ru, words, kind == "q", extra, topics, keys=(np.key, ak)))
    return out


def t_super_questions(rng) -> list:
    """¿Quién es el más alto de la clase? / ¿Qué coche es el más caro? / ¿Qué falda es la más cara de la tienda?"""
    out = []
    for ak in PERSON_ADJ:
        a = ADJ[ak]
        for g_es, g_ru in (([], ""), (["de", "la", "clase"], "в классе"), (["de", "la", "familia"], "в семье")):
            if rng.random() < 0.4:
                continue
            words = ["quién", "es", "el", "más", a.f("m")] + g_es
            ru = ru_sent(["Кто", "самый", a.r("m"), g_ru], True)
            extra = traps(words, ["qué", "los", a.f("mp"), "que"], 3)
            out.append(phrase(ru, words, True, extra, ["super"], keys=("quién", ak)))
    for np in NPS:
        n = np.noun
        if not n.dem:
            continue
        for ak in n.cmp:
            if rng.random() < 0.75:
                continue
            a = ADJ[ak]
            wh = where_of(n)
            g_es, g_ru = rng.choice(wh) if wh and rng.random() < 0.4 else ("", "")
            g_es = g_es.split()
            verb = ser3(np.gn)
            words = ["qué", np.es, verb, det("def", np.gn), "más", a.f(np.gn)] + g_es
            ru = ru_sent([RU_KAKOY[np.rg], np.nom, RU_SAMY[np.rg], a.r(np.rg), g_ru], True)
            extra = traps(words, [det_traps("def", np.gn)[0], a.wrong(np.gn)[0], "quién", "que"], 3)
            topics = ["super"] + agree_topic(np.gn, a, np) + colors_topic(np, a)
            out.append(phrase(ru, words, True, extra, topics, keys=(np.key, ak)))
    return out


def t_super_irreg(rng) -> list:
    """Ana es la mayor de sus hermanas. / Carlos es el mejor alumno de la clase. / Es la peor película del año."""
    out = []
    # el mayor / el menor
    for s in [x for x in pron_subjects() if x.who in ("yo", "tú", "él", "ella", "usted")] + noun_subjects():
        for w in ("mayor", "menor"):
            if rng.random() < 0.45:
                continue
            groups = [g for g in super_groups(s) if g[1] != "в классе"]
            if not groups:
                continue
            g_es, g_ru = rng.choice(groups)
            q = rng.random() < 0.2
            rest = [det("def", s.gn), irr_form(w, s.gn)] + g_es
            words = s.es + [s.ser] + rest
            ru_w = {"mayor": "старш", "menor": "младш"}[w]
            ru_adj_ = {"m": ru_w + "ий", "f": ru_w + "ая", "pl": ru_w + "ие"}[s.rg]
            ru = ru_sent([s.ru, RU_SAMY[s.rg], ru_adj_, g_ru], q)
            it = irr_traps(w, s.gn)
            art_wrong = None if s.who == "ustedes" else det_traps("def", s.gn)[0]
            extra = traps(words, [it[0], art_wrong, it[1], "que"], 3)
            alts = [[s.ser] + s.es + rest] if q else []
            out.append(phrase(ru, words, q, extra, ["super", "irreg"], who=s.who, hint=s.hint, alts=alts,
                              keys=(s.key, w)))
    # el mejor alumno de la clase
    for s in [x for x in pron_subjects() if x.who in ("yo", "tú", "él", "ella")] + \
            [x for x in noun_subjects() if x.kind == "name" or x.es[-1] in ("hermano", "hermana", "amigo", "amiga")]:
        if is_pl(s.gn) or rng.random() < 0.4:
            continue
        w = rng.choice(["mejor", "mejor", "peor"])
        noun_es = "alumno" if s.gn == "m" else "alumna"
        noun_ru = "ученик" if s.gn == "m" else "ученица"
        ru_best = {("mejor", "m"): "лучший", ("mejor", "f"): "лучшая", ("peor", "m"): "худший",
                   ("peor", "f"): "худшая"}[(w, s.gn)]
        words = s.es + [s.ser, det("def", s.gn), w, noun_es, "de", "la", "clase"]
        if len(words) > 8:
            continue
        ru = ru_sent([s.ru + (" —" if s.kind != "pron" else ""), ru_best, noun_ru, "в классе"])
        extra = traps(words, ["más", w + "es", det_traps("def", s.gn)[0], "que"], 3)
        out.append(phrase(ru, words, False, extra, ["super", "irreg"], who=s.who, hint=s.hint, keys=(s.key, w)))
    # Es el mejor hotel del barrio. / Este hotel es el mejor de la ciudad. / ¿Qué hotel es el mejor?
    for np in NPS:
        n = np.noun
        if n.key not in GOOD_BAD:
            continue
        wh = [WHERE[w] for w in n.where if w in WHERE]
        for w in ("mejor", "peor"):
            if rng.random() < 0.35:
                continue
            ru_best = {"mejor": dict(m="лучший", f="лучшая", n="лучшее", pl="лучшие"),
                       "peor": dict(m="худший", f="худшая", n="худшее", pl="худшие")}[w][np.rg]
            g_es, g_ru = rng.choice(wh) if wh and rng.random() < 0.7 else ("", "")
            g_es = g_es.split()
            form = irr_form(w, np.gn)
            verb = ser3(np.gn)
            it = irr_traps(w, np.gn)
            style = rng.choice(["es", "es", "dem", "qué"])
            if style == "es":
                kind = "yes" if g_es else kind_of(rng, 50, 30, 20)
                words = (["no"] if kind == "no" else []) + [verb, det("def", np.gn), form, np.es] + g_es
                ru = ru_sent(["Это", "не" if kind == "no" else "", ru_best, np.nom, g_ru], kind == "q")
                extra = traps(words, [it[0], det_traps("def", np.gn)[0], it[1], "que" if g_es else None], 3)
                out.append(phrase(ru, words, kind == "q", extra, ["super", "irreg"] + colors_topic(np),
                                  keys=(np.key, w)))
            elif style == "dem":
                if g_es == ["del", "año"]:
                    g_es, g_ru = [], ""  # «Этот фильм лучший года» — так не говорят
                q = rng.random() < 0.25
                subj = [det("este", np.gn), np.es]
                rest = [det("def", np.gn), form] + g_es
                words = subj + [verb] + rest
                ru = ru_sent([RU_DET_NOM["este"][np.rg], np.nom, "—", ru_best, g_ru], q)
                extra = traps(words, [it[0], det_traps("def", np.gn)[0], it[1], det_traps("este", np.gn)[-1]], 3)
                alts = [[verb] + subj + rest] if q else []
                out.append(phrase(ru, words, q, extra, ["super", "irreg"] + colors_topic(np), alts=alts,
                                  keys=(np.key, w)))
            elif np.bare_ok:
                words = ["qué", np.es, verb, det("def", np.gn), form]
                ru = ru_sent([RU_KAKOY[np.rg], np.nom, ru_best], True)
                extra = traps(words, [it[0], det_traps("def", np.gn)[0], "quién", it[1]], 3)
                out.append(phrase(ru, words, True, extra, ["super", "irreg"] + colors_topic(np), keys=(np.key, w)))
    # ¿Quién es el mayor de la familia?
    for w, ru_w in (("mayor", "старший"), ("menor", "младший"), ("mejor", None), ("peor", None)):
        for g_es, g_ru in (([], ""), (["de", "la", "familia"], "в семье"), (["de", "la", "clase"], "в классе")):
            if ru_w is None and g_es != ["de", "la", "clase"]:
                continue
            if ru_w is None:
                words = ["quién", "es", "el", w, "alumno"] + g_es
                ru = ru_sent(["Кто", {"mejor": "лучший", "peor": "худший"}[w], "ученик", g_ru], True)
            else:
                words = ["quién", "es", "el", w] + g_es
                ru = ru_sent(["Кто", "самый", ru_w, g_ru], True)
            extra = traps(words, ["más", w + "es", "qué", "que"], 3)
            out.append(phrase(ru, words, True, extra, ["super", "irreg"], keys=("quién", w)))
    return out


# ---------- Сборка ----------

def pick(cands: list, n: int, rng: random.Random) -> list[dict]:
    """n фраз из кандидатов по очереди по ключам: одно слово не повторяется подряд десятки раз."""
    cands = list(cands)
    rng.shuffle(cands)
    use: Counter = Counter()
    ranked = []
    for i, (p, keys) in enumerate(cands):
        r = max((use[k] for k in keys), default=0)
        for k in keys:
            use[k] += 1
        ranked.append((r, i, p))
    ranked.sort(key=lambda x: (x[0], x[1]))
    return [p for _, _, p in ranked[:n]]


PLAN = [  # шаблон, сколько взять
    (t_desc_things, 150),
    (t_desc_people, 110),
    (t_nations, 50),
    (t_two_adj, 40),
    (t_es_un, 50),
    (t_verb_obj, 130),
    (t_noun_color_adj, 45),
    (t_hay, 25),
    (t_what_color, 25),
    (t_comp_dem, 60),
    (t_comp_pairs, 40),
    (t_comp_colors, 30),
    (t_comp_people, 65),
    (t_less_people, 25),
    (t_comp_po, 50),
    (t_comp_questions, 25),
    (t_tan_things, 55),
    (t_tan_people, 60),
    (t_age, 65),
    (t_good_bad, 50),
    (t_super_people, 55),
    (t_super_things, 45),
    (t_super_noun, 50),
    (t_super_questions, 25),
    (t_super_irreg, 50),
]


def words_of(es: str) -> list[str]:
    return es.strip("¿?¡!.").split()


def build() -> list[dict]:
    rng = random.Random(20261219)
    core = json.loads((LESSONS / f"lesson-{LESSON:02d}" / "practice.json").read_text(encoding="utf-8"))["phrases"]
    seen_es = {p["es"] for p in core}
    prompts = {(p["ru"], p.get("hint") or "") for p in core}
    out, dropped = [], Counter()
    for fn, n in PLAN:
        got = 0
        for p in pick(fn(rng), 10 ** 6, rng):
            if got >= n:
                break
            words = words_of(p["es"])
            if len(words) > 8 or len(words) + len(p["extra"]) > 12:
                dropped["длинная"] += 1
                continue
            if len(p["extra"]) < 2:
                dropped["мало ловушек"] += 1
                continue
            if p["es"] in seen_es:
                dropped["повтор"] += 1
                continue
            key = (p["ru"], p.get("hint") or "")
            if key in prompts:
                dropped["тот же русский"] += 1
                continue
            seen_es.add(p["es"])
            prompts.add(key)
            out.append(p)
            got += 1
        if got < n:
            print(f"  {fn.__name__}: набрано {got} из {n}")
    if dropped:
        print("  генератор пропустил:", dict(dropped))
    return out


if __name__ == "__main__":
    save(LESSON, build())
