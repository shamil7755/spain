"""Урок 7: без артикля; мой, этот, много.

Фразы строятся из шаблонов. Для каждого слова записаны испанский род и число и русские формы
(падежи; мой/моя/моё/мои — по русскому роду: «наш дом» — nuestra casa). Конструкции:
  job      — ser + профессия, все лица: Soy profesor. ¿Eres camarera? Ella es abogada.
             Mi amigo es doctor.
  nation   — ser + национальность, ser de + страна: Soy rusa. ¿Sois italianos? Soy de Rusia.
             Национальность людей и вещей: Aquellos estudiantes son ingleses. Este coche es alemán.
  general  — глагол + существительное без артикля («вообще»): Bebo café. ¿Tenéis coche?
             Laura siempre lleva pendientes. No tengo anillos de oro.
  material — de + материал: La mesa es de madera. ¿De qué es tu anillo? Compro un anillo de plata.
  poss     — mi, tu, su, nuestro, vuestro: Vendo mi coche. ¿Dónde están tus llaves? Es nuestra casa.
  dem      — este, ese, aquel: Vivo en este barrio. ¿Ves aquella casa? Esta llave es de metal.
  much     — числа, mucho/poco, cuánto: Tengo dos llaves. Bebo mucha agua. ¿Cuántos amigos tienes?
             Trabajo mucho. En mi barrio hay muchas tiendas.

Местоимение — как в основных фразах урока: без него у yo, tú, nosotros, vosotros (Soy rusa.
¿Bebéis cerveza?); в «ser + кто» ещё и у ellos/ellas, если род виден по слову (Son ingleses.
Son italianas.). él/ella — местоимение или имя; usted, ustedes — всегда с местоимением.

    python -I -X utf8 tools/practice_gen/lesson_07.py
"""
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import PERSONS, TWIN, WHO, P, cap, confused_forms, present, ru_form, save  # noqa: E402

# ---------- Лица ----------

U = {"yo": "у меня", "tú": "у тебя", "él": "у него", "ella": "у неё", "usted": "у Вас",
     "nosotros": "у нас", "nosotras": "у нас", "vosotros": "у вас", "vosotras": "у вас",
     "ellos": "у них", "ellas": "у них", "ustedes": "у Вас"}
FEM_P = {"ella", "nosotras", "vosotras", "ellas"}
PLUR_P = {"nosotros", "nosotras", "vosotros", "vosotras", "ellos", "ellas", "ustedes"}
DROP = {"yo", "tú", "nosotros", "vosotros"}  # в глагольных фразах — без местоимения
WOMEN_ONLY = "только женщины"

# Имена: испанское, русское, «у кого» (родительный).
MEN = [("Pedro", "Педро", "Педро"), ("Pablo", "Пабло", "Пабло"), ("Luis", "Луис", "Луиса"),
       ("José", "Хосе", "Хосе"), ("Juan", "Хуан", "Хуана"), ("Carlos", "Карлос", "Карлоса"),
       ("Jorge", "Хорхе", "Хорхе"), ("Miguel", "Мигель", "Мигеля"), ("Antonio", "Антонио", "Антонио"),
       ("Javier", "Хавьер", "Хавьера"), ("Diego", "Диего", "Диего"), ("Tomás", "Томас", "Томаса"),
       ("Sergio", "Серхио", "Серхио"), ("Raúl", "Рауль", "Рауля")]
WOMEN = [("María", "Мария", "Марии"), ("Ana", "Ана", "Аны"), ("Laura", "Лаура", "Лауры"),
         ("Marta", "Марта", "Марты"), ("Clara", "Клара", "Клары"), ("Lucía", "Лусия", "Лусии"),
         ("Elena", "Елена", "Елены"), ("Sofía", "София", "Софии"), ("Carmen", "Кармен", "Кармен"),
         ("Isabel", "Исабель", "Исабель"), ("Paula", "Паула", "Паулы"), ("Rosa", "Роса", "Росы")]

# ---------- Глаголы: 6 испанских форм и 6 русских (я, ты, он, мы, вы, они) ----------


def V(inf, ru, forms=None):
    return {"es": inf, "forms": forms.split() if forms else present(inf), "ru": ru.split()}


VB = {
    "ser": V("ser", "являюсь являешься является являемся являетесь являются", "soy eres es somos sois son"),
    "estar": V("estar", "нахожусь находишься находится находимся находитесь находятся",
               "estoy estás está estamos estáis están"),
    "tener": V("tener", "имею имеешь имеет имеем имеете имеют", "tengo tienes tiene tenemos tenéis tienen"),
    "beber": V("beber", "пью пьёшь пьёт пьём пьёте пьют"),
    "comer": V("comer", "ем ешь ест едим едите едят"),
    "comprar": V("comprar", "покупаю покупаешь покупает покупаем покупаете покупают"),
    "vender": V("vender", "продаю продаёшь продаёт продаём продаёте продают"),
    "buscar": V("buscar", "ищу ищешь ищет ищем ищете ищут"),
    "llevar": V("llevar", "ношу носишь носит носим носите носят"),
    "escribir": V("escribir", "пишу пишешь пишет пишем пишете пишут"),
    "leer": V("leer", "читаю читаешь читает читаем читаете читают"),
    "estudiar": V("estudiar", "изучаю изучаешь изучает изучаем изучаете изучают"),
    "estudiar_en": V("estudiar", "учусь учишься учится учимся учитесь учатся"),
    "querer": V("querer", "хочу хочешь хочет хотим хотите хотят", "quiero quieres quiere queremos queréis quieren"),
    "perder": V("perder", "теряю теряешь теряет теряем теряете теряют", "pierdo pierdes pierde perdemos perdéis pierden"),
    "dejar": V("dejar", "оставляю оставляешь оставляет оставляем оставляете оставляют"),
    "traer": V("traer", "приношу приносишь приносит приносим приносите приносят", "traigo traes trae traemos traéis traen"),
    "guardar": V("guardar", "храню хранишь хранит храним храните хранят"),
    "vivir": V("vivir", "живу живёшь живёт живём живёте живут"),
    "trabajar": V("trabajar", "работаю работаешь работает работаем работаете работают"),
    "conocer": V("conocer", "знаю знаешь знает знаем знаете знают", "conozco conoces conoce conocemos conocéis conocen"),
    "ver": V("ver", "вижу видишь видит видим видите видят", "veo ves ve vemos veis ven"),
    "cerrar": V("cerrar", "закрываю закрываешь закрывает закрываем закрываете закрывают",
                "cierro cierras cierra cerramos cerráis cierran"),
    "abrir": V("abrir", "открываю открываешь открывает открываем открываете открывают"),
    "hablar": V("hablar", "говорю говоришь говорит говорим говорите говорят"),
    "viajar": V("viajar", "путешествую путешествуешь путешествует путешествуем путешествуете путешествуют"),
    "descansar": V("descansar", "отдыхаю отдыхаешь отдыхает отдыхаем отдыхаете отдыхают"),
    "pasear": V("pasear", "гуляю гуляешь гуляет гуляем гуляете гуляют"),
    "correr": V("correr", "бегаю бегаешь бегает бегаем бегаете бегают"),
    "bailar": V("bailar", "танцую танцуешь танцует танцуем танцуете танцуют"),
    "cantar": V("cantar", "пою поёшь поёт поём поёте поют"),
}

# ---------- Существительные ----------
# es/pl — испанские формы, g — испанский род; ru — «им. род. вин. пред.» ед. ч., rg — русский род
# (m/f/n), rpl — те же падежи мн. ч.; loc — «в» или «на» (где); anim — одушевлённое (вин. = род.).


def N(es, pl, g, ru, rg, rpl=None, loc="в", **kw):
    d = {"es": es, "pl": pl, "g": g, "ru": ru.split(), "rg": rg, "rpl": rpl.split() if rpl else None, "loc": loc}
    d.update(kw)
    return d


NOUN = {
    # урок 7
    "llave": N("llave", "llaves", "f", "ключ ключа ключ ключе", "m", "ключи ключей ключи ключах"),
    "pared": N("pared", "paredes", "f", "стена стены стену стене", "f", "стены стен стены стенах", "на"),
    "novela": N("novela", "novelas", "f", "роман романа роман романе", "m", "романы романов романы романах"),
    "amiga": N("amiga", "amigas", "f", "подруга подруги подругу подруге", "f", "подруги подруг подруг подругах",
               anim=True),
    "amigo": N("amigo", "amigos", "m", "друг друга друга друге", "m", "друзья друзей друзей друзьях", anim=True),
    "pulsera": N("pulsera", "pulseras", "f", "браслет браслета браслет браслете", "m",
                 "браслеты браслетов браслеты браслетах"),
    "cadena": N("cadena", "cadenas", "f", "цепочка цепочки цепочку цепочке", "f",
                "цепочки цепочек цепочки цепочках"),
    "calle": N("calle", "calles", "f", "улица улицы улицу улице", "f", "улицы улиц улицы улицах", "на"),
    "piso": N("piso", "pisos", "m", "квартира квартиры квартиру квартире", "f", "квартиры квартир квартиры квартирах"),
    "coche": N("coche", "coches", "m", "машина машины машину машине", "f", "машины машин машины машинах"),
    "anillo": N("anillo", "anillos", "m", "кольцо кольца кольцо кольце", "n", "кольца колец кольца кольцах"),
    "barrio": N("barrio", "barrios", "m", "район района район районе", "m", "районы районов районы районах"),
    "pendientes": N("pendiente", "pendientes", "m", "серьга серьги серьгу серьге", "f",
                    "серьги серёг серьги серьгах", only_pl=True),
    "libro": N("libro", "libros", "m", "книга книги книгу книге", "f", "книги книг книги книгах"),
    # урок 6: дом
    "casa": N("casa", "casas", "f", "дом дома дом доме", "m", "дома домов дома домах"),
    "mesa": N("mesa", "mesas", "f", "стол стола стол столе", "m", "столы столов столы столах", "на"),
    "silla": N("silla", "sillas", "f", "стул стула стул стуле", "m", "стулья стульев стулья стульях"),
    "ventana": N("ventana", "ventanas", "f", "окно окна окно окне", "n", "окна окон окна окнах"),
    "puerta": N("puerta", "puertas", "f", "дверь двери дверь двери", "f", "двери дверей двери дверях"),
    "cama": N("cama", "camas", "f", "кровать кровати кровать кровати", "f", "кровати кроватей кровати кроватях"),
    "estanteria": N("estantería", "estanterías", "f", "полка полки полку полке", "f", "полки полок полки полках", "на"),
    "mesilla": N("mesilla", "mesillas", "f", "тумбочка тумбочки тумбочку тумбочке", "f",
                 "тумбочки тумбочек тумбочки тумбочках"),
    "armario": N("armario", "armarios", "m", "шкаф шкафа шкаф шкафу", "m", "шкафы шкафов шкафы шкафах"),
    "sillon": N("sillón", "sillones", "m", "кресло кресла кресло кресле", "n", "кресла кресел кресла креслах"),
    "catedral": N("catedral", "catedrales", "f", "собор собора собор соборе", "m", "соборы соборов соборы соборах"),
    # урок 6: город
    "banco": N("banco", "bancos", "m", "банк банка банк банке", "m", "банки банков банки банках"),
    "hotel": N("hotel", "hoteles", "m", "отель отеля отель отеле", "m", "отели отелей отели отелях"),
    "restaurante": N("restaurante", "restaurantes", "m", "ресторан ресторана ресторан ресторане", "m",
                     "рестораны ресторанов рестораны ресторанах"),
    "bar": N("bar", "bares", "m", "бар бара бар баре", "m", "бары баров бары барах"),
    "hospital": N("hospital", "hospitales", "m", "больница больницы больницу больнице", "f",
                  "больницы больниц больницы больницах"),
    "museo": N("museo", "museos", "m", "музей музея музей музее", "m", "музеи музеев музеи музеях"),
    "teatro": N("teatro", "teatros", "m", "театр театра театр театре", "m", "театры театров театры театрах"),
    "supermercado": N("supermercado", "supermercados", "m", "супермаркет супермаркета супермаркет супермаркете", "m",
                      "супермаркеты супермаркетов супермаркеты супермаркетах"),
    "mercado": N("mercado", "mercados", "m", "рынок рынка рынок рынке", "m", "рынки рынков рынки рынках", "на"),
    "parque": N("parque", "parques", "m", "парк парка парк парке", "m", "парки парков парки парках"),
    "colegio": N("colegio", "colegios", "m", "школа школы школу школе", "f", "школы школ школы школах"),
    "tienda": N("tienda", "tiendas", "f", "магазин магазина магазин магазине", "m",
                "магазины магазинов магазины магазинах"),
    "farmacia": N("farmacia", "farmacias", "f", "аптека аптеки аптеку аптеке", "f", "аптеки аптек аптеки аптеках"),
    "cafeteria": N("cafetería", "cafeterías", "f", "кафе кафе кафе кафе", "n", "кафе кафе кафе кафе"),
    "universidad": N("universidad", "universidades", "f", "университет университета университет университете", "m",
                     "университеты университетов университеты университетах"),
    "ciudad": N("ciudad", "ciudades", "f", "город города город городе", "m", "города городов города городах"),
    "plaza": N("plaza", "plazas", "f", "площадь площади площадь площади", "f", "площади площадей площади площадях",
               "на"),
    # «вообще»: еда и предметы учёбы — без множественного числа
    "cafe": N("café", None, "m", "кофе кофе кофе кофе", "m", mass=True),
    "agua": N("agua", None, "f", "вода воды воду воде", "f", mass=True, art="el"),
    "leche": N("leche", None, "f", "молоко молока молоко молоке", "n", mass=True),
    "carne": N("carne", None, "f", "мясо мяса мясо мясе", "n", mass=True),
    "cerveza": N("cerveza", None, "f", "пиво пива пиво пиве", "n", mass=True),
    "pan": N("pan", None, "m", "хлеб хлеба хлеб хлебе", "m", mass=True),
    "fisica": N("física", None, "f", "физика физики физику физике", "f", mass=True),
    "quimica": N("química", None, "f", "химия химии химию химии", "f", mass=True),
}

