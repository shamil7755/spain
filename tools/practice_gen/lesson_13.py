"""Урок 13: будущее время правильных глаголов; ir, ser, estar, dar, ver — тоже по правилу.

Что строится (100 основных фраз — в phrases, остальное — в more):
  • глагол × 12 лиц × утверждение / отрицание / вопрос с подходящим дополнением;
  • то же со словом времени (mañana, la semana que viene, dentro de unos días…) в начале или в конце;
  • nunca и siempre перед глаголом; para siempre — навсегда;
  • обороты estar de vacaciones и jugar al tenis;
  • conmigo / contigo (и con él, con nosotros…);
  • вопросы со словом: dónde, cuándo, qué, quién, cómo, adónde, cuánto, por qué;
  • me / te / le / nos / les перед глаголом (Te llamaré.);
  • ser: профессии (Seré periodista.) и «будет дорогим» (El coche será caro.).

Местоимение-подлежащее: у él, ella, usted, ustedes, nosotras, vosotras, ellos, ellas — всегда; у yo, tú,
nosotros, vosotros его, как в основных фразах, обычно опускают (Mañana trabajaré.). Русский: «буду
работать» — процесс, «куплю, напишу» — результат, как в theory.json и основных фразах.

    python -I -X utf8 tools/practice_gen/lesson_13.py
"""
from __future__ import annotations

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import PERSONS, TWIN, WHO, P, cap, confused_forms, future, present, preterite, pronoun_trap, save  # noqa: E402

LESSON = 13
SEED = 20261913
DROP = ("yo", "tú", "nosotros", "vosotros")  # у них местоимение можно опустить: форма и так одна
PLURAL = ("nosotros", "nosotras", "vosotros", "vosotras", "ellos", "ellas", "ustedes")
FEM = {"ella", "nosotras", "vosotras", "ellas"}
KINDS = ("yes", "no", "q")

# ---------- Русские формы будущего ----------
BUD = ["буду", "будешь", "будет", "будем", "будете", "будут"]
RU_PERF: dict[str, list[str]] = {}
for _line in """
быть: буду будешь будет будем будете будут
купить: куплю купишь купит купим купите купят
написать: напишу напишешь напишет напишем напишете напишут
прочитать: прочитаю прочитаешь прочитает прочитаем прочитаете прочитают
продать: продам продашь продаст продадим продадите продадут
вернуться: вернусь вернёшься вернётся вернёмся вернётесь вернутся
открыть: открою откроешь откроет откроем откроете откроют
получить: получу получишь получит получим получите получат
позвонить: позвоню позвонишь позвонит позвоним позвоните позвонят
заплатить: заплачу заплатишь заплатит заплатим заплатите заплатят
оплатить: оплачу оплатишь оплатит оплатим оплатите оплатят
закончить: закончу закончишь закончит закончим закончите закончат
увидеть: увижу увидишь увидит увидим увидите увидят
посмотреть: посмотрю посмотришь посмотрит посмотрим посмотрите посмотрят
подарить: подарю подаришь подарит подарим подарите подарят
дать: дам дашь даст дадим дадите дадут
устроить: устрою устроишь устроит устроим устроите устроят
помочь: помогу поможешь поможет поможем поможете помогут
подождать: подожду подождёшь подождёт подождём подождёте подождут
запомнить: запомню запомнишь запомнит запомним запомните запомнят
сохранить: сохраню сохранишь сохранит сохраним сохраните сохранят
рассказать: расскажу расскажешь расскажет расскажем расскажете расскажут
понять: пойму поймёшь поймёт поймём поймёте поймут
пойти: пойду пойдёшь пойдёт пойдём пойдёте пойдут
поехать: поеду поедешь поедет поедем поедете поедут
прийти: приду придёшь придёт придём придёте придут
приехать: приеду приедешь приедет приедем приедете приедут
добраться: доберусь доберёшься доберётся доберёмся доберётесь доберутся
поговорить: поговорю поговоришь поговорит поговорим поговорите поговорят
потанцевать: потанцую потанцуешь потанцует потанцуем потанцуете потанцуют
спеть: спою споёшь споёт споём споёте споют
сыграть: сыграю сыграешь сыграет сыграем сыграете сыграют
выучить: выучу выучишь выучит выучим выучите выучат
потерять: потеряю потеряешь потеряет потеряем потеряете потеряют
разбить: разобью разобьёшь разобьёт разобьём разобьёте разобьют
сломать: сломаю сломаешь сломает сломаем сломаете сломают
забрать: заберу заберёшь заберёт заберём заберёте заберут
решить: решу решишь решит решим решите решат
описать: опишу опишешь опишет опишем опишете опишут
попросить: попрошу попросишь попросит попросим попросите попросят
заказать: закажу закажешь закажет закажем закажете закажут
выбрать: выберу выберешь выберет выберем выберете выберут
закрыть: закрою закроешь закроет закроем закроете закроют
начать: начну начнёшь начнёт начнём начнёте начнут
полететь: полечу полетишь полетит полетим полетите полетят
подумать: подумаю подумаешь подумает подумаем подумаете подумают
снять: сниму снимешь снимет снимем снимете снимут
спросить: спрошу спросишь спросит спросим спросите спросят
ответить: отвечу ответишь ответит ответим ответите ответят
отправить: отправлю отправишь отправит отправим отправите отправят
поменять: поменяю поменяешь поменяет поменяем поменяете поменяют
сменить: сменю сменишь сменит сменим смените сменят
оставить: оставлю оставишь оставит оставим оставите оставят
бросить: брошу бросишь бросит бросим бросите бросят
погулять: погуляю погуляешь погуляет погуляем погуляете погуляют
""".strip().splitlines():
    _name, _forms = _line.split(":")
    RU_PERF[_name.strip()] = _forms.split()
assert all(len(f) == 6 for f in RU_PERF.values())


def ru_fut(spec: str, who: str, mid: str = "") -> str:
    """«~работать» → «буду работать», «купить» → «куплю». mid — слово между «буду» и глаголом
    («буду тебе помогать»); у глаголов без «буду» оно встаёт после глагола («помогу тебе»)."""
    i = PERSONS[who]["ru_form"]
    if spec.startswith("~"):
        return " ".join(x for x in (BUD[i], mid, spec[1:]) if x)
    return " ".join(x for x in (RU_PERF[spec][i], mid) if x)


# ---------- Испанские глаголы: будущее, настоящее и прошедшее (для ловушек) ----------
VERBS: dict[str, dict] = {}


def verb(inf: str, topic: str, pres: str | None = None, past: str | None = None) -> None:
    VERBS[inf] = {
        "es": inf,
        "topic": topic,
        "fut": future(inf),
        "pres": pres.split() if pres else present(inf),
        "past": past.split() if past else preterite(inf),
    }


for _v in ("trabajar hablar viajar estudiar comprar llegar fumar llamar terminar ayudar bailar cantar esperar "
           "pagar guardar descansar pasear escuchar practicar alquilar preguntar contestar cambiar dejar "
           "buscar amar").split():
    verb(_v, "ar")
verb("jugar", "ar", pres="juego juegas juega jugamos jugáis juegan")
verb("recordar", "ar", pres="recuerdo recuerdas recuerda recordamos recordáis recuerdan")
verb("contar", "ar", pres="cuento cuentas cuenta contamos contáis cuentan")
verb("cerrar", "ar", pres="cierro cierras cierra cerramos cerráis cierran")
verb("pensar", "ar", pres="pienso piensas piensa pensamos pensáis piensan")
verb("empezar", "ar", pres="empiezo empiezas empieza empezamos empezáis empiezan")
verb("volar", "ar", pres="vuelo vuelas vuela volamos voláis vuelan")
verb("enviar", "ar", pres="envío envías envía enviamos enviáis envían")
for _v in "comer beber leer vender comprender aprender correr romper vivir escribir recibir abrir decidir describir".split():
    verb(_v, "erir")
verb("volver", "erir", pres="vuelvo vuelves vuelve volvemos volvéis vuelven")
verb("perder", "erir", pres="pierdo pierdes pierde perdemos perdéis pierden")
verb("recoger", "erir", pres="recojo recoges recoge recogemos recogéis recogen")
verb("pedir", "erir", pres="pido pides pide pedimos pedís piden", past="pedí pediste pidió pedimos pedisteis pidieron")
verb("elegir", "erir", pres="elijo eliges elige elegimos elegís eligen",
     past="elegí elegiste eligió elegimos elegisteis eligieron")
verb("ir", "irreg", pres="voy vas va vamos vais van", past="fui fuiste fue fuimos fuisteis fueron")
verb("ser", "irreg", pres="soy eres es somos sois son", past="fui fuiste fue fuimos fuisteis fueron")
verb("estar", "irreg", pres="estoy estás está estamos estáis están",
     past="estuve estuviste estuvo estuvimos estuvisteis estuvieron")
verb("dar", "irreg", pres="doy das da damos dais dan", past="di diste dio dimos disteis dieron")
verb("ver", "irreg", pres="veo ves ve vemos veis ven", past="vi viste vio vimos visteis vieron")


