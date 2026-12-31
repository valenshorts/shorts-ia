"""Una mano suelta de un partido del Mundial, lista para el motor del mano a mano (duo/partido.py).
PARTIDO=m_<clip> con <clip> de guion_ep1.CLIPS. crudo() traduce los eventos del motor al formato de ia/duelo.py; lineas() arma lo que
antes era un lineas_<partido>.py. Las claves del guion son los números de evento que muestra `python3 clip.py ver <clip>`."""
import importlib, json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.append(AQUI)
from equipos import IAS
EP = os.environ.get("EPISODIO", "guion_muestra"); SILLA = {"claude": "claude", "deepseek": "gpt", "A": "claude", "B": "gpt"}
CG = dict(A=(255, 196, 61), B=(88, 196, 255), C=(255, 112, 112), D=(126, 222, 128))
COLOR = {"claude": (242, 126, 70), "gpt": (70, 210, 150), "gemini": (120, 160, 255), "deepseek": (70, 205, 230), "grok": (205, 208, 216), "meta": (255, 110, 190), "copilot": (150, 185, 225), "mistral": (255, 205, 60), "qwen": (185, 135, 255), "perplexity": (225, 145, 95), "siri": (205, 200, 240), "alexa": (255, 140, 120), "kimi": (135, 140, 255), "latam": (255, 90, 90), "falcon": (235, 195, 130), "luzia": (165, 220, 80)}


def guion(): return importlib.import_module(EP).CLIPS


def _mano(cl):
    D = guion()[cl]; P = json.load(open(f"{AQUI}/partidos/{D['p']}.json")); m = P["manos"][D["mano"] - 1]; ini = P["manos"][D["mano"] - 2]["marcador"] if D["mano"] > 1 else {"A": 0, "B": 0}
    return D, P, m, ini


DOBLE_JUNTO = True
TRUCO_ANTES = False          # solo para arbitro.py probar: el error viejo, el truco entre el envido querido y los tantos


def convertir(m):
    """[(número original, evento en el formato del mano a mano)]"""
    out, por, luego = [], None, []
    for j, e in enumerate(m["eventos"]):
        if luego and e["tipo"] not in ("tanto", "son_mejores", "son_buenas", "gana_tanto"): out += luego; luego = []          # "envido y truco" y se quieren los dos: primero los tantos, después el truco
        t, q = e["tipo"], SILLA.get(e["quien"], e["quien"]); b = dict(quien=q)
        if t == "tirar": out.append((j, dict(b, tipo="tirar", carta=e["carta"], nombre=e["nombre"], baza=e["baza"])))
        elif t == "canto" and e["canto"] == "ENVIDO Y TRUCO": out.append((j, dict(b, tipo="canto", canto="ENVIDO"))); por = q
        elif t == "respuesta_doble" and DOBLE_JUNTO and e["envido"] and not e["truco"] and not any(x["tipo"] == "puntos" and x["por"] != "envido" for x in m["eventos"]):
            out.append((j, dict(b, tipo="quiero")))          # con el envido se terminó el partido: el truco no llega a contar. Se dice todo junto ("Envido y truco." / "Quiero el primero. El segundo, no.")
        elif t == "respuesta_doble":          # "envido y truco": se contesta uno por vez, vale lo mismo
            out.append((j, dict(b, tipo="quiero" if e["envido"] else "no_quiero"))); (luego if e["envido"] and not TRUCO_ANTES else out).extend([(j + 0.1, dict(quien=por, tipo="canto", canto="TRUCO")), (j + 0.2, dict(b, tipo="quiero" if e["truco"] else "no_quiero"))])
        elif t == "canto": out.append((j, dict(b, tipo="canto", canto={"ENVIDO ENVIDO": "ENVIDO"}.get(e["canto"], e["canto"]))))
        elif t in ("quiero", "no_quiero"): out.append((j, dict(b, tipo=t)))
        elif t == "baza": out.append((j, dict(b, tipo="baza", n=e["n"], gana=SILLA[e["jugador"]] if e.get("jugador") else "parda", quien=q)))
        elif t in ("tanto", "son_mejores"): out.append((j, dict(b, tipo="tanto", tanto=e["tanto"])))
        elif t == "son_buenas": out.append((j, dict(b, tipo="son_buenas", tanto=e["tanto"])))
        elif t == "muestra": out.append((j, dict(b, tipo="muestra", tanto=e["tanto"], cartas=e["cartas"])))
        elif t == "al_mazo": out.append((j, dict(b, tipo="mazo")))
        elif t == "puntos": out.append((j, dict(b, tipo="puntos", suma=e["suma"], por="envido" if e["por"] == "envido" else "truco", marcador={SILLA[x]: v for x, v in e["marcador"].items()})))
        elif t in ("reparte", "calla_tanto", "gana_tanto", "envido_primero", "truco_anulado"): pass
        else: raise SystemExit(f"evento sin contemplar: {e}")
    return out + luego