CASE = {"nom": 0, "gen": 1, "acc": 2, "prep": 3}


def es_n(n, pl):
    return n["pl"] if pl else n["es"]


def ru_n(n, pl, case="nom"):
    return (n["rpl"] if pl else n["ru"])[CASE[case]]


def rg(n, pl):
    """Русский род для согласования: m/f/n или pl."""
    return "pl" if pl else n["rg"]


# ---------- Испанские определители ----------

ART = {("m", False): "el", ("f", False): "la", ("m", True): "los", ("f", True): "las"}
INDEF = {("m", False): "un", ("f", False): "una", ("m", True): "unos", ("f", True): "unas"}
DEM = {"este": ("este", "esta", "estos", "estas"), "ese": ("ese", "esa", "esos", "esas"),
       "aquel": ("aquel", "aquella", "aquellos", "aquellas")}


def es_art(n, pl):
    if not pl and n.get("art"):
        return n["art"]
    return ART[(n["g"], pl)]


def es_poss(owner, g, pl):
    """owner: yo, tú, su, nosotros, vosotros."""
    if owner in ("yo", "tú", "su"):
        return {"yo": "mi", "tú": "tu", "su": "su"}[owner] + ("s" if pl else "")
    return {"nosotros": "nuestr", "vosotros": "vuestr"}[owner] + ("o" if g == "m" else "a") + ("s" if pl else "")


def es_dem(d, g, pl):
    return DEM[d][(2 if pl else 0) + (1 if g == "f" else 0)]


def es_det(det, n, pl):
    """det: ("art",), ("poss", owner), ("dem", d)."""
    if det[0] == "art":
        return es_art(n, pl)
    if det[0] == "poss":
        return es_poss(det[1], n["g"], pl)
    return es_dem(det[1], n["g"], pl)


# ---------- Русские определители ----------

GI = {"m": 0, "f": 1, "n": 2, "pl": 3}
_MOY = {"nom": ("мой", "моя", "моё", "мои"), "acc": ("мой", "мою", "моё", "мои"),
        "prep": ("моём", "моей", "моём", "моих"), "gen": ("моего", "моей", "моего", "моих")}
_NASH = {"nom": ("наш", "наша", "наше", "наши"), "acc": ("наш", "нашу", "наше", "наши"),
         "prep": ("нашем", "нашей", "нашем", "наших"), "gen": ("нашего", "нашей", "нашего", "наших")}
_ETOT = {"nom": ("этот", "эта", "это", "эти"), "acc": ("этот", "эту", "это", "эти"),
         "prep": ("этом", "этой", "этом", "этих"), "gen": ("этого", "этой", "этого", "этих")}
_TOT = {"nom": ("тот", "та", "то", "те"), "acc": ("тот", "ту", "то", "те"),
        "prep": ("том", "той", "том", "тех"), "gen": ("того", "той", "того", "тех")}


def ru_det(kind, g, case="nom", anim=False):
    """kind: my your self our yourpl Your his her their this that yon; g: m/f/n/pl."""
    if anim and case == "acc" and g in ("m", "pl"):
        case = "gen"
    i = GI[g]
    if kind in ("his", "her", "their"):
        return {"his": "его", "her": "её", "their": "их"}[kind]
    if kind in ("my", "your", "self"):
        w = _MOY[case][i]
        return {"my": w, "your": "тв" + w[1:], "self": "св" + w[1:]}[kind]
    if kind in ("our", "yourpl", "Your"):
        w = _NASH[case][i]
        return {"our": w, "yourpl": "в" + w[1:], "Your": "В" + w[1:]}[kind]
    if kind == "this":
        return _ETOT[case][i]
    if kind == "that":
        return _TOT[case][i]
    return "вон " + _TOT[case][i]


# Владелец: испанское слово (es_poss), русское (ru_det) и подсказка.
OWNER = {
    "yo": ("yo", "my", None), "tú": ("tú", "your", None),
    "él": ("su", "his", None), "ella": ("su", "her", None), "ellos": ("su", "their", None),
    "usted": ("su", "Your", "вежливо, одному"), "ustedes": ("su", "Your", "вежливо, нескольким"),
    "nosotros": ("nosotros", "our", None), "vosotros": ("vosotros", "yourpl", "друзьям"),
}
SU_OWNERS = ["él", "ella", "ellos", "usted", "ustedes"]
# Указательные: русское слово и подсказка (ese — «рядом с тобой», как в основных фразах).
DEM_RU = {"este": ("this", None), "ese": ("that", "рядом с тобой"), "aquel": ("yon", None)}


PERSONAL = {"anillo", "pulsera", "cadena", "pendientes"}  # украшения: у нескольких хозяев — мн. ч.


def plural_owner(o):
    """Хозяев несколько: наш, ваш, их, Ваш (нескольким)."""
    return o[1] in ("our", "yourpl", "their") or (o[1] == "Your" and o[2] == "вежливо, нескольким")


def owner_pick(rng, owner):
    """owner: yo, tú, su, nosotros, vosotros → (es-владелец, ru-вид, подсказка). su — случайный из его/её/их/Ваш."""
    if owner == "su":
        return OWNER[rng.choice(SU_OWNERS)]
    return OWNER[owner]


def det_ru(det, n, pl, case, rng_owner=None):
    """Русский определитель к det (для poss — уже выбранный вид owner)."""
    g = rg(n, pl)
    if det[0] == "art":
        return "", None
    if det[0] == "poss":
        _, kind, hint = rng_owner
        return ru_det(kind, g, case, n.get("anim", False)), hint
    kind, hint = DEM_RU[det[1]]
    return ru_det(kind, g, case, n.get("anim", False)), hint


# ---------- Национальности, профессии, материалы ----------

NAT = [
    # он, она, они, только женщины; русские: он, она, они, только женщины; прилагательное m f n pl;
    # страна и «из …»
    dict(es=("ruso", "rusa", "rusos", "rusas"), ru=("русский", "русская", "русские", "русские"),
         adj=("русский", "русская", "русское", "русские"), country=("Rusia", "России")),
    dict(es=("español", "española", "españoles", "españolas"), ru=("испанец", "испанка", "испанцы", "испанки"),
         adj=("испанский", "испанская", "испанское", "испанские"), country=("España", "Испании")),
    dict(es=("inglés", "inglesa", "ingleses", "inglesas"), ru=("англичанин", "англичанка", "англичане", "англичанки"),
         adj=("английский", "английская", "английское", "английские"), country=("Inglaterra", "Англии")),
    dict(es=("francés", "francesa", "franceses", "francesas"),
         ru=("француз", "француженка", "французы", "француженки"),
         adj=("французский", "французская", "французское", "французские"), country=("Francia", "Франции")),
    dict(es=("italiano", "italiana", "italianos", "italianas"), ru=("итальянец", "итальянка", "итальянцы", "итальянки"),
         adj=("итальянский", "итальянская", "итальянское", "итальянские"), country=("Italia", "Италии")),
    dict(es=("alemán", "alemana", "alemanes", "alemanas"), ru=("немец", "немка", "немцы", "немки"),
         adj=("немецкий", "немецкая", "немецкое", "немецкие"), country=("Alemania", "Германии")),
]

JOBS = [
    (("abogado", "abogada", "abogados", "abogadas"), ("адвокат", "адвокат", "адвокаты", "адвокаты")),
    (("profesor", "profesora", "profesores", "profesoras"),
     ("преподаватель", "преподаватель", "преподаватели", "преподаватели")),
    (("traductor", "traductora", "traductores", "traductoras"), ("переводчик", "переводчица", "переводчики", "переводчицы")),
    (("programador", "programadora", "programadores", "programadoras"),
     ("программист", "программист", "программисты", "программисты")),
    (("doctor", "doctora", "doctores", "doctoras"), ("врач", "врач", "врачи", "врачи")),
    (("peluquero", "peluquera", "peluqueros", "peluqueras"), ("парикмахер", "парикмахер", "парикмахеры", "парикмахеры")),
    (("estudiante", "estudiante", "estudiantes", "estudiantes"), ("студент", "студентка", "студенты", "студентки")),
    (("economista", "economista", "economistas", "economistas"), ("экономист", "экономист", "экономисты", "экономисты")),
    (("cocinero", "cocinera", "cocineros", "cocineras"), ("повар", "повар", "повара", "повара")),
    (("camarero", "camarera", "camareros", "camareras"), ("официант", "официантка", "официанты", "официантки")),
    (("dependiente", "dependienta", "dependientes", "dependientas"), ("продавец", "продавщица", "продавцы", "продавщицы")),
    (("periodista", "periodista", "periodistas", "periodistas"), ("журналист", "журналистка", "журналисты", "журналистки")),
    (("maestro", "maestra", "maestros", "maestras"), ("учитель", "учительница", "учителя", "учительницы")),
]

