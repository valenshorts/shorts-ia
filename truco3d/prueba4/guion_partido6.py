"""Partido de a 6 (3 contra 3, con pica pica y señas), a 30: le pone las líneas encima a la simulación y arma EV.

La partida sale de truco3d/partidos/$PARTIDO (a6_partido.json; partido6.py). Las líneas propias vienen de $GUION
(lineas_a6.py). Chequea todas las reglas de la checklist (truco/reglas/Checklist videos de truco (19-12).md) más lo
nuevo de a 6:
- SEÑAS (19/12): nadie sabe las cartas de sus compañeros. Un pensamiento solo puede nombrar cartas propias, cartas
  ya jugadas o cartas que el que piensa conoce por una seña que vio (de un compañero, o de un rival si la espió).
  Si un pensamiento dice que alguien hizo un gesto ("frunció la nariz", "levantó las cejas"...), ese gesto tuvo que
  pasar y el que piensa lo tuvo que ver.
- Pica pica: en el mano a mano juegan dos; nadie más habla de la mano (los otros pueden comentar después).

  REVISAR=1 GUION=lineas_a6 PARTIDO=a6_partido.json CARPETA_VOCES=a6_partido python3 guion_partido6.py
"""
import json, os, re, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(AQUI))
PARTIDO = os.environ.get("PARTIDO", "a6_partido.json")
P = json.load(open(os.path.join(REPO, "truco3d", "partidos", PARTIDO)))
sys.path.insert(0, AQUI)
import partido6 as P6
J = P6.J
EQUIPO = P6.EQ
N = "narrador"

UNI = ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez", "once", "doce",
       "trece", "catorce", "quince", "dieciséis", "diecisiete", "dieciocho", "diecinueve", "veinte", "veintiuno",
       "veintidós", "veintitrés", "veinticuatro", "veinticinco", "veintiséis", "veintisiete", "veintiocho",
       "veintinueve", "treinta", "treinta y uno", "treinta y dos", "treinta y tres"]

# 19/12: los tantos (envido, real, falta) y el retruco se cantan sin ¡!, en tono normal; el truco puede ir con ¡!
CANTO_TXT = {"ENVIDO": "Envido.", "ENVIDO ENVIDO": "¿Envido dijiste? Envido.", "REAL ENVIDO": "Real envido.",
             "FALTA ENVIDO": "Falta envido.", "TRUCO": "¡Truco!", "QUIERO RETRUCO": "Quiero retruco.",
             "QUIERO VALE CUATRO": "¡Quiero vale cuatro!", "ENVIDO Y TRUCO": "Envido y truco."}
RECANTO = ["Y el truco, ¿van a querer?", "Y el truco, ¿lo quieren?", "¿Y el truco? ¿Van a querer?"]
FORZADO = ("lo importante", "ahora lo otro", "con lo otro", "con la otra", "de nuevo", "sigamos con", "pasaron los puntos")
DOBLE_TXT = {(True, True): "Quiero.", (False, False): "No quiero.",
             (False, True): "Paso el primero, quiero el segundo.", (True, False): "Paso el segundo, quiero el primero."}
QUIERO = {"claude": ["Quiero.", "Quiero, vamos."], "gemini": ["Quiero.", "Quiero, dale."],
          "gpt": ["Quiero.", "Quiero, ¿qué vas a tener?"], "deepseek": ["Quiero.", "Quiero. Vamos a ver."],
          "qwen": ["Quiero.", "Quiero."], "mistral": ["Quiero.", "Quiero, voilà."]}
# 22/12 (Valentín): siempre se les pregunta a los compañeros por los tantos; contestan en clave
PREG_TANTOS = {"claude": ["¿Cómo andan de tantos?", "¿Tienen tantos, muchachos?"],
               "gpt": ["¿Tantos? ¿Alguno?", "¿Cómo vienen de tantos?"],
               "gemini": ["¿Tienen tantos?", "¿Cómo andan de tantos, chicos?"],
               "deepseek": ["¿Tantos?", "¿Hay tantos?"], "qwen": ["¿Tantos?", "¿Tienen tantos?"],
               "mistral": ["¿Tantos, muchachos?", "¿Hay tantos o no hay?"]}
RESP_TANTOS = {"anio_nuevo": ["Tengo Año Nuevo.", "Año Nuevo, tranquilo."], "navidad": ["Tengo Navidad.", "Navidad."],
               "algo": ["Algo tengo.", "Tengo algo, eh."], "nada": ["No tengo nada.", "Tengo poco.", "Nada."]}