def fut(v: str, who: str) -> str:
    return VERBS[v]["fut"][PERSONS[who]["form"]]


# ---------- Дополнения к глаголам ----------
# (испанское дополнение, русский глагол («~» — «буду + инфинитив»), русское дополнение,
#  группы слов времени: s — позже/скоро/потом, d — завтра/на следующей неделе, l — в следующем году…,
#  виды фраз: y — утверждение, n — отрицание, q — вопрос)
A = tuple
ACTS: dict[str, list[tuple]] = {
    "trabajar": [
        A(("", "~работать", "", "sdl")),
        A(("en casa", "~работать", "дома", "dl")),
        A(("en el banco", "~работать", "в банке", "l")),
        A(("en el hospital", "~работать", "в больнице", "l")),
        A(("en Madrid", "~работать", "в Мадриде", "l")),
        A(("aquí", "~работать", "здесь", "l")),
    ],
    "hablar": [
        A(("español", "~говорить", "по-испански", "l")),
        A(("inglés", "~говорить", "по-английски", "l")),
        A(("con el director", "поговорить", "с директором", "sd")),
        A(("con el médico", "поговорить", "с врачом", "sd")),
        A(("con María", "поговорить", "с Марией", "sd")),
        A(("con el profesor", "поговорить", "с преподавателем", "sd")),
    ],
    "viajar": [
        A(("", "~путешествовать", "", "l")),
        A(("por España", "~путешествовать", "по Испании", "l")),
        A(("por Argentina", "~путешествовать", "по Аргентине", "l")),
        A(("a España", "поехать", "в Испанию", "dl")),
        A(("a Argentina", "поехать", "в Аргентину", "l")),
        A(("a Inglaterra", "поехать", "в Англию", "l")),
    ],
    "estudiar": [
        A(("", "~учиться", "", "dl")),
        A(("en España", "~учиться", "в Испании", "l")),
        A(("en la universidad", "~учиться", "в университете", "l")),
        A(("español", "~изучать", "испанский", "l")),
        A(("física", "~изучать", "физику", "l")),
        A(("química", "~изучать", "химию", "l")),
        A(("biología", "~изучать", "биологию", "l")),
    ],
    "comprar": [
        A(("un coche", "купить", "машину", "dl")),
        A(("una casa", "купить", "дом", "l")),
        A(("un piso", "купить", "квартиру", "l")),
        A(("un regalo", "купить", "подарок", "sd")),
        A(("pan", "купить", "хлеб", "sd")),
        A(("leche", "купить", "молоко", "sd")),
        A(("un ordenador", "купить", "компьютер", "dl")),
        A(("una maleta", "купить", "чемодан", "dl")),
        A(("un vestido", "купить", "платье", "dl")),
        A(("una camisa", "купить", "рубашку", "dl")),
    ],
    "llegar": [
        A(("", "прийти", "", "s")),
        A(("a casa", "прийти", "домой", "sd")),
        A(("a Madrid", "приехать", "в Мадрид", "dl")),
        A(("al hotel", "приехать", "в отель", "sd")),
        A(("a la estación", "приехать", "на вокзал", "sd")),
        A(("a la fiesta", "прийти", "на вечеринку", "sd")),
    ],
    "fumar": [
        A(("", "~курить", "", "")),
        A(("aquí", "~курить", "здесь", "")),
        A(("en casa", "~курить", "дома", "")),
    ],
    "llamar": [
        A(("a María", "позвонить", "Марии", "sd")),
        A(("a José", "позвонить", "Хосе", "sd")),
        A(("al médico", "позвонить", "врачу", "sd")),
        A(("al director", "позвонить", "директору", "sd")),
    ],
    "recordar": [
        A(("este día", "~помнить", "этот день", "")),
        A(("esta historia", "~помнить", "эту историю", "")),
        A(("esta fiesta", "~помнить", "эту вечеринку", "")),
        A(("este verano", "~помнить", "это лето", "")),
    ],
    "terminar": [
        A(("el artículo", "закончить", "статью", "sd")),
        A(("la carta", "закончить", "письмо", "sd")),
        A(("la novela", "закончить", "роман", "dl")),
        A(("el trabajo", "закончить", "работу", "sd")),
    ],
    "ayudar": [
        A(("a María", "помочь", "Марии", "sd")),
        A(("a José", "помочь", "Хосе", "sd")),
        A(("al niño", "помочь", "ребёнку", "sd")),
    ],
    "bailar": [
        A(("", "~танцевать", "", "sd")),
        A(("salsa", "~танцевать", "сальсу", "sd")),
        A(("en la fiesta", "~танцевать", "на вечеринке", "sd")),
    ],
    "cantar": [
        A(("", "~петь", "", "sd")),
        A(("en la fiesta", "~петь", "на вечеринке", "sd")),
        A(("en el concierto", "~петь", "на концерте", "sd")),
    ],
    "esperar": [
        A(("", "~ждать", "", "")),
        A(("aquí", "подождать", "здесь", "")),
        A(("a María", "подождать", "Марию", "")),
        A(("el paquete", "~ждать", "посылку", "d")),
    ],
    "pagar": [
        A(("", "заплатить", "", "s")),
        A(("la cena", "заплатить", "за ужин", "sd")),
        A(("la cuenta", "оплатить", "счёт", "sd")),
        A(("el hotel", "заплатить", "за отель", "sd")),
    ],
    "guardar": [
        A(("la carta", "сохранить", "письмо", "")),
        A(("el secreto", "сохранить", "тайну", "")),
        A(("el regalo", "сохранить", "подарок", "")),
    ],
    "contar": [
        A(("una historia", "рассказать", "историю", "sd")),
        A(("el secreto", "рассказать", "тайну", "sd")),
        A(("la verdad", "рассказать", "правду", "sd")),
        A(("las noticias", "рассказать", "новости", "sd")),
    ],
    "descansar": [
        A(("", "~отдыхать", "", "dl")),
        A(("en casa", "~отдыхать", "дома", "dl")),
        A(("en el campo", "~отдыхать", "в деревне", "l")),
    ],
    "pasear": [
        A(("", "~гулять", "", "sd")),
        A(("por el parque", "~гулять", "по парку", "sd")),
        A(("por Madrid", "~гулять", "по Мадриду", "dl")),
    ],
    "escuchar": [
        A(("jazz", "~слушать", "джаз", "")),
        A(("las noticias", "~слушать", "новости", "")),
    ],
    "practicar": [
        A(("español", "~практиковать", "испанский", "l")),
        A(("deporte", "~заниматься", "спортом", "l")),
    ],
    "alquilar": [
        A(("un piso", "снять", "квартиру", "dl")),
        A(("una casa", "снять", "дом", "l")),
    ],
    "preguntar": [
        A(("al profesor", "спросить", "преподавателя", "sd")),
        A(("a María", "спросить", "Марию", "sd")),
        A(("al médico", "спросить", "врача", "sd")),
    ],
    "contestar": [A(("la carta", "ответить", "на письмо", "sd"))],
    "enviar": [
        A(("la carta", "отправить", "письмо", "sd")),
        A(("el paquete", "отправить", "посылку", "sd")),
        A(("el regalo", "отправить", "подарок", "sd")),
    ],
    "cambiar": [
        A(("de piso", "сменить", "квартиру", "l")),
        A(("de trabajo", "сменить", "работу", "l")),
        A(("el dinero", "поменять", "деньги", "sd")),
    ],
    "dejar": [
        A(("de fumar", "бросить", "курить", "dl")),
        A(("la llave aquí", "оставить", "ключ здесь", "s")),
        A(("el coche en el aparcamiento", "оставить", "машину на парковке", "")),
    ],
    "buscar": [
        A(("un piso", "~искать", "квартиру", "dl")),
        A(("trabajo", "~искать", "работу", "dl")),
        A(("la llave", "~искать", "ключ", "s")),
    ],
    "cerrar": [
        A(("la ventana", "закрыть", "окно", "s")),
        A(("la puerta", "закрыть", "дверь", "s")),
        A(("la tienda", "закрыть", "магазин", "sd")),
    ],
    "pensar": [A(("", "подумать", "", "", "yq"))],
    "empezar": [
        A(("", "начать", "", "sd", "yq")),
        A(("el artículo", "начать", "статью", "sd")),
    ],
    "volar": [
        A(("a Madrid", "полететь", "в Мадрид", "dl")),
        A(("a Moscú", "полететь", "в Москву", "dl")),
        A(("a Argentina", "полететь", "в Аргентину", "l")),
    ],
    "comer": [
        A(("", "~есть", "", "s")),
        A(("carne", "~есть", "мясо", "")),
        A(("pescado", "~есть", "рыбу", "")),
        A(("verduras", "~есть", "овощи", "")),
        A(("en casa", "~есть", "дома", "s")),
        A(("en el restaurante", "~есть", "в ресторане", "s")),
    ],
    "beber": [
        A(("café", "~пить", "кофе", "")),
        A(("cerveza", "~пить", "пиво", "")),
        A(("agua", "~пить", "воду", "")),
        A(("leche", "~пить", "молоко", "")),
        A(("vino", "~пить", "вино", "")),
    ],
    "leer": [
        A(("el artículo", "прочитать", "статью", "sd")),
        A(("la carta", "прочитать", "письмо", "sd")),
        A(("una novela", "~читать", "роман", "")),
        A(("el poema", "прочитать", "стихотворение", "sd")),
        A(("las noticias", "~читать", "новости", "")),
    ],
    "vender": [
        A(("la casa", "продать", "дом", "dl")),
        A(("el coche", "продать", "машину", "dl")),
        A(("el piso", "продать", "квартиру", "dl")),
        A(("el ordenador", "продать", "компьютер", "dl")),
    ],
    "volver": [
        A(("", "вернуться", "", "sd")),
        A(("a casa", "вернуться", "домой", "sd")),
        A(("a Madrid", "вернуться", "в Мадрид", "dl")),
        A(("a España", "вернуться", "в Испанию", "dl")),
        A(("al hotel", "вернуться", "в отель", "s")),
    ],
    "comprender": [
        A(("", "понять", "", "")),
        A(("el problema", "понять", "проблему", "")),
        A(("la situación", "понять", "ситуацию", "")),
    ],
    "aprender": [A(("el poema de memoria", "выучить", "стихотворение наизусть", "sd"))],
    "correr": [
        A(("", "~бегать", "", "d")),
        A(("en el parque", "~бегать", "в парке", "d")),
    ],
    "perder": [
        A(("la llave", "потерять", "ключ", "", "nq")),
        A(("el dinero", "потерять", "деньги", "", "nq")),
        A(("el monedero", "потерять", "кошелёк", "", "nq")),
    ],
    "romper": [
        A(("la taza", "разбить", "чашку", "", "nq")),
        A(("la ventana", "разбить", "окно", "", "nq")),
        A(("el ordenador", "сломать", "компьютер", "", "nq")),
    ],
    "recoger": [
        A(("el paquete", "забрать", "посылку", "sd")),
        A(("la llave", "забрать", "ключ", "sd")),
    ],
    "vivir": [
        A(("en Madrid", "~жить", "в Мадриде", "l")),
        A(("en España", "~жить", "в Испании", "l")),
        A(("en Moscú", "~жить", "в Москве", "l")),
        A(("aquí", "~жить", "здесь", "l")),
        A(("en el campo", "~жить", "в деревне", "l")),
    ],
    "escribir": [
        A(("una carta", "написать", "письмо", "sd")),
        A(("un artículo", "написать", "статью", "dl")),
        A(("una novela", "~писать", "роман", "l")),
        A(("un poema", "написать", "стихотворение", "sd")),
    ],
    "recibir": [
        A(("una carta", "получить", "письмо", "d")),
        A(("el regalo", "получить", "подарок", "d")),
        A(("el paquete", "получить", "посылку", "d")),
        A(("el dinero", "получить", "деньги", "dl")),
    ],
    "abrir": [
        A(("la ventana", "открыть", "окно", "s")),
        A(("la puerta", "открыть", "дверь", "s")),
        A(("la tienda", "открыть", "магазин", "dl")),
        A(("el regalo", "открыть", "подарок", "s")),
        A(("un restaurante", "открыть", "ресторан", "l")),
    ],
    "decidir": [A(("", "решить", "", "sd", "yq"))],
    "describir": [A(("la situación", "описать", "ситуацию", "sd"))],
    "pedir": [
        A(("la cuenta", "попросить", "счёт", "s")),
        A(("pescado", "заказать", "рыбу", "")),
        A(("un café", "заказать", "кофе", "s")),
    ],
    "elegir": [
        A(("un regalo", "выбрать", "подарок", "sd")),
        A(("un vestido", "выбрать", "платье", "sd")),
        A(("el coche", "выбрать", "машину", "dl")),
    ],
    "ir": [
        A(("al cine", "пойти", "в кино", "sd")),
        A(("al teatro", "пойти", "в театр", "dl")),
        A(("al museo", "пойти", "в музей", "dl")),
        A(("al parque", "пойти", "в парк", "sd")),
        A(("al concierto", "пойти", "на концерт", "dl")),
        A(("a la fiesta", "пойти", "на вечеринку", "sd")),
        A(("al mercado", "пойти", "на рынок", "sd")),
        A(("a la tienda", "пойти", "в магазин", "sd")),
        A(("al banco", "пойти", "в банк", "sd")),
        A(("a la farmacia", "пойти", "в аптеку", "sd")),
        A(("al restaurante", "пойти", "в ресторан", "sd")),
        A(("al médico", "пойти", "к врачу", "sd")),
        A(("a casa", "пойти", "домой", "s")),
        A(("al mar", "поехать", "на море", "l")),
        A(("al campo", "поехать", "в деревню", "dl")),
    ],
    "estar": [
        A(("en casa", "быть", "дома", "sd")),
        A(("en Madrid", "быть", "в Мадриде", "dl")),
        A(("en España", "быть", "в Испании", "l")),
        A(("en el hotel", "быть", "в отеле", "sd")),
        A(("en la universidad", "быть", "в университете", "sd")),
        A(("en el banco", "быть", "в банке", "sd")),
        A(("en el cine", "быть", "в кино", "sd")),
        A(("en el teatro", "быть", "в театре", "sd")),
        A(("en la fiesta", "быть", "на вечеринке", "sd")),
        A(("aquí", "быть", "здесь", "sd")),
        A(("allí", "быть", "там", "sd")),
    ],
    "dar": [
        A(("una fiesta", "устроить", "вечеринку", "dl")),
        A(("un concierto", "дать", "концерт", "dl")),
    ],
    "ver": [
        A(("el mar", "увидеть", "море", "dl")),
        A(("la película", "посмотреть", "фильм", "sd")),
        A(("la televisión", "~смотреть", "телевизор", "s")),
        A(("a María", "увидеть", "Марию", "d")),
        A(("a José", "увидеть", "Хосе", "d")),
        A(("la catedral", "увидеть", "собор", "dl")),
    ],
}
# Глаголы, у которых каждое лицо получает все три вида фраз; у остальных — по одному виду на лицо.
CORE = set("trabajar hablar viajar estudiar comprar comer beber leer vivir escribir vender volver abrir recibir "
           "llamar esperar pagar ayudar bailar ir estar dar ver".split())