# Материал: «из чего» (родительный) и прилагательное m f n pl, вин. ж. р., род. мн.
MAT = {
    "madera": ("дерева", ("деревянный", "деревянная", "деревянное", "деревянные"), "деревянную", "деревянных"),
    "piedra": ("камня", ("каменный", "каменная", "каменное", "каменные"), "каменную", "каменных"),
    "plata": ("серебра", ("серебряный", "серебряная", "серебряное", "серебряные"), "серебряную", "серебряных"),
    "metal": ("металла", ("металлический", "металлическая", "металлическое", "металлические"), "металлическую",
              "металлических"),
    "oro": ("золота", ("золотой", "золотая", "золотое", "золотые"), "золотую", "золотых"),
    "vidrio": ("стекла", ("стеклянный", "стеклянная", "стеклянное", "стеклянные"), "стеклянную", "стеклянных"),
}


def mat_adj(mat, g, case="nom"):
    """Прилагательное материала по русскому роду g (m/f/n/pl): nom, acc (неодуш.), gen (только мн.)."""
    _, nom, f_acc, gen_pl = MAT[mat]
    if case == "acc" and g == "f":
        return f_acc
    if case == "gen":
        return gen_pl
    return nom[GI[g]]


def g_index(g, pl):
    return (2 if pl else 0) + (1 if g == "f" else 0)


# ---------- Сборка фраз ----------


def words_of(es: str) -> list[str]:
    return es.strip("¿¡?!.").split()


def sentence(words, kind):
    body = cap(" ".join(w for w in words if w))
    return f"¿{body}?" if kind == "q" else f"{body}."


def ru_sentence(words, kind):
    text = " ".join(w for w in words if w)
    return cap(text) + ("?" if kind == "q" else ".")


def traps(es, cands, n=3):
    """До n ловушек по порядку из cands: без слов ответа и без повторов."""
    ans = {w.lower() for w in words_of(es)}
    out = []
    for c in cands:
        if c and c.lower() not in ans and c not in out:
            out.append(c)
        if len(out) >= n:
            break
    return out


def subj_verb(who, rng, pron_only=False):
    """Подлежащее глагольной фразы: es — слова (пусто у yo, tú, nosotros, vosotros), ru — кто,
    u — «у кого», name — имя (Pedro) вместо él/ella."""
    if who in ("él", "ella") and not pron_only and rng.random() < 0.5:
        es, ru, gen = rng.choice(MEN if who == "él" else WOMEN)
        return {"es": [es], "ru": ru, "u": f"у {gen}", "name": True}
    es = [] if who in DROP else [who]
    return {"es": es, "ru": PERSONS[who]["ru"], "u": U[who], "name": False}


def verb_phrase(who, s, vkey, kind, es_pre=(), es_post=(), ru_pre=(), ru_post=(), ru_subj=None):
    """«кто + (no) + глагол + …»: es, alt, ru, форма глагола. es_pre — слово перед глаголом (siempre).
    Вопрос с подлежащим: alt — глагол впереди (¿Bebe Pedro café?), с siempre — siempre после глагола."""
    v = VB[vkey]
    form = v["forms"][PERSONS[who]["form"]]
    neg = kind == "no"
    es_words = list(s["es"]) + list(es_pre) + (["no"] if neg else []) + [form] + list(es_post)
    es = sentence(es_words, kind)
    alt = None
    if es_pre and not neg:
        alt = [sentence(list(s["es"]) + [form] + list(es_pre) + list(es_post), kind)]
    elif kind == "q" and s["es"]:
        alt = [sentence([form] + list(s["es"]) + list(es_post), kind)]
    subj = s["ru"] if ru_subj is None else ru_subj
    ru_words = [subj] + list(ru_pre) + (["не"] if neg else []) + [ru_form(v["ru"], who)] + list(ru_post)
    return es, alt, ru_sentence(ru_words, kind), form


def verb_traps(vkey, who, es, n=2):
    ans = {w.lower() for w in words_of(es)}
    return confused_forms(VB[vkey]["forms"], who, n, exclude=ans)


def twin_trap(who, s):
    """Пара-местоимение (он ↔ она, мы — только женщины → nosotros), если местоимение есть в фразе."""
    if s["es"] and not s["name"]:
        return TWIN.get(who)
    return None


# «Мы …?» звучит естественно, только когда это предложение: ¿Compramos pan? ¿Vendemos nuestro coche?
WE_Q = {"comprar", "buscar", "beber", "comer", "vender", "dejar"}
# «Вы хотите …» — только вопросом: «Вы хотите воды.» никто не говорит.
ASK_ONLY = {"querer": {"tú", "usted", "vosotros", "vosotras", "ustedes"}}


def kinds_for(who, allowed=("yes", "no", "q"), vkey=None):
    """Виды фраз для лица: у «я» нет вопроса, у «мы» — только в WE_Q; querer к «ты, вы» — только вопрос."""
    if who in ASK_ONLY.get(vkey, ()) and "q" in allowed:
        return ["q"]
    if who == "yo" or (who in ("nosotros", "nosotras") and vkey not in WE_Q):
        return [k for k in allowed if k not in ("q", "where")]
    return list(allowed)


def pick_kinds(rng, kinds, two=0.35):
    k = 2 if len(kinds) > 1 and rng.random() < two else 1
    return rng.sample(kinds, k)


# ---------- job, nation: ser + кто ----------


def identity(rng, es4, ru4, topic, two=0.35):
    """ser + профессия или национальность, все лица: Soy rusa. ¿Eres camarero? Ella es abogada.
    es4, ru4 — формы «он, она, они, только женщины»."""
    out = []
    ser = VB["ser"]["forms"]
    for who in WHO:
        pl = who in PLUR_P
        genders = ["f"] if who in FEM_P else ["m"]
        # «я, ты, Вы» — женский род, только если он виден и по-русски, и по-испански.
        if who in ("yo", "tú", "usted") and es4[0] != es4[1] and ru4[0] != ru4[1]:
            genders.append("f")
        if who == "ustedes" and es4[2] != es4[3] and ru4[2] != ru4[3]:
            genders.append("f")
        for g in genders:
            i, j, k = g_index(g, pl), g_index("m" if g == "f" else "f", pl), g_index(g, not pl)
            pred, pred_ru = es4[i], ru4[i]
            same_es, same_ru = es4[i] == es4[j], ru4[i] == ru4[j]
            name = None
            if who in ("él", "ella"):
                if rng.random() < 0.5:
                    name = rng.choice(MEN if who == "él" else WOMEN)
                subj = [name[0]] if name else [who]
            elif who in ("usted", "ustedes") or (who in FEM_P and same_es):
                subj = [who]  # Nosotras somos estudiantes. — без местоимения было бы как у nosotros
            else:
                subj = []
            hint = PERSONS[who].get("hint")
            if who in ("nosotras", "ellas") and not same_ru:
                hint = None  # «Мы испанки.» — и так видно, что только женщины
            ru_subj = name[1] if name else PERSONS[who]["ru"]
            allowed = ["yes", "no"] if who in ("yo", "nosotros", "nosotras") else ["yes", "no", "q"]
            for kind in pick_kinds(rng, allowed):
                form = ser[PERSONS[who]["form"]]
                es = sentence(subj + (["no"] if kind == "no" else []) + [form, pred], kind)
                alt = None
                if kind == "q" and subj:
                    alt = [sentence([form, pred] + subj if name else [form] + subj + [pred], kind)]
                if kind == "no":
                    ru_words = [ru_subj, "не", pred_ru]
                elif name:
                    ru_words = [ru_subj, "—", pred_ru]
                else:
                    ru_words = [ru_subj, pred_ru]
                ru = ru_sentence(ru_words, kind)
                # Ловушки: артикль; другой род (если по-русски он виден) или другое число; форма ser.
                gender_ok = not same_es and (who in FEM_P or who == "él" or not same_ru)
                other = ([es4[j]] if gender_ok else []) + ([es4[k]] if es4[k] != pred else [])
                rng.shuffle(other)
                cands = [INDEF[(g, pl)]] + other[:1] + verb_traps("ser", who, es, 1)
                if subj and not name and TWIN.get(who):
                    cands.append(TWIN[who])
                out.append(P(ru, es, traps(es, cands, 4), who=who, verb="ser", topics=[topic], hint=hint, alt=alt))
    return out


def pair_names(rng, g):
    """Двое: m — мужчина и женщина или двое мужчин, f — две женщины."""
    if g == "f":
        a, b = rng.sample(WOMEN, 2)
    elif rng.random() < 0.6:
        a, b = rng.choice(WOMEN), rng.choice(MEN)
        if rng.random() < 0.5:
            a, b = b, a
    else:
        a, b = rng.sample(MEN, 2)
    return [a[0], "y", b[0]], f"{a[1]} и {b[1]}"


def pair_pred(rng, es4, ru4, topic):
    """María y Carlos son cocineros. Ana y Marta no son italianas."""
    out = []
    for g in ("m", "f"):
        es_subj, ru_subj = pair_names(rng, g)
        i, j = g_index(g, True), g_index("m" if g == "f" else "f", True)
        kind = rng.choice(["yes", "no", "q"])
        es = sentence(es_subj + (["no"] if kind == "no" else []) + ["son", es4[i]], kind)
        alt = [sentence(["son", es4[i]] + es_subj, kind)] if kind == "q" else None
        ru = ru_sentence([ru_subj, "не" if kind == "no" else "—", ru4[i]], kind)
        cands = [INDEF[(g, True)]] + ([es4[j]] if es4[j] != es4[i] else [es4[g_index(g, False)]]) + ["es"]
        out.append(P(ru, es, traps(es, cands), who="ellas" if g == "f" else "ellos", verb="ser", topics=[topic], alt=alt))
    return out


def friend_pred(rng, es4, ru4, topic, variants=(("amigo", False), ("amiga", False), ("amigo", True), ("amiga", True))):
    """Mi amigo es doctor. ¿Tu amiga es rusa? Nuestros amigos no son camareros."""
    out = []
    for key, pl in variants:
        n = NOUN[key]
        g = n["g"]
        owner = rng.choice(["yo", "tú", "su", "nosotros", "vosotros"])
        o = owner_pick(rng, owner)
        poss = es_poss(o[0], g, pl)
        i, j, k = g_index(g, pl), g_index("m" if g == "f" else "f", pl), g_index(g, not pl)
        form = "son" if pl else "es"
        kind = rng.choice(["yes", "no", "q"] if owner in ("tú", "su", "vosotros") else ["yes", "no"])
        subj = [poss, es_n(n, pl)]
        es = sentence(subj + (["no"] if kind == "no" else []) + [form, es4[i]], kind)
        alt = [sentence([form, es4[i]] + subj, kind)] if kind == "q" else None
        det, hint = det_ru(("poss",), n, pl, "nom", o)
        ru = ru_sentence([det, ru_n(n, pl), "не" if kind == "no" else "—", ru4[i]], kind)
        other_poss = es_poss(o[0], g, not pl)
        cands = [es4[j] if es4[j] != es4[i] else es4[k], other_poss, INDEF[(g, pl)], "son" if not pl else "es"]
        out.append(P(ru, es, traps(es, cands, 3), who=("ellas" if g == "f" else "ellos") if pl else ("ella" if g == "f" else "él"),
                     verb="ser", topics=[topic, "poss"], hint=hint, alt=alt))
    return out


