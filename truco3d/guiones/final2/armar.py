"""La final, versión 2 (reemplaza al 177, que tenía 2 jugadas sin sentido).
Arranca 27 a 27, a 30, y se juega mano por mano hasta que alguien llega. Simulación con cerebro.py:
truco3d/partidos/final2.json (semilla 536745522, cartas con random.SystemRandom). Claude gana 30 a 28 en 2 manos.
Cada carta, canto y punto es lo que salió en la simulación; los diálogos están escritos a mano.
Por qué cada jugada tiene sentido (chequeado con el cerebro):
- Mano 1: Claude es mano con 5 de envido y canta envido de farol (27 iguales: si no quiere, suma 1 y no arriesga
  el partido). GPT con 7 no quiere. Claude tira el 4 de basto; GPT (siete de oro, 6, 10) canta truco y Claude, con
  dos cincos, no quiere. 28 a 28.
- Mano 2: GPT es mano con 1 de copa, 2 de basto y 12: canta truco. Claude: "el envido está primero", falta envido con
  28 (la falta vale 2 = el partido). GPT con 22 no quiere (+1, 29-28). Claude quiere el truco con el ancho de espada
  y el 3, gana primera con el 3, tira el 5 para guardar el ancho y lo mata en la tercera: +2, 30 a 28.
Uso: python3 truco3d/guiones/final2/armar.py  → escribe m01.json y m02.json al lado de este archivo.
"""
import json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(AQUI, "..", "..", "partidos", "final2.json")))
CENSURA = {"puta": "p*ta", "concha": "c*ncha", "pelotudo": "pel*tudo", "mierda": "m*erda", "carajo": "c*rajo",
           "orto": "*rto", "cago": "c*go", "cagón": "c*gón", "cagar": "c*gar", "forro": "f*rro"}

def L(quien, texto, **kw):
    return dict(quien=quien, texto=texto, **kw)

def T(quien, texto, carta, **kw):
    return dict(quien=quien, texto=texto, accion="tirar", carta=carta, **kw)

def C(quien, texto, canto, **kw):
    return dict(quien=quien, texto=texto, canto=canto, **kw)

S, M, CE, SU, SA = {"sonrisa": 1}, {"mirada": 1}, {"ceja": 1}, {"sudor": 1, "mirada": 1}, {"sonrisa": 1, "salto": 1}

MANOS = {
 1: [
  L("gpt", "Veintisiete iguales. El que llega a treinta se lleva todo. Reparto yo", accion="repartir", pose=CE),
  C("claude", "Envido", "ENVIDO", pose=CE, pensamiento_antes="cinco de envido. Cinco. Pero él no lo sabe"),
  L("gpt", "No quiero. Llevate el puntito, mandarina", pose=M,
    pensamiento_antes="siete de envido… con esto no me mato en la final"),
  T("claude", "Cuatro de basto. A ver qué tenés", "4b"),
  C("gpt", "¡Truco!", "TRUCO", pose=CE, pensamiento_antes="el siete de oro. Este no tiene nada"),
  L("claude", "No quiero… dos cincos tengo, la concha de la lora", pose=SU, puntos={"claude": 1, "gpt": 1}),
  L("gpt", "Veintiocho a veintiocho. Ahora sí te quiero ver", pose=S),
 ],
 2: [
  L("claude", "Veintiocho iguales. Reparto yo, y rezá", accion="repartir", pose=CE),
  C("gpt", "¡Truco!", "TRUCO", pose=CE, pensamiento_antes="el uno de copa y un dos. Pego primero"),
  L("claude", "¡Pará, pará, tostadora! El envido está primero", pose=CE),
  C("claude", "¡Falta envido!", "FALTA ENVIDO", pose=CE, tension=1,
    pensamiento_antes="veintiocho de envido. La falta es el partido"),
  L("gpt", "No quiero… veintidós tengo, no soy pelotudo", pose=SU, pensamiento_antes="si quiero y pierdo, me fui"),
  L("claude", "Y el truco te lo quiero, forro", pose=S, pensamiento_antes="el ancho de espada y un tres. Vení"),
  T("gpt", "Uno de copa. Primera mía", "1c", pose=S),
  T("claude", "Tres de copa. Primera mía, gil", "3c", pose=CE),
  T("claude", "Cinco de copa", "5c", pose=M, pensamiento_antes="el ancho me lo guardo para el final"),
  T("gpt", "¡Doce de basto! Una y una, mandarina", "12b", pose=S),
  T("gpt", "Dos de basto… mostrá lo que tenés", "2b", pose=SU, tension=1),
  T("claude", "¡El ancho de espada, la puta madre que te parió!", "1e", lenta=1, pose=CE, tension=1,
    puntos={"claude": 3}),
  L("claude", "¡Treinta! ¡Ganó Claude la final, chatarra!", pose=SA),
 ],
}