PREG_CANTO = ["¿Lo canto entonces?", "¿Los canto, entonces?", "¿Entonces los canto?"]
RESP_CANTO = {True: ["Dale, cantá.", "Sí, metele."], False: ["No, dejá, es poco.", "No, guardala."]}
TAMPOCO = ["Tampoco... quiero.", "Y tampoco... quiero."]      # 25/12: parece que se va, pero dijo "quiero"
PREG_MAZO = {1: ["¿Tenés para darle a eso?", "¿Le podés dar a eso?"], 2: ["¿Alguno tiene para darle a eso?"]}
RESP_MAZO = {True: ["Sí, dejá.", "Tengo, tranquilo."], False: ["No, nada.", "No tengo nada."]}
AL_MAZO = ["Me voy al mazo.", "Al mazo.", "Nos vamos al mazo."]
NOQ = {"claude": ["No quiero."], "gemini": ["No quiero.", "No quiero, gracias."],
       "gpt": ["No quiero.", "No quiero... ya fue."], "deepseek": ["No quiero.", "No quiero, no me cierra."],
       "qwen": ["No quiero."], "mistral": ["No quiero.", "No quiero, andá."]}

sys.path.insert(0, AQUI)
_g = __import__(os.environ.get("GUION", "lineas_a6"))
X, INTRO, FINAL = _g.X, _g.INTRO, _g.FINAL
CANTO_OK = getattr(_g, "CANTO_OK", set())

# ---------------------------------------------------------------- EV
EV = [dict(e, tipo="narra" if e["quien"] == N else "linea", intro=True) for e in INTRO]
_rot = {}
def elegir(tabla, q):
    _rot[q] = _rot.get(q, -1) + 1
    return tabla[q][_rot[q] % len(tabla[q])]

EXTRA = ("cara", "hacia", "oye", "camara", "fest")       # 23/12: cómo se filma cada línea (montaje6.py)

def extras(lst, mano, ev=None):
    # las reacciones (tipo "reac": la cara de otro, sin hablar) y los festejos vienen con su tipo puesto
    return [dict(e, tipo=e.get("tipo") or ("narra" if e["quien"] == N else "linea"), mano=mano, **({} if ev is None else {"ev": ev}))
            for e in lst]