def job(rng):
    out = []
    for es4, ru4 in JOBS:
        out += identity(rng, es4, ru4, "job", two=0.3)
        out += pair_pred(rng, es4, ru4, "job")
        out += friend_pred(rng, es4, ru4, "job")
    return out


# Профессии для «Этот официант — итальянец.»: женский род — только где он виден по-русски.
DEM_PEOPLE = [(es4, ru4, ru4[0] != ru4[1]) for es4, ru4 in JOBS]


def dem_people(rng, nat):
    """Este camarero es italiano. Aquellas estudiantes no son inglesas."""
    out = []
    for _ in range(3):
        es4, ru4, fem_ok = rng.choice(DEM_PEOPLE)
        pl = rng.random() < 0.45
        g = "f" if fem_ok and rng.random() < 0.5 else "m"
        if g == "f" and pl and ru4[2] == ru4[3]:
            g = "m"
        d = rng.choice(["este", "este", "aquel", "aquel", "ese"])
        i, j = g_index(g, pl), g_index("m" if g == "f" else "f", pl)
        noun_es, noun_ru = es4[i], ru4[i]
        kind = rng.choice(["yes", "no", "q"])
        form = "son" if pl else "es"
        det_es = es_dem(d, g, pl)
        nat_es, nat_ru = nat["es"][i], nat["ru"][i]
        es = sentence([det_es, noun_es] + (["no"] if kind == "no" else []) + [form, nat_es], kind)
        alt = [sentence([form, nat_es, det_es, noun_es], kind)] if kind == "q" else None
        kind_ru, hint = DEM_RU[d]
        det = ru_det(kind_ru, "pl" if pl else ("f" if g == "f" else "m"))
        ru = ru_sentence([det, noun_ru, "не" if kind == "no" else "—", nat_ru], kind)
        cands = [nat["es"][j], es_dem(d, "m" if g == "f" else "f", pl), INDEF[(g, pl)]]
        if d != "ese":
            cands.insert(2, es_dem("este" if d == "aquel" else "aquel", g, pl))
        out.append(P(ru, es, traps(es, cands, 3), who=("ellas" if g == "f" else "ellos") if pl else ("ella" if g == "f" else "él"),
                     verb="ser", topics=["nation", "dem"], hint=hint, alt=alt))
    return out


def origin(rng, nat):
    """Soy de Rusia. ¿Eres de Francia? Pedro no es de Italia."""
    out = []
    country, ru_country = nat["country"]
    persons = ["yo", "tú", "él", "ella", "usted", "nosotros", "vosotros", "ellos", "ustedes"]
    for who in rng.sample(persons, 5):
        name = rng.choice(MEN if who == "él" else WOMEN) if who in ("él", "ella") and rng.random() < 0.5 else None
        subj = [name[0]] if name else ([who] if who in ("él", "ella", "usted", "ustedes") else [])
        ru_subj = name[1] if name else PERSONS[who]["ru"]
        form = VB["ser"]["forms"][PERSONS[who]["form"]]
        kind = rng.choice(kinds_for(who) if who != "nosotros" else ["yes", "no"])
        es = sentence(subj + (["no"] if kind == "no" else []) + [form, "de", country], kind)
        alt = None
        if kind == "q" and subj:
            alt = [sentence([form, "de", country] + subj if name else [form] + subj + ["de", country], kind)]
        ru = ru_sentence([ru_subj] + (["не"] if kind == "no" else []) + ["из", ru_country], kind)
        cands = ["la", "del"] + verb_traps("ser", who, es, 1)
        out.append(P(ru, es, traps(es, cands), who=who, verb="ser", topics=["nation"], hint=PERSONS[who].get("hint"), alt=alt))
    return out


def where_from(rng):
    """¿De dónde eres? ¿De dónde es usted? ¿De dónde es tu amiga?"""
    out = []
    simple = [("tú", [], "ты"), ("usted", ["usted"], "Вы"), ("vosotros", [], "вы"), ("ellos", ["ellos"], "они"),
              ("ellas", ["ellas"], "они"), ("ustedes", ["ustedes"], "Вы"), ("él", ["él"], "он"), ("ella", ["ella"], "она")]
    for who, subj, ru_subj in simple:
        form = VB["ser"]["forms"][PERSONS[who]["form"]]
        es = sentence(["de", "dónde", form] + subj, "q")
        hint = PERSONS[who].get("hint")
        cands = ["qué"] + verb_traps("ser", who, es, 1) + (["estás"] if who == "tú" else ["está"])
        out.append(P(ru_sentence(["откуда", ru_subj], "q"), es, traps(es, cands), who=who, verb="ser",
                     topics=["nation"], hint=hint))
    for es_name, ru_name, _ in rng.sample(MEN, 2) + rng.sample(WOMEN, 2):
        who = "él" if any(es_name == m[0] for m in MEN) else "ella"
        es = sentence(["de", "dónde", "es", es_name], "q")
        out.append(P(ru_sentence(["откуда", ru_name], "q"), es, traps(es, ["qué", "eres", "está"]), who=who,
                     verb="ser", topics=["nation"]))
    for owner in ["tú", "su", "su", "vosotros"]:
        for key, pl in (("amigo", rng.random() < 0.5), ("amiga", rng.random() < 0.5)):
            n = NOUN[key]
            o = owner_pick(rng, owner)
            form = "son" if pl else "es"
            es = sentence(["de", "dónde", form, es_poss(o[0], n["g"], pl), es_n(n, pl)], "q")
            det, hint = det_ru(("poss",), n, pl, "nom", o)
            ru = ru_sentence(["откуда", det, ru_n(n, pl)], "q")
            cands = [es_poss(o[0], n["g"], not pl), "qué", "es" if pl else "son"]
            who = ("ellas" if key == "amiga" else "ellos") if pl else ("ella" if key == "amiga" else "él")
            out.append(P(ru, es, traps(es, cands), who=who, verb="ser", topics=["nation", "poss"], hint=hint))
    return out


# Вещи и их национальность: какие сочетания осмысленны.
NAT_THINGS = {
    "coche": ["ruso", "español", "inglés", "francés", "italiano", "alemán"],
    "novela": ["ruso", "español", "inglés", "francés", "italiano", "alemán"],
    "libro": ["ruso", "español", "inglés", "francés", "italiano", "alemán"],
    "cerveza": ["español", "inglés", "italiano", "alemán"],
    "pan": ["ruso", "español", "francés", "italiano", "alemán"],
    "cafe": ["italiano"],
}
POSS_THINGS = {"coche", "libro"}  # «мой хлеб, моё пиво, наш роман» — странно


def thing_nation(rng):
    """Este coche es alemán. ¿Tu novela es rusa? La cerveza no es alemana."""
    out = []
    by_m = {nat["es"][0]: nat for nat in NAT}
    for key, nats in NAT_THINGS.items():
        n = NOUN[key]
        for m in nats:
            nat = by_m[m]
            for pl in ([False, True] if not n.get("mass") else [False]):
                if pl and rng.random() < 0.4:
                    continue
                dets = [("art",), ("dem", "este"), ("dem", "ese")]
                if not n.get("mass"):
                    dets.append(("dem", "aquel"))  # «вон тот хлеб» — странно, еда рядом
                if key in POSS_THINGS:
                    dets += [("poss", rng.choice(["yo", "tú", "su", "nosotros", "vosotros"]))] * 2
                det = rng.choice(dets)
                o = owner_pick(rng, det[1]) if det[0] == "poss" else None
                g = n["g"]
                i, j = g_index(g, pl), g_index("m" if g == "f" else "f", pl)
                det_es = es_det((det[0], o[0]) if o else det, n, pl)
                form = "son" if pl else "es"
                kind = rng.choice(["yes", "no", "q"])
                subj = [det_es, es_n(n, pl)]
                es = sentence(subj + (["no"] if kind == "no" else []) + [form, nat["es"][i]], kind)
                alt = [sentence([form, nat["es"][i]] + subj, kind)] if kind == "q" else None
                det_r, hint = det_ru(det, n, pl, "nom", o)
                adj = nat["adj"][GI[rg(n, pl)]]
                ru = ru_sentence([det_r, ru_n(n, pl)] + (["не"] if kind == "no" else []) + [adj], kind)
                if det[0] == "art":
                    det_trap = ART[("m" if g == "f" else "f", pl)]
                elif det[0] == "poss":
                    det_trap = es_poss(o[0], g, not pl) if o[0] in ("yo", "tú", "su") else es_poss(o[0], "m" if g == "f" else "f", pl)
                else:
                    det_trap = es_dem(det[1], "m" if g == "f" else "f", pl)
                cands = [nat["es"][j], det_trap, "son" if not pl else "es"]
                topics = ["nation"] + (["dem"] if det[0] == "dem" else ["poss"] if det[0] == "poss" else [])
                out.append(P(ru, es, traps(es, cands), verb="ser", topics=topics, hint=hint, alt=alt))
    return out


def nation(rng):
    out = []
    for nat in NAT:
        out += identity(rng, nat["es"], nat["ru"], "nation", two=0.45)
        out += pair_pred(rng, nat["es"], nat["ru"], "nation")
        out += friend_pred(rng, nat["es"], nat["ru"], "nation")
        out += dem_people(rng, nat)
        out += origin(rng, nat)
    out += where_from(rng)
    out += thing_nation(rng)
    return out


# ---------- general: «вообще» без артикля ----------

# Глагол → что (вообще): (слово, мн. ч.). querer — с родительным: «хочу воды».
GENERAL = {
    "beber": [("cafe", False), ("leche", False), ("agua", False), ("cerveza", False)],
    "comer": [("carne", False), ("pan", False)],
    "comprar": [("pan", False), ("leche", False), ("carne", False), ("cerveza", False), ("cafe", False),
                ("libro", True), ("novela", True)],
    "vender": [("coche", True), ("piso", True), ("libro", True), ("anillo", True), ("pulsera", True),
               ("pan", False)],
    "buscar": [("piso", False), ("casa", False), ("coche", False)],
    "llevar": [("pendientes", True), ("anillo", True), ("pulsera", True), ("cadena", True)],
    "escribir": [("novela", True), ("libro", True)],
    "leer": [("novela", True), ("libro", True)],
    "estudiar": [("fisica", False), ("quimica", False)],
    "querer": [("cafe", False), ("agua", False), ("cerveza", False), ("leche", False)],
    "tener": [("coche", False), ("piso", False), ("llave", False)],
}