# ---------- Слова времени ----------
# (испанский, русский, группы, ловушки)
TIMES = [
    ("mañana", "завтра", "d", ["ayer"]),
    ("la semana que viene", "на следующей неделе", "dl", ["pasada"]),
    ("el mes que viene", "в следующем месяце", "l", ["pasado"]),
    ("el año que viene", "в следующем году", "l", ["pasado"]),
    ("dentro de unos días", "через несколько дней", "dl", ["hace"]),
    ("más tarde", "позже", "s", ["ayer"]),
    ("pronto", "скоро", "s", ["ayer"]),
    ("después", "потом", "s", ["ayer"]),
    # из заметок теории: que viene с любым сроком, dentro de + срок, mañana por la mañana
    ("mañana por la mañana", "завтра утром", "d", ["ayer"]),
    ("el verano que viene", "следующим летом", "l", ["pasado"]),
    ("el invierno que viene", "следующей зимой", "l", ["pasado"]),
    ("la primavera que viene", "следующей весной", "l", ["pasada"]),
    ("el lunes que viene", "в следующий понедельник", "d", ["pasado"]),
    ("el sábado que viene", "в следующую субботу", "d", ["pasado"]),
    ("dentro de dos días", "через два дня", "d", ["hace"]),
    ("dentro de una semana", "через неделю", "d", ["hace"]),
    ("dentro de un mes", "через месяц", "l", ["hace"]),
    ("dentro de un año", "через год", "l", ["hace"]),
]
CORE_TIMES = {t[0] for t in TIMES[:8]}


def pick_time(groups: str, room: int, rng: random.Random, neg: bool = False):
    """Слово времени из групп. С отрицанием «позже, скоро, потом» и «через …» звучат странно
    («Позже она не купит подарок») — с ним берём только «завтра», «на следующей неделе»…"""
    if neg:
        groups = groups.replace("s", "")
    cands = [t for t in TIMES if set(t[2]) & set(groups) and len(t[0].split()) <= room
             and not (neg and t[0].startswith("dentro"))]
    if not cands:
        return None
    return rng.choices(cands, weights=[3 if t[0] in CORE_TIMES else 1 for t in cands])[0]


# ---------- Сборка фразы ----------

def es_text(words, q: bool = False) -> str:
    s = cap(" ".join(w for w in words if w))
    return f"¿{s}?" if q else f"{s}."


def ru_text(words, q: bool = False) -> str:
    return cap(" ".join(w for w in words if w)) + ("?" if q else ".")


def ru_timed(ru_core: list, t_ru: str, front: bool, q: bool) -> str:
    """Русская фраза со словом времени: в начале или в конце; «скоро» — перед глаголом
    («Она скоро вернётся.», а не «Она вернётся скоро.»)."""
    if front:
        return ru_text([t_ru] + ru_core, q)
    if t_ru == "скоро":
        return ru_text(ru_core[:1] + ["скоро"] + ru_core[1:], q)
    return ru_text(ru_core + [t_ru], q)