usados = set()
anulado_usados = []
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
    anulado = set()
    junta_quiero = None
    for i, e in enumerate(eventos):
        x = X.get((n, i), {})
        if x:
            usados.add((n, i))
        EV.extend(extras(x.get("antes", []), n, i))
        q, t = e["quien"], e["tipo"]
        base = dict(mano=n, ev=i, quien=q, **{k_: x[k_] for k_ in EXTRA if k_ in x})
        if t == "reparte":
            EV.append(dict(base, tipo="reparto", reparte=q, es_mano=e["mano"], pies=m["pies"], cartas=m["cartas"],
                           act=m["act"], duelo=m["duelo"], vuelta=m["vuelta"]))
        elif t == "sena":
            # 22/12 (Valentín): en el video solo se ve la seña que ve un rival (y las de mentira)
            if e["vio"] or e.get("mentira"):
                EV.append(dict(base, tipo="sena", gesto=e["gesto"], carta=e["carta"], a=e["a"], vio=e["vio"],
                               mentira=e.get("mentira", False), descubre=e.get("descubre", []), mostrar=True))
        elif t == "pregunta_tantos":
            EV.append(dict(base, tipo="linea", pregunta="tantos", para=e["a"],
                           texto=x.get("texto", elegir(PREG_TANTOS, q))))
        elif t == "responde_tantos":
            EV.append(dict(base, tipo="linea", responde="tantos", codigo=e["codigo"],
                           texto=x.get("texto", elegir({q: RESP_TANTOS[e["codigo"]]}, q))))
        elif t == "pregunta_canto":      # 25/12 (9:45 del a6e): el compañero dijo "tengo algo"
            EV.append(dict(base, tipo="linea", pregunta="canto", para=[e["a"]], texto=x.get("texto", PREG_CANTO[n % len(PREG_CANTO)])))
        elif t == "responde_canto":
            EV.append(dict(base, tipo="linea", responde="canto", si=e["si"], texto=x.get("texto", RESP_CANTO[e["si"]][n % 2])))
        elif t == "calla_tanto":         # va a la pesca callado: no dice nada (se explica con un pensamiento en las líneas)
            continue
        elif t == "pregunta_mazo":
            EV.append(dict(base, tipo="linea", pregunta="mazo", para=e["a"],
                           texto=x.get("texto", PREG_MAZO[min(2, len(e["a"]))][n % len(PREG_MAZO[min(2, len(e["a"]))])])))
        elif t == "responde_mazo":
            EV.append(dict(base, tipo="linea", responde="mazo", si=e["si"],
                           texto=x.get("texto", elegir({q: RESP_MAZO[e["si"]]}, q))))
        elif t == "al_mazo":
            EV.append(dict(base, tipo="linea", al_mazo=e["con"], texto=x.get("texto", AL_MAZO[n % len(AL_MAZO)])))
        elif t == "tirar":
            d = dict(base, tipo="linea" if "texto" in x else "tira", tira=e["carta"], baza=e["baza"])
            if "texto" in x:
                d["texto"] = x["texto"]
            EV.append(d)
        elif t == "canto":
            prim = i and eventos[i - 1]["tipo"] == "envido_primero"
            txt = x.get("texto") or ("Pará, el envido está primero." if prim and e["canto"] == "ENVIDO"
                                     else (f"Pará. {e['canto'].capitalize()}." if prim else CANTO_TXT[e["canto"]]))
            if e["canto"] == "TRUCO" and q in anulado and "texto" not in x:
                txt = RECANTO[len(anulado_usados) % len(RECANTO)]
                anulado_usados.append(n)
            EV.append(dict(base, tipo="linea", canto=e["canto"], farol=e.get("farol", False), marca=e.get("marca"),
                           texto=txt))
        elif t == "envido_primero":
            sig = eventos[i + 1]
            assert sig["tipo"] == "canto" and sig["quien"] == q and "ENVIDO" in sig["canto"], (n, i)
        elif t == "respuesta_doble":
            EV.append(dict(base, tipo="linea", respuesta="doble", envido=e["envido"], truco=e["truco"],
                           canto="QUIERO" if e["truco"] else "NO QUIERO",
                           texto=x.get("texto", DOBLE_TXT[(e["envido"], e["truco"])])))
        elif t == "muestra":
            EV.append(dict(base, tipo="linea", muestra=e["cartas"], tanto=e["tanto"],
                           texto=x.get("texto", f"{UNI[e['tanto']].capitalize()} en mesa.")))
        elif t in ("quiero", "no_quiero"):
            sig = eventos[i + 1] if i + 1 < len(eventos) else {}
            if t == "quiero" and sig.get("tipo") == "tanto" and sig.get("quien") == q and "texto" not in x:
                # 22/12 (Valentín): el que quiere el envido y es el primero en cantar los tantos, en una sola toma
                junta_quiero = q
                continue
            EV.append(dict(base, tipo="linea", respuesta=t, canto="QUIERO" if t == "quiero" else "NO QUIERO",
                           texto=x.get("texto", TAMPOCO[n % 2] if e.get("viveza") == "tampoco" else elegir(QUIERO if t == "quiero" else NOQ, q))))
        elif t == "tanto":
            if junta_quiero == q:
                junta_quiero = None
                EV.append(dict(base, tipo="linea", tanto=e["tanto"], respuesta="quiero", canto="QUIERO",
                               texto=x.get("texto", f"Quiero, {UNI[e['tanto']]}.")))
            else:
                EV.append(dict(base, tipo="linea", tanto=e["tanto"], texto=x.get("texto", f"Tengo {UNI[e['tanto']]}.")))
        elif t == "son_mejores":
            EV.append(dict(base, tipo="linea", tanto=e["tanto"],
                           texto=x.get("texto", f"{UNI[e['tanto']].capitalize()} son mejores.")))
        elif t == "paso":
            EV.append(dict(base, tipo="linea", paso=e["tanto"], texto=x.get("texto", "Paso.")))
        elif t == "truco_anulado":
            anulado.add(q)
        elif t == "son_buenas":
            EV.append(dict(base, tipo="linea", son_buenas=e["tanto"], texto=x.get("texto", "Son buenas.")))
        elif t == "gana_tanto":
            EV.append(dict(base, tipo="tanto_gana", tanto=e["tanto"]))
        elif t == "baza":
            EV.append(dict(base, tipo="baza", n=e["n"], gana=e["gana"], jugador=e["jugador"]))
        elif t == "puntos":
            EV.append(dict(base, tipo="puntos", eq=q, suma=e["suma"], por=e["por"], marcador=e["marcador"],
                           querido=e.get("querido"), cadena=e.get("cadena"), motivo=e.get("motivo")))
            if max(e["marcador"].values()) >= P["a"]:
                cortar = True
        EV.extend(extras(x.get("despues", []), n, i))
        if cortar:
            break
EV.extend(dict(e, tipo=e.get("tipo", "linea"), final=True) for e in FINAL)
EV.append(dict(tipo="cierre", ganador=P["ganador"], marcador=P["final"]))
assert usados == set(X), set(X) - usados