def obj_traps(key, n, pl):
    """Артикль и другая форма слова (другое число; физика ↔ химия)."""
    out = [es_art(n, pl)]
    if key == "fisica":
        out.append("química")
    elif key == "quimica":
        out.append("física")
    elif not n.get("mass") and not n.get("only_pl"):
        out.append(es_n(n, not pl))
    return out


def tener_phrase(who, s, kind, obj_es, ru_yes, ru_no):
    """«У меня есть машина.» / «У меня нет машины.» — tengo coche."""
    form = VB["tener"]["forms"][PERSONS[who]["form"]]
    neg = kind == "no"
    es = sentence(list(s["es"]) + (["no"] if neg else []) + [form] + list(obj_es), kind)
    alt = [sentence([form] + list(s["es"]) + list(obj_es), kind)] if kind == "q" and s["es"] else None
    ru = ru_sentence([s["u"]] + (["нет", ru_no] if neg else ["есть", ru_yes]), kind)
    return es, alt, ru


def general(rng):
    """Bebo café. ¿Tenéis coche? Laura siempre lleva pendientes. Ellos no venden coches."""
    out = []
    for vkey, objs in GENERAL.items():
        for who in WHO:
            for kind in pick_kinds(rng, kinds_for(who, vkey=vkey), two=0.25):
                key, pl = rng.choice(objs)
                n = NOUN[key]
                s = subj_verb(who, rng)
                obj_es = [es_n(n, pl)]
                if vkey == "tener":
                    es, alt, ru = tener_phrase(who, s, kind, obj_es, ru_n(n, pl, "nom"), ru_n(n, pl, "gen"))
                else:
                    case = "gen" if vkey == "querer" else "acc"
                    siempre = vkey == "llevar" and kind != "no" and rng.random() < 0.4
                    es, alt, ru, _ = verb_phrase(who, s, vkey, kind, es_pre=["siempre"] if siempre else [],
                                                 es_post=obj_es, ru_pre=["всегда"] if siempre else [],
                                                 ru_post=[ru_n(n, pl, case)])
                cands = obj_traps(key, n, pl)[:1] + [twin_trap(who, s)] + obj_traps(key, n, pl)[1:]
                cands += verb_traps(vkey, who, es, 2)
                out.append(P(ru, es, traps(es, cands), who=who, verb=VB[vkey]["es"], topics=["general"],
                             hint=PERSONS[who].get("hint"), alt=alt))
    return out


# ---------- material: de + материал ----------

MAT_OBJ = {
    "mesa": ["madera", "piedra", "metal", "vidrio"],
    "silla": ["madera", "metal"],
    "casa": ["madera", "piedra"],
    "pared": ["piedra", "madera"],
    "ventana": ["vidrio", "madera"],
    "puerta": ["madera", "metal", "vidrio"],
    "anillo": ["oro", "plata", "metal"],
    "pulsera": ["oro", "plata", "metal"],
    "cadena": ["oro", "plata", "metal"],
    "pendientes": ["oro", "plata"],
    "llave": ["metal"],
    "estanteria": ["madera", "metal", "vidrio"],
    "cama": ["madera", "metal"],
    "armario": ["madera", "metal"],
    "mesilla": ["madera"],
    "catedral": ["piedra"],
}
SMALL = {"anillo", "pulsera", "cadena", "pendientes", "llave"}  # ese «рядом с тобой» — то, что в руке
NO_POSS = {"pared", "catedral", "ventana"}
OWNERS5 = ["yo", "tú", "su", "nosotros", "vosotros"]


def det_trap(det, o, n, pl):
    """Неверный определитель: другой род (el ↔ la, este ↔ esta) или число (mi ↔ mis)."""
    g = n["g"]
    other_g = "m" if g == "f" else "f"
    if det[0] == "art":
        return ART[(other_g, pl)]
    if det[0] == "poss":
        if o[0] in ("yo", "tú", "su"):
            return es_poss(o[0], g, not pl)
        return es_poss(o[0], other_g, pl)
    return es_dem(det[1], other_g, pl)


def random_det(rng, key, allow_poss=True, allow_ese=True):
    dets = [("art",), ("art",), ("dem", "este"), ("dem", "aquel")]
    if allow_ese and key in SMALL:
        dets.append(("dem", "ese"))
    if allow_poss and key not in NO_POSS:
        dets += [("poss", rng.choice(OWNERS5)), ("poss", rng.choice(OWNERS5))]
    det = rng.choice(dets)
    o = owner_pick(rng, det[1]) if det[0] == "poss" else None
    return det, o


def det_topics(det):
    return ["dem"] if det[0] == "dem" else ["poss"] if det[0] == "poss" else []


def made_of(rng):
    """La mesa es de madera. ¿Este anillo es de oro? ¿De qué son tus pendientes? Стол деревянный."""
    out = []
    for key, mats in MAT_OBJ.items():
        n = NOUN[key]
        reps = 3 if key in SMALL else 2
        for mat in mats:
            for _ in range(reps if len(mats) < 3 else 2):
                pl = True if n.get("only_pl") else rng.random() < 0.3
                det, o = random_det(rng, key)
                if key == "casa" and det[0] == "art":
                    pl = False  # «Дома деревянные.» читается и как «дома» = у себя дома
                if key in PERSONAL and o and plural_owner(o):
                    pl = True
                det_es = es_det((det[0], o[0]) if o else det, n, pl)
                det_r, hint = det_ru(det, n, pl, "nom", o)
                form = "son" if pl else "es"
                kind = rng.choice(["yes", "no", "q", "what"])
                subj = [det_es, es_n(n, pl)]
                noun_ru = ru_n(n, pl)
                gen, _, _, _ = MAT[mat]
                as_adj = rng.random() < 0.4
                pred_ru = [mat_adj(mat, rg(n, pl))] if as_adj else ["из", gen]
                alt = None
                if kind == "what":
                    es = sentence(["de", "qué", form] + subj, "q")
                    ru = ru_sentence(["из", "чего", det_r, noun_ru], "q")
                else:
                    es = sentence(subj + (["no"] if kind == "no" else []) + [form, "de", mat], kind)
                    if kind == "q":
                        alt = [sentence([form, "de", mat] + subj, kind)]
                    ru = ru_sentence([det_r, noun_ru] + (["не"] if kind == "no" else []) + pred_ru, kind)
                cands = ["del", det_trap(det, o, n, pl), "es" if pl else "son"]
                if kind == "what":
                    cands = ["dónde"] + cands
                out.append(P(ru, es, traps(es, cands), verb="ser", topics=["material"] + det_topics(det),
                             hint=hint, alt=alt))
    return out


# Глагол + un/una + вещь + de + материал (описание — с un): Compro un anillo de plata.
MAT_VERBS = {
    "comprar": ["anillo", "pulsera", "cadena", "mesa", "silla", "cama", "estanteria", "armario", "mesilla"],
    "llevar": ["anillo", "pulsera", "cadena"],
    "tener": ["mesa", "casa", "anillo", "pulsera", "cadena", "cama", "armario"],
    "querer": ["anillo", "pulsera", "cadena", "mesa", "casa"],
    "buscar": ["casa", "mesa", "armario", "estanteria"],
    "vender": ["mesa", "silla", "casa", "anillo", "armario"],
}
# Без артикля, много вещей вообще: No tengo anillos de oro. Vendemos mesas de madera.
MAT_PLURAL = {
    "tener": ["anillo", "pulsera", "cadena", "pendientes"],
    "llevar": ["anillo", "pulsera", "cadena", "pendientes"],
    "vender": ["mesa", "silla", "anillo", "pulsera", "cadena", "pendientes", "puerta", "ventana", "cama", "armario"],
    "comprar": ["mesa", "silla", "anillo", "pulsera", "pendientes", "estanteria"],
}


def mat_ru_obj(rng, n, pl, mat, case):
    """«серебряное кольцо» / «кольцо из серебра» в нужном падеже (nom, acc, gen — мн.)."""
    g = rg(n, pl)
    if rng.random() < 0.75:
        return [mat_adj(mat, g, case), ru_n(n, pl, case)]
    return [ru_n(n, pl, case), "из", MAT[mat][0]]


def with_material(rng):
    out = []
    for vkey, keys in MAT_VERBS.items():
        for who in rng.sample(WHO, 7):
            key = rng.choice(keys)
            n = NOUN[key]
            mat = rng.choice(MAT_OBJ[key])
            kind = rng.choice(kinds_for(who, ("yes", "q"), vkey))
            s = subj_verb(who, rng)
            obj_es = [INDEF[(n["g"], False)], es_n(n, False), "de", mat]
            if vkey == "tener":
                es, alt, ru = tener_phrase(who, s, kind, obj_es, " ".join(mat_ru_obj(rng, n, False, mat, "nom")), "")
            else:
                es, alt, ru, _ = verb_phrase(who, s, vkey, kind, es_post=obj_es,
                                             ru_post=mat_ru_obj(rng, n, False, mat, "acc"))
            cands = [INDEF[("m" if n["g"] == "f" else "f", False)], "del", twin_trap(who, s)] + verb_traps(vkey, who, es, 1)
            out.append(P(ru, es, traps(es, cands), who=who, verb=VB[vkey]["es"], topics=["material"],
                         hint=PERSONS[who].get("hint"), alt=alt))
    for vkey, keys in MAT_PLURAL.items():
        for who in rng.sample(WHO, 8):
            key = rng.choice(keys)
            n = NOUN[key]
            mat = rng.choice(MAT_OBJ[key])
            kind = rng.choice(kinds_for(who, vkey=vkey))
            s = subj_verb(who, rng)
            obj_es = [es_n(n, True), "de", mat]
            if vkey == "tener":
                es, alt, ru = tener_phrase(who, s, kind, obj_es, " ".join(mat_ru_obj(rng, n, True, mat, "nom")),
                                           " ".join([mat_adj(mat, "pl", "gen"), ru_n(n, True, "gen")]))
            else:
                es, alt, ru, _ = verb_phrase(who, s, vkey, kind, es_post=obj_es,
                                             ru_post=mat_ru_obj(rng, n, True, mat, "acc"))
            cands = [es_art(n, True), "del"]
            if not n.get("only_pl"):
                cands.append(es_n(n, False))
            cands += [twin_trap(who, s)] + verb_traps(vkey, who, es, 1)
            out.append(P(ru, es, traps(es, cands), who=who, verb=VB[vkey]["es"], topics=["material", "general"],
                         hint=PERSONS[who].get("hint"), alt=alt))
    return out


def material(rng):
    return made_of(rng) + with_material(rng)


# ---------- poss: mi, tu, su, nuestro, vuestro ----------

# Чей — по лицу подлежащего («свой»): yo → mi, nosotras → nuestro…
OWNER_OF = {"yo": "yo", "tú": "tú", "él": "su", "ella": "su", "usted": "su", "nosotros": "nosotros",
            "nosotras": "nosotros", "vosotros": "vosotros", "vosotras": "vosotros", "ellos": "su", "ellas": "su",
            "ustedes": "su"}
PLACE_RU = {"aquí": "здесь", "cerca": "рядом", "lejos": "далеко", "en la calle": "на улице", "en la mesa": "на столе",
            "en casa": "дома", "en el coche": "в машине", "en la estantería": "на полке", "en la cocina": "на кухне",
            "en el salón": "в гостиной", "en el armario": "в шкафу"}


