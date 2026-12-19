"""Partido completo de a 4, a 30, estilo Santi (17/12; tercera vuelta: partido p6 con farol, pesca y disimulo).

La partida sale de truco3d/partidos/$PARTIDO (p6_partido.json por defecto; partido4.py: cartas con random.SystemRandom, jugadas con
Monte Carlo, envido solo del pie). Este archivo le pone las líneas encima y arma EV, la lista que usa el montaje.

  python3 guion_partido.py            # chequea todo y escribe demo/truco/prueba6_partido/lineas.json
"""
import json, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(AQUI))
PARTIDO = os.environ.get("PARTIDO", "p6_partido.json")
P = json.load(open(os.path.join(REPO, "truco3d", "partidos", PARTIDO)))
J = ["claude", "gpt", "gemini", "grok"]
EQUIPO = {"claude": "A", "gemini": "A", "gpt": "B", "grok": "B"}
N = "narrador"

UNI = ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez", "once", "doce",
       "trece", "catorce", "quince", "dieciséis", "diecisiete", "dieciocho", "diecinueve", "veinte", "veintiuno",
       "veintidós", "veintitrés", "veinticuatro", "veinticinco", "veintiséis", "veintisiete", "veintiocho",
       "veintinueve", "treinta", "treinta y uno", "treinta y dos", "treinta y tres"]

CANTO_TXT = {"ENVIDO": "¡Envido!", "ENVIDO ENVIDO": "¡Envido, envido!", "REAL ENVIDO": "¡Real envido!",
             "FALTA ENVIDO": "¡Falta envido!", "TRUCO": "¡Truco!", "QUIERO RETRUCO": "¡Quiero retruco!",
             "QUIERO VALE CUATRO": "¡Quiero vale cuatro!", "ENVIDO Y TRUCO": "¡Envido y truco!"}
# 19/12 (Valentín, al aprobar la sexta prueba): los tantos (envido, real, falta) y el retruco se cantan sin ¡!, en
# tono normal ("con los signos queda medio largo y raro"); el truco sí puede ir con ¡!. Los partidos ya grabados
# (LEGADO) siguen con el texto viejo para que sus voces sigan sirviendo.
LEGADO = {"p6_partido.json", "p7_partido.json", "p8_partido.json", "p9_partido.json"}
NUEVAS = PARTIDO not in LEGADO
if NUEVAS:
    CANTO_TXT = dict(CANTO_TXT, **{"ENVIDO": "Envido.", "ENVIDO ENVIDO": "Envido, envido.", "REAL ENVIDO": "Real envido.",
                                   "FALTA ENVIDO": "Falta envido.", "QUIERO RETRUCO": "Quiero retruco.",
                                   "ENVIDO Y TRUCO": "Envido y truco."})
# el que cantó truco y se lo anuló "el envido está primero" lo vuelve a cantar natural, sin anunciarlo
RECANTO = ["Y el truco, ¿van a querer?", "Y el truco, ¿lo quieren?", "¿Y el truco? ¿Van a querer?"]
FORZADO = ("lo importante", "ahora lo otro", "con lo otro", "con la otra", "de nuevo", "sigamos con", "pasaron los puntos")
# 18/12 (5): respuestas al "envido y truco" (envido, truco) -> lo que se dice
DOBLE_TXT = {(True, True): "Quiero.", (False, False): "No quiero.",
             (False, True): "Paso el primero, quiero el segundo.", (True, False): "Paso el segundo, quiero el primero."}
QUIERO = {"claude": ["Quiero.", "Quiero, vamos."], "gemini": ["Quiero.", "Quiero, dale."],
          "gpt": ["Quiero.", "Quiero, ¿qué vas a tener?"], "grok": ["Quiero.", "Quiero, papá."]}
NOQ = {"claude": ["No quiero."], "gemini": ["No quiero.", "No quiero, gracias."],
       "gpt": ["No quiero.", "No quiero... ya fue."], "grok": ["No quiero, andá.", "No quiero."]}

def L(quien, texto, **kw):
    d = dict(quien=quien, texto=texto)
    d.update(kw)
    return d

def piensa(quien, texto):
    return L(quien, texto, piensa=True)

