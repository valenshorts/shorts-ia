"""Guiones del partido 1 (truco3d/partidos/partido1.json, semilla 238924003): Claude 15 · ChatGPT 13 en 11 manos.
Cada carta, canto y punto es lo que salió en la simulación; los diálogos están escritos a mano.
Uso: python3 truco3d/guiones/partido1/armar.py  → escribe m01.json … m11.json al lado de este archivo.
"""
import json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(AQUI, "..", "..", "partidos", "partido1.json")))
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
  L("claude", "Dale que arrancamos de cero. Reparto yo, vení", accion="repartir", pose=CE),
  T("gpt", "Seis de oro… pa ir calentando", "6o", pose=S),
  C("claude", "¡Truco!", "TRUCO", pose=CE, pensamiento_antes="un tres y un dos… este no sabe lo que se viene"),
  L("gpt", "Quiero, papafrita. Vení"),
  T("claude", "Once de copa. Esta es mía eh", "11c"),
  T("claude", "Y el dos de oro… mirá cómo te paso por arriba", "2o", pose=CE),
  T("gpt", "Cinco de basto… ah la puta madre", "5b", pose=SU, puntos={"claude": 2}),
  L("claude", "Dos a cero papá. Andá acostumbrándote", pose=S),
 ],
 2: [
  L("gpt", "Dos a cero nada. Dame que reparto yo y te doy vuelta", accion="repartir", pose=S),
  T("claude", "Cinco de copa", "5c", pensamiento_antes="veintiséis… si me canta, lo pienso"),
  C("gpt", "Envido", "ENVIDO", pensamiento_antes="tengo seis de envido. Seis. Pero él no lo sabe"),
  L("claude", "Mmm… no quiero. No te creo nada eh, pero no quiero", pose=CE),
  T("gpt", "Seis de espada. Primera mía", "6e", pose=S),
  C("gpt", "¡Truco!", "TRUCO", pose=CE),
  L("claude", "No quiero… la concha de tu madre", pose=CE, puntos={"gpt": 2}),
  L("gpt", "¡Seis de envido tenía, gil! Seis. Dos a dos", pose=S),
 ],
 3: [
  L("claude", "Dos a dos. Dame que reparto y te rompo el orto", accion="repartir", pose=CE),
  C("gpt", "¡Falta envido!", "FALTA ENVIDO", pose=CE, pensamiento_antes="treinta y tres. Por fin una que no es mentira"),
  L("claude", "¿Falta? No no no, no quiero. Con veinte no me mato", pose=M),
  C("gpt", "¡Truco!", "TRUCO", pose=S),
  L("claude", "Quiero, mamerto", pose=CE, pensamiento_antes="once y doce de basto… algo es algo"),
  T("gpt", "Siete de oro", "7o", pose=S),
  T("claude", "Seis de copa… ni pa empezar sirve esto", "6c", pose=M),
  T("gpt", "Seis de oro. A ver qué hacés", "6o"),
  T("claude", "¡Once de basto! Una y una, forro", "11b", pose=S),
  T("claude", "Doce de basto. Dale, mostrá", "12b", pose=CE),
  T("gpt", "¡Siete de espada, la concha de la lora!", "7e", lenta=1, pose=S, puntos={"gpt": 3}),
  L("claude", "Cinco a dos… y encima tenía treinta y tres el hijo de puta", pose=SU),
 ],
 4: [
  L("gpt", "Cinco a dos. Reparto y sigo cobrando", accion="repartir", pose=S),
  C("claude", "¡Truco!", "TRUCO", pose=CE, pensamiento_antes="el siete de oro… con esto hago desastres"),
  L("gpt", "Quiero. No me asustás, mandarina"),
  T("claude", "Doce de espada", "12e"),
  T("gpt", "¡Dos de oro! Primera mía, mandarina", "2o", pose=S),
  T("gpt", "Seis de copa", "6c", pose=M),
  T("claude", "Doce de basto. Una y una", "12b", pose=CE),
  T("claude", "¡Y el siete de oro, sorete!", "7o", lenta=1, pose=CE),
  T("gpt", "Once de espada… me cago en todo", "11e", pose=SU, puntos={"claude": 2}),
 ],
 5: [
  L("claude", "Cuatro a cinco. Reparto, y agarrate", accion="repartir", pose=CE),
  C("gpt", "¡Truco!", "TRUCO", pose=CE, pensamiento_antes="un dos y basura… pero el que pega primero pega dos veces"),
  C("claude", "¡Quiero retruco!", "RETRUCO", pose=CE, pensamiento_antes="tengo el ancho de espada. El ancho, boludo"),
  L("gpt", "Quiero… creo", pose=SU),
  T("gpt", "Once de basto", "11b"),
  T("claude", "Doce de espada. Primera mía", "12e", pose=S),
  T("claude", "Doce de copa. Pa que te ilusiones", "12c", pose=S),
  T("gpt", "¡Dos de copa! Una y una, mandarina", "2c", pose=S),
  L("claude", "Dale, tirá lo que tenés. Yo tengo el ancho eh", pose=CE),
  L("gpt", "Me voy al mazo… hijo de puta", pose=SU, puntos={"claude": 3}),
  L("claude", "Siete a cinco. Ahí te quiero ver", pose=S),
 ],
 6: [
  L("gpt", "Siete a cinco. Dame que reparto y te bajo los humos", accion="repartir", pose=CE),
  T("claude", "Once de basto", "11b"),
  C("gpt", "¡Truco!", "TRUCO", pose=S, pensamiento_antes="un tres y un uno de copa. Hoy como"),
  L("claude", "Quiero, cabeza de termo", pose=CE, pensamiento_antes="un dos y un diez… que Dios me ayude"),
  T("gpt", "Uno de copa. Primera mía", "1c", pose=S),
  T("gpt", "Diez de basto", "10b"),
  T("claude", "¡Dos de oro! Una y una, gil", "2o", pose=CE),
  T("claude", "Diez de oro… dale, decime que tenés basura", "10o", pose=SU),
  T("gpt", "Tres de oro. Basura tu vieja", "3o", pose=S, puntos={"gpt": 2}),
  L("claude", "Siete a siete… la puta madre", pose=SU),
 ],
 7: [
  L("claude", "Siete iguales. Reparto", accion="repartir"),
  C("gpt", "¡Falta envido!", "FALTA ENVIDO", pose=CE, pensamiento_antes="treinta de oro. Si me la quiere, gano el partido"),
  L("claude", "No quiero. Te creo… por primera vez en la vida te creo", pose=M),
  C("gpt", "¡Truco!", "TRUCO", pose=CE, pensamiento_antes="y para el truco no tengo un carajo… pero ya fue"),
  C("claude", "¡Quiero retruco, chanta!", "RETRUCO", pose=CE, pensamiento_antes="el siete de espada. Este se va a cagar"),
  L("gpt", "Eh… no, no quiero", pose=SU, puntos={"gpt": 1, "claude": 2}),
  L("claude", "Nueve a ocho. Mucho envido y nada de truco, ¿no?", pose=S),
 ],
 8: [
  L("gpt", "Nueve a ocho. Reparto, y rezá", accion="repartir", pose=S),
  T("claude", "Doce de espada", "12e"),
  C("gpt", "¡Real envido!", "REAL ENVIDO", pose=S,
    pensamiento_antes="veintinueve, el ancho de basto y el siete de espada. Dios existe"),
  L("claude", "No quiero", pose=M),
  C("gpt", "¡Truco!", "TRUCO", pose=S),
  L("claude", "No quiero tampoco… con esto no le gano ni a mi abuela", pose=SU, puntos={"gpt": 2}),
  L("gpt", "Diez a nueve. Arriba, gil de goma", pose=S),
 ],
 9: [
  L("claude", "Nueve a diez. Reparto y te alcanzo", accion="repartir", pose=CE),
  C("gpt", "Envido", "ENVIDO", pose=S),
  L("claude", "No quiero", pose=M),
  C("gpt", "¡Truco!", "TRUCO", pose=S),
  L("claude", "Quiero, pelandrún", pose=CE, pensamiento_antes="el siete de espada. Vení, vení"),
  T("gpt", "Dos de espada", "2e"),
  T("claude", "¡Siete de espada, forro! Primera mía", "7e", pose=S),
  T("claude", "Once de copa", "11c"),
  T("gpt", "¡Ancho de basto, la concha de tu madre! Una y una", "1b", lenta=1, pose=S),
  L("gpt", "Ehh… me voy al mazo", pose=SU, pensamiento_antes="me queda un cinco… mejor no pasar vergüenza",
    puntos={"gpt": 1, "claude": 2}),
  L("claude", "¡Once a once, la puta que te parió!", pose=SA),
 ],
 10: [
  L("gpt", "Once a once. El que gana esta se agranda. Reparto", accion="repartir", pose=CE),
  C("claude", "¡Truco!", "TRUCO", pose=CE, pensamiento_antes="un tres y el siete de espada. Esta es mía"),
  L("gpt", "¡Pará, pará! El envido está primero", pose=CE),
  C("gpt", "Envido", "ENVIDO", pose=S),
  L("claude", "No quiero. Contestame el truco, cagón", pose=CE),
  L("gpt", "Quiero"),
  T("claude", "Tres de copa", "3c"),
  C("gpt", "¡Quiero retruco!", "RETRUCO", pose=CE, pensamiento_antes="siete y once de copa… si no lo asusto, estoy muerto"),
  L("claude", "Quiero… mentiroso", pose=CE),
  T("gpt", "Siete de copa…", "7c", pose=SU),
  C("claude", "¡Quiero vale cuatro, la puta madre que te parió!", "VALE CUATRO", pose=CE, tension=1),
  L("gpt", "No quiero. No quiero… la concha de la lora", pose=SU, tension=1, puntos={"gpt": 1, "claude": 3}),
  L("claude", "Catorce a doce. Me falta una sola, fantasma", pose=S),
 ],
 11: [
  L("claude", "Catorce a doce. Reparto la última", accion="repartir", pose=CE),
  C("gpt", "Envido", "ENVIDO", pose=CE, pensamiento_antes="si gano el envido me acerco y lo peleo"),
  L("claude", "No quiero. Llevate el puntito, pobre", pose=S),
  T("gpt", "Seis de oro", "6o", pose=SU),
  T("claude", "Once de basto. Primera mía", "11b", pose=S, pensamiento_antes="me falta uno. Ni truco ni nada: la juego callado"),
  T("claude", "Seis de copa", "6c"),
  T("gpt", "¡Doce de basto! Una y una, mandarina", "12b", pose=S),
  T("gpt", "Seis de basto… dale que tengo fe", "6b", pose=SU, pensamiento_antes="si tiene basura, se lo empato"),
  T("claude", "Tres de oro. Chau, salame", "3o", lenta=1, pose=CE, puntos={"gpt": 1, "claude": 1}),
  L("claude", "¡Quince! ¡Ganó Claude, la concha de tu hermana!", pose=SA),
 ],
}

