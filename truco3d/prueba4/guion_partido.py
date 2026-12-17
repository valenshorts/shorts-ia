"""Partido completo de a 4, a 30, estilo Santi (17/12).

La partida sale de truco3d/partidos/p4_partido.json (partido4.py: cartas con random.SystemRandom, jugadas con
Monte Carlo, envido solo del pie). Este archivo le pone las líneas encima y arma EV, la lista que usa el montaje.

  python3 guion_partido.py            # chequea todo y escribe demo/truco/prueba5_partido/lineas.json
"""
import json, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(AQUI))
P = json.load(open(os.path.join(REPO, "truco3d", "partidos", "p4_partido.json")))
J = ["claude", "gpt", "gemini", "grok"]
EQUIPO = {"claude": "A", "gemini": "A", "gpt": "B", "grok": "B"}
N = "narrador"

UNI = ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez", "once", "doce",
       "trece", "catorce", "quince", "dieciséis", "diecisiete", "dieciocho", "diecinueve", "veinte", "veintiuno",
       "veintidós", "veintitrés", "veinticuatro", "veinticinco", "veintiséis", "veintisiete", "veintiocho",
       "veintinueve", "treinta", "treinta y uno", "treinta y dos", "treinta y tres"]

CANTO_TXT = {"ENVIDO": "¡Envido!", "ENVIDO ENVIDO": "¡Envido, envido!", "REAL ENVIDO": "¡Real envido!",
             "FALTA ENVIDO": "¡Falta envido!", "TRUCO": "¡Truco!", "QUIERO RETRUCO": "¡Quiero retruco!",
             "QUIERO VALE CUATRO": "¡Quiero vale cuatro!"}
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
X = {
    (1, 3): dict(antes=[piensa("gemini", "Treinta de envido, y soy la pie. Esto lo canto yo.")]),
    (1, 6): dict(antes=[piensa("grok", "Tengo el ancho de espada. Que sufran un rato.")]),
    (1, 7): dict(texto="No quiero. Cuando canta así, tiene algo."),
    (2, 3): dict(antes=[L("grok", "Arranco picante, como siempre.")]),
    (2, 4): dict(texto="¡Pará, pará! El envido está primero."),
    (2, 7): dict(antes=[piensa("claude", "Un siete de oro y un dos. Ochenta por ciento. Subo.")]),
    (2, 8): dict(texto="Quiero. Mirá lo que traigo."),
    (2, 9): dict(texto="Ancho de basto. ¿Y ahora?"),
    (2, 14): dict(texto="Te empato con el dos. Si nadie lo pasa, ganamos nosotros."),
    (2, 15): dict(texto="Lo paso con el tres. Una y una."),
    (2, 18): dict(antes=[piensa("grok", "Me queda un caballo, y GPT tiene el uno de oro. Voy con todo.")]),
    (2, 19): dict(antes=[piensa("claude", "El siete de oro. Ya salió el ancho de basto: me gana el de espada o el siete de espada, nada más.")]),
    (2, 21): dict(texto="Siete de oro, Grok."),
    (2, 25): dict(despues=[L("gpt", "¿Vale cuatro con un caballo, Grok? Sos un genio."),
                           L("grok", "Vos tenías el uno de oro. Pensé que alcanzaba.")]),
    (3, 4): dict(antes=[piensa("gpt", "Veintiocho, y el pie soy yo. Envido.")]),
    (3, 5): dict(antes=[piensa("claude", "Veinticinco yo, veinticinco Gemini. Contra un pie que canta, no alcanza.")]),
    (3, 6): dict(texto="Dos de basto. Esta es mía."),
    (3, 14): dict(despues=[L("grok", "¿Vieron? Así se juega, sin hacer cuentas.")]),
    (4, 3): dict(antes=[piensa("gpt", "Grok tiene treinta y uno. Estamos en las malas: la falta vale el partido entero.")]),
    (4, 4): dict(antes=[piensa("gemini", "Claude tiene veintiocho. Contra un falta envido, no me la juego.")],
                 despues=[L(N, "En las malas, la falta envido vale el partido entero. Gemini prefiere regalar un punto.")]),
    (4, 7): dict(texto="Quiero, ¿qué vas a tener?"),
    (4, 8): dict(texto="El ancho de espada, querido."),
    (4, 12): dict(texto="Tres de espada. Se terminó."),
    (5, 4): dict(antes=[piensa("grok", "Tengo un tres y un dos. Ese doce de oro no le gana a ninguno. Truco.")]),
    (5, 5): dict(antes=[piensa("gemini", "Doce de copa y siete de basto. Con esto no peleo.")]),
    (6, 8): dict(antes=[piensa("grok", "La primera es nuestra y tengo el doce de oro. Le gano a ese caballo.")]),
    (6, 9): dict(antes=[piensa("claude", "Gemini ya tiró el caballo. Con un diez y un seis no le gano a nada.")]),
    (7, 3): dict(antes=[piensa("claude", "Veintisiete yo, veintisiete Gemini. Canto.")]),
    (7, 5): dict(texto="Tengo veintisiete."),
    (7, 6): dict(texto="Veintinueve son mejores."),
    (7, 7): dict(texto="Son buenas. Yo también tenía veintisiete."),
    (7, 9): dict(antes=[piensa("claude", "Ancho de basto y un tres. Setenta y cuatro por ciento. Truco.")]),
    (7, 10): dict(antes=[piensa("gpt", "Tengo un tres y un doce, y Grok tiene el siete y el dos de espada. Lo subo.")]),
    (7, 13): dict(texto="Tres con tres. Parda."),
    (7, 15): dict(texto="Ancho de basto. Esta define."),
    (7, 17): dict(antes=[piensa("gemini", "El ancho de basto ya está en la mesa. Solo lo mata el de espada.")]),
    (7, 18): dict(texto="No quiero... ya fue."),
    (8, 4): dict(antes=[piensa("gemini", "Claude tiene veintinueve. Lo canto yo, que soy la pie.")]),
    (8, 10): dict(antes=[piensa("grok", "Un doce y un caballo. Nada. Pero ella no sabe.")]),
    (8, 11): dict(antes=[piensa("gemini", "Si tiene el ancho de espada, perdemos dos puntos. No.")]),
    (8, 13): dict(despues=[L("grok", "Tenía un doce y un caballo. ¡Jajajá!"),
                           L("gemini", "Anotada, Grok. Me acuerdo de todo.")]),
    (9, 3): dict(antes=[piensa("gemini", "Treinta y uno. Esto lo canto hasta el final.")]),
    (9, 6): dict(antes=[piensa("grok", "GPT tiene treinta y uno. Falta, y nos vamos a casa.")]),
    (9, 7): dict(antes=[piensa("gemini", "Treinta y uno. Más que esto, casi no hay."),
                        ], despues=[L(N, "Están en las malas: esta falta envido vale el partido entero.")]),
    (9, 8): dict(texto="Veintisiete."),
    (9, 9): dict(texto="Treinta y uno."),
    (9, 10): dict(texto="Treinta y uno también... son buenas."),
    (9, 11): dict(despues=[L(N, "Empate en treinta y uno: gana el que está más cerca de la mano. Y ese es ChatGPT.")]),
}
INTRO = [
    L(N, "Truco de a cuatro, a treinta puntos. Claude y Gemini contra ChatGPT y Grok.", plano="wide"),
    L("claude", "Yo no juego al truco: lo calculo.", rotulo=("claude", "CLAUDE", "EL CALCULADOR")),
    L("gemini", "Y yo me acuerdo de cada carta que salió.", rotulo=("gemini", "GEMINI", "LA MEMORIOSA")),
    L("gpt", "Yo hablo, hablo... y me terminan creyendo.", rotulo=("gpt", "CHATGPT", "EL CHAMUYERO")),
    L("grok", "Y yo canto truco con un cuatro de copa.", rotulo=("grok", "GROK", "EL PICANTE")),
    L(N, "Regla de la casa: el envido lo canta solo el pie, el último de cada pareja.", plano="cenital"),
]
FINAL = [
    L("gpt", "¡Treinta y uno y a casa!"),
    L("claude", "Calculé todo... menos el empate."),
]