# ---------------------------------------------------------------- chequeos contra la simulación
for m in P["manos"]:
    act = m["act"]
    ciclo = [p for p in J if p in act]
    tir = [(e["quien"], e["carta"]) for e in m["eventos"] if e["tipo"] == "tirar"]
    for q, c in tir:
        assert c in m["cartas"][q] and q in act
    assert len({c for _, c in tir}) == len(tir)
    for q in J:
        assert P6.envido(m["cartas"][q]) == m["envido"][q], (m["n"], q)
    for e in m["eventos"]:
        if e["tipo"] == "canto" and "ENVIDO" in e["canto"]:
            assert m["pies"][EQUIPO[e["quien"]]] == e["quien"], (m["n"], e)      # solo el pie
        if e["tipo"] not in ("reparte", "baza", "puntos", "gana_tanto"):
            assert e["quien"] in act, (m["n"], e)
    sale, k = m["mano"], 0
    bazas = [e for e in m["eventos"] if e["tipo"] == "baza"]
    nact = len(ciclo)
    for b in range(len(bazas)):
        t = tir[k:k + nact]
        i0 = ciclo.index(sale)
        assert [q for q, _ in t] == [ciclo[(i0 + j) % nact] for j in range(len(t))], (m["n"], b, t)
        eq, sale = P6.ganador_baza(t)
        assert (eq or "parda") == bazas[b]["gana"], (m["n"], b)
        k += nact
    # señas solo en la redonda; los que la reciben son los compañeros
    for e in m["eventos"]:
        if e["tipo"] == "sena":
            assert m["tipo"] == "redonda", (m["n"], "seña en la pica pica")
            assert e.get("mentira") or set(e["a"]) == set(P6.SOCIOS[e["quien"]]), (m["n"], e)
            if e.get("mentira"):
                assert e["carta"] not in m["cartas"][e["quien"]] and e["vio"] and not e["a"], (m["n"], e)
            elif e["carta"]:
                assert e["carta"] in m["cartas"][e["quien"]] and P6.sena_de(e["carta"]) == e["gesto"]
            else:
                assert e["gesto"] == "nariz" and m["envido"][e["quien"]] >= 27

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
            assert e["tanto"] <= best, (m["n"], i)
        elif t == "son_buenas":
            assert best is not None and e["tanto"] <= best, (m["n"], i)
        elif t == "truco_anulado":
            assert any(x["tipo"] == "envido_primero" for x in ev[:i]), (m["n"], i)
    for eq in "AB":
        socios = [q for q in m["act"] if EQUIPO[q] == eq]
        if max(m["envido"][q] for q in socios) >= 28:
            assert any(x["tipo"] == "canto" and "ENVIDO" in x["canto"] for x in ev), (m["n"], eq)
    mk = [x["marcador"] for x in ev if x["tipo"] == "puntos"]
    if mk:
        assert mk[-1] == m["marcador"], m["n"]
    if any(x["tipo"] == "gana_tanto" for x in ev):
        assert any(x["tipo"] == "son_buenas" for x in ev), (m["n"], "falta son buenas")
        assert any(x["tipo"] == "muestra" for x in ev), (m["n"], "falta mostrar")

_pts = {"A": 0, "B": 0}
_TRUCOS = ("TRUCO", "QUIERO RETRUCO", "QUIERO VALE CUATRO", "ENVIDO Y TRUCO")
for m in P["manos"]:
    ev, a = m["eventos"], P["a"]
    envsum = next(((x["quien"], x["suma"]) for x in ev if x["tipo"] == "puntos" and x["por"] == "envido"), None)
    # 24/12 (Valentín): en el pica pica la falta querida vale 6 solo si al que va ganando le faltan más de 6 puntos; si
    # no, es la falta de siempre: lo que le falta al que va ganando (con el rival en 29 vale 1)
    if m.get("duelo"):
        for x in ev:
            if x["tipo"] == "puntos" and x["por"] == "envido" and x.get("querido") and "falta envido" in x.get("cadena", []):
                _vf = P6.falta_de(_pts, a, True)
                assert _vf == min(6, a - max(_pts.values())) and x["suma"] == _vf, (m["n"], "falta del pica pica mal contada", x["suma"], _vf)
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
            if b[eq] >= a - 1:
                assert e["canto"] == "FALTA ENVIDO", (m["n"], i, "a 1 punto solo se canta la falta", e)
            if e["canto"] == "FALTA ENVIDO":
                _fv = P6.falta_de(_pts, a, bool(m.get("duelo")))
                assert not (_pts[eq] < max(_pts.values()) and _fv <= 3), (m["n"], i, "falta inútil")
            ult = e
        elif t == "quiero" and ult and ult["canto"] in _TRUCOS[:2]:
            eq = EQUIPO[e["quien"]]
            otro = "B" if eq == "A" else "A"
            assert not (b[otro] >= a - 1 and b[eq] < a - 1), (m["n"], i, "tenía que subir")
        elif t in ("tanto", "son_mejores", "paso"):
            assert nsb == 0, (m["n"], i, "nadie habla después de son buenas")
            hablaron.add(e["quien"])
        elif t == "son_buenas":
            nsb += 1
            hablaron.add(e["quien"])
            socios = [q for q in m["act"] if EQUIPO[q] == EQUIPO[e["quien"]] and q != e["quien"]]
            mejor = max(x["tanto"] for x in ev[:i] if x["tipo"] in ("tanto", "son_mejores"))
            for s_ in socios:
                assert s_ in hablaron or m["envido"][s_] <= mejor, (m["n"], i, "el compañero tenía más")
    # 24/12 (Valentín): después de "33 son mejores" nadie dice "paso": el rival que sigue dice "son buenas" y listo
    for i, e in enumerate(ev):
        if e["tipo"] in ("tanto", "son_mejores") and e["tanto"] == 33:
            sig_ = next((x for x in ev[i + 1:] if x["tipo"] in ("tanto", "son_mejores", "paso", "son_buenas")), None)
            assert sig_ is None or sig_["tipo"] == "son_buenas", (m["n"], i, "después de 33 van directo a son buenas", sig_)
    assert nsb <= 1, (m["n"], "un solo son buenas")
    _pts = dict(m["marcador"])