def n_words(es: str) -> int:
    return len(es.strip("¿?¡!.").split())


def obj_traps(obj: str) -> list[str]:
    """Ловушки по дополнению: не тот артикль, не тот предлог."""
    w = obj.split()
    if not w:
        return []
    if w[0] == "al":
        return ["el", "en"]
    if w[:2] == ["a", "la"]:
        return ["al", "en"]
    if w[:2] == ["a", "casa"]:
        return ["en", "al"]
    if w[0] == "a" and len(w) == 2 and w[1] in ("España", "Argentina", "Inglaterra", "Madrid", "Moscú"):
        return ["en"]
    if w[0] == "en":
        return ["a"]
    if w[0] == "por":
        return ["a"]
    swap = {"un": "una", "una": "un", "el": "la", "la": "el", "los": "las", "las": "los"}
    if w[0] in swap:
        return [swap[w[0]]]
    return []


def drop_of(who: str, mode: str, rng: random.Random) -> bool:
    """Опустить ли местоимение: keep — никогда, drop — у yo/tú/nosotros/vosotros, mix — через раз."""
    if who not in DROP or mode == "keep":
        return False
    return mode == "drop" or rng.random() < 0.5


def pron_traps(who: str, rng: random.Random, answer: set[str]) -> list[str]:
    """Чужое местоимение-подлежащее (для фраз с местоимением)."""
    out = []
    twin = TWIN.get(who)
    if twin and twin not in answer:
        out.append(twin)
    t = pronoun_trap(who, rng, exclude=answer | set(out))
    if t:
        out.append(t)
    return out


def finish(ru, es, cands, who=None, verb=None, topics=(), alts=(), hint=None) -> dict:
    """Фраза с ловушками: 2–4, не из ответа, всего плиток ≤ 12."""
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


# Настоящее время часто говорит о будущем: «¿Cuándo vuelves?», «Voy al cine», «Te llamo», «¿Bailas conmigo?».
# Поэтому форма настоящего — ловушка только в утверждении без слова времени и не у этих глаголов.
PRES_IS_FUTURE = {"ir", "volver", "llegar", "viajar", "volar", "llamar"}


def tense_trap(v: str, rng: random.Random, time=None, q: bool = False) -> str:
    """Какое время дать ловушкой: pres (comes) или past (comiste)."""
    if time or q or v in PRES_IS_FUTURE:
        return "past"
    return rng.choice(["pres", "pres", "past"])


def verb_traps(v: str, who: str, n_conf: int, tense: str | None, answer: set[str]) -> tuple[list, list]:
    """Ловушки-формы: путаница лиц (n_conf штук) и форма другого времени (pres / past)."""
    V = VERBS[v]
    conf = confused_forms(V["fut"], who, n_conf, exclude=answer)
    other = []
    if tense:
        f = V[tense][PERSONS[who]["form"]]
        if f not in answer:
            other.append(f)
    return conf, other


class Out(list):
    """Список фраз без повторов и без одинаковых подсказок с разными ответами."""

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


# ---------- Семейства фраз ----------

def simple(v, act, who, kind, rng, mode="mix", time=None, front=False, topics=(), ctx=()) -> dict | None:
    """«(Когда) кто (no) глагол дополнение (когда)» — с местоимением или без.
    ctx — ловушки оборота (en для de vacaciones, el для al tenis): они идут первыми после формы."""
    obj, spec, ru_obj = act[0], act[1], act[2]
    neg, q = kind in ("no", "qno"), kind in ("q", "qno")
    drop = drop_of(who, mode, rng)
    form = fut(v, who)
    subj = None if drop else who
    core = [subj, "no" if neg else None, form, obj]
    ru_core = [PERSONS[who]["ru"], "не" if neg else None, ru_fut(spec, who), ru_obj]
    alts = []
    if time:
        t_es, t_ru = time[0], time[1]
        if q:
            es = es_text(core + [t_es], True)
            alts.append(es_text([t_es] + core, True))
            if subj:
                alts.append(es_text(["no" if neg else None, form, subj, obj, t_es], True))
            ru = ru_timed(ru_core, t_ru, False, True)
        elif front:
            es = es_text([t_es] + core)
            alts.append(es_text(core + [t_es]))
            ru = ru_timed(ru_core, t_ru, True, False)
        else:
            es = es_text(core + [t_es])
            alts.append(es_text([t_es] + core))
            ru = ru_timed(ru_core, t_ru, False, False)
    else:
        es = es_text(core, q)
        if q and subj:
            alts.append(es_text(["no" if neg else None, form, subj, obj], True))
        ru = ru_text(ru_core, q)
    if n_words(es) > 8:
        return None
    answer = {w.lower() for w in es.strip("¿?.").split()}
    # Со словом времени настоящее (Mañana trabajo.) тоже верно по-испански — тогда ловушка — прошедшее.
    tense = tense_trap(v, rng, time, q)
    conf, other = verb_traps(v, who, 1 if subj else 2, tense, answer)
    low = (pron_traps(who, rng, answer)[:1] if subj else []) + conf[1:] + obj_traps(obj)
    rng.shuffle(low)
    if not neg and rng.random() < 0.25:
        low.append("no")
    cands = conf[:1] + list(ctx) + other + (time[3][:1] if time else []) + low
    tps = [VERBS[v]["topic"]] + list(topics) + (["time"] if time else [])
    return finish(ru, es, cands, who=who, verb=v, topics=tps, alts=alts)


def allowed(act, kind) -> bool:
    kinds = act[4] if len(act) > 4 else "ynq"
    return {"yes": "y", "no": "n", "q": "q"}[kind] in kinds


def fam_plain(rng, out: Out) -> None:
    for v, acts in ACTS.items():
        order = acts[:]
        rng.shuffle(order)
        i = 0
        for wi, who in enumerate(WHO):
            kinds = KINDS if v in CORE else (KINDS[(wi + len(v)) % 3],)
            for kind in kinds:
                if who == "yo" and kind == "q":
                    kind = "no" if v not in CORE else None
                if not kind:
                    continue
                for _ in range(len(order)):
                    act = order[i % len(order)]
                    i += 1
                    if allowed(act, kind):
                        out.add(simple(v, act, who, kind, rng, mode="mix"))
                        break


def fam_time(rng, out: Out) -> None:
    for v, acts in ACTS.items():
        timed = [a for a in acts if a[3]]
        if not timed:
            continue
        for who in WHO:
            kind = rng.choice(["yes", "yes", "no", "q"])
            if who == "yo" and kind == "q":
                kind = "yes"
            cands = [a for a in timed if allowed(a, kind)]
            if not cands:
                continue
            act = rng.choice(cands)
            base = 1 + (0 if who in DROP else 1) + (1 if kind == "no" else 0) + len(act[0].split())
            time = pick_time(act[3], 8 - base, rng, neg=kind == "no")
            if not time and kind == "no":
                kind = "yes"
                time = pick_time(act[3], 8 - base + 1, rng)
            if not time:
                continue
            out.add(simple(v, act, who, kind, rng, mode="drop", time=time, front=rng.random() < 0.55))


# --- nunca / siempre / para siempre ---
NUNCA = [  # (глагол, дополнение, русский глагол, русское дополнение)
    ("fumar", "", "~курить", ""),
    ("fumar", "en casa", "~курить", "дома"),
    ("beber", "cerveza", "~пить", "пиво"),
    ("beber", "café", "~пить", "кофе"),
    ("comer", "carne", "~есть", "мясо"),
    ("vender", "la casa", "продать", "дом"),
    ("vender", "el coche", "продать", "машину"),
    ("comprender", "", "понять", ""),
    ("comprender", "el problema", "понять", "проблему"),
    ("volver", "aquí", "вернуться", "сюда"),
    ("volver", "a Madrid", "вернуться", "в Мадрид"),
    ("vivir", "en Moscú", "~жить", "в Москве"),
    ("vivir", "aquí", "~жить", "здесь"),
    ("contar", "el secreto", "рассказать", "тайну"),
    ("cantar", "", "~петь", ""),
    ("bailar", "salsa", "~танцевать", "сальсу"),
    ("trabajar", "aquí", "~работать", "здесь"),
    ("perder", "la llave", "потерять", "ключ"),
    ("comprar", "un coche", "купить", "машину"),
    ("llamar", "a María", "позвонить", "Марии"),
    ("ver", "el mar", "увидеть", "море"),
    ("estudiar", "física", "~изучать", "физику"),
    ("ir", "al médico", "пойти", "к врачу"),
]