# ---------------------------------------------------------------- líneas propias, por (mano, evento)
# "antes"/"despues": líneas sueltas; "texto": lo que dice en ese evento (en una tirada, la dice mientras tira)
# 17/12 (3): cada canto se dice una vez, nadie dice que es el pie, el que pierde el tanto dice "son buenas" y nada más.
X_P6 = {
    (1, 3): dict(antes=[piensa("gemini", "Dos treses y un siete de oro. Esta es nuestra.")]),
    (1, 4): dict(texto="No quiero. Con tres figuras no voy a ningún lado."),
    (2, 3): dict(antes=[piensa("grok", "Un tres y nada más. Pero GPT tiene el ancho de basto.")]),
    (2, 4): dict(antes=[piensa("claude", "Veintinueve yo, veintinueve Gemini. Esto no lo dejo pasar.")]),
    (2, 5): dict(texto="¡Pará! Real envido."),
    (2, 6): dict(texto="No quiero. Andá a saber qué tenés."),
    (2, 7): dict(texto="Y el truco, quiero."),
    (2, 9): dict(texto="Tres con tres. Parda."),
    (2, 13): dict(texto="Ancho de basto. Por eso cantaba Grok."),
    (2, 17): dict(despues=[L("grok", "¿Vieron? Truco con un tres, y ganamos igual.")]),
    (3, 3): dict(antes=[piensa("claude", "Veinte yo, pero Gemini tiene veintisiete.")]),
    (3, 5): dict(antes=[piensa("claude", "Gemini tiene el ancho de basto y un tres. Setenta por ciento.")]),
    (3, 8): dict(texto="Tres de basto. La primera es nuestra."),
    (3, 10): dict(antes=[piensa("gpt", "Ganamos la primera y Grok guarda el dos de basto.")]),
    (3, 13): dict(texto="Tres de copa. Esta es nuestra."),
    (3, 15): dict(antes=[piensa("claude", "La segunda es nuestra y Gemini guarda el ancho de basto. Noventa y siete por ciento.")]),
    (3, 16): dict(texto="No quiero... ya fue."),
    (4, 4): dict(antes=[piensa("gemini", "Claude tiene veintinueve. Ellos no cantaron nada.")]),
    (4, 6): dict(antes=[piensa("gemini", "Tengo el ancho de espada. Que lo sufran.")]),
    (4, 7): dict(texto="No quiero. Ni a palos."),
    (5, 4): dict(texto="Dos de oro. La primera es mía."),
    (5, 9): dict(antes=[piensa("gemini", "Claude tiene el dos de basto y el siete de oro. Esto ya lo ganamos.")]),
    (5, 10): dict(texto="No quiero, andá."),
    (6, 3): dict(antes=[piensa("grok", "Treinta y dos. Me callo el envido y canto truco. A ver si pican.")]),
    (6, 4): dict(antes=[piensa("claude", "Treinta y uno. No me lo pierdo.")]),
    (6, 5): dict(texto="¡Pará! El envido está primero."),
    (6, 6): dict(despues=[L(N, "La falta vale lo que le falta al que va ganando: veintiún puntos.")]),
    (6, 7): dict(antes=[piensa("claude", "Treinta y uno contra una falta. Si ganamos, se terminó el partido.")], texto="Quiero."),
    (6, 10): dict(texto="Treinta y dos. Fui a la pesca, Claude."),
    (6, 15): dict(despues=[L("claude", "Me comí el anzuelo.")]),
    (7, 3): dict(antes=[piensa("claude", "Gemini tiene treinta y uno. Si canto fuerte, no me lo quiere nadie. Me hago el tonto.")]),
    (7, 4): dict(antes=[piensa("gpt", "Veintiocho. Contra un envido solo, quiero.")], texto="Quiero."),
    (7, 5): dict(texto="Treinta y uno."),
    (7, 7): dict(despues=[piensa("claude", "Dos puntos en vez de uno. Con la falta, me decían que no.")]),
    (7, 8): dict(antes=[piensa("claude", "Ancho de basto y dos de oro.")]),
    (7, 11): dict(texto="Uno de copa. La primera es mía."),
    (7, 13): dict(antes=[piensa("gpt", "Primera nuestra, y Grok guarda un tres.")]),
    (7, 18): dict(antes=[piensa("claude", "Dos de oro y ancho de basto. Noventa y siete por ciento.")]),
    (7, 19): dict(texto="Quiero, ¿qué vas a tener?"),
    (7, 20): dict(texto="Dos de oro."),
    (7, 22): dict(texto="Ancho de basto."),
    (7, 28): dict(despues=[L("grok", "¿Quién quiso el vale cuatro?"), L("gpt", "Yo. No me miren.")]),
    (8, 4): dict(antes=[piensa("gemini", "Claude tiene el ancho de espada.")]),
    (9, 4): dict(antes=[piensa("grok", "Veintisiete. Que se asusten.")]),
    (9, 5): dict(antes=[piensa("gemini", "Claude tiene veintidós. No alcanza.")]),
    (9, 8): dict(antes=[piensa("gemini", "La primera es nuestra y Claude tiene el dos de espada.")]),
    (10, 4): dict(antes=[piensa("claude", "Siete de envido. Pero Grok no cantó, y la falta vale cinco. Me la juego.")]),
    (10, 5): dict(antes=[piensa("grok", "Veinte. Contra una falta, no.")]),
    (10, 6): dict(antes=[piensa("claude", "Siete de espada, siete de basto, y Gemini tiene un dos.")]),
    (10, 8): dict(texto="Siete de espada."),
    (10, 11): dict(antes=[piensa("gpt", "Grok tiene el ancho de espada. Esta no la perdemos.")]),
    (10, 15): dict(texto="El ancho de espada, Claude."),
    (10, 19): dict(texto="Dos de espada. Se terminó."),
    (10, 23): dict(despues=[L("grok", "¿Qué tenías en esa falta?"), L("claude", "Siete. Gracias por el punto.")]),
    (11, 3): dict(antes=[piensa("claude", "Veintisiete. Si canto, me suben la falta y con dos puntos ganan. Me callo.")]),
    (11, 4): dict(antes=[piensa("gpt", "Dos de basto, y Grok tiene el ancho de espada.")]),
    (11, 6): dict(texto="Dos de basto."),
    (11, 11): dict(antes=[piensa("claude", "Gemini ganó la segunda y yo tengo el ancho de basto. Ochenta y nueve por ciento.")]),
    (11, 12): dict(antes=[piensa("gpt", "Grok guarda el ancho de espada. A todo o nada.")]),
    (11, 13): dict(texto="Quiero."),
    (11, 17): dict(texto="El ancho de espada."),
    (11, 18): dict(texto="Ancho de basto... no alcanza."),
}
INTRO_P6 = [
    L(N, "Truco de a cuatro, a treinta puntos. Claude y Gemini contra ChatGPT y Grok.", plano="wide"),
    L("claude", "Yo no juego al truco: lo calculo.", rotulo=("claude", "CLAUDE", "EL CALCULADOR")),
    L("gemini", "Y yo me acuerdo de cada carta que salió.", rotulo=("gemini", "GEMINI", "LA MEMORIOSA")),
    L("gpt", "Yo hablo, hablo... y me terminan creyendo.", rotulo=("gpt", "CHATGPT", "EL CHAMUYERO")),
    L("grok", "Y yo canto truco con un cuatro de copa.", rotulo=("grok", "GROK", "EL PICANTE")),
]
FINAL_P6 = [
    L("grok", "¡Treinta! ¡A casa!"),
    L("claude", "Calculé todo... menos ese ancho de espada."),
]