def prob(cl, gp):
    return max(5, min(95, 50 + 8 * (cl - gp)))

def main():
    marc = dict(P["inicio"])
    n_manos = len(P["manos"])
    gan = max(P["final"], key=P["final"].get)
    for m in P["manos"]:
        n = m["n"]
        ev = [{"tipo": "titulo"}] + MANOS[n]
        tir_sim = [e["carta"] for e in m["eventos"] if e["tipo"] == "tirar"]
        tir_gui = [e["carta"] for e in ev if e.get("accion") == "tirar"]
        assert tir_sim == tir_gui, (n, tir_sim, tir_gui)
        can_sim = [e["canto"] for e in m["eventos"] if e["tipo"] == "canto"]
        can_gui = [e["canto"] for e in ev if e.get("canto")]
        assert can_sim == can_gui, (n, can_sim, can_gui)
        pts = {"claude": 0, "gpt": 0}
        for e in ev:
            for k, v in e.get("puntos", {}).items():
                pts[k] += v
        assert pts == m["puntos_mano"], (n, pts, m["puntos_mano"])
        for e in ev:
            if e.get("quien"):
                assert e["quien"] in ("claude", "gpt")
        ultima = n == n_manos
        if ultima:
            ev.append({"tipo": "cierre"})
        fin = {k: min(30, marc[k] + pts[k]) for k in marc}
        g = {
            "base": f"final2_m{n:02d}",
            "titulo": f"Claude vs ChatGPT, la final del truco: mano {n}",
            "titulo_mano": f"MANO {n}",
            "dur_titulo": 1.2,
            "subtitulo": "LA FINAL · 27 IGUALES" if n == 1 else ("LA ÚLTIMA" if ultima else ""),
            "puntos_inicio": dict(marc),
            "a_cuantos": 30,
            "mano": m["mano"],
            "manos": m["cartas"],
            "cold_open": None,
            "eventos": ev,
            "censura": CENSURA,
            "voz_gpt": "argentina",
            "estabilidad": 0.35,
            "probabilidad": [[0, prob(marc["claude"], marc["gpt"])], [len(ev) - 2, prob(fin["claude"], fin["gpt"])]],
            "ganador": gan,
            "cierre": {"linea1": f"GANÓ {'CLAUDE' if gan == 'claude' else 'CHATGPT'}",
                       "linea2": f"{P['final']['claude']} A {P['final']['gpt']}",
                       "pregunta": "¿Quién juega contra Claude? ¿Gemini o Grok? Comentá"},
            "nota_reglas": f"Simulación final2 (semilla {P['semilla']}), mano {n}. Ver truco3d/partidos/final2.json.",
        }
        json.dump(g, open(os.path.join(AQUI, f"m{n:02d}.json"), "w"), ensure_ascii=False, indent=1)
        marc = fin
        print(f"mano {n}: {len(MANOS[n])} líneas, marcador {marc['claude']}-{marc['gpt']}")
    assert marc == P["final"], (marc, P["final"])

if __name__ == "__main__":
    main()