SIEMPRE = [  # (глагол, местоимение-дополнение, дополнение, русский глагол, русское дополнение, кто нельзя)
    ("recordar", None, "este día", "~помнить", "этот день"),
    ("recordar", None, "esta historia", "~помнить", "эту историю"),
    ("ayudar", "te", "", "~помогать", "тебе"),
    ("ayudar", "me", "", "~помогать", "мне"),
    ("amar", "te", "", "~любить", "тебя"),
    ("esperar", "te", "", "~ждать", "тебя"),
    ("escuchar", "te", "", "~слушать", "тебя"),
    ("llamar", "te", "", "~звонить", "тебе"),
    ("comprender", "te", "", "~понимать", "тебя"),
    ("estar", None, "contigo", "быть", "с тобой"),
    ("estar", None, "conmigo", "быть", "со мной"),
    ("vivir", None, "aquí", "~жить", "здесь"),
    ("pagar", None, "la cena", "~платить", "за ужин"),
    ("ser", None, "amigos", "быть", "друзьями"),
]

# Кому нельзя: «я позвоню мне», «мы поможем нам», «вы (друзьям) будете с тобой»…
NOT_WITH = {
    "me": {"yo", "nosotros", "nosotras"},
    "te": {"tú", "vosotros", "vosotras", "usted", "ustedes"},
    "nos": {"yo", "nosotros", "nosotras"},
    "les": {"ellos", "ellas", "ustedes"},
    "le": set(),
    "conmigo": {"yo", "nosotros", "nosotras"},
    "contigo": {"tú", "vosotros", "vosotras", "usted", "ustedes"},
    "con él": {"él"},
    "con ella": {"ella"},
    "con nosotros": {"yo", "nosotros", "nosotras"},
    "con ellos": {"ellos", "ellas", "ustedes"},
}
CLITIC_TRAPS = {"me": ["te", "le"], "te": ["me", "le"], "nos": ["os", "les"], "le": ["te", "les"], "les": ["le", "nos"]}


def friends(who: str) -> tuple[str, str]:
    """amigos / amigas и «друзьями» / «подругами» — по лицу."""
    return ("amigas", "подругами") if who in FEM else ("amigos", "друзьями")


def fam_nunca(rng, out: Out) -> None:
    whos = WHO[:]
    k = 0
    for v, obj, spec, ru_obj in NUNCA:
        for _ in range(5):
            who = whos[k % len(whos)]
            k += 1
            drop = who in DROP
            words = ([] if drop else [who]) + ["nunca", fut(v, who), obj]
            es = es_text(words)
            ru = ru_text([PERSONS[who]["ru"], "никогда не", ru_fut(spec, who), ru_obj])
            answer = {w.lower() for w in es.strip(".").split()}
            conf, other = verb_traps(v, who, 2 if drop else 1, "pres", answer)
            cands = ["siempre"] + conf[:1] + other + (pron_traps(who, rng, answer)[:1] if not drop else conf[1:])
            cands += obj_traps(obj)
            out.add(finish(ru, es, cands, who=who, verb=v, topics=[VERBS[v]["topic"], "nunca"]))
        # вопрос: «Ты никогда не вернёшься?»
        who = rng.choice(["tú", "vosotros", "usted", "ustedes", "ella", "él"])
        drop = who in DROP
        es = es_text(([] if drop else [who]) + ["nunca", fut(v, who), obj], True)
        ru = ru_text([PERSONS[who]["ru"], "никогда не", ru_fut(spec, who), ru_obj], True)
        answer = {w.lower() for w in es.strip("¿?").split()}
        conf, other = verb_traps(v, who, 2, "pres", answer)
        cands = ["siempre"] + conf[:1] + other + conf[1:]
        out.add(finish(ru, es, cands, who=who, verb=v, topics=[VERBS[v]["topic"], "nunca"]))


def fam_siempre(rng, out: Out) -> None:
    k = 0
    for v, clitic, obj, spec, ru_obj in SIEMPRE:
        made = 0
        tries = 0
        while made < 6 and tries < 24:
            who = WHO[k % len(WHO)]
            k += 1
            tries += 1
            if clitic and who in NOT_WITH[clitic]:
                continue
            if obj in NOT_WITH and who in NOT_WITH[obj]:
                continue
            o_es, o_ru = obj, ru_obj
            if obj == "amigos":
                if who not in PLURAL:
                    continue
                o_es, o_ru = friends(who)
            drop = who in DROP
            subj = [] if drop else [who]
            form = fut(v, who)
            es = es_text(subj + ["siempre", clitic, form, o_es])
            alt = es_text(subj + [clitic, form, o_es, "siempre"])
            if clitic:  # «Я всегда буду тебе помогать.»
                ru = ru_text([PERSONS[who]["ru"], "всегда", ru_fut(spec, who, o_ru)])
            else:
                ru = ru_text([PERSONS[who]["ru"], "всегда", ru_fut(spec, who), o_ru])
            answer = {w.lower() for w in es.strip(".").split()}
            conf, other = verb_traps(v, who, 1, "pres", answer)
            cands = ["nunca"] + conf + other
            cands += CLITIC_TRAPS.get(clitic, [])[:1] if clitic else []
            cands += pron_traps(who, rng, answer)[:1] if not drop else []
            if o_es in ("amigos", "amigas"):
                cands.append("amigas" if o_es == "amigos" else "amigos")
            if o_es in ("conmigo", "contigo"):
                cands.append("contigo" if o_es == "conmigo" else "conmigo")
            tps = [VERBS[v]["topic"], "nunca"] + (["con"] if o_es in ("conmigo", "contigo") else [])
            out.add(finish(ru, es, cands, who=who, verb=v, topics=tps, alts=[alt]))
            made += 1


PARA_SIEMPRE = [  # (глагол, дополнение, русский глагол, русское дополнение)
    ("recordar", "este día", "запомнить", "этот день"),
    ("recordar", "esta historia", "запомнить", "эту историю"),
    ("guardar", "la carta", "сохранить", "письмо"),
    ("guardar", "el secreto", "сохранить", "тайну"),
    ("guardar", "el regalo", "сохранить", "подарок"),
    ("cerrar", "la tienda", "закрыть", "магазин"),
    ("volver", "a España", "вернуться", "в Испанию"),
    ("volver", "a casa", "вернуться", "домой"),
    ("dejar", "de fumar", "бросить", "курить"),
    ("ser", "amigos", "быть", "друзьями"),
]


def fam_para_siempre(rng, out: Out) -> None:
    k = 0
    for v, obj, spec, ru_obj in PARA_SIEMPRE:
        made = 0
        tries = 0
        while made < 7 and tries < 30:
            who = WHO[k % len(WHO)]
            k += 1
            tries += 1
            o_es, o_ru = obj, ru_obj
            if obj == "amigos":
                if who not in PLURAL:
                    continue
                o_es, o_ru = friends(who)
            q = made % 3 == 2 and who != "yo"
            drop = who in DROP
            subj = [] if drop else [who]
            form = fut(v, who)
            es = es_text(subj + [form, o_es, "para siempre"], q)
            ru = ru_text([PERSONS[who]["ru"], ru_fut(spec, who), o_ru, "навсегда"], q)
            alts = [es_text([form, who, o_es, "para siempre"], True)] if q and not drop else []
            answer = {w.lower() for w in es.strip("¿?.").split()}
            # «Vuelvo a España para siempre» — тоже о будущем, поэтому настоящее — только где не спутать
            conf, other = verb_traps(v, who, 1, tense_trap(v, rng, q=q), answer)
            cands = conf + ["nunca"] + other
            cands += pron_traps(who, rng, answer)[:1] if not drop else []
            cands += obj_traps(o_es)
            if o_es in ("amigos", "amigas"):
                cands.append("amigas" if o_es == "amigos" else "amigos")
            out.add(finish(ru, es, cands, who=who, verb=v, topics=[VERBS[v]["topic"], "fixed"], alts=alts))
            made += 1


# --- обороты: estar de vacaciones, jugar al tenis ---