# 18/12: el partido p7 trae sus líneas en lineas_p7.py (GUION=lineas_p7)
if os.environ.get("GUION"):
    sys.path.insert(0, AQUI)
    _g = __import__(os.environ["GUION"])
    X, INTRO, FINAL = _g.X, _g.INTRO, _g.FINAL
    CANTO_OK = getattr(_g, "CANTO_OK", set())
else:
    X, INTRO, FINAL = X_P6, INTRO_P6, FINAL_P6
    CANTO_OK = set()

# ---------------------------------------------------------------- EV
EV = [dict(e, tipo="narra" if e["quien"] == N else "linea", intro=True) for e in INTRO]
_rot = {}
def elegir(tabla, q):
    _rot[q] = _rot.get(q, -1) + 1
    return tabla[q][_rot[q] % len(tabla[q])]

def extras(lst, mano, ev=None):
    return [dict(e, tipo="narra" if e["quien"] == N else "linea", mano=mano, **({} if ev is None else {"ev": ev}))
            for e in lst]

usados = set()
anulado_usados = []
CORTE = {}      # mano: último evento que entra al video (la falta envido que llega a 30 termina el partido ahí)
for m in P["manos"]:
    n = m["n"]
    cortar = False
    eventos = list(m["eventos"])
    for i, e in enumerate(eventos):
        if e["tipo"] == "gana_tanto":
            pe = next(x for x in eventos if x["tipo"] == "puntos" and x["por"] == "envido")
            if pe["marcador"][pe["quien"]] >= P["a"]:
                mu = [x for x in eventos if x["tipo"] == "muestra"]
                eventos = eventos[:i + 1] + mu + [pe]
                break
    CORTE[n] = len(eventos) - 1
    anulado = set()
    for i, e in enumerate(eventos):
        x = X.get((n, i), {})
        if x:
            usados.add((n, i))
        EV.extend(extras(x.get("antes", []), n, i))
        q, t = e["quien"], e["tipo"]
        base = dict(mano=n, ev=i, quien=q)
        if t == "reparte":
            EV.append(dict(base, tipo="reparto", reparte=q, es_mano=e["mano"], pies=m["pies"], cartas=m["cartas"]))
        elif t == "tirar":
            d = dict(base, tipo="linea" if "texto" in x else "tira", tira=e["carta"], baza=e["baza"])
            if "texto" in x:
                d["texto"] = x["texto"]
            EV.append(d)
        elif t == "canto":
            prim = i and eventos[i - 1]["tipo"] == "envido_primero"
            # "el envido está primero" YA es el envido cantado: nunca lleva otro canto atrás (real/falta van directo)
            if NUEVAS:
                txt = x.get("texto") or ("Pará, el envido está primero." if prim and e["canto"] == "ENVIDO"
                                         else (f"Pará. {e['canto'].capitalize()}." if prim else CANTO_TXT[e["canto"]]))
                if e["canto"] == "TRUCO" and q in anulado and "texto" not in x:
                    txt = RECANTO[len(anulado_usados) % len(RECANTO)]
                    anulado_usados.append(n)
            else:
                txt = x.get("texto") or ("¡Pará! El envido está primero." if prim and e["canto"] == "ENVIDO"
                                         else (f"¡Pará! {e['canto'].capitalize()}." if prim else CANTO_TXT[e["canto"]]))
            EV.append(dict(base, tipo="linea", canto=e["canto"], farol=e.get("farol", False), marca=e.get("marca"),
                           texto=txt))
        elif t == "envido_primero":
            # 17/12 (3): "el envido está primero" y el canto van en una sola línea, en el evento del canto
            sig = eventos[i + 1]
            assert sig["tipo"] == "canto" and sig["quien"] == q and "ENVIDO" in sig["canto"], (n, i)
        elif t == "respuesta_doble":
            EV.append(dict(base, tipo="linea", respuesta="doble", envido=e["envido"], truco=e["truco"],
                           canto="QUIERO" if e["truco"] else "NO QUIERO",
                           texto=x.get("texto", DOBLE_TXT[(e["envido"], e["truco"])])))
        elif t == "muestra":
            # 18/12 (5): el que ganó el envido muestra las cartas ("veintiocho en mesa"); si no, se pierde todo lo cantado
            EV.append(dict(base, tipo="linea", muestra=e["cartas"], tanto=e["tanto"],
                           texto=x.get("texto", f"{UNI[e['tanto']].capitalize()} en mesa.")))
        elif t in ("quiero", "no_quiero"):
            EV.append(dict(base, tipo="linea", respuesta=t, canto="QUIERO" if t == "quiero" else "NO QUIERO",
                           texto=x.get("texto", elegir(QUIERO if t == "quiero" else NOQ, q))))
        elif t == "tanto":
            EV.append(dict(base, tipo="linea", tanto=e["tanto"], texto=x.get("texto", f"Tengo {UNI[e['tanto']]}.")))
        elif t == "son_mejores":
            # 18/12: el siguiente en la mano que tiene más dice "N son mejores"; si tiene menos, "Paso"
            EV.append(dict(base, tipo="linea", tanto=e["tanto"],
                           texto=x.get("texto", f"{UNI[e['tanto']].capitalize()} son mejores.")))
        elif t == "paso":
            EV.append(dict(base, tipo="linea", paso=e["tanto"], texto=x.get("texto", "Paso.")))
        elif t == "truco_anulado":
            anulado.add(q)  # el envido borró el truco: el que cantó lo vuelve a cantar (natural, ver RECANTO)
        elif t == "son_buenas":
            EV.append(dict(base, tipo="linea", son_buenas=e["tanto"], texto=x.get("texto", "Son buenas.")))
        elif t == "gana_tanto":
            EV.append(dict(base, tipo="tanto_gana", tanto=e["tanto"]))
        elif t == "baza":
            EV.append(dict(base, tipo="baza", n=e["n"], gana=e["gana"], jugador=e["jugador"]))
        elif t == "puntos":
            EV.append(dict(base, tipo="puntos", eq=q, suma=e["suma"], por=e["por"], marcador=e["marcador"]))
            if max(e["marcador"].values()) >= P["a"]:
                cortar = True
        EV.extend(extras(x.get("despues", []), n, i))
        if cortar:
            break