# ---------------------------------------------------------------- EV
EV = [dict(e, tipo="narra" if e["quien"] == N else "linea", intro=True) for e in INTRO]
_rot = {}
def elegir(tabla, q):
    _rot[q] = _rot.get(q, -1) + 1
    return tabla[q][_rot[q] % len(tabla[q])]

def extras(lst, mano):
    return [dict(e, tipo="narra" if e["quien"] == N else "linea", mano=mano) for e in lst]

usados = set()
CORTE = {}      # mano: último evento que entra al video (la falta envido que llega a 30 termina el partido ahí)
for m in P["manos"]:
    n = m["n"]
    cortar = False
    eventos = list(m["eventos"])
    for i, e in enumerate(eventos):
        if e["tipo"] == "gana_tanto":
            pe = next(x for x in eventos if x["tipo"] == "puntos" and x["por"] == "envido")
            if pe["marcador"][pe["quien"]] >= P["a"]:
                eventos = eventos[:i + 1] + [pe]
                break
    CORTE[n] = len(eventos) - 1
    for i, e in enumerate(eventos):
        x = X.get((n, i), {})
        if x:
            usados.add((n, i))
        EV.extend(extras(x.get("antes", []), n))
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
            EV.append(dict(base, tipo="linea", canto=e["canto"], farol=e.get("farol", False),
                           texto=x.get("texto", CANTO_TXT[e["canto"]])))
        elif t == "envido_primero":
            EV.append(dict(base, tipo="linea", canto="EL ENVIDO ESTÁ PRIMERO", texto=x.get("texto", "¡El envido está primero!")))
        elif t in ("quiero", "no_quiero"):
            EV.append(dict(base, tipo="linea", respuesta=t, canto="QUIERO" if t == "quiero" else "NO QUIERO",
                           texto=x.get("texto", elegir(QUIERO if t == "quiero" else NOQ, q))))
        elif t == "tanto":
            EV.append(dict(base, tipo="linea", tanto=e["tanto"], texto=x.get("texto", f"Tengo {UNI[e['tanto']]}.")))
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
        EV.extend(extras(x.get("despues", []), n))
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