def fam_fixed(rng, out: Out) -> None:
    vac = ("estar", ("de vacaciones", "быть", "в отпуске", "dl"), ["en"])
    ten = ("jugar", ("al tenis", "~играть", "в теннис", "dl"), ["el"])
    for v, act, ctx in (vac, ten):
        for who in WHO:
            # estar de vacaciones: ловушки en (en vacaciones) и ser (seré de vacaciones)
            c = ctx + ([fut("ser", who)] if v == "estar" else [])
            for kind in KINDS:
                if who == "yo" and kind == "q":
                    continue
                out.add(simple(v, act, who, kind, rng, mode="mix", topics=["fixed"], ctx=c))
            # со словом времени
            kind = rng.choice(["yes", "no", "q"]) if who != "yo" else rng.choice(["yes", "no"])
            base = 3 + (0 if who in DROP else 1) + (1 if kind == "no" else 0)
            time = pick_time("dl", 8 - base, rng, neg=kind == "no")
            out.add(simple(v, act, who, kind, rng, mode="drop", time=time, front=rng.random() < 0.5,
                           topics=["fixed"], ctx=ctx))
    # «Мы будем в отпуске в Испании.», «Когда ты будешь в отпуске?», «Где вы будете играть в теннис?»
    places = [("en España", "в Испании"), ("en Argentina", "в Аргентине"), ("en el campo", "в деревне"),
              ("en Madrid", "в Мадриде")]
    for i, who in enumerate(WHO):
        o_es, o_ru = places[i % len(places)]
        drop = who in DROP
        q = i % 3 == 1 and who != "yo"
        form = fut("estar", who)
        es = es_text(([] if drop else [who]) + [form, "de vacaciones", o_es], q)
        alts = [es_text([form, who, "de vacaciones", o_es], True)] if q and not drop else []
        ru = ru_text([PERSONS[who]["ru"], ru_fut("быть", who), "в отпуске", o_ru], q)
        answer = {w.lower() for w in es.strip("¿?.").split()}
        conf, other = verb_traps("estar", who, 1, tense_trap("estar", rng, q=q), answer)
        out.add(finish(ru, es, ["en"] + conf + other + ["a"], who=who, verb="estar",
                       topics=["irreg", "fixed"], alts=alts))
    for i, who in enumerate(WHO):
        if who == "yo":
            continue
        drop = who in DROP
        if i % 2:
            qw, qtrap, v, rest, ru_q, spec, ru_rest = "cuándo", "dónde", "estar", "de vacaciones", "Когда", "быть", "в отпуске"
        else:
            qw, qtrap, v, rest, ru_q, spec, ru_rest = "dónde", "cuándo", "jugar", "al tenis", "Где", "~играть", "в теннис"
        form = fut(v, who)
        es = es_text([qw, form, None if drop else who, rest], True)
        ru = ru_text([ru_q, PERSONS[who]["ru"], ru_fut(spec, who), ru_rest], True)
        answer = {w.lower() for w in es.strip("¿?").split()}
        conf, other = verb_traps(v, who, 1, "past", answer)
        cands = [qtrap] + conf + other + (["en"] if v == "estar" else ["el"])
        out.add(finish(ru, es, cands, who=who, verb=v, topics=[VERBS[v]["topic"], "fixed"]))


# --- conmigo, contigo, con él… ---
CON_OBJ = {
    "conmigo": "со мной", "contigo": "с тобой", "con él": "с ним", "con ella": "с ней",
    "con nosotros": "с нами", "con ellos": "с ними",
}
CON_TRAPS = {
    "conmigo": ["contigo"], "contigo": ["conmigo"], "con él": ["ella", "conmigo"], "con ella": ["él", "contigo"],
    "con nosotros": ["conmigo", "vosotros"], "con ellos": ["él", "conmigo"],
}
CON_ACTS = [  # (глагол, дополнение до con, русский глагол, русское дополнение, ещё темы)
    ("hablar", "", "поговорить", "", ()),
    ("viajar", "", "поехать", "", ()),
    ("bailar", "", "потанцевать", "", ()),
    ("estudiar", "", "~учиться", "", ()),
    ("trabajar", "", "~работать", "", ()),
    ("ir", "al cine", "пойти", "в кино", ()),
    ("ir", "", "пойти", "", ()),
    ("comer", "", "~есть", "", ()),
    ("vivir", "", "~жить", "", ()),
    ("pasear", "", "погулять", "", ()),
    ("estar", "", "быть", "", ()),
    ("cantar", "", "спеть", "", ()),
    ("volver", "", "вернуться", "", ()),
    ("jugar", "al tenis", "сыграть", "в теннис", ("fixed",)),
    ("ir", "a la fiesta", "пойти", "на вечеринку", ()),
    ("viajar", "por España", "~путешествовать", "по Испании", ()),
    ("descansar", "", "~отдыхать", "", ()),
]


def fam_con(rng, out: Out) -> None:
    objs = list(CON_OBJ)
    k = 0
    for v, obj, spec, ru_obj, more_t in CON_ACTS:
        for who in WHO:
            # две трети — conmigo / contigo
            pool = ["conmigo", "contigo"] if rng.random() < 0.65 else objs[2:]
            pool = [c for c in pool if who not in NOT_WITH[c]]
            if not pool:
                pool = [c for c in objs if who not in NOT_WITH[c]]
            con = pool[k % len(pool)]
            k += 1
            kind = KINDS[k % 3]
            if who == "yo" and kind == "q":
                kind = "yes"
            neg, q = kind == "no", kind == "q"
            drop = who in DROP
            subj = None if drop else who
            form = fut(v, who)
            core = [subj, "no" if neg else None, form]
            es = es_text(core + [obj, con], q)
            alts = [es_text(core + [con, obj], q)] if obj else []
            if q and subj:
                alts.append(es_text(["no" if neg else None, form, subj, obj, con], True))
            ru = ru_text([PERSONS[who]["ru"], "не" if neg else None, ru_fut(spec, who), ru_obj, CON_OBJ[con]], q)
            if n_words(es) > 8:
                continue
            answer = {w.lower() for w in es.strip("¿?.").split()}
            conf, other = verb_traps(v, who, 1, tense_trap(v, rng, q=q), answer)
            cands = CON_TRAPS[con][:1] + conf + other
            cands += pron_traps(who, rng, answer)[:1] if subj else []
            cands += CON_TRAPS[con][1:] + obj_traps(obj)
            if v == "jugar":
                cands.insert(1, "el")
            tps = [VERBS[v]["topic"], "con", *more_t]
            out.add(finish(ru, es, cands, who=who, verb=v, topics=tps, alts=alts))


# --- вопросы со словом ---
QW = {  # испанское слово, русское, ловушка
    "dónde": ("dónde", "Где", "cuándo"),
    "cuándo": ("cuándo", "Когда", "dónde"),
    "qué": ("qué", "Что", "quién"),
    "cómo": ("cómo", "Как", "dónde"),
    "adónde": ("adónde", "Куда", "dónde"),
    "cuánto": ("cuánto", "Сколько", "cuándo"),
}
QWORD = [  # (слово, глагол, дополнение, русский глагол, русское дополнение, группы времени)
    ("dónde", "vivir", "", "~жить", "", "l"),
    ("dónde", "trabajar", "", "~работать", "", "l"),
    ("dónde", "estudiar", "", "~учиться", "", "l"),
    ("dónde", "comer", "", "~есть", "", "d"),
    ("dónde", "esperar", "", "~ждать", "", ""),
    ("dónde", "estar", "", "быть", "", "d"),
    ("dónde", "descansar", "", "~отдыхать", "", "l"),
    ("dónde", "dejar", "el coche", "оставить", "машину", ""),
    ("dónde", "comprar", "el pan", "купить", "хлеб", ""),
    ("dónde", "pasear", "", "~гулять", "", "d"),
    ("qué", "comer", "", "~есть", "", "d"),
    ("qué", "beber", "", "~пить", "", ""),
    ("qué", "comprar", "", "купить", "", "d"),
    ("qué", "leer", "", "~читать", "", ""),
    ("qué", "escribir", "", "написать", "", ""),
    ("qué", "estudiar", "", "~изучать", "", "l"),
    ("qué", "vender", "", "продать", "", ""),
    ("qué", "pedir", "", "заказать", "", ""),
    ("qué", "cantar", "", "~петь", "", ""),
    ("qué", "contestar", "", "ответить", "", ""),
    ("qué", "preguntar", "", "спросить", "", ""),
    ("qué", "decidir", "", "решить", "", ""),
    ("qué", "ver", "en Madrid", "увидеть", "в Мадриде", ""),
    ("cuándo", "volver", "", "вернуться", "", ""),
    ("cuándo", "volver", "a casa", "вернуться", "домой", ""),
    ("cuándo", "llegar", "", "приехать", "", ""),
    ("cuándo", "terminar", "el artículo", "закончить", "статью", ""),
    ("cuándo", "viajar", "a España", "поехать", "в Испанию", ""),
    ("cuándo", "comprar", "el coche", "купить", "машину", ""),
    ("cuándo", "vender", "la casa", "продать", "дом", ""),
    ("cuándo", "llamar", "", "позвонить", "", ""),
    ("cuándo", "escribir", "la carta", "написать", "письмо", ""),
    ("cuándo", "ir", "al cine", "пойти", "в кино", ""),
    ("cuándo", "abrir", "la tienda", "открыть", "магазин", ""),
    ("cuándo", "recibir", "el paquete", "получить", "посылку", ""),
    ("cuándo", "pagar", "la cuenta", "оплатить", "счёт", ""),
    ("cuándo", "empezar", "", "начать", "", ""),
    ("cuándo", "estar", "en casa", "быть", "дома", ""),
    ("cuándo", "dar", "una fiesta", "устроить", "вечеринку", ""),
    ("cuándo", "ver", "el mar", "увидеть", "море", ""),
    ("cómo", "viajar", "", "поехать", "", ""),
    ("cómo", "pagar", "", "~платить", "", ""),
    ("cómo", "volver", "", "вернуться", "", ""),
    ("cómo", "llegar", "al hotel", "добраться", "до отеля", ""),
    ("adónde", "ir", "", "пойти", "", "d"),
    ("adónde", "viajar", "", "поехать", "", "l"),
    ("cuánto", "pagar", "", "заплатить", "", ""),
]
POR_QUE = [  # «Почему он не будет учиться?»
    ("estudiar", "", "~учиться", ""),
    ("trabajar", "", "~работать", ""),
    ("comer", "", "~есть", ""),
    ("ir", "al cine", "пойти", "в кино"),
    ("bailar", "", "~танцевать", ""),
    ("viajar", "", "поехать", ""),
    ("esperar", "", "~ждать", ""),
    ("volver", "", "вернуться", ""),
    ("pagar", "", "заплатить", ""),
    ("vender", "la casa", "продать", "дом"),
    ("jugar", "al tenis", "~играть", "в теннис"),
    ("estar", "en casa", "быть", "дома"),
]
QUIEN = [  # «Кто заплатит за ужин?» — без лица, глагол в форме «он»
    ("pagar", "la cuenta", "оплатить", "счёт", ()),
    ("comprar", "el pan", "купить", "хлеб", ()),
    ("escribir", "la carta", "написать", "письмо", ()),
    ("abrir", "la puerta", "открыть", "дверь", ()),
    ("cerrar", "la ventana", "закрыть", "окно", ()),
    ("cantar", "", "~петь", "", ()),
    ("bailar", "conmigo", "потанцевать", "со мной", ("con",)),
    ("viajar", "contigo", "поехать", "с тобой", ("con",)),
    ("estudiar", "conmigo", "~учиться", "со мной", ("con",)),
    ("jugar", "al tenis contigo", "сыграть", "в теннис с тобой", ("fixed", "con")),
    ("llamar", "al médico", "позвонить", "врачу", ()),
    ("ayudar", "a María", "помочь", "Марии", ()),
    ("leer", "el artículo", "прочитать", "статью", ()),
    ("vender", "el coche", "продать", "машину", ()),
    ("recoger", "el paquete", "забрать", "посылку", ()),
    ("terminar", "el artículo", "закончить", "статью", ()),
    ("esperar", "aquí", "~ждать", "здесь", ()),
    ("dar", "una fiesta", "устроить", "вечеринку", ()),
    ("estar", "en casa", "быть", "дома", ()),
    ("trabajar", "mañana", "~работать", "завтра", ("time",)),
    ("ir", "al mercado", "пойти", "на рынок", ()),
    ("volver", "pronto", "вернуться", "скоро", ("time",)),
]