EV.extend(dict(e, tipo="linea", final=True) for e in FINAL)
EV.append(dict(tipo="cierre", ganador=P["ganador"], marcador=P["final"]))
assert usados == set(X), set(X) - usados

# ---------------------------------------------------------------- chequeos contra la simulación
sys.path.insert(0, AQUI)
import partido4 as P4
for m in P["manos"]:
    tir = [(e["quien"], e["carta"]) for e in m["eventos"] if e["tipo"] == "tirar"]
    for q, c in tir:
        assert c in m["cartas"][q]
    assert len({c for _, c in tir}) == len(tir)
    for q in J:
        assert P4.envido(m["cartas"][q]) == m["envido"][q], (m["n"], q)
    # solo el pie canta envido (y lo responde el otro pie)
    for e in m["eventos"]:
        if e["tipo"] == "canto" and "ENVIDO" in e["canto"]:
            assert m["pies"][EQUIPO[e["quien"]]] == e["quien"], (m["n"], e)
    # el orden de cada baza arranca en quien corresponde
    sale, k = m["mano"], 0
    bazas = [e for e in m["eventos"] if e["tipo"] == "baza"]
    for b in range(len(bazas)):
        t = tir[k:k + 4]
        i0 = J.index(sale)
        assert [q for q, _ in t] == [J[(i0 + j) % 4] for j in range(len(t))], (m["n"], b, t)
        eq, sale = P4.ganador_baza(t)
        assert (eq or "parda") == bazas[b]["gana"], (m["n"], b)
        k += 4

