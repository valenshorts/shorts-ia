"""Guion de un partido mano a mano (22/12): junta el partido real (truco3d/partidos/$PARTIDO, de truco3d/ia/duelo.py) con
sus líneas (lineas_<partido>.py) y arma EV, la lista de eventos que usa montaje_duelo.py. Las sillas se llaman "claude"
y "gpt" en los archivos; en el video son los modelos que jugaron.

  python3 guion_duelo.py      # chequea todo (REVISAR=1 lista todas las fallas) y escribe demo/truco/<carpeta>/lineas.json
"""
import importlib, json, os, re, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(AQUI))
sys.path.insert(0, AQUI)
PARTIDO = os.environ.get("PARTIDO", "opus1")
CARPETA = os.path.join(REPO, "demo", "truco", os.environ.get("CARPETA_VOCES", PARTIDO))
if PARTIDO.startswith("m_"):          # 30/12: una mano suelta de un partido del Mundial (mundial/clip.py)
    sys.path.append(os.path.join(REPO, "truco3d", "mundial")); import clip
    CRUDO, G = clip.crudo(PARTIDO), clip.lineas(PARTIDO)
else:
    CRUDO = json.load(open(os.path.join(REPO, "truco3d", "partidos", PARTIDO + ".json")))
    G = importlib.import_module("lineas_" + PARTIDO)
from partido4 import rank, envido, CB

J = ["claude", "gpt"]
EQUIPO = {"claude": "A", "gpt": "B"}
N = "narrador"
UNI = ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez", "once", "doce",
       "trece", "catorce", "quince", "dieciséis", "diecisiete", "dieciocho", "diecinueve", "veinte", "veintiuno",
       "veintidós", "veintitrés", "veinticuatro", "veinticinco", "veintiséis", "veintisiete", "veintiocho",
       "veintinueve", "treinta", "treinta y uno", "treinta y dos", "treinta y tres"]
SUBE = {"RETRUCO": "QUIERO RETRUCO", "VALE CUATRO": "QUIERO VALE CUATRO"}


def ganador_baza(baza):
    """[(jugador, carta)] -> (pareja o None si es parda, jugador que sale después)."""
    (p, a), (q, b) = baza
    if rank(a) == rank(b):
        return None, p
    return (EQUIPO[p], p) if rank(a) > rank(b) else (EQUIPO[q], q)


def ab(m):
    return {EQUIPO[k]: v for k, v in m.items()}


# ---------------------------------------------------------------- P: el partido, con las parejas A y B del montaje
CLIP = "inicio" in CRUDO; INICIO = ab(CRUDO["inicio"]) if CLIP else {"A": 0, "B": 0}; RELATO = getattr(G, "RELATO", {})
P = dict(a=CRUDO["a"], inicio=INICIO, clip=CLIP, ganador=EQUIPO[CRUDO["ganador"]], final=ab(CRUDO["final"]), manos=[])
for m in CRUDO["manos"]:
    ev = [dict(e, i=i) for i, e in enumerate(m["eventos"])]
    # "quiero" + retruco / vale cuatro es una sola frase: "Quiero retruco"
    ev = [e for j, e in enumerate(ev) if not (e["tipo"] == "quiero" and j + 1 < len(ev) and
          ev[j + 1]["tipo"] == "canto" and ev[j + 1]["canto"] in SUBE)]
    # el que ganó el envido y se va al mazo primero muestra las cartas y después se va
    im = next((j for j, e in enumerate(ev) if e["tipo"] == "mazo"), None)
    if im is not None and im + 1 < len(ev) and ev[im + 1]["tipo"] == "muestra":
        ev[im], ev[im + 1] = ev[im + 1], ev[im]
    P["manos"].append(dict(n=m["n"], n_real=m.get("n_real", m["n"]), mano=m["mano"], reparte=next(k for k in J if k != m["mano"]), cartas=m["cartas"],
                           envido=m["envido"], eventos=ev, marcador=ab(m["marcador"])))