def fam_qword(rng, out: Out) -> None:
    k = 0
    for qw, v, obj, spec, ru_obj, tg in QWORD:
        made = 0
        tries = 0
        while made < 6 and tries < 20:
            who = WHO[k % len(WHO)]
            k += 1
            tries += 1
            if qw in ("cómo", "adónde", "cuánto") and who == "yo":
                continue
            drop = who in DROP
            q_es, q_ru, q_trap = QW[qw]
            form = fut(v, who)
            time = None
            if tg and rng.random() < 0.35:
                time = pick_time(tg, 8 - (2 + (0 if drop else 1) + len(obj.split())), rng)
            es = es_text([q_es, form, None if drop else who, obj, time[0] if time else None], True)
            # «Что ты будешь есть завтра?» (у вопросов со словом нет группы s — «скоро» сюда не попадает)
            ru = ru_text([q_ru, PERSONS[who]["ru"], ru_fut(spec, who), ru_obj, time[1] if time else None], True)
            if n_words(es) > 8:
                continue
            answer = {w.lower() for w in es.strip("¿?").split()}
            # в вопросе со словом настоящее — тоже ответ («¿Dónde comes mañana?»), поэтому — прошедшее
            conf, other = verb_traps(v, who, 1 if not drop else 2, "past", answer)
            cands = [q_trap] + conf[:1] + other
            cands += pron_traps(who, rng, answer)[:1] if not drop else conf[1:]
            cands += (time[3] if time else []) + obj_traps(obj)
            tps = [VERBS[v]["topic"]] + (["time"] if time else [])
            if v == "estar" and obj == "de vacaciones":
                tps.append("fixed")
            out.add(finish(ru, es, cands, who=who, verb=v, topics=tps))
            made += 1
    for v, obj, spec, ru_obj in POR_QUE:
        for _ in range(4):
            who = WHO[k % len(WHO)]
            k += 1
            if who == "yo":
                continue
            drop = who in DROP
            form = fut(v, who)
            es = es_text(["por qué", "no", form, None if drop else who, obj], True)
            # с por qué подлежащее можно поставить и перед глаголом: ¿Por qué él no estudiará?
            alts = [] if drop else [es_text(["por qué", who, "no", form, obj], True)]
            ru = ru_text(["Почему", PERSONS[who]["ru"], "не", ru_fut(spec, who), ru_obj], True)
            if n_words(es) > 8:
                continue
            answer = {w.lower() for w in es.strip("¿?").split()}
            conf, other = verb_traps(v, who, 1, "past", answer)
            cands = ["porque"] + conf + other + (pron_traps(who, rng, answer)[:1] if not drop else [])
            tps = [VERBS[v]["topic"]] + (["fixed"] if v == "jugar" else [])
            out.add(finish(ru, es, cands, who=who, verb=v, topics=tps, alts=alts))
    for v, obj, spec, ru_obj, more_t in QUIEN:
        es = es_text(["quién", fut(v, "él"), obj], True)
        ru = ru_text(["Кто", ru_fut(spec, "él"), ru_obj], True)
        answer = {w.lower() for w in es.strip("¿?").split()}
        V = VERBS[v]
        cands = [V["fut"][5], "qué", V["pres"][2], V["fut"][1]]
        cands += {"conmigo": ["contigo"], "contigo": ["conmigo"]}.get(obj.split()[-1] if obj else "", [])
        if "time" in more_t:
            cands.append("ayer")
        out.add(finish(ru, es, [c for c in cands if c.lower() not in answer], verb=v,
                       topics=[V["topic"], *more_t]))


# --- me, te, le, nos, les перед глаголом ---
RU_PRON = {
    "dat": {"me": "мне", "te": "тебе", "nos": "нам", "les": "им"},
    "acc": {"me": "меня", "te": "тебя", "nos": "нас", "les": "их"},
}
OBJPRON = [  # (глагол, тип: d — только me/te/nos, i — ещё le/les; падеж; дополнение; рус. глагол; рус. доп.; время)
    ("llamar", "d", "dat", "", "позвонить", "", "sd"),
    ("esperar", "d", "acc", "", "~ждать", "", "s"),
    ("ayudar", "d", "dat", "", "помочь", "", "sd"),
    ("ver", "d", "acc", "", "увидеть", "", "d"),
    ("comprender", "d", "acc", "", "понять", "", ""),
    ("buscar", "d", "acc", "", "~искать", "", ""),
    ("escribir", "i", "dat", "una carta", "написать", "письмо", "sd"),
    ("escribir", "i", "dat", "", "написать", "", "sd"),
    ("dar", "i", "dat", "un regalo", "подарить", "подарок", "d"),
    ("dar", "i", "dat", "la llave", "дать", "ключ", "s"),
    ("dar", "i", "dat", "el dinero", "дать", "деньги", "d"),
    ("contar", "i", "dat", "una historia", "рассказать", "историю", "s"),
    ("contar", "i", "dat", "el secreto", "рассказать", "тайну", "s"),
    ("contar", "i", "dat", "la verdad", "рассказать", "правду", "s"),
    ("comprar", "i", "dat", "un regalo", "купить", "подарок", "d"),
    ("enviar", "i", "dat", "el paquete", "отправить", "посылку", "d"),
    ("enviar", "i", "dat", "la carta", "отправить", "письмо", "d"),
    ("dejar", "i", "dat", "la llave", "оставить", "ключ", ""),
    ("vender", "i", "dat", "el coche", "продать", "машину", ""),
    ("leer", "i", "dat", "una historia", "прочитать", "историю", ""),
    ("abrir", "i", "dat", "la puerta", "открыть", "дверь", ""),
    ("preguntar", "i", "acc", "", "спросить", "", "s"),
    ("contestar", "i", "dat", "", "ответить", "", "sd"),
]


def fam_objpron(rng, out: Out) -> None:
    k = 0
    for v, typ, case, obj, spec, ru_obj, tg in OBJPRON:
        clitics = ["te", "me", "nos"] + (["le", "les"] if typ == "i" else [])
        made = 0
        tries = 0
        while made < 8 and tries < 30:
            who = WHO[k % len(WHO)]
            cl = clitics[(k * 7 + tries) % len(clitics)]
            k += 1
            tries += 1
            if who in NOT_WITH[cl]:
                continue
            kind = KINDS[(k + made) % 3]
            if who == "yo" and kind == "q":
                kind = "no"
            neg, q = kind == "no", kind == "q"
            drop = who in DROP
            subj = None if drop else who
            form = fut(v, who)
            if cl == "le":
                ru_cl = {"dat": rng.choice(["ему", "ей"]), "acc": rng.choice(["его", "её"])}[case]
            else:
                ru_cl = RU_PRON[case][cl]
            time = None
            if tg and not q and rng.random() < 0.35:
                room = 8 - (2 + (0 if drop else 1) + (1 if neg else 0) + len(obj.split()))
                time = pick_time(tg, room, rng, neg=neg)
            core = [subj, "no" if neg else None, cl, form, obj]
            alts = []
            if time:
                es = es_text(core + [time[0]])
                alts.append(es_text([time[0]] + core))
            else:
                es = es_text(core, q)
                if q and subj:
                    alts.append(es_text(["no" if neg else None, cl, form, subj, obj], True))
            ru_core = [PERSONS[who]["ru"], "не" if neg else None, ru_fut(spec, who, ru_cl), ru_obj]
            ru = ru_timed(ru_core, time[1], False, False) if time else ru_text(ru_core, q)
            if n_words(es) > 8:
                continue
            answer = {w.lower() for w in es.strip("¿?.").split()}
            conf, other = verb_traps(v, who, 1, tense_trap(v, rng, time, q), answer)
            cands = CLITIC_TRAPS[cl][:1] + conf + other
            cands += pron_traps(who, rng, answer)[:1] if subj else []
            cands += (time[3] if time else []) + obj_traps(obj)
            tps = [VERBS[v]["topic"]] + (["time"] if time else [])
            out.add(finish(ru, es, cands, who=who, verb=v, topics=tps, alts=alts))
            made += 1