# 18/12: reglas que pidió Valentín, contra la simulación
for m in P["manos"]:
    ev = m["eventos"]
    best = None
    for i, e in enumerate(ev):
        t = e["tipo"]
        if t == "tanto":
            best = e["tanto"]
        elif t == "son_mejores":
            assert best is not None and e["tanto"] > best, (m["n"], i)
            best = e["tanto"]
        elif t == "paso":
            assert e["tanto"] <= best, (m["n"], i)          # empate: gana el que está antes en la mano
        elif t == "son_buenas":
            assert best is not None and e["tanto"] <= best, (m["n"], i)
        elif t == "truco_anulado":
            # lo anula un envido que se cantó con "el envido está primero" después del truco
            assert any(x["tipo"] == "envido_primero" for x in ev[:i]), (m["n"], i)
    # con 28 o más en un equipo, ese equipo canta (lo hace el pie)
    for eq in "AB":
        socios = [q for q in J if EQUIPO[q] == eq]
        if max(m["envido"][q] for q in socios) >= 28:
            assert any(x["tipo"] == "canto" and "ENVIDO" in x["canto"] for x in ev), (m["n"], eq)
    # el marcador sigue pasado 30 (el vale cuatro desde 28 llega a 32)
    mk = [x["marcador"] for x in ev if x["tipo"] == "puntos"]
    if mk:
        assert mk[-1] == m["marcador"], m["n"]
    # 18/12 (5): todo envido querido termina en "son buenas" y el ganador muestra las cartas
    if any(x["tipo"] == "gana_tanto" for x in ev):
        assert any(x["tipo"] == "son_buenas" for x in ev), (m["n"], "falta son buenas")
        assert any(x["tipo"] == "muestra" for x in ev), (m["n"], "falta mostrar")