MUDAS = PARTIDO.startswith("m_") and os.environ.get("EPISODIO", "guion_muestra") not in ("guion_ep1", "guion_muestra")
# ---------------------------------------------------------------- EV
EV = [dict(e, tipo="narra" if e["quien"] == N else "linea", intro=True) for e in G.INTRO]
usados = set()
for m in P["manos"]:
    n = m["n"]
    if n in G.RELATOR:
        EV.append(dict(tipo="narra", quien=N, texto=G.RELATOR[n], mano=n, antes=True))
    if (n, -1) in RELATO: EV.append(dict(tipo="narra", quien=N, texto=RELATO[(n, -1)], mano=n, antes=True, solapa=True))
    EV.append(dict(tipo="reparto", mano=n, quien=m["reparte"], reparte=m["reparte"], es_mano=m["mano"], cartas=m["cartas"]))
    for e in m["eventos"]:
        t, q = e["tipo"], e["quien"]
        piensa, dice = G.X.get((n, e["i"]), (None, None))
        usados.add((n, e["i"]))
        base = dict(mano=n, ev=e["i"], quien=q)
        if piensa:
            EV.append(dict(base, tipo="linea", texto=piensa, piensa=True))
        relato = RELATO.get((n, e["i"]))
        if relato and relato.startswith("<"): EV.append(dict(tipo="narra", quien=N, texto=relato[1:], mano=n, solapa=True)); relato = None          # "<": antes de la jugada
        if t == "tirar":
            EV.append(dict(base, tipo="linea" if dice else "tira", tira=e["carta"], baza=e["baza"],
                           **({"texto": dice} if dice else {})))
        elif t == "canto":
            EV.append(dict(base, tipo="linea", canto=SUBE.get(e["canto"], e["canto"]), texto=dice))
        elif t in ("quiero", "no_quiero"):
            EV.append(dict(base, tipo="linea", respuesta=t, canto="QUIERO" if t == "quiero" else "NO QUIERO", texto=dice))
        elif t == "tanto":
            previo = [x for x in m["eventos"] if x["tipo"] == "tanto" and x["i"] < e["i"]]
            nt = UNI[e["tanto"]]
            EV.append(dict(base, tipo="linea", tanto=e["tanto"],
                           texto=dice or (f"{nt.capitalize()} son mejores." if previo else f"Tengo {nt}.")))
        elif t == "son_buenas":
            EV.append(dict(base, tipo="linea", son_buenas=e["tanto"], texto=dice or "Son buenas."))
        elif t == "muestra":
            EV.append(dict(base, tipo="linea", muestra=e["cartas"], tanto=e["tanto"],
                           texto=dice or ("" if MUDAS else f"{UNI[e['tanto']].capitalize()} en mesa.")))          # Mundial, desde el ep. 2: muestra las cartas callado
        elif t == "mazo":
            EV.append(dict(base, tipo="linea", mazo=True, texto=dice))
        elif t == "baza":
            gana = e["gana"] if e["gana"] == "parda" else EQUIPO[e["gana"]]
            EV.append(dict(base, tipo="baza", n=e["n"], gana=gana, jugador=e["quien"]))
        elif t == "puntos":
            EV.append(dict(base, tipo="puntos", eq=EQUIPO[q], suma=e["suma"], por=e["por"], marcador=ab(e["marcador"])))
        else:
            raise SystemExit(f"evento sin contemplar: {e}")
        if relato: EV.append(dict(tipo="narra", quien=N, texto=relato, mano=n, solapa=True))
EV.extend(dict(e, tipo="linea", final=True) for e in G.FINAL)
if not CLIP: EV.append(dict(tipo="cierre", ganador=P["ganador"], marcador=P["final"]))

# ---------------------------------------------------------------- chequeos (CHECKLIST.md, lo que vale mano a mano)
FALLAS = []
def regla(ok, *info):
    if not ok:
        FALLAS.append(info)

regla(set(G.X) <= usados, "líneas de eventos que no existen", set(G.X) - usados)
VALE = {None: 1, "TRUCO": 2, "QUIERO RETRUCO": 3, "QUIERO VALE CUATRO": 4}
pts = dict(INICIO)
for m in P["manos"]:
    n, ev, todas = m["n"], m["eventos"], m["cartas"]["claude"] + m["cartas"]["gpt"]
    regla(len(set(todas)) == 6, "cartas repetidas", n)
    regla(all(envido(m["cartas"][k]) == m["envido"][k] for k in J), "tanto mal contado", n)
    tir = [(e["quien"], e["carta"]) for e in ev if e["tipo"] == "tirar"]
    regla(all(c in m["cartas"][q] for q, c in tir) and len({c for _, c in tir}) == len(tir), "carta ajena o repetida", n)
    sale = m["mano"]
    for j, b in enumerate(e for e in ev if e["tipo"] == "baza"):
        bz = tir[2 * j:2 * j + 2]
        regla(bz[0][0] == sale and bz[1][0] != sale, "sale quien no va", n, j + 1)
        eq, sale = ganador_baza(bz)
        regla((eq or "parda") == (b["gana"] if b["gana"] == "parda" else EQUIPO[b["gana"]]), "baza mal dada", n, j + 1)
    mesa3 = {}
    for e in ev:
        if e["tipo"] == "tirar" and e["baza"] == 3:
            mesa3[e["quien"]] = e["carta"]
        elif e["tipo"] == "canto" and e["canto"] in ("TRUCO", "RETRUCO", "VALE CUATRO"):
            # sonnet1 se publicó con este error (26/12): se deja pasar solo ahí, para poder sacarle Shorts
            regla(PARTIDO == "sonnet1" or not CB.al_ultimo_4(2, [mesa3.get(k) for k in J if k != e["quien"]]),
                  "le canta truco al último 4", n, e["canto"])
    if any(e["tipo"] in ("tanto",) for e in ev):
        regla(any(e["tipo"] == "muestra" for e in ev), "envido querido sin mostrar", n)
    for e in ev:
        if e["tipo"] == "muestra":
            c = m["cartas"][e["quien"]]
            regla(set(e["cartas"]) <= set(c) and e["tanto"] == m["envido"][e["quien"]], "muestra mal", n)
        if e["tipo"] == "puntos":
            pts[EQUIPO[e["quien"]]] += e["suma"]
            regla(pts == ab(e["marcador"]), "marcador mal", n, pts, e["marcador"])