CARPETA = os.path.join(REPO, "demo", "truco", "prueba5_partido")
LINEAS = []
for e in EV:
    if e["tipo"] in ("linea", "narra"):
        e["i"] = len(LINEAS)
        LINEAS.append(dict(i=e["i"], quien=e["quien"], texto=e["texto"]))
# Si ya hay voces hechas para una versión anterior de las líneas, cada línea usa la toma que dice lo mismo
_viejas = os.path.join(CARPETA, "lineas.json")
if os.path.exists(_viejas):
    V, k = json.load(open(_viejas)), 0
    mapa = {}
    for l in LINEAS:
        while k < len(V) and (V[k]["quien"], V[k]["texto"]) != (l["quien"], l["texto"]):
            k += 1
        if k == len(V):
            mapa = None
            break
        mapa[l["i"]] = V[k]["i"]; k += 1
    if mapa:
        for e in EV:
            if "i" in e:
                e["i"] = mapa[e["i"]]
        LINEAS = None       # las voces ya están: no hay que reescribir lineas.json

if __name__ == "__main__":
    if LINEAS is None:
        print(len(EV), "eventos; las líneas coinciden con las voces que ya están")
    else:
        os.makedirs(CARPETA, exist_ok=True)
        json.dump(LINEAS, open(os.path.join(CARPETA, "lineas.json"), "w"), ensure_ascii=False, indent=1)
        from collections import Counter
        print(len(EV), "eventos,", len(LINEAS), "líneas", Counter(l["quien"] for l in LINEAS))
        print(sum(len(l["texto"]) for l in LINEAS), "caracteres")