# 18/12 (6): estrategia de puntos que pidió Valentín ("que nunca vuelva a pasar")
_pts = {"A": 0, "B": 0}
_TRUCOS = ("TRUCO", "QUIERO RETRUCO", "QUIERO VALE CUATRO", "ENVIDO Y TRUCO")
for m in P["manos"]:
    ev, a = m["eventos"], P["a"]
    envsum = next(((x["quien"], x["suma"]) for x in ev if x["tipo"] == "puntos" and x["por"] == "envido"), None)
    gano_env, nsb, hablaron, ult = False, 0, set(), None
    for i, e in enumerate(ev):
        t = e["tipo"]
        if t == "gana_tanto":
            gano_env = True
        b = dict(_pts)
        if gano_env and envsum:
            b[envsum[0]] += envsum[1]
        if t == "canto":
            eq = EQUIPO[e["quien"]]
            # a la pareja que le falta 1 punto: solo la falta envido (no truco, no envido, no real)
            if b[eq] >= a - 1:
                assert e["canto"] == "FALTA ENVIDO", (m["n"], i, "a 1 punto solo se canta la falta", e)
            # la que va perdiendo no canta una falta que vale 3 o menos (como mucho real envido)
            if e["canto"] == "FALTA ENVIDO":
                assert not (_pts[eq] < max(_pts.values()) and a - max(_pts.values()) <= 3), (m["n"], i, "falta inútil")
            ult = e
        elif t == "quiero" and ult and ult["canto"] in _TRUCOS[:2]:
            eq = EQUIPO[e["quien"]]
            otro = "B" if eq == "A" else "A"
            # si el rival está a 1 punto, aceptar sin subir es perder igual: el que va perdiendo sube
            assert not (b[otro] >= a - 1 and b[eq] < a - 1), (m["n"], i, "tenía que subir")
        elif t in ("tanto", "son_mejores", "paso"):
            assert nsb == 0, (m["n"], i, "nadie habla después de son buenas")
            hablaron.add(e["quien"])
        elif t == "son_buenas":
            nsb += 1
            hablaron.add(e["quien"])
            socio = next(q for q in J if EQUIPO[q] == EQUIPO[e["quien"]] and q != e["quien"])
            mejor = max(x["tanto"] for x in ev[:i] if x["tipo"] in ("tanto", "son_mejores"))
            # no dice "son buenas" si su compañero, que todavía no habló, tiene más
            assert socio in hablaron or m["envido"][socio] <= mejor, (m["n"], i, "el compañero tenía más")
    assert nsb <= 1, (m["n"], "un solo son buenas")
    _pts = dict(m["marcador"])
import re
CANTOS_RE = re.compile(r"\b(truco|retruco|envido|vale cuatro|quiero|quiere|quer[ée]s)\b", re.I)
NUM_RE = re.compile(r"\b(veinti\w*|treinta\w*|\d+)\b", re.I)
for k, x in X.items():
    for l in x.get("antes", []) + x.get("despues", []):
        tx = l["texto"].lower()
        assert "me callo" not in tx, k
        assert "borr" not in tx and "se te cayó" not in tx, (k, l["texto"])
        if l["quien"] != N:
            # 18/12 (5): decir "truco", "envido" o "quiero" es cantar: ni en pensamientos ni en charla.
            # Entre compañeros: "tantos" (envido), "el turco" / "rabón" (truco), "Navidad" 24-25, "Año Nuevo" 30-31.
            assert not CANTOS_RE.search(tx), (k, l["texto"])
            if not l.get("piensa"):
                assert not NUM_RE.search(tx), (k, l["texto"])      # en voz alta no se dicen los tantos
    if "texto" in x and k not in CANTO_OK:
        assert not re.search(r"\btruco\b", x["texto"].lower()) or k in CANTO_OK, (k, x["texto"])