def crudo(partido):
    D, P, m, ini = _mano(partido[2:]); ab = lambda d: {SILLA[k]: v for k, v in d.items()}; fin = ab(m["marcador"])
    return dict(a=30, inicio=ab(ini), final=fin, ganador=max(fin, key=fin.get), manos=[dict(n=1, n_real=D["mano"], mano=SILLA[m["mano"]], cartas=ab({k: m["cartas"][k] for k in ("claude", "deepseek")}), envido=ab({k: m["envido"][k] for k in ("claude", "deepseek")}), eventos=[e for _, e in convertir(m)], marcador=fin)])


BASICO = {"TRUCO": "¡Truco!", "QUIERO RETRUCO": "Quiero retruco.", "QUIERO VALE CUATRO": "¡Quiero vale cuatro!", "ENVIDO": "Envido.", "REAL ENVIDO": "¡Real envido!", "FALTA ENVIDO": "Falta envido.", "quiero": "Quiero.", "no_quiero": "No quiero.", "mazo": "Me voy al mazo."}


class L: pass


def lineas(partido):
    D, P, m, _ = _mano(partido[2:]); g = L(); ev = convertir(m); num = {o: i for i, (o, _) in enumerate(ev)}; a, b = P["uno"], P["dos"]
    g.INTRO, g.FINAL, g.RELATOR, g.LUGAR, g.HORA, g.IZQUIERDA, g.RIVAL = [], [], {}, "salon", {1: "dorada"}, a, b
    g.COL = {"claude": COLOR[a], "gpt": COLOR[b]}; g.APODO = {"claude": IAS[a]["alias"], "gpt": IAS[b]["alias"]}; g.CORTO = {"claude": IAS[a]["nombre"], "gpt": IAS[b]["nombre"]}
    mal = [k for k in list(D.get("dice", {})) + list(D.get("piensa", {})) + [k for k in D.get("relato", {}) if k != -1] if k not in num]
    if mal: raise SystemExit(f"{partido}: el guion habla de eventos que no están: {mal}")
    g.X = {}
    for o, e in ev:
        t = e["tipo"]; tx = D.get("dice", {}).get(o) or BASICO.get(e["canto"] if t == "canto" else t)
        if t in ("tanto", "son_buenas", "muestra"): tx = D.get("dice", {}).get(o)
        g.X[(1, num[o])] = (D.get("piensa", {}).get(o), tx)
    g.RELATO = {(1, -1 if o == -1 else num[o]): t for o, t in D.get("relato", {}).items()}
    return g


if __name__ == "__main__":
    for cl in sys.argv[2:] or guion():
        D, P, m, ini = _mano(cl); print("##", cl, P["uno"], ini["A"], m["cartas"]["claude"], m["envido"]["claude"], "|", P["dos"], ini["B"], m["cartas"]["deepseek"], m["envido"]["deepseek"])
        for o, e in convertir(m): print("  ", o, {"claude": P["uno"], "gpt": P["dos"]}[e["quien"]], e["tipo"], e.get("canto") or e.get("carta") or e.get("tanto") or e.get("suma") or "")