# ---------------------------------------------------------------- reglas de las líneas (18/12 y 19/12)
CANTOS_RE = re.compile(r"\b(truco|retruco|envido|vale cuatro|quiero|quiere|quer[ée]s)\b", re.I)
NUM_RE = re.compile(r"\b(veinti\w*|treinta\w*|\d+)\b", re.I)
PALO = {"oro": "o", "copa": "c", "basto": "b", "espada": "e"}
NUMW = {"ancho": 1, "uno": 1, "as": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7,
        "diez": 10, "sota": 10, "once": 11, "caballo": 11, "doce": 12, "rey": 12}
CARTA_RE = re.compile(r"\b(ancho|uno|as|dos|tres|cuatro|cinco|seis|siete|diez|sota|once|caballo|doce|rey|\d+)\s+de\s+"
                      r"(oro|copa|basto|espada)s?\b", re.I)
NOMBRE = {"claude": r"claude", "gpt": r"(gpt|chatgpt)", "gemini": r"gemini", "deepseek": r"deepseek",
          "qwen": r"qwen", "mistral": r"mistral"}
GESTO_RE = {"nariz": r"(frunc\w*|nariz)", "cejas": r"(ceja\w*)", "guino": r"(guiñ\w*)",
            "boca_der": r"(boca\b[^.]{0,30}derecha)", "boca_izq": r"(boca\b[^.]{0,30}izquierda)",
            "labio": r"(labio|mordi\w*|muerd\w*)", "trompita": r"(trompita|besito)"}
# lo que quiere decir cada seña (lo que puede saber el que la vio)
SENA_CARTAS = {"cejas": {"1e"}, "guino": {"1b"}, "boca_der": {"7e"}, "boca_izq": {"7o"},
               "labio": {"3o", "3c", "3e", "3b"}, "trompita": {"2o", "2c", "2e", "2b"}}

def cartas_dichas(tx):
    out = set()
    for nm, pl in CARTA_RE.findall(tx):
        nm = nm.lower()
        v = int(nm) if nm.isdigit() else NUMW[nm]
        out.add(f"{v}{PALO[pl.lower()]}")
    return out

FALLAS = []
def regla(ok, info):
    if ok:
        return
    if os.environ.get("REVISAR"):
        FALLAS.append(info)
    else:
        raise AssertionError(info)

for k, x in X.items():
    for l in x.get("antes", []) + x.get("despues", []):
        if "texto" not in l:
            continue
        tx = l["texto"].lower()
        regla("me callo" not in tx, ("me callo", k))
        # 24/12 (Valentín): "Fe." solo sonaba "F-E", y "sopla" sin tilde no es rioplatense
        regla(len(re.findall(r"[a-záéíóúñü]+", tx)) > 1 or len(re.sub(r"[^a-záéíóúñü]", "", tx)) >= 4 or tx.strip(" .¡!¿?") in ("sí", "no", "eh", "uh", "ja", "va", "uf", "mmm", "epa", "ojo"),
              ("palabra suelta muy corta: la voz la deletrea", k, l["texto"]))
        regla(not re.search(r"(^|[.!¡¿,:] ?)(sopla|mira|canta|tira|juga|deja|anda|toma|escucha)\b[!,.]", tx) or l.get("ok_tilde"), ("¿imperativo sin tilde rioplatense?", k, l["texto"]))
        regla("borr" not in tx and "se te cayó" not in tx, ("borró", k, l["texto"]))
        if l["quien"] != N:
            # decir "truco", "envido" o "quiero" es cantar: ni en pensamientos ni en charla (clave: tantos, el turco)
            regla(not CANTOS_RE.search(tx), ("palabra de canto", k, l["texto"]))
            if not l.get("piensa"):
                regla(not NUM_RE.search(tx), ("número en voz alta", k, l["texto"]))
    if "texto" in x and k not in CANTO_OK:
        regla(not re.search(r"\btruco\b", x["texto"].lower()), ("truco en un texto", k, x["texto"]))
for l in INTRO + FINAL:
    if "texto" in l and l["quien"] != N:
        regla(not CANTOS_RE.search(l["texto"]) and not NUM_RE.search(l["texto"]), ("intro/final", l["texto"]))