for l in INTRO + FINAL:
    if l["quien"] != N:
        assert not CANTOS_RE.search(l["texto"]) and not NUM_RE.search(l["texto"]), l["texto"]

# ---------------------------------------------------------------- 19/12: checklist que pidió Valentín al aprobar la sexta prueba
# (truco/reglas/Checklist videos de truco (19-12).md). Valen para los partidos nuevos; los ya grabados quedan como están.
PALO = {"oro": "o", "copa": "c", "basto": "b", "espada": "e"}
NUMW = {"ancho": 1, "uno": 1, "as": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7,
        "diez": 10, "sota": 10, "once": 11, "caballo": 11, "doce": 12, "rey": 12}
CARTA_RE = re.compile(r"\b(ancho|uno|as|dos|tres|cuatro|cinco|seis|siete|diez|sota|once|caballo|doce|rey|\d+)\s+de\s+"
                      r"(oro|copa|basto|espada)s?\b", re.I)
SENA_RE = re.compile(r"(seña|frunc|ceja|guiñ|hombro|boca|labio|nariz|ojo)", re.I)
def cartas_dichas(tx):
    out = set()
    for nm, pl in CARTA_RE.findall(tx):
        nm = nm.lower()
        v = int(nm) if nm.isdigit() else NUMW[nm]
        out.add(f"{v}{PALO[pl.lower()]}")
    return out
# REVISAR=1 junta todas las fallas y las lista; si no, frena en la primera
FALLAS = []
def regla(ok, info):
    if ok:
        return
    if os.environ.get("REVISAR"):
        FALLAS.append(info)
    else:
        raise AssertionError(info)
if NUEVAS:
    MANOS_N = {m["n"]: m for m in P["manos"]}
    for e in EV:
        if e.get("tipo") not in ("linea", "narra") or e.get("intro") or e.get("final") or e["quien"] == N:
            continue
        tx, q, m = e["texto"], e["quien"], MANOS_N.get(e.get("mano"))
        low = tx.lower()
        # nadie anuncia la carta que tira ni nombra cartas en voz alta: la gente ya la ve (19/12 07:04)
        if not e.get("piensa"):
            regla(not cartas_dichas(tx) and "ancho" not in low, ("no se anuncia la carta", e["mano"], tx))
        # los tantos y el retruco sin signos de exclamación; el recanto del truco natural, sin anunciarlo
        if e.get("canto") and ("ENVIDO" in e["canto"] or "RETRUCO" in e["canto"]):
            regla("¡" not in tx and "!" not in tx, ("tantos sin ¡!", e["mano"], tx))
        regla(not any(f in low for f in FORZADO), ("recanto forzado", e["mano"], tx))
        if m is None:
            continue
        # señas: nadie sabe las cartas de su compañero; un pensamiento que nombra una carta del compañero que todavía
        # no se jugó tiene que venir de una seña que se vio (19/12 07:02)
        if e.get("piensa"):
            socio = next(x for x in J if EQUIPO[x] == EQUIPO[q] and x != q)
            ev_hasta = m["eventos"][:e.get("ev", len(m["eventos"])) + 1]
            vistas = {x["carta"] for x in ev_hasta if x["tipo"] == "tirar"}
            ajenas = (cartas_dichas(tx) & set(m["cartas"][socio])) - vistas
            nom = {"claude": "claude", "gpt": "gpt", "gemini": "gemini", "grok": "grok"}[socio]
            dice_mano = re.search(nom + r"\b[^.]{0,12}\b(tiene|guarda|tenía|el|un|una)\b[^.]{0,10}\b(ancho|as|dos|tres|siete|"
                                  r"cuatro|cinco|seis|sota|caballo|rey|figura)", low)
            regla((not ajenas and not dice_mano) or SENA_RE.search(tx), ("sabe cartas del compañero sin seña", e["mano"], tx))
    # estrategia (10:20 de la sexta): con 30 o más en la pareja no se canta truco antes que los puntos
    for m in P["manos"]:
        env_canto = False
        for e in m["eventos"]:
            if e["tipo"] == "canto" and "ENVIDO" in e["canto"]:
                env_canto = True
            if e["tipo"] == "tirar" and e["baza"] > 1:
                break
            if e["tipo"] == "canto" and e["canto"] == "TRUCO" and not env_canto:
                eq = EQUIPO[e["quien"]]
                pareja = max(m["envido"][x] for x in J if EQUIPO[x] == eq)
                regla(pareja < 30, ("con 30 o más primero los puntos", m["n"], e["quien"], pareja))
    # pensamientos que reflejan lo que tiene (11:20 de la sexta): el que acepta un envido con 28 o más lo piensa con
    # su número, no como si no tuviera nada
    for i, e in enumerate(EV):
        if e.get("respuesta") == "quiero" and e.get("mano") in MANOS_N:
            m = MANOS_N[e["mano"]]
            prev = [x for x in m["eventos"][:e["ev"]] if x["tipo"] == "canto"]
            if prev and "ENVIDO" in prev[-1]["canto"] and m["envido"][e["quien"]] >= 28:
                pens = [x for x in EV[max(0, i - 3):i] if x.get("piensa") and x["quien"] == e["quien"]]
                num = UNI[m["envido"][e["quien"]]]
                regla(not pens or any(num in x["texto"].lower() for x in pens),
                  ("el pensamiento no refleja su tanto", e["mano"], e["quien"], [x["texto"] for x in pens]))
    if FALLAS:
        from collections import Counter
        print("REGLAS 19/12:", len(FALLAS), "fallas", dict(Counter(f[0] for f in FALLAS)))
        for f in FALLAS:
            print("  ", f)
        sys.exit(1)

