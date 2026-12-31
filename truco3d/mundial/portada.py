"""El texto de la portada del PDF, armado con los datos del episodio, y su control. 31/12: la portada de la final decía "Ocho partidos a 30 al mismo tiempo" porque era texto fijo que nadie controlaba."""
import re
N = "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce".split()


def resumen(G, M):
    if hasattr(G, "RESUMEN"): return G.RESUMEN
    n = sum(p["fecha"] == getattr(G, "FECHA", 1) for p in M["partidos"]); d = G.LUGAR if hasattr(G, "LUGAR") else "un solo salón"
    a = f"Un solo partido a 30, en {d}. Se ven {len(G.CLIPS)} manos: cómo arranca, lo que lo cambia y cómo termina. El partido lo jugó" if n == 1 else f"{N[n].capitalize()} partidos a 30 al mismo tiempo, en {d}. Se ven {len(G.CLIPS)} manos: cómo arranca cada partido, lo que lo cambia y cómo termina. Los partidos los jugó"
    return a + " nuestro programa, sin cartas armadas."


def fallas(G, M):
    """[(qué, ...)] cada dato de la portada contra el fixture y el guion."""
    t = resumen(G, M).lower(); f = getattr(G, "FECHA", 1); n = sum(p["fecha"] == f for p in M["partidos"]); out = []; uno = re.search(r"\bun solo partido\b", t); z = re.search(r"\b(" + "|".join(N) + r"|\d+) partidos\b", t)
    dice = 1 if uno else (N.index(z[1]) if z[1] in N else int(z[1])) if z else None
    if dice != n: out.append(("la portada dice otra cantidad de partidos", dice, n))
    if n == 1 and re.search(r"cada partido|al mismo tiempo|los partidos", t): out.append(("la portada habla de varios partidos y es uno solo", t[:80]))
    z = re.search(r"se ven (\d+) manos", t)
    if not z or int(z[1]) != len(G.CLIPS): out.append(("la portada dice otra cantidad de manos", z and z[1], len(G.CLIPS)))
    if hasattr(G, "LUGAR") and G.LUGAR.lower() not in t: out.append(("la portada no dice la sede", G.LUGAR))
    e = {1: "primera fecha", 2: "segunda fecha", 3: "tercera fecha|última fecha", 4: "cuartos", 5: "semifinales", 6: "final"}[f]; ti = getattr(G, "TITULO", "la primera fecha").lower()
    if not re.search(rf"\b(?:{e})\b", ti) or (f == 6 and "cuartos" in ti) or (hasattr(G, "TITULO") and not re.search(rf"episodio {f}\b", ti)): out.append(("el título no es el de esta fecha", ti))
    return out