MANOS_N = {m["n"]: m for m in P["manos"]}
REALES = set()
for e in EV:
    if e.get("tipo") not in ("linea", "narra") or e.get("intro") or e.get("final") or e["quien"] == N:
        continue
    tx, q, m = e["texto"], e["quien"], MANOS_N.get(e.get("mano"))
    low = tx.lower()
    if not e.get("piensa"):
        regla(not cartas_dichas(tx) and "ancho" not in low, ("no se anuncia la carta", e["mano"], tx))
    if e.get("canto") == "REAL ENVIDO":
        # 24/12 (Valentín aprobó la muestra: "así tiene que ser", "con ese formato para todos los personajes"): "¡Real
        # envido!" con signos y una frase corta pegada, en la misma toma y distinta cada vez; así sale de corrido y rápido
        mr = re.match(r"^¡(Pará, r|R)eal envido! (.{6,60})$", tx)
        regla(mr and len(mr.group(2).split()) >= 2 and not CANTOS_RE.search(mr.group(2)) and not NUM_RE.search(mr.group(2)),
              ("el real envido va '¡Real envido! + frase corta'", e["mano"], tx))
        regla(mr is None or mr.group(2) not in REALES, ("frase del real envido repetida", e["mano"], tx))
        if mr: REALES.add(mr.group(2))
    # 25/12 (Valentín, 12:30 del a6e): subir el envido con "envido, envido" es de novato. Se dice una sola vez, o "¿envido
    # dijiste?" y ahí se sube
    if e.get("canto") == "ENVIDO ENVIDO":
        regla(len(re.findall(r"envido", re.sub(r"¿[^?]*envido[^?]*\?", "", low))) == 1, ("para subir, 'envido' se dice una sola vez", e["mano"], tx))
    if e.get("canto") and e["canto"] != "REAL ENVIDO" and ("ENVIDO" in e["canto"] or "RETRUCO" in e["canto"]):
        regla("¡" not in tx and "!" not in tx, ("tantos sin ¡!", e["mano"], tx))
    regla(not any(f in low for f in FORZADO), ("recanto forzado", e["mano"], tx))
    if m is None:
        continue
    # en la pica pica, de la mano solo hablan los dos que juegan (los demás comentan al final de la mano)
    if m["tipo"] == "pica" and e.get("ev") is not None and e["ev"] < len(m["eventos"]) - 1:
        ult_p = max(i for i, x in enumerate(m["eventos"]) if x["tipo"] == "puntos")
        if e["ev"] < ult_p:
            regla(q in m["act"], ("en la pica pica habla uno que no juega", m["n"], q, tx))
    if e.get("piensa"):
        hasta = m["eventos"][:e.get("ev", len(m["eventos"])) + 1]
        vistas = {x["carta"] for x in hasta if x["tipo"] == "tirar"}
        mias = set(m["cartas"][q])
        conoce, gestos_vistos, carta_gesto = set(), set(), {}
        for x in hasta:
            if x["tipo"] == "sena" and (q in x["a"] or q in x["vio"]):
                gestos_vistos.add((x["quien"], x["gesto"]))
                carta_gesto[(x["quien"], x["gesto"])] = x["carta"]
                if x["carta"]:
                    conoce.add(x["carta"])
        regla(not any(f in low for f in ("me gustan los puntos", "nadie me frunci", "nadie frunci")),
              ("frase que no va (22/12)", m["n"], q, tx))
        dichas = cartas_dichas(tx)
        # señas: solo cartas propias, jugadas o conocidas por una seña que vio (19/12 07:02)
        ajenas = dichas - mias - vistas - conoce
        regla(not ajenas, ("piensa cartas que no puede saber", m["n"], q, sorted(ajenas), tx))
        # un gesto que nombra en el pensamiento tuvo que pasar y lo tuvo que ver
        for frase in re.split(r"[.;:]", low):
            # cada gesto es de los que se nombran entre el gesto anterior y él ("Mistral guiñó y DeepSeek levantó las
            # cejas": el guiño es de Mistral y las cejas de DeepSeek; "Gemini y Claude fruncieron": de los dos)
            gs = sorted((mt.start(), mt.end(), g) for g, gp in GESTO_RE.items() for mt in re.finditer(gp, frase))
            desde = 0
            for a0, a1, g in gs:
                tramo = frase[desde:a0]
                for p, pat in NOMBRE.items():
                    if p != q and re.search(r"\b" + pat + r"\b", tramo):
                        regla((p, g) in gestos_vistos, ("piensa un gesto que no vio", m["n"], q, p, g, tx))
                        # 22/12: la seña de una carta que ya está en la mesa no se menciona
                        regla(carta_gesto.get((p, g)) not in vistas,
                              ("piensa la seña de una carta ya jugada", m["n"], q, p, g, tx))
                desde = a1
        # "X tiene el ancho / un tres": de un compañero o un rival, solo si lo sabe por seña o ya se jugó
        for p, pat in NOMBRE.items():
            if p == q:
                continue
            mm = re.search(r"\b" + pat + r"\b[^.]{0,14}\b(tiene|guarda|tenía)\b[^.]{0,12}\b(el ancho|ancho|un as|el as|"
                           r"un dos|el dos|un tres|el tres|siete|figura)", low)
            if mm:
                vis = {g for (pp, g) in gestos_vistos if pp == p}
                regla(bool(vis - {"nariz"}), ("dice qué carta tiene otro sin seña", m["n"], q, p, tx))
# 22/12 (Valentín): cada seña que se ve en el video (la vio un rival, o es de mentira) la piensa uno que la vio
for i, e in enumerate(EV):
    if e.get("tipo") == "sena" and e.get("mostrar"):
        m = MANOS_N[e["mano"]]
        pens = [x for x in EV if x.get("mano") == e["mano"] and x.get("piensa") and x["quien"] in e["vio"]
                and re.search(r"\b" + NOMBRE[e["quien"]] + r"\b", x["texto"].lower())]
        regla(bool(pens), ("seña vista por un rival sin pensamiento", e["mano"], e["quien"], e["gesto"], e["vio"]))