# --- ser: профессии и «будет дорогим» ---
PROF = [  # м, ж, мн. м, мн. ж, рус. м, рус. ж, рус. мн. м, рус. мн. ж
    ("abogado abogada abogados abogadas", "адвокатом адвокатом адвокатами адвокатами"),
    ("profesor profesora profesores profesoras",
     "преподавателем преподавательницей преподавателями преподавательницами"),
    ("traductor traductora traductores traductoras", "переводчиком переводчицей переводчиками переводчицами"),
    ("programador programadora programadores programadoras", "программистом программистом программистами программистами"),
    ("doctor doctora doctores doctoras", "врачом врачом врачами врачами"),
    ("peluquero peluquera peluqueros peluqueras", "парикмахером парикмахером парикмахерами парикмахерами"),
    ("cocinero cocinera cocineros cocineras", "поваром поваром поварами поварами"),
    ("camarero camarera camareros camareras", "официантом официанткой официантами официантками"),
    ("maestro maestra maestros maestras", "учителем учительницей учителями учительницами"),
    ("estudiante estudiante estudiantes estudiantes", "студентом студенткой студентами студентками"),
    ("periodista periodista periodistas periodistas", "журналистом журналисткой журналистами журналистками"),
    ("economista economista economistas economistas", "экономистом экономистом экономистами экономистами"),
    ("astronauta astronauta astronautas astronautas", "космонавтом космонавтом космонавтами космонавтами"),
]
NEUTRAL = {"estudiante", "periodista", "economista", "astronauta"}


def fam_ser_prof(rng, out: Out) -> None:
    k = 0
    for who in WHO:
        for kind in KINDS:
            if who == "yo" and kind == "q":
                continue
            # yo, tú, usted, ustedes: по-русски род не виден → только профессии без рода в испанском
            pool = [p for p in PROF if p[0].split()[0] in NEUTRAL] if who in ("yo", "tú", "usted", "ustedes") else PROF
            es_f, ru_f = pool[k % len(pool)]
            k += 1
            es_f, ru_f = es_f.split(), ru_f.split()
            idx = (2 if who in PLURAL else 0) + (1 if who in FEM else 0)
            o_es, o_ru = es_f[idx], ru_f[idx]
            neg, q = kind == "no", kind == "q"
            drop = who in DROP and rng.random() < 0.5
            subj = None if drop else who
            form = fut("ser", who)
            es = es_text([subj, "no" if neg else None, form, o_es], q)
            alts = [es_text(["no" if neg else None, form, subj, o_es], True)] if q and subj else []
            ru = ru_text([PERSONS[who]["ru"], "не" if neg else None, ru_fut("быть", who), o_ru], q)
            answer = {w.lower() for w in es.strip("¿?.").split()}
            conf, other = verb_traps("ser", who, 1, "pres", answer)
            # другой род — только если по-русски он виден (он/она, подсказка, «учительницей»);
            # «Мы будем врачами» без подсказки могут сказать и женщины → тогда ловушка — число.
            gender_seen = who in ("él", "ella") or PERSONS[who].get("hint") or ru_f[idx] != ru_f[idx ^ 1]
            swap = es_f[idx ^ 1] if es_f[idx ^ 1] != o_es and gender_seen else es_f[idx ^ 2]
            cands = [swap] + conf + other + [fut("estar", who)]
            cands += pron_traps(who, rng, answer)[:1] if subj else []
            out.add(finish(ru, es, cands, who=who, verb="ser", topics=["irreg"], alts=alts))


ADJ_RU = {  # творительный: м, ж, ср, мн
    "caro": "дорогим дорогой дорогим дорогими",
    "barato": "дешёвым дешёвой дешёвым дешёвыми",
    "grande": "большим большой большим большими",
    "pequeño": "маленьким маленькой маленьким маленькими",
    "cómodo": "удобным удобной удобным удобными",
    "bonito": "красивым красивой красивым красивыми",
    "interesante": "интересным интересной интересным интересными",
    "aburrido": "скучным скучной скучным скучными",
    "largo": "длинным длинной длинным длинными",
    "corto": "коротким короткой коротким короткими",
    "difícil": "трудным трудной трудным трудными",
    "elegante": "элегантным элегантной элегантным элегантными",
}
NOUNS = [  # испанское, род/число по-испански, русское, род по-русски (m f n pl), прилагательные
    ("el coche", "m", "машина", "f", "caro barato grande pequeño cómodo"),
    ("la casa", "f", "дом", "m", "grande pequeño caro bonito cómodo"),
    ("el regalo", "m", "подарок", "m", "caro bonito grande pequeño"),
    ("la cena", "f", "ужин", "m", "caro barato"),
    ("el artículo", "m", "статья", "f", "interesante aburrido largo corto difícil"),
    ("la historia", "f", "история", "f", "interesante aburrido largo corto"),
    ("la película", "f", "фильм", "m", "interesante aburrido largo"),
    ("la fiesta", "f", "вечеринка", "f", "aburrido largo"),
    ("la carta", "f", "письмо", "n", "largo corto"),
    ("el piso", "m", "квартира", "f", "caro barato grande pequeño cómodo"),
    ("la novela", "f", "роман", "m", "interesante aburrido largo"),
    ("el concierto", "m", "концерт", "m", "largo interesante aburrido"),
    ("la habitación", "f", "комната", "f", "grande pequeño cómodo"),
    ("el vestido", "m", "платье", "n", "caro bonito elegante largo corto"),
    ("los zapatos", "mpl", "туфли", "pl", "caro cómodo bonito"),
    ("las vacaciones", "fpl", "отпуск", "m", "largo corto"),
]


def adj_es(adj: str, g: str) -> str:
    """Испанское прилагательное в роде и числе: caro → cara, caros; grande → grandes."""
    pl = g.endswith("pl")
    fem = g.startswith("f")
    if adj.endswith("o"):
        base = adj[:-1] + ("a" if fem else "o")
        return base + ("s" if pl else "")
    if not pl:
        return adj
    if adj == "difícil":
        return "difíciles"
    return adj + ("s" if adj.endswith("e") else "es")


def fam_ser_adj(rng, out: Out) -> None:
    k = 0
    for noun, g, n_ru, g_ru, adjs in NOUNS:
        for adj in adjs.split():
            kind = KINDS[k % 3]
            k += 1
            neg, q = kind == "no", kind == "q"
            pl = g.endswith("pl")
            form = "serán" if pl else "será"
            a_es = adj_es(adj, g)
            a_ru = ADJ_RU[adj].split()["mfnp".index(g_ru[0] if g_ru != "pl" else "p")]
            es = es_text([noun, "no" if neg else None, form, a_es], q)
            n_ru_words = [n_ru, "не" if neg else None, "будут" if g_ru == "pl" else "будет", a_ru]
            ru = ru_text(n_ru_words, q)
            # ловушки: другая форма прилагательного, есть/будет, число глагола, estar
            other_a = [adj_es(adj, x) for x in ("m", "f", "mpl", "fpl")]
            other_a = [a for a in other_a if a != a_es]
            cands = other_a[:1] + ["serán" if not pl else "será", "son" if pl else "es", "estarán" if pl else "estará"]
            art = {"el": "la", "la": "el", "los": "las", "las": "los"}[noun.split()[0]]
            cands.append(art)
            out.add(finish(ru, es, cands, verb="ser", topics=["irreg"]))


def build() -> Out:
    rng = random.Random(SEED)
    out = Out()
    fam_plain(rng, out)
    fam_time(rng, out)
    fam_nunca(rng, out)
    fam_siempre(rng, out)
    fam_para_siempre(rng, out)
    fam_fixed(rng, out)
    fam_con(rng, out)
    fam_qword(rng, out)
    fam_objpron(rng, out)
    fam_ser_prof(rng, out)
    fam_ser_adj(rng, out)
    return out


if __name__ == "__main__":
    phrases = build()
    print(f"собрано {len(phrases)}; повторов выброшено {phrases.dup}, одинаковых подсказок {len(phrases.clash)}")
    for c in phrases.clash[:20]:
        print("   ", c)
    save(LESSON, list(phrases))