def poss_traps(owner, g, pl, n=3):
    """Неверные mi/tu/su/nuestro: другое число, другой род, чужой владелец; «tú» вместо tu."""
    right = es_poss(owner, g, pl)
    out = []
    if owner in ("yo", "tú", "su"):
        out.append(es_poss(owner, g, not pl))
        if owner == "tú":
            out.append("tú")
        others = [o for o in ("yo", "tú", "su") if o != owner]
        out += [es_poss(o, g, pl) for o in others]
    else:
        out.append(es_poss(owner, "m" if g == "f" else "f", pl))
        out.append(es_poss(owner, g, not pl))
        out.append(es_poss("su", g, pl))
    return [x for x in out if x != right][:n]


# «свой»: глагол → вещи (ключ, мн. ч.); dejar/guardar — ещё и где.
SELF_VERBS = {
    "vender": [("coche", False), ("piso", False), ("casa", False), ("anillo", False), ("pulsera", False),
               ("libro", True)],
    "buscar": [("llave", True), ("llave", False), ("coche", False), ("anillo", False), ("libro", False),
               ("pendientes", True), ("pulsera", False)],
    "perder": [("llave", True), ("llave", False), ("anillo", False), ("pulsera", False), ("pendientes", True),
               ("cadena", False)],
    "dejar": [("coche", False, ["aquí", "en la calle"]), ("llave", True, ["aquí", "en la mesa", "en casa", "en el coche"]),
              ("libro", True, ["aquí", "en la mesa", "en casa"])],
    "traer": [("libro", True), ("novela", True)],
    "guardar": [("anillo", True, ["aquí", "en el armario"]), ("libro", True, ["en la estantería", "aquí"]),
                ("pendientes", True, ["aquí", "en el armario"])],
}


def own_things(rng):
    """Vendo mi coche. ¿Buscas tus llaves? Siempre pierdo mis llaves. ¿Dónde dejas tu coche?"""
    out = []
    for vkey, objs in SELF_VERBS.items():
        for who in WHO:
            base = ("yes", "q") if vkey == "perder" else ("yes", "no", "q")  # теряю — только «всегда»
            if vkey in ("dejar", "guardar"):
                base = base + ("where",)
            allowed = kinds_for(who, base, vkey)
            for kind in pick_kinds(rng, allowed, two=0.2):
                obj = rng.choice(objs)
                key, pl = obj[0], obj[1] or (obj[0] in PERSONAL and who in PLUR_P)
                place = rng.choice(obj[2]) if len(obj) > 2 and kind != "where" else None
                n = NOUN[key]
                owner = OWNER_OF[who]
                poss = es_poss(owner, n["g"], pl)
                s = subj_verb(who, rng)
                obj_es = [poss, es_n(n, pl)] + (place.split() if place else [])
                obj_ru = [ru_det("self", rg(n, pl), "acc"), ru_n(n, pl, "acc")] + ([PLACE_RU[place]] if place else [])
                siempre = vkey == "perder"
                if kind == "where":
                    v = VB[vkey]
                    form = v["forms"][PERSONS[who]["form"]]
                    es = sentence(["dónde", form] + s["es"] + obj_es, "q")
                    ru = ru_sentence(["где", s["ru"], ru_form(v["ru"], who)] + obj_ru, "q")
                    alt = None
                else:
                    es, alt, ru, _ = verb_phrase(who, s, vkey, kind, es_pre=["siempre"] if siempre else [],
                                                 es_post=obj_es, ru_pre=["всегда"] if siempre else [], ru_post=obj_ru)
                cands = [x for x in poss_traps(owner, n["g"], pl, 3) if x != who] + verb_traps(vkey, who, es, 2)
                # «tú» в ловушках дал бы верное «¿Tú vendes tu coche?»
                out.append(P(ru, es, traps(es, cands), who=who, verb=VB[vkey]["es"], topics=["poss"],
                             hint=PERSONS[who].get("hint"), alt=alt))
    return out


# Где чьё: Mi coche está aquí. ¿Dónde están tus llaves? Nuestra casa no está lejos.
WHERE_THINGS = {
    ("coche", False): ["aquí", "cerca", "lejos", "en la calle"],
    ("llave", True): ["aquí", "en la mesa", "en casa", "en el coche"],
    ("llave", False): ["aquí", "en la mesa", "en el coche"],
    ("anillo", False): ["aquí", "en la mesa"],
    ("libro", True): ["aquí", "en la mesa", "en la estantería", "en casa"],
    ("casa", False): ["cerca", "lejos"],
    ("piso", False): ["cerca", "lejos"],
    ("calle", False): ["cerca", "lejos"],
    ("barrio", False): ["cerca", "lejos"],
    ("amigo", False): ["aquí", "en casa", "en la cocina", "en el salón"],
    ("amiga", False): ["aquí", "en casa", "en la cocina", "en el salón"],
    ("amigo", True): ["aquí", "en casa"],
    ("pulsera", False): ["aquí", "en la mesa"],
    ("pendientes", True): ["aquí", "en la mesa"],
}


def where_things(rng):
    out = []
    for (key, base_pl), places in WHERE_THINGS.items():
        n = NOUN[key]
        for _ in range(5):
            owner = rng.choice(OWNERS5)
            o = owner_pick(rng, owner)
            pl = base_pl or (key in PERSONAL and plural_owner(o))
            poss = es_poss(o[0], n["g"], pl)
            form = "están" if pl else "está"
            fixed = key in ("casa", "piso", "calle", "barrio")
            # «Где моя улица?», «Мой дом далеко?» — странно; про свои ключи спросить можно.
            ask = not fixed or owner in ("tú", "su", "vosotros")
            kind = rng.choice(["yes", "no", "q", "where", "where"] if ask else ["yes", "no"])
            place = rng.choice(places)
            subj = [poss, es_n(n, pl)]
            det_r, hint = det_ru(("poss",), n, pl, "nom", o)
            noun_r = ru_n(n, pl)
            alt = None
            if kind == "where":
                es = sentence(["dónde", form] + subj, "q")
                ru = ru_sentence(["где", det_r, noun_r], "q")
            else:
                es = sentence(subj + (["no"] if kind == "no" else []) + [form] + place.split(), kind)
                if kind == "q":
                    alt = [sentence([form] + place.split() + subj, kind)]
                if kind == "no" and place == "aquí":
                    det_g, _ = det_ru(("poss",), n, pl, "gen", o)
                    ru_words = [det_g, ru_n(n, pl, "gen"), "здесь", "нет"]
                elif kind == "no" and place == "lejos":
                    ru_words = [det_r, noun_r, "недалеко"]
                elif kind == "no":
                    ru_words = [det_r, noun_r, "не", PLACE_RU[place]]
                else:
                    ru_words = [det_r, noun_r, PLACE_RU[place]]
                ru = ru_sentence(ru_words, kind)
            cands = poss_traps(o[0], n["g"], pl, 2) + ["son" if pl else "es", "está" if pl else "están"]
            who = None
            if n.get("anim"):
                who = ("ellas" if key == "amiga" else "ellos") if pl else ("ella" if key == "amiga" else "él")
            out.append(P(ru, es, traps(es, cands), who=who, verb="estar", topics=["poss"], hint=hint, alt=alt))
    return out


# Это чьё: Es mi coche. ¿Son tus llaves? No es nuestra casa.
WHOSE = [("coche", False), ("piso", False), ("casa", False), ("llave", False), ("llave", True), ("anillo", False),
         ("pulsera", False), ("cadena", False), ("pendientes", True), ("libro", False), ("libro", True),
         ("novela", False), ("amigo", False), ("amiga", False), ("amigo", True), ("amiga", True)]


def whose(rng):
    out = []
    for key, base_pl in WHOSE:
        n = NOUN[key]
        for owner in rng.sample(OWNERS5, 4):
            o = owner_pick(rng, owner)
            pl = base_pl or (key in PERSONAL and plural_owner(o))
            poss = es_poss(o[0], n["g"], pl)
            form = "son" if pl else "es"
            ask = not n.get("anim") or owner in ("tú", "su", "vosotros")
            kind = rng.choice(["yes", "no", "q"] if ask else ["yes", "no"])
            es = sentence((["no"] if kind == "no" else []) + [form, poss, es_n(n, pl)], kind)
            det_r, hint = det_ru(("poss",), n, pl, "nom", o)
            ru = ru_sentence(["это"] + (["не"] if kind == "no" else []) + [det_r, ru_n(n, pl)], kind)
            cands = poss_traps(o[0], n["g"], pl, 2) + ["está" if not pl else "están", es_art(n, pl)]
            out.append(P(ru, es, traps(es, cands), verb="ser", topics=["poss"], hint=hint))
    return out


# У кого чьё: Tengo tu llave. ¿Tienes mis llaves? Pedro tiene mi libro.
HAVE_OTHERS = [("yo", "tú"), ("tú", "yo"), ("yo", "su"), ("nosotros", "tú"), ("tú", "nosotros"), ("él", "yo"),
               ("ella", "yo"), ("vosotros", "yo"), ("yo", "vosotros"), ("ellos", "nosotros")]


def have_others(rng):
    out = []
    for who, owner in HAVE_OTHERS:
        for _ in range(2):
            key, pl = rng.choice([("llave", False), ("llave", True), ("libro", False), ("libro", True), ("coche", False),
                                  ("anillo", False), ("novela", False)])
            n = NOUN[key]
            o = OWNER[rng.choice(["él", "ella", "ellos"])] if owner == "su" else OWNER[owner]
            pl = pl or (key in PERSONAL and plural_owner(o))
            kind = rng.choice(kinds_for(who))
            s = subj_verb(who, rng)
            obj_es = [es_poss(o[0], n["g"], pl), es_n(n, pl)]
            form = VB["tener"]["forms"][PERSONS[who]["form"]]
            es = sentence(list(s["es"]) + (["no"] if kind == "no" else []) + [form] + obj_es, kind)
            alt = [sentence([form] + list(s["es"]) + obj_es, kind)] if kind == "q" and s["es"] else None
            if kind == "no":
                ru_words = [s["u"], "нет", ru_det(o[1], rg(n, pl), "gen"), ru_n(n, pl, "gen")]
            else:
                ru_words = [s["u"], ru_det(o[1], rg(n, pl), "nom"), ru_n(n, pl)]
            ru = ru_sentence(ru_words, kind)
            cands = poss_traps(o[0], n["g"], pl, 2) + [twin_trap(who, s)] + verb_traps("tener", who, es, 1)
            out.append(P(ru, es, traps(es, cands), who=who, verb="tener", topics=["poss"],
                         hint=PERSONS[who].get("hint") or o[2], alt=alt))
    return out


def poss(rng):
    return own_things(rng) + where_things(rng) + whose(rng) + have_others(rng)


# ---------- dem: este, ese, aquel ----------

IN_PLACE = {
    "vivir": ["calle", "barrio", "casa", "piso", "ciudad", "hotel"],
    "trabajar": ["banco", "hotel", "hospital", "restaurante", "bar", "tienda", "farmacia", "museo", "teatro",
                 "supermercado", "colegio", "universidad", "cafeteria", "mercado"],
    "estudiar_en": ["universidad", "colegio"],
    "comer": ["restaurante", "cafeteria", "bar"],
}