CARPETA = os.path.join(REPO, "demo", "truco", os.environ.get("CARPETA_VOCES", "prueba6_partido"))
LINEAS = []
for e in EV:
    if e["tipo"] in ("linea", "narra"):
        e["i"] = len(LINEAS)
        LINEAS.append(dict(i=e["i"], quien=e["quien"], texto=e["texto"]))
# Si ya hay voces hechas, cada línea usa una toma que dice exactamente lo mismo (mismo personaje, mismo texto).
# Las que no tienen toma quedan en FALTAN (números nuevos) y son las únicas que hay que generar.
_viejas = os.path.join(CARPETA, "lineas_todas.json")
if not os.path.exists(_viejas):
    _viejas = os.path.join(CARPETA, "lineas.json")
FALTAN = []
if os.path.exists(_viejas):
    V = json.load(open(_viejas))
    tomas = {}
    for v in V:
        if os.path.exists(os.path.join(CARPETA, "voces", f"{v['i']:02d}.wav")):
            tomas.setdefault((v["quien"], v["texto"]), v["i"])
    sig = max([v["i"] for v in V] + [0]) + 1
    mapa = {}
    for l in LINEAS:
        k = (l["quien"], l["texto"])
        if k not in tomas:
            tomas[k] = sig
            FALTAN.append(dict(i=sig, quien=l["quien"], texto=l["texto"]))
            sig += 1
        mapa[l["i"]] = tomas[k]
    for e in EV:
        if "i" in e:
            e["i"] = mapa[e["i"]]
    TODAS = V + FALTAN
    LINEAS = None       # las voces viejas siguen sirviendo: solo faltan las de FALTAN

if __name__ == "__main__":
    if LINEAS is None:
        print(len(EV), "eventos;", len(FALTAN), "líneas sin toma")
        for l in FALTAN:
            print("  FALTA", l)
        json.dump(FALTAN, open(os.path.join(CARPETA, "faltan.json"), "w"), ensure_ascii=False, indent=1)
    else:
        os.makedirs(CARPETA, exist_ok=True)
        json.dump(LINEAS, open(os.path.join(CARPETA, "lineas.json"), "w"), ensure_ascii=False, indent=1)
        from collections import Counter
        print(len(EV), "eventos,", len(LINEAS), "líneas", Counter(l["quien"] for l in LINEAS))
        print(sum(len(l["texto"]) for l in LINEAS), "caracteres")
