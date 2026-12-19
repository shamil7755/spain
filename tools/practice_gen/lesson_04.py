"""Урок 4: отклоняющиеся глаголы настоящего времени и «кого?» — me, te, lo, la, nos, os, los, las.

Что строится (всё идёт в more; 100 основных фраз в phrases не трогаются):
  1. Спряжение: кто + (no) + глагол + дополнение — 27 глаголов урока × 12 лиц × утверждение,
     отрицание, вопрос. Дополнения у каждого глагола свои, только подходящие по смыслу.
  2. Могу, хочу, умею + что делать: poder, querer, saber + инфинитив.
  3. Вопросы со словами: qué, cuándo, dónde, por qué, cómo, en qué; ¿Quién…?
  4. Подлежащее-существительное (дети, Мария, урок…), ¿Cuánto cuesta…?, seguir — «всё ещё».
  5. Кого? — местоимение перед глаголом: люди (Yo te espero. ¿Tú me entiendes?),
     вещи (Lo leo — «книгу — el libro»), lo — «это» (Ella no lo sabe.), ¿Por qué no me…?
Ловушки — как в основных фразах: форма без смены гласной (podo, quero, pedes), «мы» и «вы»
со сменой (puedemos, pidís), zc не там (conoco, conozces), особое «я» не там (hago у «ты»),
соседние формы, чужое местоимение, не тот артикль или предлог, sé ↔ conozco.

    python -I -X utf8 tools/practice_gen/lesson_04.py
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import LESSONS, PERSONS, TWIN, WHO, P, cap, confused_forms, present, pronoun_trap, save, uniq  # noqa: E402

LESSON = 4
STEM = ("ue", "ie", "i")  # группы со сменой гласной: у «мы» и «вы» — тема boot
# В вопросах со словом и во «могу / хочу + что делать» эти лица — без местоимения, как в основных фразах.
DROP = ("yo", "tú", "nosotros", "vosotros")
FIRST = ("yo", "nosotros", "nosotras")
# В вопросе «да/нет» с usted, ustedes верен и порядок «глагол + usted»: ¿Entiende usted español?
POLITE = ("usted", "ustedes")
SECOND = ("tú", "usted", "vosotros", "vosotras", "ustedes")

# ---------- Глаголы ----------
# forms — 6 испанских форм; ru — 6 русских (я, ты, он, мы, вы, они), другие значения — именованные;
# wrong — ловушка «не та основа» для каждой из 6 форм («-» — нет; через «/» — несколько);
# cross — sé ↔ conozco: те же лица другого «знать».

VERBS: dict[str, dict] = {}


def verb(inf: str, group: str | None, forms: str, ru: str, wrong: str = "", cross: str = "", **senses: str) -> None:
    v = {"es": inf, "group": group, "forms": forms.split(), "ru": {"": ru.split()}}
    v["wrong"] = [[] if w == "-" else w.split("/") for w in wrong.split()] if wrong else [[] for _ in range(6)]
    v["cross"] = cross.split() if cross else None
    for key, text in senses.items():
        v["ru"][key] = text.split()
    assert len(v["forms"]) == 6 and len(v["wrong"]) == 6, inf
    assert all(len(x) == 6 for x in v["ru"].values()), inf
    VERBS[inf] = v


# o → ue (и jugar: u → ue)
verb("volver", "ue", "vuelvo vuelves vuelve volvemos volvéis vuelven",
     "возвращаюсь возвращаешься возвращается возвращаемся возвращаетесь возвращаются",
     "volvo volves volve vuelvemos vuelvéis volven")
verb("contar", "ue", "cuento cuentas cuenta contamos contáis cuentan",
     "считаю считаешь считает считаем считаете считают",
     "conto contas conta cuentamos cuentáis contan",
     tell="рассказываю рассказываешь рассказывает рассказываем рассказываете рассказывают")
verb("poder", "ue", "puedo puedes puede podemos podéis pueden",
     "могу можешь может можем можете могут",
     "podo podes pode puedemos puedéis poden")
verb("recordar", "ue", "recuerdo recuerdas recuerda recordamos recordáis recuerdan",
     "помню помнишь помнит помним помните помнят",
     "recordo recordas recorda recuerdamos recuerdáis recordan")
verb("costar", "ue", "cuesto cuestas cuesta costamos costáis cuestan",
     "стою стоишь стоит стоим стоите стоят",
     "costo costas costa cuestamos cuestáis costan")
verb("volar", "ue", "vuelo vuelas vuela volamos voláis vuelan",
     "лечу летишь летит летим летите летят",
     "volo volas vola vuelamos vueláis volan",
     often="летаю летаешь летает летаем летаете летают")
verb("jugar", "ue", "juego juegas juega jugamos jugáis juegan",
     "играю играешь играет играем играете играют",
     "jugo jugas juga juegamos juegáis jugan")
# e → ie
verb("querer", "ie", "quiero quieres quiere queremos queréis quieren",
     "хочу хочешь хочет хотим хотите хотят",
     "quero queres quere quieremos quieréis queren",
     love="люблю любишь любит любим любите любят")
verb("pensar", "ie", "pienso piensas piensa pensamos pensáis piensan",
     "думаю думаешь думает думаем думаете думают",
     "penso pensas pensa piensamos piensáis pensan")
verb("perder", "ie", "pierdo pierdes pierde perdemos perdéis pierden",
     "теряю теряешь теряет теряем теряете теряют",
     "perdo perdes perde pierdemos pierdéis perden")
verb("empezar", "ie", "empiezo empiezas empieza empezamos empezáis empiezan",
     "начинаю начинаешь начинает начинаем начинаете начинают",
     "empezo empezas empeza empiezamos empiezáis empezan",
     itself="начинаюсь начинаешься начинается начинаемся начинаетесь начинаются")
verb("entender", "ie", "entiendo entiendes entiende entendemos entendéis entienden",
     "понимаю понимаешь понимает понимаем понимаете понимают",
     "entendo entendes entende entiendemos entiendéis entenden")
verb("cerrar", "ie", "cierro cierras cierra cerramos cerráis cierran",
     "закрываю закрываешь закрывает закрываем закрываете закрывают",
     "cerro cerras cerra cierramos cierráis cerran")
# e → i
verb("pedir", "i", "pido pides pide pedimos pedís piden",
     "прошу просишь просит просим просите просят",
     "- pedes pede pidimos pidís peden",  # «pedo» — грубое слово, такой ловушки нет
     order="заказываю заказываешь заказывает заказываем заказываете заказывают")
verb("elegir", "i", "elijo eliges elige elegimos elegís eligen",
     "выбираю выбираешь выбирает выбираем выбираете выбирают",
     "eligo/elego eleges elege eligimos eligís elegen")
verb("seguir", "i", "sigo sigues sigue seguimos seguís siguen",
     "- - - - - -",  # «всё ещё здесь» — по-русски без глагола, см. seguir_phrases()
     "siguo/sego segues segue siguimos siguís seguen")
verb("repetir", "i", "repito repites repite repetimos repetís repiten",
     "повторяю повторяешь повторяет повторяем повторяете повторяют",
     "repeto repetes repete repitimos repitís repeten")
verb("reír", "i", "río ríes ríe reímos reís ríen",
     "смеюсь смеёшься смеётся смеёмся смеётесь смеются",
     "reo rees ree rímos - reen")
# «я» на -zco
verb("conocer", "zc", "conozco conoces conoce conocemos conocéis conocen",
     "знаю знаешь знает знаем знаете знают",
     "conoco conozces conozce conozcemos conozcéis conozcen",
     cross="sé sabes sabe sabemos sabéis saben")
verb("traducir", "zc", "traduzco traduces traduce traducimos traducís traducen",
     "перевожу переводишь переводит переводим переводите переводят",
     "traduco traduzces traduzce traduzcimos traduzcís traduzcen")
verb("producir", "zc", "produzco produces produce producimos producís producen",
     "произвожу производишь производит производим производите производят",
     "produco produzces produzce produzcimos produzcís produzcen")
verb("ofrecer", "zc", "ofrezco ofreces ofrece ofrecemos ofrecéis ofrecen",
     "предлагаю предлагаешь предлагает предлагаем предлагаете предлагают",
     "ofreco ofrezces ofrezce ofrezcemos ofrezcéis ofrezcen")
verb("agradecer", "zc", "agradezco agradeces agradece agradecemos agradecéis agradecen",
     "благодарю благодаришь благодарит благодарим благодарите благодарят",
     "agradeco agradezces agradezce agradezcemos agradezcéis agradezcen")
# особое «я»
verb("hacer", "yo", "hago haces hace hacemos hacéis hacen",
     "делаю делаешь делает делаем делаете делают",
     "haco hago hago hago hago hago",
     ask="задаю задаёшь задаёт задаём задаёте задают")
verb("saber", "yo", "sé sabes sabe sabemos sabéis saben",
     "знаю знаешь знает знаем знаете знают",
     "sabo/se sé sé sé sé sé",
     cross="conozco conoces conoce conocemos conocéis conocen",
     can="умею умеешь умеет умеем умеете умеют")
verb("traer", "yo", "traigo traes trae traemos traéis traen",
     "приношу приносишь приносит приносим приносите приносят",
     "trao traigo traigo traigo traigo traigo")
verb("dar", "yo", "doy das da damos dais dan",
     "даю даёшь даёт даём даёте дают",
     "do doy doy doy dáis/doy doy")
verb("salir", "yo", "salgo sales sale salimos salís salen",
     "выхожу выходишь выходит выходим выходите выходят",
     "salo salgo salgo salgo salgo salgo",
     leave="выезжаю выезжаешь выезжает выезжаем выезжаете выезжают",
     depart="отправляюсь отправляешься отправляется отправляемся отправляетесь отправляются")
verb("ver", "yo", "veo ves ve vemos veis ven",
     "вижу видишь видит видим видите видят",
     "- veo veo veo véis/veo veo")

# Правильные глаголы уроков 1–3: для «кого?» и «могу + что делать».
for _inf, _ru in [
    ("esperar", "жду ждёшь ждёт ждём ждёте ждут"),
    ("buscar", "ищу ищешь ищет ищем ищете ищут"),
    ("escuchar", "слушаю слушаешь слушает слушаем слушаете слушают"),
    ("ayudar", "помогаю помогаешь помогает помогаем помогаете помогают"),
    ("llamar", "звоню звонишь звонит звоним звоните звонят"),
    ("leer", "читаю читаешь читает читаем читаете читают"),
    ("comprar", "покупаю покупаешь покупает покупаем покупаете покупают"),
    ("abrir", "открываю открываешь открывает открываем открываете открывают"),
    ("escribir", "пишу пишешь пишет пишем пишете пишут"),
    ("vender", "продаю продаёшь продаёт продаём продаёте продают"),
]:
    verb(_inf, None, " ".join(present(_inf)), _ru)


def forms_of(inf: str) -> list[str]:
    return VERBS[inf]["forms"] if inf in VERBS else present(inf)


def vtopics(v: dict, who: str | None) -> list[str]:
    """Темы по глаголу: его группа; у «мы» и «вы» глаголов со сменой гласной — ещё boot."""
    out = [v["group"]] if v["group"] else []
    if who and v["group"] in STEM and PERSONS[who]["form"] in (3, 4):
        out.append("boot")
    return out


# ---------- Дополнения ----------

class C:
    """Дополнение после глагола.

    es, ru  — слова дополнения; ru_neg — по-русски при «не» (воды, денег);
    pre     — по-русски перед глаголом: «Мы много думаем», «Она сегодня возвращается»;
    kinds   — y утверждение, n отрицание, q вопрос; move — hoy, mañana: можно и в начале (alt);
    rv      — другое значение глагола (contar: tell — рассказывать);
    drop    — слово, без которого тоже верно (un café → café): даёт alt;
    extra   — свои ловушки (артикль, предлог); ban — слова, которые ловушкой давать нельзя;
    who     — какие лица подходят; comma — «Я знаю, где он живёт»; cross — ловушка sé ↔ conozco.
    """

    def __init__(self, es="", ru="", *, ru_neg=None, pre=False, kinds="ynq", move=False, rv="",
                 drop=None, extra="", ban="", who=None, comma=False, cross=None):
        self.es, self.ru, self.ru_neg = es, ru, ru_neg
        self.pre, self.kinds, self.move, self.rv = pre, kinds, move, rv
        self.drop, self.extra, self.ban = drop, extra.split(), set(ban.split())
        self.who = who.split() if who else None
        self.comma, self.cross = comma, cross

    def ok(self, who: str, kind: str) -> bool:
        return kind in self.kinds and (self.who is None or who in self.who)


# ---------- Сборка фразы ----------

def sentence(words: list[str], q: bool) -> str:
    body = cap(" ".join(words))
    return f"¿{body}?" if q else f"{body}."


def ru_line(parts: list[str], q: bool) -> str:
    text = " ".join(p for p in parts if p).replace(" ,", ",")
    return cap(text) + ("?" if q else ".")


def flat(cands) -> list[str]:
    out = []
    for c in cands:
        if not c:
            continue
        if isinstance(c, (list, tuple)):
            out.extend(x for x in c if x)
        else:
            out.append(c)
    return out


def make(words, q, ru, cands, *, who=None, verb=None, topics=(), hint=None, alts=(), neg=False, ban=(), limit=4):
    """Фраза: es из слов, alt — другие порядки; ловушки — первые подходящие из cands."""
    es = sentence(words, q)
    alt = [a for a in uniq(sentence(a, q) for a in alts) if a != es]
    answer = {w.lower() for s in [words, *alts] for w in s}
    banned = {b.lower() for b in ban}
    extra: list[str] = []
    for c in flat(cands):
        if c.lower() in answer or c.lower() in banned or c in extra:
            continue
        extra.append(c)
        if len(extra) >= limit:
            break
    if len(extra) < 3 and not neg and "no" not in answer:
        extra.append("no")
    return P(ru, es, extra, who=who, verb=verb, topics=topics, hint=hint, alt=alt)


def subject_trap(who: str, rng: random.Random, answer: set[str]) -> str | None:
    """Чужое местоимение: сначала пара по роду (él ↔ ella), иначе с другой формой глагола."""
    twin = TWIN.get(who)
    if twin and twin not in answer:
        return twin
    return pronoun_trap(who, rng, exclude=answer)


# ---------- 1. Спряжение: кто + (no) + глагол + дополнение ----------

BASIC: dict[str, list[C]] = {
    "volver": [
        C("a casa", "домой", extra="en"),
        C("hoy", "сегодня", pre=True, move=True),
        C("mañana", "завтра", pre=True, move=True),
        C("a Madrid", "в Мадрид", extra="en"),
        C("a España", "в Испанию", extra="en"),
        C("al hotel", "в отель", extra="el en"),
        C(),
    ],
    "contar": [
        C("el dinero", "деньги", extra="la"),
        C("los libros", "книги", extra="las"),
        C("las palabras", "слова", extra="los"),
        C("mucho", "много", pre=True, kinds="yq", rv="tell", extra="muy"),
        C("todo", "всё", pre=True, kinds="yq", rv="tell"),
        C("bien", "хорошо", pre=True, kinds="yq", rv="tell"),
    ],
    "poder": [C()],
    "recordar": [
        C(),
        C("la palabra", "слово", extra="el"),
        C("la pregunta", "вопрос", extra="el"),
        C("la promesa", "обещание", extra="el"),
        C("a María", "Марию", extra="la"),
        C("a Juan", "Хуана", extra="el"),
        C("el libro", "книгу", extra="la"),
        C("todo", "всё", pre=True, kinds="yq"),
    ],
    "volar": [
        C("a Madrid", "в Мадрид", extra="en"),
        C("a España", "в Испанию", extra="en"),
        C("a Moscú", "в Москву", extra="en"),
        C("hoy", "сегодня", pre=True, move=True),
        C("mañana", "завтра", pre=True, move=True),
        C("mucho", "много", pre=True, kinds="yq", rv="often", extra="muy"),
    ],
    "jugar": [
        C("al fútbol", "в футбол", extra="el"),
        C("aquí", "здесь"),
        C("hoy", "сегодня", pre=True, move=True),
        C("mucho", "много", pre=True, kinds="yq", extra="muy"),
        C("bien", "хорошо", pre=True, kinds="yq"),
        C("en el parque", "в парке", extra="la al"),
        C(),
    ],
    "querer": [
        C("café", "кофе", extra="la"),
        C("agua", "воды", extra="la"),
        C("pan", "хлеба", extra="la"),
        C("vino", "вина", extra="la"),
        C("cerveza", "пива", extra="el"),
        C("queso", "сыра", extra="la"),
        C("a María", "Марию", rv="love", extra="la"),
        C("a Juan", "Хуана", rv="love", extra="el"),
        C("a los niños", "детей", rv="love", extra="las"),
    ],
    "pensar": [
        C(),
        C("mucho", "много", pre=True, kinds="yq", extra="muy"),
        C("en María", "о Марии", extra="a"),
        C("en el examen", "об экзамене", extra="a la"),
        C("en el dinero", "о деньгах", extra="a la"),
        C("en los niños", "о детях", extra="a las"),
        C("en el fútbol", "о футболе", extra="a la"),
        C("en la música", "о музыке", extra="a el"),
    ],
    "perder": [
        C("dinero", "деньги", ru_neg="денег", extra="la"),
        C("el tiempo", "время", extra="la"),
        C("mucho", "много", pre=True, kinds="yq", extra="muy"),
        C("los libros", "книги", extra="las"),
        C("las cartas", "письма", extra="los"),
    ],
    "empezar": [
        C("hoy", "сегодня", pre=True, move=True),
        C("mañana", "завтра", pre=True, move=True),
        C("la clase", "урок", extra="el"),
        C("el libro", "книгу", extra="la"),
        C("el examen", "экзамен", extra="la"),
        C(),
    ],
    "entender": [
        C(),
        C("español", "по-испански", extra="inglés"),
        C("ruso", "по-русски", extra="español"),
        C("la pregunta", "вопрос", extra="el"),
        C("la palabra", "слово", extra="el"),
        C("las palabras", "слова", extra="los"),
        C("todo", "всё", pre=True, kinds="yq"),
        C("bien", "хорошо", pre=True, kinds="yq"),
    ],
    "cerrar": [
        C("la puerta", "дверь", extra="el"),
        C("la ventana", "окно", extra="el"),
        C("las puertas", "двери", extra="los"),
        C("las ventanas", "окна", extra="los"),
        C("el libro", "книгу", extra="la"),
        C("la casa", "дом", extra="el"),
    ],
    "pedir": [
        C("agua", "воды", extra="la"),
        C("ayuda", "помощи", extra="el"),
        C("dinero", "денег", extra="la"),
        C("pan", "хлеба", extra="la"),
        C("un café", "кофе", rv="order", drop="un", extra="una"),
        C("vino", "вино", rv="order", extra="la"),
        C("cerveza", "пиво", rv="order", extra="el"),
    ],
    "elegir": [
        C("el café", "кофе", drop="el", extra="la"),
        C("el libro", "книгу", extra="la"),
        C("el vino", "вино", drop="el", extra="la"),
        C("la música", "музыку", drop="la", extra="el"),
        C("la mesa", "стол", extra="el"),
        C("el hotel", "отель", extra="la"),
        C("la casa", "дом", extra="el"),
        C("bien", "хорошо", pre=True, kinds="yq"),
    ],
    "repetir": [
        C("la pregunta", "вопрос", extra="el"),
        C("la palabra", "слово", extra="el"),
        C("las palabras", "слова", extra="los"),
        C(),
        C("todo", "всё", pre=True, kinds="yq"),
    ],
    "reír": [
        C(),
        C("mucho", "много", pre=True, kinds="yq", extra="muy"),
    ],
    "conocer": [
        C("a María", "Марию", extra="la"),
        C("a Juan", "Хуана", extra="el"),
        C("a Pedro", "Педро", extra="el"),
        C("a Miguel", "Мигеля", extra="el"),
        C("Madrid", "Мадрид", extra="a"),
        C("España", "Испанию", extra="a"),
        C("Moscú", "Москву", extra="a"),
        C("a los niños", "детей", extra="las"),
    ],
    "traducir": [
        C("el libro", "книгу", extra="la"),
        C("la carta", "письмо", extra="el"),
        C("las cartas", "письма", extra="los"),
        C("la palabra", "слово", extra="el"),
        C("la pregunta", "вопрос", extra="el"),
        C("bien", "хорошо", pre=True, kinds="yq"),
        C("mucho", "много", pre=True, kinds="yq", extra="muy"),
        C("al español", "на испанский", extra="el en"),
        C("al ruso", "на русский", extra="el en"),
    ],
    "producir": [
        C("vino", "вино", extra="la"),
        C("queso", "сыр", extra="la"),
        C("cerveza", "пиво", extra="el"),
        C("café", "кофе", extra="la"),
        C("pan", "хлеб", extra="la"),
        C("mucho", "много", pre=True, kinds="yq", extra="muy"),
    ],
    "ofrecer": [
        C("café", "кофе", extra="la"),
        C("agua", "воду", ru_neg="воды", extra="la"),
        C("vino", "вино", extra="la"),
        C("ayuda", "помощь", ru_neg="помощи", extra="el"),
        C("dinero", "деньги", ru_neg="денег", extra="la"),
        C("pan", "хлеб", extra="la"),
        C("cerveza", "пиво", extra="el"),
    ],
    # «Ты благодаришь за кофе?», «Я не благодарю за помощь» — странно: только утверждение
    # и упрёк «Они не благодарят за помощь».
    "agradecer": [
        C("la ayuda", "за помощь", kinds="y", extra="por el"),
        C("la ayuda", "за помощь", kinds="n", extra="por el",
          who="tú él ella usted vosotros vosotras ellos ellas ustedes"),
        C("el café", "за кофе", kinds="y", extra="por la"),
        C("el libro", "за книгу", kinds="y", extra="por la"),
        C("la carta", "за письмо", kinds="y", extra="por el"),
        C("el vino", "за вино", kinds="y", extra="por la"),
        C("todo", "за всё", kinds="y", extra="por"),
        C("el dinero", "за деньги", kinds="y", extra="por la"),
    ],
    "hacer": [
        C("café", "кофе", extra="la"),
        C("pan", "хлеб", extra="la"),
        C("mucho", "много", pre=True, kinds="yq", extra="muy"),
        C("todo", "всё", pre=True, kinds="yq"),
        C("preguntas", "вопросы", ru_neg="вопросов", rv="ask"),
    ],
    "saber": [
        C(),
        C("español", "испанский", ru_neg="испанского", extra="inglés"),
        C("todo", "всё", pre=True, kinds="yq"),
        # «…где он живёт»: «él» ловушкой нельзя — «dónde vive él» тоже верно.
        C("dónde vive", "где он живёт", comma=True, extra="vives cuándo", ban="él ella usted", cross=True,
          who="yo tú ella usted nosotros nosotras vosotros vosotras ellos ellas ustedes"),
        C("cuándo vuelve", "когда он возвращается", comma=True, extra="vuelves dónde", ban="él ella usted",
          cross=True, who="yo tú ella usted nosotros nosotras vosotros vosotras ellos ellas ustedes"),
    ],
    "traer": [
        C("pan", "хлеб", ru_neg="хлеба", extra="la"),
        C("agua", "воду", ru_neg="воды", extra="la"),
        C("vino", "вино", extra="la"),
        C("café", "кофе", extra="la"),
        C("cerveza", "пиво", extra="el"),
        C("queso", "сыр", extra="la"),
        C("el libro", "книгу", extra="la"),
        C("los libros", "книги", extra="las"),
        C("la carta", "письмо", extra="el"),
        C("el dinero", "деньги", extra="la"),
        C("la guitarra", "гитару", extra="el"),
    ],
    "dar": [
        C("clases de español", "уроки испанского", extra="a"),
        C("clases de ruso", "уроки русского", extra="a"),
        C("clases", "уроки"),
        C("dinero", "деньги", ru_neg="денег", extra="la"),
        C("mucho", "много", pre=True, kinds="yq", extra="muy"),
    ],
    "salir": [
        C("de casa", "из дома", extra="a"),
        C("hoy", "сегодня", pre=True, move=True),
        C("del hotel", "из отеля", extra="al"),
        C("de clase", "из класса", extra="a"),
        C("del colegio", "из школы", extra="al"),
        C("de Madrid", "из Мадрида", rv="leave", extra="a"),
        C("a la calle", "на улицу", extra="de"),
        C(),
    ],
    "ver": [
        C("la casa", "дом", extra="a el"),
        C("el autobús", "автобус", extra="a la"),
        C("a María", "Марию", extra="la"),
        C("a Juan", "Хуана", extra="el"),
        C("a los niños", "детей", extra="las"),
        C("el parque", "парк", extra="a la"),
        C("la plaza", "площадь", extra="a el"),
        C("bien", "хорошо", pre=True, kinds="yq"),
        C(),
    ],
}

# Подлежащее-существительное: (es, ru, лицо, ловушка-артикль). Артикль с маленькой буквы:
# в начале фразы его поднимет cap(), а в alt («Hoy los niños juegan.») он стоит в середине.
SUBJ = {
    "niños": ("los niños", "Дети", "ellos", "las"),
    "niño": ("el niño", "Ребёнок", "él", "la"),
    "maría": ("María", "Мария", "ella", None),
    "juan": ("Juan", "Хуан", "él", None),
    "pedro": ("Pedro", "Педро", "él", None),
    "miguel": ("Miguel", "Мигель", "él", None),
    "médico": ("el médico", "Врач", "él", "la"),
    "mj": ("María y Juan", "Мария и Хуан", "ellos", None),
    "pm": ("Pedro y Miguel", "Педро и Мигель", "ellos", None),
    "clase": ("la clase", "Урок", "ella", "el"),
    "examen": ("el examen", "Экзамен", "él", "la"),
    "música": ("la música", "Музыка", "ella", "el"),
    "autobús": ("el autobús", "Автобус", "él", "la"),
    "españa": ("España", "Испания", "ella", None),
}


def conj_phrase(v: dict, who: str, kind: str, c: C, rng: random.Random, subj: str | None = None) -> dict:
    """«Ella no vuelve a casa.» — местоимение (или существительное) + (no) + глагол + дополнение."""
    p = PERSONS[who]
    f = p["form"]
    neg, q = kind == "n", kind == "q"
    s = SUBJ[subj] if subj else None
    head = s[0].split() if s else [who]
    core = (["no"] if neg else []) + [v["forms"][f]]
    comp = c.es.split()
    words = head + core + comp
    alts = []
    if c.move:
        alts += [head + comp + core, comp + head + core]
    if c.drop:
        alts.append(head + core + [w for w in comp if w != c.drop])
    if q and not s and who in POLITE:
        alts.append(core + [who] + comp)

    rverb = v["ru"][c.rv][p["ru_form"]]
    robj = c.ru_neg if neg and c.ru_neg else c.ru
    rsubj = s[1] if s else p["ru"]
    if c.pre:
        parts = [rsubj, robj] + (["не"] if neg else []) + [rverb]
    else:
        parts = [rsubj] + (["не"] if neg else []) + [rverb + ("," if c.comma else ""), robj]

    answer = {w.lower() for a in [words, *alts] for w in a}
    conf = confused_forms(v["forms"], who, 2, exclude=answer)
    cross = c.cross if c.cross is not None else v["es"] == "conocer"
    cands = [v["wrong"][f], conf[:1], c.extra]
    if cross and v["cross"]:
        cands.append(v["cross"][f])
    if s:
        cands.append(s[3])
    else:
        cands.append(subject_trap(who, rng, answer | c.ban))
    cands.append(conf[1:])
    return make(words, q, ru_line(parts, q), cands, who=who, verb=v["es"], topics=vtopics(v, who),
                hint=None if s else p.get("hint"), alts=alts, neg=neg, ban=c.ban)


def basic_phrases(rng: random.Random) -> list[dict]:
    out = []
    for n, (inf, comps) in enumerate(BASIC.items()):
        v = VERBS[inf]
        i = n * 3  # разный сдвиг у глаголов, чтобы дополнения не шли одинаково
        for who in WHO:
            for kind in "ynq":
                if who == "yo" and kind == "q":
                    continue
                pool = [c for c in comps if c.ok(who, kind)]
                if not pool:
                    continue
                out.append(conj_phrase(v, who, kind, pool[i % len(pool)], rng))
                i += 1
    return out


# Подлежащее-существительное: «Los niños juegan aquí.», «La clase empieza hoy.»
NOUN_PHRASES = [
    ("niños", "jugar", C("aquí", "здесь")),
    ("niños", "jugar", C("al fútbol", "в футбол", extra="el")),
    ("niños", "reír", C("mucho", "много", pre=True, kinds="yq", extra="muy")),
    ("niños", "querer", C("agua", "воды", extra="la")),
    ("niños", "volver", C("a casa", "домой", extra="en")),
    ("niños", "salir", C("del colegio", "из школы", extra="al")),
    ("niños", "repetir", C("la palabra", "слово", extra="el")),
    ("niños", "hacer", C("preguntas", "вопросы", ru_neg="вопросов", rv="ask")),
    ("niños", "entender", C("la pregunta", "вопрос", extra="el")),
    ("niño", "querer", C("pan", "хлеба", extra="la")),
    ("niño", "contar", C("el dinero", "деньги", extra="la")),
    ("niño", "cerrar", C("la puerta", "дверь", extra="el")),
    ("maría", "volver", C("mañana", "завтра", pre=True, move=True)),
    ("maría", "conocer", C("Madrid", "Мадрид", extra="a")),
    ("maría", "traducir", C("la carta", "письмо", extra="el")),
    ("maría", "elegir", C("la música", "музыку", drop="la", extra="el")),
    ("maría", "pedir", C("un café", "кофе", rv="order", drop="un", extra="una")),
    ("juan", "jugar", C("al fútbol", "в футбол", extra="el")),
    ("juan", "entender", C("español", "по-испански", extra="inglés")),
    ("juan", "recordar", C("la promesa", "обещание", extra="el")),
    ("juan", "dar", C("clases de español", "уроки испанского", extra="a")),
    ("pedro", "querer", C("vino", "вина", extra="la")),
    ("pedro", "perder", C("el tiempo", "время", extra="la")),
    ("pedro", "traer", C("el pan", "хлеб", extra="la")),
    ("pedro", "producir", C("vino", "вино", extra="la")),
    ("pedro", "volar", C("a Madrid", "в Мадрид", extra="en")),
    ("miguel", "ofrecer", C("ayuda", "помощь", ru_neg="помощи", extra="el")),
    ("miguel", "pensar", C("en María", "о Марии", extra="a")),
    ("miguel", "saber", C("todo", "всё", pre=True, kinds="yq")),
    ("miguel", "ver", C("el autobús", "автобус", extra="a la")),
    ("médico", "volver", C("mañana", "завтра", pre=True, move=True)),
    ("médico", "recordar", C("la palabra", "слово", extra="el")),
    ("médico", "repetir", C("la pregunta", "вопрос", extra="el")),
    ("mj", "volver", C("hoy", "сегодня", pre=True, move=True)),
    ("mj", "jugar", C("al fútbol", "в футбол", extra="el")),
    ("mj", "conocer", C("a Pedro", "Педро", extra="el")),
    ("pm", "pedir", C("cerveza", "пиво", rv="order", extra="el")),
    ("pm", "salir", C("de casa", "из дома", extra="a")),
    ("clase", "empezar", C("hoy", "сегодня", pre=True, move=True, rv="itself")),
    ("examen", "empezar", C("mañana", "завтра", pre=True, move=True, rv="itself")),
    ("música", "empezar", C(rv="itself")),
    ("autobús", "salir", C("hoy", "сегодня", pre=True, move=True, rv="depart")),
    ("españa", "producir", C("mucho vino", "много вина", kinds="yq")),
]


def noun_phrases(rng: random.Random) -> list[dict]:
    out = []
    for subj, inf, c in NOUN_PHRASES:
        who = SUBJ[subj][2]
        for kind in "ynq":
            if c.ok(who, kind):
                out.append(conj_phrase(VERBS[inf], who, kind, c, rng, subj=subj))
    return out


# ---------- ¿Cuánto cuesta…? ----------

ITEMS = [
    ("el libro", "книга"), ("el café", "кофе"), ("el pan", "хлеб"), ("el vino", "вино"), ("la casa", "дом"),
    ("la cerveza", "пиво"), ("el hotel", "отель"), ("la mesa", "стол"), ("el queso", "сыр"),
    ("la guitarra", "гитара"), ("la clase", "урок"), ("el examen", "экзамен"),
    ("los libros", "книги"), ("las casas", "дома"), ("los zapatos", "ботинки"), ("las clases", "уроки"),
    ("las mesas", "столы"),
]
ART_SWAP = {"el": "la", "la": "el", "los": "las", "las": "los"}
ART_WHO = {"el": "él", "la": "ella", "los": "ellos", "las": "ellas"}


def costar_phrases() -> list[dict]:
    out = []
    v = VERBS["costar"]
    for es, ru in ITEMS:
        art = es.split()[0]
        plural = art in ("los", "las")
        form, other, wrong = ("cuestan", "cuesta", "costan") if plural else ("cuesta", "cuestan", "costa")
        rv = "стоят" if plural else "стоит"
        who = ART_WHO[art]
        noun = es.split()
        common = dict(who=who, verb="costar", topics=["ue"])
        out.append(make(["cuánto", form] + noun, True, f"Сколько {rv} {ru}?",
                        [wrong, other, ART_SWAP[art], "qué"], **common))
        out.append(make(noun + [form, "mucho"], False, f"{cap(ru)} {rv} дорого.",
                        [wrong, other, ART_SWAP[art], "muy"], **common))
        out.append(make(noun + ["no", form, "mucho"], False, f"{cap(ru)} {rv} недорого.",
                        [wrong, other, "muy", ART_SWAP[art]], neg=True, **common))
        out.append(make(noun + [form, "mucho"], True, f"{cap(ru)} {rv} дорого?",
                        [wrong, other, ART_SWAP[art], "muy"], **common))
    out.append(make(["cuánto", "cuesta"], True, "Сколько стоит?", ["costa", "cuestan", "qué"],
                    verb="costar", topics=["ue"]))
    assert v["forms"][2] == "cuesta"
    return out


# ---------- seguir: «всё ещё» ----------

PLACES = [
    C("aquí", "здесь"),
    C("en casa", "дома", extra="a"),
    C("en Madrid", "в Мадриде", extra="a"),
    C("en España", "в Испании", extra="a"),
    C("en clase", "на уроке", extra="a"),
    C("en el hotel", "в отеле", extra="a la"),
    C("en el parque", "в парке", extra="a la"),
]


def seguir_phrase(who: str, c: C, q: bool, rng: random.Random, subj: str | None = None, why: bool = False) -> dict:
    """«Ella sigue en casa.» — «Она всё ещё дома.»; why — «¿Por qué sigues aquí?»"""
    v = VERBS["seguir"]
    p = PERSONS[who]
    f = p["form"]
    form = v["forms"][f]
    comp = c.es.split()
    s = SUBJ[subj] if subj else None
    alts = []
    if why:
        if who in DROP:
            words = ["por", "qué", form] + comp
        else:
            words = ["por", "qué", form, who] + comp
            alts = [["por", "qué", who, form] + comp]
        parts = ["почему", p["ru"], "всё ещё", c.ru]
    else:
        head = s[0].split() if s else [who]
        words = head + [form] + comp
        if q and not s and who in POLITE:
            alts = [[form, who] + comp]
        parts = [s[1] if s else p["ru"], "всё ещё", c.ru]
    answer = {w.lower() for a in [words, *alts] for w in a}
    conf = confused_forms(v["forms"], who, 2, exclude=answer)
    cands = [v["wrong"][f], conf[:1], c.extra]
    if why:
        cands.append("porque")
    if s:
        cands.append(s[3])
    elif who not in DROP or not why:
        cands.append(subject_trap(who, rng, answer))
    cands.append(conf[1:])
    return make(words, q, ru_line(parts, q), cands, who=who, verb="seguir", topics=vtopics(v, who),
                hint=None if s else p.get("hint"), alts=alts)


def seguir_phrases(rng: random.Random) -> list[dict]:
    out = []
    i = 0
    for who in WHO:
        for q in (False, True):
            if who == "yo" and q:
                continue
            out.append(seguir_phrase(who, PLACES[i % len(PLACES)], q, rng))
            i += 1
    for subj, k in (("maría", 1), ("niños", 6), ("juan", 2), ("médico", 0), ("pedro", 5)):
        for q in (False, True):
            out.append(seguir_phrase(SUBJ[subj][2], PLACES[k], q, rng, subj=subj))
    for who in ("yo", "tú", "él", "ella", "usted", "nosotros", "vosotros", "ellos", "ustedes"):
        out.append(seguir_phrase(who, PLACES[i % len(PLACES)], True, rng, why=True))
        i += 1
    # ¿Quién sigue aquí?
    out.append(make(["quién", "sigue", "aquí"], True, "Кто всё ещё здесь?", ["segue", "siguen", "qué"],
                    verb="seguir", topics=["i"]))
    out.append(make(["quién", "sigue", "en", "casa"], True, "Кто всё ещё дома?", ["segue", "siguen", "a"],
                    verb="seguir", topics=["i"]))
    return out


# ---------- 2. Могу, хочу, умею + что делать ----------
# (испанский инфинитив, по-русски, по-русски при «не» — несовершенный вид: «не хочу возвращаться»)

CAN = [
    ("ayudar", "помочь"), ("esperar", "подождать"), ("pagar aquí", "заплатить здесь"), ("entrar", "войти"),
    ("hablar", "говорить"), ("trabajar", "работать"), ("descansar", "отдохнуть"), ("volver", "вернуться"),
    ("jugar aquí", "играть здесь"), ("repetir", "повторить"), ("salir", "выйти"), ("entender", "понять"),
    ("elegir", "выбрать"), ("empezar", "начать"), ("traducir", "перевести"), ("llamar", "позвонить"),
    ("leer", "читать"), ("escribir", "писать"), ("abrir la puerta", "открыть дверь"),
    ("cerrar la ventana", "закрыть окно"), ("comprar pan", "купить хлеб"), ("vivir aquí", "жить здесь"),
    ("comer aquí", "есть здесь"), ("pedir ayuda", "попросить помощи"),
]
WANT = [
    ("comer", "есть"), ("beber", "пить"), ("hablar", "говорить"), ("trabajar", "работать"),
    ("descansar", "отдохнуть", "отдыхать"), ("volver", "вернуться", "возвращаться"), ("jugar", "играть"),
    ("bailar", "танцевать"), ("cantar", "петь"), ("viajar", "путешествовать"),
    ("aprender español", "учить испанский"), ("leer", "читать"), ("vivir aquí", "жить здесь"),
    ("ayudar", "помочь", "помогать"), ("pagar", "заплатить", "платить"), ("saber", "знать"),
    ("pedir vino", "заказать вино", "заказывать вино"), ("elegir", "выбрать", "выбирать"),
    ("empezar", "начать", "начинать"), ("salir", "выйти", "выходить"),
    ("comprar pan", "купить хлеб", "покупать хлеб"), ("esperar", "подождать", "ждать"),
    ("pasear", "погулять", "гулять"), ("repetir", "повторить", "повторять"),
]
KNOW_HOW = [
    ("cantar", "петь"), ("bailar", "танцевать"), ("leer", "читать"), ("escribir", "писать"),
    ("hablar español", "говорить по-испански"), ("jugar al fútbol", "играть в футбол"),
    ("traducir", "переводить"), ("esperar", "ждать"), ("escuchar", "слушать"), ("contar", "считать"),
    ("elegir", "выбирать"),
]
MODALS = [  # глагол, значение, инфинитивы, сколько фраз на лицо и вид
    ("poder", "", CAN, 2),
    ("querer", "", WANT, 2),
    ("saber", "can", KNOW_HOW, 1),
]


def modal_phrase(v: dict, rv: str, inf: tuple, who: str, kind: str, rng: random.Random) -> dict:
    """«Puedo ayudar.», «Ella no quiere volver.», «¿Sabes bailar?»"""
    p = PERSONS[who]
    f = p["form"]
    neg, q = kind == "n", kind == "q"
    inf_es = inf[0].split()
    ru_inf = inf[2] if neg and len(inf) > 2 else inf[1]
    head = [] if who in DROP else [who]
    words = head + (["no"] if neg else []) + [v["forms"][f]] + inf_es
    alts = [[v["forms"][f], who] + inf_es] if q and who in POLITE else []
    parts = [p["ru"]] + (["не"] if neg else []) + [v["ru"][rv][p["ru_form"]], ru_inf]
    answer = {w.lower() for a in [words, *alts] for w in a}
    conf = confused_forms(v["forms"], who, 2, exclude=answer)
    conj = forms_of(inf_es[0])[f]  # «puedes ayudas» — частая ошибка
    cands = [v["wrong"][f], conf[:1], conj]
    if v["cross"]:
        cands.append(v["cross"][f])
    cands.append(subject_trap(who, rng, answer) if head else conf[1:])
    cands.append(conf[1:])
    return make(words, q, ru_line(parts, q), cands, who=who, verb=v["es"], topics=vtopics(v, who),
                hint=p.get("hint"), alts=alts, neg=neg)


def modal_phrases(rng: random.Random) -> list[dict]:
    out = []
    for inf, rv, infs, per in MODALS:
        v = VERBS[inf]
        i = 0
        for who in WHO:
            for kind in "ynq":
                if who == "yo" and kind == "q" and inf != "poder":  # «¿Puedo entrar?» — да, «¿Quiero…?» — нет
                    continue
                for _ in range(per):
                    out.append(modal_phrase(v, rv, infs[i % len(infs)], who, kind, rng))
                    i += 1
    return out


# ---------- 3. Вопросы со словами ----------

QUE = (["qué"], "что", ["dónde", "cómo"])
CUANDO = (["cuándo"], "когда", ["dónde", "qué"])
DONDE = (["dónde"], "где", ["cuándo", "qué"])
PORQUE = (["por", "qué"], "почему", ["porque"])
COMO = (["cómo"], "как", ["qué", "dónde"])
ENQUE = (["en", "qué"], "о чём", ["a", "dónde"])

# глагол: [(слово, дополнение, с «no», можно ли «я»)]
WH = {
    "volver": [(CUANDO, C(), False, False), (CUANDO, C("a casa", "домой", extra="en"), False, False),
               (PORQUE, C(), True, False), (PORQUE, C("a casa", "домой", extra="en"), True, False)],
    "contar": [(QUE, C(rv="tell", who="tú él ella usted vosotros ellos ellas ustedes"), False, False),
               (CUANDO, C("el dinero", "деньги", extra="la"), False, False)],
    "poder": [(PORQUE, C(), True, True)],
    "recordar": [(QUE, C(), False, False), (PORQUE, C(), True, True)],
    "volar": [(CUANDO, C("a Madrid", "в Мадрид", extra="en"), False, False),
              (CUANDO, C("a España", "в Испанию", extra="en"), False, False)],
    "jugar": [(DONDE, C(), False, False), (CUANDO, C(), False, False), (PORQUE, C(), True, False),
              (DONDE, C("al fútbol", "в футбол", extra="el"), False, False)],
    "querer": [(QUE, C(), False, False), (PORQUE, C(), True, False)],
    "pensar": [(QUE, C(), False, False), (ENQUE, C(), False, False)],
    "perder": [(PORQUE, C("el tiempo", "время", extra="la"), False, False)],
    "empezar": [(CUANDO, C(), False, False), (PORQUE, C(), True, False)],
    "entender": [(QUE, C(), True, False), (PORQUE, C(), True, True)],
    "cerrar": [(PORQUE, C("la puerta", "дверь", extra="el"), False, False),
               (PORQUE, C("la ventana", "окно", extra="el"), False, False)],
    "pedir": [(QUE, C(rv="order"), False, False)],
    "elegir": [(QUE, C(), False, False)],
    "repetir": [(PORQUE, C(), False, False), (QUE, C(), False, False)],
    "reír": [(PORQUE, C(), False, False), (PORQUE, C(), True, False)],
    "traducir": [(QUE, C(), False, False), (COMO, C("la palabra", "слово", extra="el"), False, False)],
    "producir": [(QUE, C(), False, False)],
    "ofrecer": [(QUE, C(), False, False)],
    "hacer": [(QUE, C(), False, False), (QUE, C("hoy", "сегодня"), False, False),
              (PORQUE, C("preguntas", "вопросы", rv="ask"), False, False)],
    "saber": [(QUE, C(), False, False), (PORQUE, C(), True, False)],
    "traer": [(QUE, C(), False, False)],
    "dar": [(CUANDO, C("clases", "уроки"), False, False)],
    "salir": [(CUANDO, C(), False, False), (PORQUE, C("de casa", "из дома", extra="a"), True, False)],
    "ver": [(QUE, C(), False, False)],
}
WH_WHO = ["tú", "él", "ella", "usted", "nosotros", "vosotros", "ellos", "ellas", "ustedes"]


def wh_phrase(v: dict, who: str, wq: tuple, c: C, neg: bool, rng: random.Random) -> dict:
    """«¿Cuándo vuelves?», «¿Por qué no vuelve ella?» (alt «¿Por qué ella no vuelve?»)."""
    p = PERSONS[who]
    f = p["form"]
    w_es, w_ru, w_traps = wq
    core = (["no"] if neg else []) + [v["forms"][f]]
    comp = c.es.split()
    alts = []
    if who in DROP:
        words = w_es + core + comp
    else:
        words = w_es + core + [who] + comp
        alts = [w_es + [who] + core + comp]
    parts = [w_ru, p["ru"]] + (["не"] if neg else []) + [v["ru"][c.rv][p["ru_form"]], c.ru]
    answer = {w.lower() for a in [words, *alts] for w in a}
    conf = confused_forms(v["forms"], who, 2, exclude=answer)
    cands = [v["wrong"][f], conf[:1], w_traps[:1], c.extra]
    cands.append(subject_trap(who, rng, answer) if who not in DROP else conf[1:])
    cands += [w_traps[1:], conf[1:]]
    return make(words, True, ru_line(parts, True), cands, who=who, verb=v["es"], topics=vtopics(v, who),
                hint=p.get("hint"), alts=alts)


def wh_phrases(rng: random.Random) -> list[dict]:
    out = []
    for n, (inf, entries) in enumerate(WH.items()):
        v = VERBS[inf]
        i = n
        for who in WH_WHO:
            fits = [e for e in entries if e[1].who is None or who in e[1].who]
            wq, c, neg, _ = fits[i % len(fits)]
            out.append(wh_phrase(v, who, wq, c, neg, rng))
            i += 1
        for wq, c, neg, yo in entries:
            if yo:  # «¿Por qué no puedo?»
                out.append(wh_phrase(v, "yo", wq, c, neg, rng))
    return out


# ¿Quién…? — глагол как у «он».
QUIEN = [
    ("querer", C("café", "кофе", extra="la"), False),
    ("querer", C("jugar", "играть"), False),
    ("poder", C("ayudar", "помочь"), False),
    ("poder", C("traducir", "перевести"), False),
    ("poder", C(), True),
    ("saber", C(), False),
    ("saber", C("cantar", "петь", rv="can"), False),
    ("cerrar", C("la puerta", "дверь", extra="el"), False),
    ("pedir", C("vino", "вино", rv="order", extra="la"), False),
    ("entender", C("la pregunta", "вопрос", extra="el"), False),
    ("entender", C(), True),
    ("recordar", C("la palabra", "слово", extra="el"), False),
    ("jugar", C("al fútbol", "в футбол", extra="el"), False),
    ("volver", C("hoy", "сегодня", pre=True), False),
    ("empezar", C(), False),
    ("repetir", C("la pregunta", "вопрос", extra="el"), False),
    ("elegir", C("la música", "музыку", extra="el"), False),
    ("conocer", C("a María", "Марию", extra="la"), False),
    ("traducir", C("la carta", "письмо", extra="el"), False),
    ("ofrecer", C("ayuda", "помощь", extra="el"), False),
    ("hacer", C("café", "кофе", extra="la"), False),
    ("traer", C("el pan", "хлеб", extra="la"), False),
    ("dar", C("clases de español", "уроки испанского", extra="a"), False),
    ("ver", C("el autobús", "автобус", extra="a la"), False),
    ("salir", C("hoy", "сегодня", pre=True), False),
    ("contar", C("el dinero", "деньги", extra="la"), False),
    ("perder", C("el tiempo", "время", extra="la"), False),
    ("pensar", C("en María", "о Марии", extra="a"), False),
    ("reír", C(), False),
    ("volar", C("a Madrid", "в Мадрид", extra="en"), False),
    ("producir", C("vino", "вино", extra="la"), False),
]


def quien_phrases() -> list[dict]:
    out = []
    for inf, c, neg in QUIEN:
        v = VERBS[inf]
        words = ["quién"] + (["no"] if neg else []) + [v["forms"][2]] + c.es.split()
        rverb = v["ru"][c.rv][2]
        parts = ["кто"] + ([c.ru] if c.pre else []) + (["не"] if neg else []) + [rverb] + ([] if c.pre else [c.ru])
        cands = [v["wrong"][2], v["forms"][5], c.extra, "qué", v["forms"][1]]
        out.append(make(words, True, ru_line(parts, True), cands, verb=inf, topics=vtopics(v, None), neg=neg))
    return out


# ---------- 5. Кого? Что? — me, te, lo, la, nos, os, los, las ----------

OBJ = {  # винительный, дательный, «кто» для ловушки, соседнее местоимение, лицо, подсказка
    "me": ("меня", "мне", "yo", "te", 1, None),
    "te": ("тебя", "тебе", "tú", "me", 2, None),
    "lo": ("его", "ему", "él", "la", 3, None),
    "la": ("её", "ей", "ella", "lo", 3, None),
    "nos": ("нас", "нам", "nosotros", "os", 1, None),
    "os": ("вас", "вам", "vosotros", "nos", 2, "друзьям"),
    "los": ("их", "им", "ellos", "lo", 3, None),
    "las": ("их", "им", "ellas", "los", 3, "о подругах"),
}
OBJ_ORDER = ["te", "me", "lo", "la", "nos", "os", "los", "las"]


def person_of(who: str) -> int:
    return 1 if who in FIRST else 2 if who in SECOND else 3


def obj_ok(who: str, obj: str) -> bool:
    """Не «я — меня», не «ты — вас»; две подсказки сразу («друзьям» и «вежливо») не даём."""
    o = OBJ[obj]
    if o[4] in (1, 2) and o[4] == person_of(who):
        return False
    return not (o[5] and PERSONS[who].get("hint"))


# глагол: (значение, падеж: 0 — кого, 1 — кому; какие местоимения)
PRON_VERBS = {
    "querer": ("love", 0, OBJ_ORDER),
    "entender": ("", 0, OBJ_ORDER),
    "recordar": ("", 0, OBJ_ORDER),
    "conocer": ("", 0, OBJ_ORDER),
    "ver": ("", 0, OBJ_ORDER),
    "esperar": ("", 0, OBJ_ORDER),
    "buscar": ("", 0, OBJ_ORDER),
    "escuchar": ("", 0, OBJ_ORDER),
    # «Te ayudo», «Te llamo»: по-русски «кому»; lo/le тут спорны — только me, te, nos, os.
    "ayudar": ("", 1, ["te", "me", "nos", "os"]),
    "llamar": ("", 1, ["te", "me", "nos", "os"]),
}


def pron_phrase(v: dict, rv: str, case: int, who: str, obj: str, kind: str, rng: random.Random) -> dict:
    """«Yo te espero.» — «Я тебя жду.»; «Ellos no nos entienden.» — «Они нас не понимают.»"""
    p = PERSONS[who]
    f = p["form"]
    neg, q = kind == "n", kind == "q"
    o = OBJ[obj]
    words = [who] + (["no"] if neg else []) + [obj, v["forms"][f]]
    alts = [[obj, v["forms"][f], who]] if q and who in POLITE else []
    parts = [p["ru"], o[case]] + (["не"] if neg else []) + [v["ru"][rv][p["ru_form"]]]
    answer = {w.lower() for a in [words, *alts] for w in a}
    conf = confused_forms(v["forms"], who, 2, exclude=answer)
    cands = [o[3], o[2], v["wrong"][f] or conf[:1], subject_trap(who, rng, answer), conf[:1]]
    return make(words, q, ru_line(parts, q), cands, who=who, verb=v["es"],
                topics=vtopics(v, who) + ["pron"], hint=p.get("hint") or o[5], alts=alts, neg=neg)


def pron_phrases(rng: random.Random) -> list[dict]:
    out = []
    for n, (inf, (rv, case, objs)) in enumerate(PRON_VERBS.items()):
        v = VERBS[inf]
        i = n
        for who in WHO:
            for kind in "ynq":
                if who == "yo" and kind == "q":
                    continue
                pool = [o for o in objs if obj_ok(who, o)]
                out.append(pron_phrase(v, rv, case, who, pool[i % len(pool)], kind, rng))
                i += 1
    return out


# Вещи: род — по испанскому слову. «Я её читаю.» (книгу — el libro) → «Yo lo leo.»
THINGS = {  # es, по-русски в фразе (вин.), по-русски «его/её/их»
    "libro": ("el libro", "книгу", "её"),
    "libros": ("los libros", "книги", "их"),
    "carta": ("la carta", "письмо", "его"),
    "cartas": ("las cartas", "письма", "их"),
    "puerta": ("la puerta", "дверь", "её"),
    "ventana": ("la ventana", "окно", "его"),
    "pan": ("el pan", "хлеб", "его"),
    "vino": ("el vino", "вино", "его"),
    "cerveza": ("la cerveza", "пиво", "его"),
    "café": ("el café", "кофе", "его"),
    "dinero": ("el dinero", "деньги", "их"),
    "casa": ("la casa", "дом", "его"),
    "pregunta": ("la pregunta", "вопрос", "его"),
    "palabra": ("la palabra", "слово", "его"),
    "palabras": ("las palabras", "слова", "их"),
    "música": ("la música", "музыку", "её"),
    "queso": ("el queso", "сыр", "его"),
    "autobús": ("el autobús", "автобус", "его"),
    "promesa": ("la promesa", "обещание", "его"),
    "mesa": ("la mesa", "стол", "его"),
}
ES_PRON = {"el": "lo", "la": "la", "los": "los", "las": "las"}
RU_GUESS = {"её": "la", "его": "lo", "их": "los"}  # как подсказал бы русский род
NUM_SWAP = {"lo": "los", "la": "las", "los": "lo", "las": "la"}
GEN_SWAP = {"lo": "la", "la": "lo", "los": "las", "las": "los"}
# Глаголы из PRON_VERBS и lo_phrases сюда не берём: «Yo la entiendo» уже значит «Я её понимаю».
THING_VERBS = {  # глагол: (значение, вещи)
    "cerrar": ("", "puerta ventana libro casa"),
    "abrir": ("", "puerta ventana libro carta"),
    "leer": ("", "libro carta libros cartas"),
    "escribir": ("", "carta cartas palabra palabras"),
    "traer": ("", "pan vino cerveza café dinero libro libros queso"),
    "comprar": ("", "pan vino casa libro queso cerveza"),
    "pedir": ("order", "café vino cerveza"),
    "elegir": ("", "libro vino música casa mesa"),
    "traducir": ("", "libro carta palabra pregunta"),
    "repetir": ("", "pregunta palabra palabras"),
    "perder": ("", "dinero libro"),
    "contar": ("", "dinero libros palabras"),
    "vender": ("", "casa libro vino"),
    "producir": ("", "vino queso cerveza"),
    "ofrecer": ("", "café vino"),
}
THING_WHO = ["yo", "tú", "él", "ella", "nosotros", "ellos"]  # без своих подсказок: подсказка — о вещи


def thing_phrase(v: dict, rv: str, who: str, thing: str, kind: str, rng: random.Random) -> dict:
    p = PERSONS[who]
    f = p["form"]
    neg, q = kind == "n", kind == "q"
    es, ru_noun, ru_pron = THINGS[thing]
    obj = ES_PRON[es.split()[0]]
    words = [who] + (["no"] if neg else []) + [obj, v["forms"][f]]
    parts = [p["ru"], ru_pron] + (["не"] if neg else []) + [v["ru"][rv][p["ru_form"]]]
    answer = {w.lower() for w in words}
    conf = confused_forms(v["forms"], who, 2, exclude=answer)
    guess = RU_GUESS[ru_pron]
    first = guess if guess != obj else GEN_SWAP[obj]
    cands = [first, v["wrong"][f] or conf[:1], NUM_SWAP[obj], subject_trap(who, rng, answer), conf[:1]]
    return make(words, q, ru_line(parts, q), cands, who=who, verb=v["es"],
                topics=vtopics(v, who) + ["pron"], hint=f"{ru_noun} — {es}", neg=neg)


def thing_phrases(rng: random.Random) -> list[dict]:
    out = []
    for n, (inf, (rv, things)) in enumerate(THING_VERBS.items()):
        v = VERBS[inf]
        things = things.split()
        i = n
        for k, who in enumerate(THING_WHO):
            kinds = "yn" if who == "yo" else ["yn", "nq", "yq"][(n + k) % 3]  # по два вида на лицо
            for kind in kinds:
                out.append(thing_phrase(v, rv, who, things[i % len(things)], kind, rng))
                i += 1
    return out


# lo — «это»: «Yo lo sé.» — «Я это знаю.», «Ella no lo hace.» — «Она этого не делает.»
def lo_phrases(rng: random.Random) -> list[dict]:
    out = []
    for inf in ("saber", "hacer"):
        v = VERBS[inf]
        for who in WHO:
            p = PERSONS[who]
            f = p["form"]
            for kind in "ynq":
                if who == "yo" and kind == "q":
                    continue
                neg, q = kind == "n", kind == "q"
                words = [who] + (["no"] if neg else []) + ["lo", v["forms"][f]]
                alts = [["lo", v["forms"][f], who]] if q and who in POLITE else []
                parts = [p["ru"], "этого" if neg else "это"] + (["не"] if neg else []) + [v["ru"][""][p["ru_form"]]]
                answer = {w.lower() for a in [words, *alts] for w in a}
                conf = confused_forms(v["forms"], who, 2, exclude=answer)
                cands = ["la", v["wrong"][f], conf[:1], subject_trap(who, rng, answer), "los"]
                out.append(make(words, q, ru_line(parts, q), cands, who=who, verb=inf,
                                topics=vtopics(v, who) + ["pron"], hint=p.get("hint"), alts=alts, neg=neg))
    return out


# ¿Por qué (no) me…? — «Почему ты меня не понимаешь?»
WHY_PRON = [  # глагол, значение, падеж, местоимение, с «no»
    ("entender", "", 0, "me", True), ("esperar", "", 0, "me", False), ("llamar", "", 1, "nos", False),
    ("escuchar", "", 0, "me", True), ("ayudar", "", 1, "nos", True), ("recordar", "", 0, "nos", True),
    ("querer", "love", 0, "me", True), ("ver", "", 0, "nos", True), ("buscar", "", 0, "me", False),
    ("entender", "", 0, "nos", True), ("llamar", "", 1, "me", True), ("esperar", "", 0, "nos", True),
]
WHY_WHO = ["tú", "usted", "vosotros", "ustedes", "él", "ella", "ellos"]


def why_pron_phrase(v, rv, case, who, obj, neg, rng, ru_obj=None) -> dict:
    p = PERSONS[who]
    f = p["form"]
    core = (["no"] if neg else []) + [obj, v["forms"][f]]
    alts = []
    if who in DROP:
        words = ["por", "qué"] + core
    else:
        words = ["por", "qué"] + core + [who]
        alts = [["por", "qué", who] + core]
    r_obj = ru_obj or OBJ[obj][case]
    parts = ["почему", p["ru"], r_obj] + (["не"] if neg else []) + [v["ru"][rv][p["ru_form"]]]
    answer = {w.lower() for a in [words, *alts] for w in a}
    conf = confused_forms(v["forms"], who, 2, exclude=answer)
    near = OBJ[obj][3] if obj in OBJ and not ru_obj else "la"
    subj = OBJ[obj][2] if obj in OBJ and not ru_obj else None
    cands = ["porque", near, v["wrong"][f] or conf[:1], subj, conf[:1]]
    if who not in DROP:
        cands.insert(3, subject_trap(who, rng, answer))
    return make(words, True, ru_line(parts, True), cands, who=who, verb=v["es"],
                topics=vtopics(v, who) + ["pron"], hint=p.get("hint"), alts=alts)


def why_pron_phrases(rng: random.Random) -> list[dict]:
    out = []
    i = 0
    for who in WHY_WHO:
        for _ in range(4):
            inf, rv, case, obj, neg = WHY_PRON[i % len(WHY_PRON)]
            i += 1
            if inf == "querer" and who not in ("tú", "él", "ella", "ellos"):
                inf, rv, case, obj, neg = WHY_PRON[i % len(WHY_PRON)]
                i += 1
            out.append(why_pron_phrase(VERBS[inf], rv, case, who, obj, neg, rng))
        # «Почему ты это делаешь?», «Почему ты этого не знаешь?»
        out.append(why_pron_phrase(VERBS["hacer"], "", 0, who, "lo", False, rng, ru_obj="это"))
        out.append(why_pron_phrase(VERBS["saber"], "", 0, who, "lo", True, rng, ru_obj="этого"))
    # «Почему он тебя не понимает?» — «тебя» при «он, она, они».
    for who, inf, case, neg in (("él", "entender", 0, True), ("ella", "llamar", 1, False),
                                ("ellos", "esperar", 0, False), ("ella", "querer", 0, True),
                                ("él", "ayudar", 1, True), ("ellos", "escuchar", 0, True)):
        rv = "love" if inf == "querer" else ""
        out.append(why_pron_phrase(VERBS[inf], rv, case, who, "te", neg, rng))
    return out


# ---------- Всё вместе ----------

def core_prompts() -> dict:
    data = json.loads((LESSONS / f"lesson-{LESSON:02d}" / "practice.json").read_text(encoding="utf-8"))
    return {(p["ru"].strip(), (p.get("hint") or "").strip()): p["es"] for p in data["phrases"]}


def build() -> list[dict]:
    rng = random.Random(20261204)
    parts = {
        "спряжение": basic_phrases(rng),
        "существительное": noun_phrases(rng),
        "cuesta": costar_phrases(),
        "seguir": seguir_phrases(rng),
        "могу/хочу/умею": modal_phrases(rng),
        "вопросы": wh_phrases(rng),
        "quién": quien_phrases(),
        "кого: люди": pron_phrases(rng),
        "кого: вещи": thing_phrases(rng),
        "lo — это": lo_phrases(rng),
        "¿por qué … me?": why_pron_phrases(rng),
    }
    core = core_prompts()
    out, same_core = [], []
    for name, items in parts.items():
        print(f"  {name}: {len(items)}")
        for p in items:
            prompt = (p["ru"].strip(), (p.get("hint") or "").strip())
            # Тот же русский текст, что у основной фразы: там ответ уже есть (часто без yo, tú).
            if prompt in core and core[prompt] != p["es"]:
                same_core.append(f"{prompt[0]} → основная {core[prompt]!r}, здесь {p['es']!r}")
                continue
            out.append(p)
    print(f"  совпали с основными по русскому тексту (пропущены): {len(same_core)}")
    for s in same_core:
        print("    ", s)
    return out


if __name__ == "__main__":
    save(LESSON, build())