def dem_place_ru(d, n):
    """«в этом банке», «на этой улице», «вон в том доме»."""
    g = n["rg"]
    if d == "aquel":
        return ["вон", n["loc"], _TOT["prep"][GI[g]], n["ru"][3]]
    return [n["loc"], _ETOT["prep"][GI[g]], n["ru"][3]]


def dem_traps(d, g, pl):
    """este → esta, estos, esto, aquel; aquel → aquella, este…"""
    other_g = "m" if g == "f" else "f"
    out = [es_dem(d, other_g, pl)]
    if d == "este" and g == "m" and not pl:
        out.append("esto")
    out.append(es_dem("aquel" if d != "aquel" else "este", g, pl))
    out.append(es_dem(d, g, not pl))
    return out


def in_this_place(rng):
    """Vivo en este barrio. Laura trabaja en aquel banco. ¿Estudiáis en esta universidad?"""
    out = []
    for vkey, places in IN_PLACE.items():
        for who in WHO:
            if vkey in ("estudiar_en", "comer") and rng.random() < 0.5:
                continue
            for kind in pick_kinds(rng, kinds_for(who, vkey=vkey), two=0.2):
                key = rng.choice(places)
                n = NOUN[key]
                d = rng.choice(["este", "este", "aquel"])
                s = subj_verb(who, rng)
                obj_es = ["en", es_dem(d, n["g"], False), n["es"]]
                es, alt, ru, _ = verb_phrase(who, s, vkey, kind, es_post=obj_es, ru_post=dem_place_ru(d, n))
                cands = dem_traps(d, n["g"], False)[:2] + [es_art(n, False), twin_trap(who, s)]
                cands += verb_traps(vkey, who, es, 1)
                out.append(P(ru, es, traps(es, cands), who=who, verb=VB[vkey]["es"], topics=["dem"],
                             hint=PERSONS[who].get("hint"), alt=alt))
    # Compro pan en esta tienda. — «вообще» + этот
    for who in rng.sample(WHO, 10):
        food = NOUN[rng.choice(["pan", "leche", "carne", "cerveza", "cafe", "agua"])]
        shop = NOUN[rng.choice(["tienda", "supermercado", "mercado"])]
        d = rng.choice(["este", "aquel"])
        kind = rng.choice(kinds_for(who, vkey="comprar"))
        s = subj_verb(who, rng)
        es, alt, ru, _ = verb_phrase(who, s, "comprar", kind, es_post=[food["es"], "en", es_dem(d, shop["g"], False), shop["es"]],
                                     ru_post=[food["ru"][2]] + dem_place_ru(d, shop))
        cands = [es_art(food, False), dem_traps(d, shop["g"], False)[0], twin_trap(who, s)] + verb_traps("comprar", who, es, 1)
        out.append(P(ru, es, traps(es, cands), who=who, verb="comprar", topics=["dem", "general"],
                     hint=PERSONS[who].get("hint"), alt=alt))
    return out


THIS_THING = {
    "comprar": ["anillo", "pulsera", "cadena", "pendientes", "coche", "piso", "casa", "libro", "novela", "mesa", "silla",
                "cama", "sillon"],
    "vender": ["coche", "piso", "casa", "anillo", "mesa", "sillon"],
    "querer": ["anillo", "pulsera", "cadena", "pendientes", "coche", "piso", "libro", "mesa"],
    "conocer": ["barrio", "calle", "restaurante", "bar", "hotel", "museo", "teatro", "cafeteria", "parque", "plaza"],
    "ver": ["casa", "coche", "hotel", "catedral", "banco", "farmacia", "museo", "teatro", "parque", "restaurante"],
    "leer": ["novela", "libro"],
    "cerrar": ["puerta", "ventana"],
    "abrir": ["puerta", "ventana"],
}
HANDY = {"anillo", "pulsera", "cadena", "pendientes", "libro", "novela"}  # ese — у собеседника в руках
# Читают то, что в руках (este, ese); видят — то, что вдали (aquel).
THIS_DEMS = {"leer": ["este"], "ver": ["aquel"], "conocer": ["este", "aquel"]}


def this_thing(rng):
    """Compro esta pulsera. ¿Ves aquella casa? Conozco este barrio. ¿Quieres ese anillo? (рядом с тобой)"""
    out = []
    for vkey, keys in THIS_THING.items():
        for who in WHO:
            if vkey in ("leer", "cerrar", "abrir", "vender") and rng.random() < 0.4:
                continue
            kind = rng.choice(kinds_for(who, vkey=vkey))
            key = rng.choice(keys)
            n = NOUN[key]
            pl = True if n.get("only_pl") else (rng.random() < 0.25 and vkey != "conocer" and key != "banco")
            dems = THIS_DEMS.get(vkey, ["este", "este", "aquel"])
            if key in HANDY and vkey != "ver" and not PERSONS[who].get("hint"):
                dems = dems + ["ese"]
            d = rng.choice(dems)
            s = subj_verb(who, rng)
            det_es = es_dem(d, n["g"], pl)
            kind_ru, dem_hint = DEM_RU[d]
            ru_obj = [ru_det(kind_ru, rg(n, pl), "acc"), ru_n(n, pl, "acc")]
            es, alt, ru, _ = verb_phrase(who, s, vkey, kind, es_post=[det_es, es_n(n, pl)], ru_post=ru_obj)
            cands = dem_traps(d, n["g"], pl)[:2] + [es_art(n, pl), twin_trap(who, s)] + verb_traps(vkey, who, es, 1)
            out.append(P(ru, es, traps(es, cands), who=who, verb=VB[vkey]["es"], topics=["dem"],
                         hint=PERSONS[who].get("hint") or dem_hint, alt=alt))
    return out


def dem(rng):
    return in_this_place(rng) + this_thing(rng)


# ---------- much: числа, mucho, poco, cuánto ----------

NUM_ES = {2: "dos", 3: "tres", 4: "cuatro", 5: "cinco", 6: "seis", 7: "siete", 8: "ocho", 9: "nueve", 10: "diez"}
NUM_RU = {3: "три", 4: "четыре", 5: "пять", 6: "шесть", 7: "семь", 8: "восемь", 9: "девять", 10: "десять"}
ONE_RU = {"m": "один", "f": "одна", "n": "одно"}
# Сколько таких вещей бывает у человека (от, до).
HAVE_NUM = {"llave": (1, 6), "coche": (1, 3), "anillo": (1, 10), "pulsera": (1, 6), "libro": (2, 10), "amigo": (1, 10),
            "amiga": (1, 10), "casa": (1, 3), "piso": (1, 3), "silla": (2, 8), "cadena": (1, 4), "novela": (2, 10)}


def es_count(num, n):
    if num == 1:
        return [INDEF[(n["g"], False)], n["es"]]
    return [NUM_ES[num], n["pl"]]


def ru_count(num, n):
    """«один ключ», «две машины», «три кольца», «пять книг»."""
    if num == 1:
        return [ONE_RU[n["rg"]], n["ru"][0]]
    if num == 2:
        return ["две" if n["rg"] == "f" else "два", n["ru"][1]]
    if num in (3, 4):
        return [NUM_RU[num], n["ru"][1]]
    return [NUM_RU[num], n["rpl"][1]]


def count_traps(num, n):
    if num == 1:
        return ["uno", INDEF[("m" if n["g"] == "f" else "f", False)], es_art(n, False)]
    return [es_art(n, True), n["es"]]


def have_count(rng):
    """Tengo dos llaves. ¿Tienes tres coches? Pedro tiene cinco anillos. — У меня два ключа."""
    out = []
    for key, (lo, hi) in HAVE_NUM.items():
        n = NOUN[key]
        for who in rng.sample(WHO, 5):
            num = rng.randint(lo, hi)
            kind = rng.choice(kinds_for(who, ("yes", "q"), "tener"))
            s = subj_verb(who, rng)
            es, alt, _ = tener_phrase(who, s, kind, es_count(num, n), "", "")
            ru = ru_sentence([s["u"]] + ru_count(num, n), kind)
            cands = count_traps(num, n) + [twin_trap(who, s)] + verb_traps("tener", who, es, 1)
            out.append(P(ru, es, traps(es, cands), who=who, verb="tener", topics=["much"],
                         hint=PERSONS[who].get("hint"), alt=alt))
    return out


ROOM_ITEMS = [
    (["en", "la", "mesa"], "на столе", [("libro", 2, 10), ("llave", 2, 5), ("anillo", 2, 6), ("novela", 2, 5),
                                       ("pulsera", 2, 4)]),
    (["en", "la", "estantería"], "на полке", [("libro", 2, 10), ("novela", 2, 10)]),
    (["en", "la", "cocina"], "на кухне", [("silla", 2, 6), ("mesa", 2, 2), ("ventana", 2, 3)]),
    (["en", "el", "salón"], "в гостиной", [("sillon", 2, 4), ("silla", 2, 8), ("ventana", 2, 4), ("mesa", 2, 3)]),
    (["en", "el", "dormitorio"], "в спальне", [("cama", 2, 3), ("armario", 2, 2), ("mesilla", 2, 2), ("ventana", 2, 3)]),
    (["en", "la", "habitación"], "в комнате", [("cama", 2, 4), ("silla", 2, 6), ("ventana", 2, 3), ("armario", 2, 2)]),
]
CITY = {"barrio": ["tienda", "bar", "restaurante", "farmacia", "hotel", "cafeteria", "banco", "supermercado", "museo",
                   "parque", "colegio", "hospital"],
        "calle": ["tienda", "bar", "restaurante", "farmacia", "hotel", "cafeteria", "banco", "supermercado"],
        "plaza": ["bar", "restaurante", "cafeteria", "hotel", "tienda", "banco"]}
CITY_MAX = {"museo": 3, "hospital": 2, "parque": 4, "colegio": 3, "supermercado": 4, "hotel": 5, "banco": 5}


def city_place(rng, key):
    """(es-слова «en mi barrio», ru «в моём районе», подсказка, темы) — район, улица, площадь с mi/este."""
    n = NOUN[key]
    if key != "plaza" and rng.random() < 0.5:  # «моя площадь» — странно
        owner = rng.choice(OWNERS5)
        o = owner_pick(rng, owner)
        det_es = es_poss(o[0], n["g"], False)
        det_r = ru_det(o[1], n["rg"], "prep")
        return ["en", det_es, n["es"]], [n["loc"], det_r, n["ru"][3]], o[2], ["poss"]
    d = rng.choice(["este", "este", "aquel"])
    return ["en", es_dem(d, n["g"], False), n["es"]], dem_place_ru(d, n), None, ["dem"]