# 22/12: con 27 o más (el pie) se canta envido; no se quiere truco sin cartas; no se sube si lo querido alcanza
_pts2 = {"A": 0, "B": 0}
for m in P["manos"]:
    ev = m["eventos"]
    env = any(x["tipo"] in ("canto",) and "ENVIDO" in x["canto"] for x in ev)
    for eq in "AB":
        pie = m["pies"].get(eq)
        if pie and m["envido"][pie] >= 27 and _pts2[eq] < P["a"] - 1:
            corto = any(x["tipo"] in ("tirar",) and x["quien"] == pie for x in ev) is False
            regla(env or corto or any(x["tipo"] == "canto" and "TRUCO" in x["canto"] and x["quien"] != pie
                                      for x in ev[:next((j for j, x in enumerate(ev) if x["tipo"] == "tirar"
                                                        and x["quien"] == pie), len(ev))]),
                  ("con 27 o más no cantó envido", m["n"], pie, m["envido"][pie]))
    ult, val = None, 1
    for j, x in enumerate(ev):
        if x["tipo"] == "canto" and ("TRUCO" in x["canto"] or "CUATRO" in x["canto"]):
            eq = EQUIPO[x["quien"]]
            if x["canto"] != "TRUCO" and x.get("marca") != "sin_nada":
                regla(_pts2[eq] + val < P["a"], ("subió con lo querido que ya alcanzaba", m["n"], x["quien"], x["canto"]))
            ult = x
        elif x["tipo"] == "quiero" and ult and ("TRUCO" in ult["canto"] or "CUATRO" in ult["canto"]):
            q = x["quien"]
            jug = {e2["carta"] for e2 in ev[:j] if e2["tipo"] == "tirar" and e2["quien"] == q}
            mano_q = [c for c in m["cartas"][q] if c not in jug]
            altas = [c for c in mano_q if P6.rank(c) >= P6.R2]
            ya = {e2["carta"] for e2 in ev[:j] if e2["tipo"] == "tirar"}
            senas = [e2["carta"] for e2 in ev[:j] if e2["tipo"] == "sena" and q in e2["a"] and e2["carta"]
                     and e2["carta"] not in ya]
            altas += [c for c in senas if P6.rank(c) >= P6.R2]
            ganadas_ = any(e2["tipo"] == "baza" and e2["gana"] in (EQUIPO[q], "parda") for e2 in ev[:j])
            regla(_pts2["B" if EQUIPO[q] == "A" else "A"] >= P["a"] - 1 or x.get("chance", 1) >= 0.75 or not P6.una_brava_sola(mano_q, senas, ganadas_ or bool([1 for e2 in ev[:j] if e2["tipo"] == "tirar" and EQUIPO[e2["quien"]] == EQUIPO[q] and P6.rank(e2["carta"]) >= 10])),
                  ("quiso el truco con una sola buena", m["n"], q, mano_q))
            ok = any(c in P6.BRAVAS for c in mano_q + senas) or len(altas) >= 2 or (
                altas and any(e2["tipo"] == "baza" and e2["gana"] == EQUIPO[q] for e2 in ev[:j]))
            otro = "B" if EQUIPO[q] == "A" else "A"
            regla(ok or not mano_q or _pts2[otro] >= P["a"] - 1, ("quiso el truco sin cartas", m["n"], q, mano_q))
            val = {"TRUCO": 2, "QUIERO RETRUCO": 3, "QUIERO VALE CUATRO": 4}.get(ult["canto"], val)
    _pts2 = dict(m["marcador"])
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
            # con señas: lo que sabe el que canta (su tanto, y 27 si un compañero frunció la nariz)
            pareja = m["envido"][e["quien"]]
            regla(pareja < 30, ("con 30 o más primero los puntos", m["n"], e["quien"], pareja))
# el que acepta un envido con 28 o más lo piensa con su número (11:20 de la sexta)
for i, e in enumerate(EV):
    if e.get("respuesta") == "quiero" and e.get("mano") in MANOS_N:
        m = MANOS_N[e["mano"]]
        prev = [x for x in m["eventos"][:e["ev"]] if x["tipo"] == "canto"]
        if prev and "ENVIDO" in prev[-1]["canto"] and m["envido"][e["quien"]] >= 28:
            pens = [x for x in EV[max(0, i - 3):i] if x.get("piensa") and x["quien"] == e["quien"]]
            num = UNI[m["envido"][e["quien"]]]
            regla(not pens or any(num in x["texto"].lower() for x in pens),
                  ("el pensamiento no refleja su tanto", e["mano"], e["quien"], [x["texto"] for x in pens]))