regla(pts == P["final"] and (CLIP or max(pts.values()) >= P["a"]), "final mal", pts)

# 30/12: los partidos son a 30. Que la presentación copiada de un partido viejo no diga otra cosa
for e in G.INTRO:
    k = re.search(r"\ba (quince|treinta|15|30)\b", e["texto"], re.I)
    regla(not k or {"quince": 15, "treinta": 30}.get(k[1].lower(), k[1]) in (P["a"], str(P["a"])), f"la presentación dice '{k and k[0]}' y el partido es a {P['a']}", e["texto"])

CANTOS_RE = re.compile(r"\b(truco|retruco|envido|vale cuatro|quiero|quiere|quer[ée]s)\b", re.I)
NUM_RE = re.compile(r"\b(veinti\w*|veinte|treinta\w*|\d+)\b", re.I)
CARTA_RE = re.compile(r"\b(ancho|bastoneta|espadita|hembra|sotita|(\w+) de (oro|copa|basto|espada)s?)\b", re.I)
for e in EV:
    tx = e.get("texto")
    if e["tipo"] not in ("linea", "narra") or e["quien"] == N:
        continue
    regla(bool(tx) or bool(MUDAS and e.get("muestra")), "evento sin frase", e.get("mano"), e.get("ev"))
    tx = tx or ""
    if e.get("piensa") or not (e.get("canto") or "mazo" in e):
        regla(not CANTOS_RE.search(tx), "nombra un canto sin cantar", e.get("mano"), tx)
    if not e.get("piensa"):
        regla(not CARTA_RE.search(tx), "nombra una carta en voz alta", e.get("mano"), tx)
        if "tanto" not in e:
            regla(not NUM_RE.search(tx), "dice un tanto en voz alta", e.get("mano"), tx)
    c = None if e.get("respuesta") or e.get("piensa") else e.get("canto")
    if c:
        regla(tx.lower().find(c.lower()) >= 0, "el canto no está en la frase", e["mano"], c, tx)
        if c != "TRUCO" and not (PARTIDO.startswith("m_") and tx.startswith(("¡Real envido!", "¡Quiero vale cuatro!"))):
            regla("¡" not in tx and "!" not in tx, "tantos y retruco sin ¡!", e["mano"], tx)
    if e.get("respuesta"):
        regla(tx.startswith("Quiero" if e["respuesta"] == "quiero" else "No quiero"), "respuesta rara", e["mano"], tx)
    # lo que piensa de su propio tanto tiene que ser el suyo
    if e.get("piensa"):
        mm = P["manos"][e["mano"] - 1]
        k = re.search(r"\b[Tt]engo (\w+(?: y \w+)?)(?: miserables)?(?: de tanto)?[,:.]", tx)
        if k and k.group(1) in UNI:
            regla(UNI.index(k.group(1)) == mm["envido"][e["quien"]], "piensa un tanto que no tiene", e["mano"], tx)
if FALLAS:
    for f in FALLAS:
        print("FALLA", *f)
    if not os.environ.get("REVISAR"):
        raise SystemExit(f"{len(FALLAS)} fallas en el guion")

for i, e in enumerate(e for e in EV if e["tipo"] in ("linea", "narra")):
    e["i"] = i

if __name__ == "__main__":
    L = [dict(i=e["i"], quien=e["quien"], texto=e["texto"]) for e in EV if "i" in e]
    os.makedirs(CARPETA, exist_ok=True)
    json.dump(L, open(os.path.join(CARPETA, "lineas.json"), "w"), ensure_ascii=False, indent=1)
    from collections import Counter
    print(len(EV), "eventos,", len(L), "líneas", dict(Counter(l["quien"] for l in L)),
          sum(len(l["texto"]) for l in L), "caracteres,", len(FALLAS), "fallas")