def there_are(rng):
    """En la mesa hay dos libros. En mi barrio hay tres farmacias. — На столе две книги."""
    out = []
    for place_es, place_ru, items in ROOM_ITEMS:
        for key, lo, hi in items:
            n = NOUN[key]
            num = rng.randint(lo, hi)
            kind = rng.choice(["yes", "yes", "q"])
            es = sentence(place_es + ["hay"] + es_count(num, n), kind)
            alt = [sentence(["hay"] + es_count(num, n) + place_es, kind)]
            ru = ru_sentence([place_ru] + ru_count(num, n), kind)
            cands = count_traps(num, n) + ["están"]
            out.append(P(ru, es, traps(es, cands), verb="haber", topics=["much"], alt=alt))
    for where, items in CITY.items():
        for key in rng.sample(items, min(len(items), 7)):
            n = NOUN[key]
            num = rng.randint(2, CITY_MAX.get(key, 8))
            place_es, place_ru, hint, topics = city_place(rng, where)
            kind = rng.choice(["yes", "yes", "q"])
            es = sentence(place_es + ["hay"] + es_count(num, n), kind)
            alt = [sentence(["hay"] + es_count(num, n) + place_es, kind)]
            ru = ru_sentence(place_ru + ru_count(num, n), kind)
            cands = count_traps(num, n) + ["están"]
            out.append(P(ru, es, traps(es, cands), verb="haber", topics=["much"] + topics, hint=hint, alt=alt))
    return out


def much_form(word, g, pl):
    """mucho → mucha, muchos, muchas; так же poco, cuánto."""
    stem = word[:-1]
    return stem + ("o" if g == "m" else "a") + ("s" if pl else "")


def much_traps(word, g, pl):
    other_g = "m" if g == "f" else "f"
    return [much_form(word, other_g, pl), much_form(word, g, not pl)]


MUCH_OBJ = {
    "beber": [("agua", False), ("leche", False), ("cerveza", False), ("cafe", False)],
    "comer": [("carne", False), ("pan", False)],
    "comprar": [("pan", False), ("leche", False), ("carne", False), ("cerveza", False), ("agua", False),
                ("libro", True), ("novela", True)],
    "tener": [("amigo", True), ("amiga", True), ("libro", True), ("llave", True), ("anillo", True), ("pulsera", True),
              ("pendientes", True)],
    "leer": [("novela", True), ("libro", True)],
    "escribir": [("novela", True), ("libro", True)],
    "llevar": [("anillo", True), ("pulsera", True), ("cadena", True), ("pendientes", True)],
    "vender": [("coche", True), ("piso", True), ("libro", True)],
}


def much_of(rng):
    """Bebo mucha agua. No tengo muchos libros. ¿Comes mucho pan? Tenemos pocos amigos."""
    out = []
    for vkey, objs in MUCH_OBJ.items():
        for who in WHO:
            options = kinds_for(who, ("yes", "no", "q", "few"))  # «Мы пьём много воды?» — нет
            for kind in pick_kinds(rng, options, two=0.2):
                key, pl = rng.choice(objs)
                n = NOUN[key]
                word = "poco" if kind == "few" else "mucho"
                k = "yes" if kind == "few" else kind
                qty = much_form(word, n["g"], pl)
                s = subj_verb(who, rng)
                gen = ru_n(n, pl, "gen")
                ru_q = "мало" if word == "poco" else "много"
                if vkey == "tener":
                    form = VB["tener"]["forms"][PERSONS[who]["form"]]
                    es = sentence(list(s["es"]) + (["no"] if k == "no" else []) + [form, qty, es_n(n, pl)], k)
                    alt = [sentence([form] + list(s["es"]) + [qty, es_n(n, pl)], k)] if k == "q" and s["es"] else None
                    ru = ru_sentence([s["u"]] + (["не", "так"] if k == "no" else []) + [ru_q, gen], k)
                else:
                    es, alt, ru, _ = verb_phrase(who, s, vkey, k, es_post=[qty, es_n(n, pl)], ru_post=[ru_q, gen])
                cands = much_traps(word, n["g"], pl)[:1] + [es_art(n, pl), twin_trap(who, s)]
                cands += much_traps(word, n["g"], pl)[1:] + verb_traps(vkey, who, es, 1)
                out.append(P(ru, es, traps(es, cands), who=who, verb=VB[vkey]["es"], topics=["much"],
                             hint=PERSONS[who].get("hint"), alt=alt))
    return out


HOW_MUCH = {
    "tener": [("amigo", True), ("amiga", True), ("llave", True), ("coche", True), ("libro", True), ("anillo", True)],
    "beber": [("agua", False), ("leche", False), ("cerveza", False), ("cafe", False)],
    "comer": [("carne", False), ("pan", False)],
    "comprar": [("pan", False), ("leche", False), ("carne", False), ("libro", True)],
    "leer": [("libro", True), ("novela", True)],
    "escribir": [("novela", True), ("libro", True)],
    "vender": [("coche", True), ("piso", True)],
}
HOW_WHO = ["tú", "él", "ella", "usted", "nosotros", "vosotros", "vosotras", "ellos", "ellas", "ustedes"]


def how_much(rng):
    """¿Cuántos amigos tienes? ¿Cuánta agua bebe usted? ¿Cuántas novelas lee Laura? — Сколько у тебя друзей?"""
    out = []
    for vkey, objs in HOW_MUCH.items():
        for who in rng.sample(HOW_WHO, 6):
            key, pl = rng.choice(objs)
            n = NOUN[key]
            s = subj_verb(who, rng)
            v = VB[vkey]
            form = v["forms"][PERSONS[who]["form"]]
            q_es = much_form("cuánto", n["g"], pl)
            es = sentence([q_es, es_n(n, pl), form] + list(s["es"]), "q")
            gen = ru_n(n, pl, "gen")
            if vkey == "tener":
                ru = ru_sentence(["сколько", s["u"], gen], "q")
            elif s["name"]:
                ru = ru_sentence(["сколько", gen, ru_form(v["ru"], who), s["ru"]], "q")
            else:
                ru = ru_sentence(["сколько", gen, s["ru"], ru_form(v["ru"], who)], "q")
            cands = much_traps("cuánto", n["g"], pl) + verb_traps(vkey, who, es, 1)
            if not n.get("mass"):
                cands.append(n["es"])
            out.append(P(ru, es, traps(es, cands), who=who, verb=v["es"], topics=["much"],
                         hint=PERSONS[who].get("hint")))
    # ¿Cuántas tiendas hay en tu barrio? — Сколько магазинов в твоём районе?
    for where, items in CITY.items():
        for key in rng.sample(items, 3):
            n = NOUN[key]
            place_es, place_ru, hint, topics = city_place(rng, where)
            es = sentence([much_form("cuánto", n["g"], True), n["pl"], "hay"] + place_es, "q")
            ru = ru_sentence(["сколько", n["rpl"][1]] + place_ru, "q")
            cands = much_traps("cuánto", n["g"], True) + ["están"]
            out.append(P(ru, es, traps(es, cands), verb="haber", topics=["much"] + topics, hint=hint))
    return out


ADV_VERBS = ["trabajar", "comer", "leer", "estudiar_en", "hablar", "viajar", "descansar", "escribir", "correr",
             "pasear", "bailar", "cantar"]


def much_adv(rng):
    """Trabajo mucho. Ella come poco. ¿Leéis mucho? — Я много работаю. Она мало ест."""
    out = []
    for vkey in ADV_VERBS:
        for who in rng.sample(WHO, 5):
            kind = rng.choice(kinds_for(who, ("yes", "q", "few"), vkey))
            word = "poco" if kind == "few" else "mucho"
            k = "yes" if kind == "few" else kind
            s = subj_verb(who, rng)
            es, alt, ru, _ = verb_phrase(who, s, vkey, k, es_post=[word],
                                         ru_pre=["мало" if word == "poco" else "много"])
            cands = [much_form(word, "f", False), much_form(word, "m", True), "muy" if word == "mucho" else None,
                     twin_trap(who, s)] + verb_traps(vkey, who, es, 1)
            out.append(P(ru, es, traps(es, cands), who=who, verb=VB[vkey]["es"], topics=["much"],
                         hint=PERSONS[who].get("hint"), alt=alt))
    return out


MASS_PLACES = [(["en", "casa"], "дома"), (["en", "el", "frigorífico"], "в холодильнике"), (["aquí"], "здесь")]
CITY_THINGS = ["tienda", "bar", "restaurante", "farmacia", "cafeteria", "parque", "coche", "hotel"]


def much_there(rng):
    """Hay poca leche en casa. En mi barrio hay muchas tiendas. ¿Hay muchos bares aquí?"""
    out = []
    for key in ["leche", "agua", "cerveza", "pan", "carne", "cafe"]:
        n = NOUN[key]
        for place_es, place_ru in MASS_PLACES:
            if rng.random() < 0.35:
                continue
            word = rng.choice(["mucho", "poco"])
            kind = "yes" if word == "poco" else rng.choice(["yes", "q"])
            qty = much_form(word, n["g"], False)
            es = sentence(place_es + ["hay", qty, n["es"]], kind)
            alt = [sentence(["hay", qty, n["es"]] + place_es, kind)]
            ru = ru_sentence([place_ru, "мало" if word == "poco" else "много", n["ru"][1]], kind)
            cands = much_traps(word, n["g"], False)[:1] + [es_art(n, False), "está"] + much_traps(word, n["g"], False)[1:]
            out.append(P(ru, es, traps(es, cands), verb="haber", topics=["much"], alt=alt))
    for key in CITY_THINGS:
        n = NOUN[key]
        for _ in range(3):
            if rng.random() < 0.3:
                place_es, place_ru, hint, topics = ["aquí"], ["здесь"], None, []
            else:
                place_es, place_ru, hint, topics = city_place(rng, rng.choice(["barrio", "calle"]))
            word = rng.choice(["mucho", "mucho", "poco"])
            kind = "yes" if word == "poco" else rng.choice(["yes", "no", "q"])
            qty = much_form(word, n["g"], True)
            body = ["hay", qty, n["pl"]]
            if kind == "no":
                es = sentence(place_es + ["no"] + body, kind)
                alt = [sentence(["no"] + body + place_es, kind)]
                ru = ru_sentence(place_ru + ["не", "так", "много", n["rpl"][1]], kind)
            else:
                es = sentence(place_es + body, kind)
                alt = [sentence(body + place_es, kind)]
                ru = ru_sentence(place_ru + ["мало" if word == "poco" else "много", n["rpl"][1]], kind)
            cands = much_traps(word, n["g"], True) + [es_art(n, True), "están"]
            out.append(P(ru, es, traps(es, cands), verb="haber", topics=["much"] + topics, hint=hint, alt=alt))
    return out


def much(rng):
    return have_count(rng) + there_are(rng) + much_of(rng) + how_much(rng) + much_adv(rng) + much_there(rng)


# ---------- Сборка ----------


def build() -> list[dict]:
    rng = random.Random(20261207)
    parts = [("job", job), ("nation", nation), ("general", general), ("material", material), ("poss", poss),
             ("dem", dem), ("much", much)]
    out, seen, prompts = [], set(), {}
    dup = Counter()
    for name, fn in parts:
        for p in fn(rng):
            if p["es"] in seen:
                dup[name] += 1
                continue
            key = (p["ru"], p.get("hint") or "")
            if key in prompts and prompts[key] != p["es"]:
                print(f"  ! тот же русский текст: {key} → {prompts[key]!r} и {p['es']!r}")
                continue
            seen.add(p["es"])
            prompts[key] = p["es"]
            out.append(p)
    print(f"Сгенерировано {len(out)}, своих повторов (то же es) выброшено: {dict(dup)}")
    return out


if __name__ == "__main__":
    save(7, build())