# 23/12 (Valentín, "suena robótico"): sin muletillas ni frases repetidas; la charla es distinta cada vez
MULETILLAS = ("está para cantarle", "me gustan los puntos", "hay que subirle", "les pregunto por los tantos", "les pregunto.")
_fr, _cortas = {}, {}
for e in EV:
    if e.get("tipo") not in ("linea", "narra"):
        continue
    propia = not any(e.get(k_) is not None for k_ in ("canto", "respuesta", "pregunta", "responde", "tanto", "paso", "son_buenas", "muestra", "al_mazo"))
    low = e["texto"].lower()
    regla(not any(x_ in low for x_ in MULETILLAS), ("muletilla", e.get("mano"), e["texto"]))
    if propia:
        ps = re.findall(r"[a-záéíóúñü]+", low)
        ant = _cortas.setdefault(" ".join(ps), e)
        regla(ant is e, ("línea repetida", e.get("mano"), e["quien"], e["texto"]))
        if e["quien"] != N:
            for j in range(len(ps) - 3):
                g4 = " ".join(ps[j:j + 4])
                if re.search(r"\bde (oro|espada|basto|copa)|(siete|ancho|dos|tres) de\b", g4):       # el nombre de una carta no es muletilla
                    continue
                ant = _fr.setdefault(g4, e)
                regla(ant is e, ("frase repetida", e.get("mano"), g4, ant["texto"], e["texto"]))
# 23/12 (Valentín, 10:00 del a6b): nadie piensa ni dice algo que dependa de los tantos del rival antes de que se digan
TANTO_AJENO = re.compile(r"(empat|empate|por uno\b|me gan[aóo]|le gan[oé]|tiene (más|menos)|tenía (más|menos)|le alcanza)", re.I)
for e in EV:
    if e.get("tipo") != "linea" or e.get("mano") not in MANOS_N or e["quien"] == N:
        continue
    evs = MANOS_N[e["mano"]]["eventos"]
    cant = next((j for j, x in enumerate(evs) if x["tipo"] == "canto" and "ENVIDO" in x["canto"]), None)
    if cant is None or e["ev"] < cant:
        continue
    dichos = [x["quien"] for x in evs[:e["ev"] + 1] if x["tipo"] in ("tanto", "son_mejores")]
    if not {EQUIPO[q_] for q_ in dichos} >= {"A", "B"}:
        regla(not TANTO_AJENO.search(e["texto"]), ("habla de tantos que no sabe", e["mano"], e["quien"], e["texto"]))
# 23/12: el que dice que no tiene tantos teniendo muchos se va de pesca: que se note (lo piensa él o un compañero)
for m in P["manos"]:
    for j, x in enumerate(m["eventos"]):
        if x["tipo"] == "responde_tantos" and x["codigo"] == "nada" and m["envido"][x["quien"]] >= 27:
            regla(any(y.get("piensa") and y["quien"] == x["quien"] and y.get("mano") == m["n"] and y.get("ev") == j for y in EV),
                  ("mentira al compañero sin explicar", m["n"], x["quien"]))
# 24/12 (Valentín, minuto 2 del a6c): se va a la pesca para subirle el envido al que pica. Lo mira el revisor de jugadas
import revisar6 as _R6
for x in _R6.revisar(P):
    regla("pesca" not in x[1], ("pesca sin subir", x[0], x[2], x[1]))
    # 25/12 (Valentín): lo que marcó en el a6e frena el guion
    regla(not any(f in x[1] for f in ("tenía algo y nadie", "pardó la primera", "una sola buena")), (x[1], x[0], x[2]))
# 25/12: "tampoco quiero" se tiene que oír así: parece que se va y dijo "quiero"; y a "¿lo canto entonces?" se le contesta
for e in EV:
    if e.get("tipo") == "linea" and e.get("mano") in MANOS_N and e.get("ev") is not None and e.get("respuesta") == "quiero":
        x = MANOS_N[e["mano"]]["eventos"][e["ev"]]
        regla(x.get("viveza") != "tampoco" or re.match(r"(y )?tampoco\b.*\bquiero\b", e["texto"].lower()), ("la viveza va 'Tampoco... quiero'", e["mano"], e["texto"]))
if FALLAS:
    from collections import Counter
    print("REGLAS:", len(FALLAS), "fallas", dict(Counter(f[0] for f in FALLAS)))
    for f in FALLAS:
        print("  ", f)
    sys.exit(1)

CARPETA = os.path.join(REPO, "demo", "truco", os.environ.get("CARPETA_VOCES", "a6_partido"))
LINEAS = []
for e in EV:
    if e["tipo"] in ("linea", "narra"):
        e["i"] = len(LINEAS)
        LINEAS.append(dict(i=e["i"], quien=e["quien"], texto=e["texto"]))

if __name__ == "__main__":
    os.makedirs(CARPETA, exist_ok=True)
    json.dump(LINEAS, open(os.path.join(CARPETA, "lineas.json"), "w"), ensure_ascii=False, indent=1)
    from collections import Counter
    print(len(EV), "eventos,", len(LINEAS), "líneas", dict(Counter(l["quien"] for l in LINEAS)))
    print(sum(len(l["texto"]) for l in LINEAS), "caracteres")