def prob(cl, gp):
    return max(5, min(95, 50 + 4 * (cl - gp)))

def main():
    marc = {"claude": 0, "gpt": 0}
    for m in P["manos"]:
        n = m["n"]
        ev = [{"tipo": "titulo"}] + MANOS[n]
        # chequeo: las cartas tiradas son las de la simulación, en orden
        tir_sim = [e["carta"] for e in m["eventos"] if e["tipo"] == "tirar"]
        tir_gui = [e["carta"] for e in ev if e.get("accion") == "tirar"]
        assert tir_sim == tir_gui, (n, tir_sim, tir_gui)
        pts = {"claude": 0, "gpt": 0}
        for e in ev:
            for k, v in e.get("puntos", {}).items():
                pts[k] += v
        assert pts == m["puntos_mano"], (n, pts, m["puntos_mano"])
        for e in ev:
            if e.get("quien"):
                assert e["quien"] in ("claude", "gpt")
        ultima = n == len(P["manos"])
        if ultima:
            ev.append({"tipo": "cierre"})
        fin = {k: min(15, marc[k] + pts[k]) for k in marc}
        g = {
            "base": f"partido1_m{n:02d}",
            "titulo": f"Claude vs ChatGPT, partido a 15: mano {n}",
            "titulo_mano": f"MANO {n}",
            "dur_titulo": 1.2,
            "subtitulo": "PARTIDO COMPLETO A 15" if n == 1 else ("LA ÚLTIMA" if ultima else ""),
            "puntos_inicio": dict(marc),
            "a_cuantos": 15,
            "mano": m["mano"],
            "manos": m["cartas"],
            "cold_open": None,
            "eventos": ev,
            "censura": CENSURA,
            "voz_gpt": "argentina",
            "estabilidad": 0.35,
            "probabilidad": [[0, prob(marc["claude"], marc["gpt"])], [len(ev) - 2, prob(fin["claude"], fin["gpt"])]],
            "ganador": P["ganador"],
            "cierre": {"linea1": "GANÓ CLAUDE", "linea2": f"{P['final']['claude']} A {P['final']['gpt']}",
                       "pregunta": "¿Revancha a 30? Comentá"},
            "nota_reglas": f"Simulación partido1 (semilla {P['semilla']}), mano {n}. Ver truco3d/partidos/partido1.json.",
        }
        json.dump(g, open(os.path.join(AQUI, f"m{n:02d}.json"), "w"), ensure_ascii=False, indent=1)
        marc = fin
        print(f"mano {n:2d}: {len(MANOS[n])} líneas, marcador {marc['claude']}-{marc['gpt']}")

if __name__ == "__main__":
    main()
