"""Partido 5 (revancha), "truco en el patio", estilo Santi Fiorino (Valentín eligió el estilo el 15/12), a 15, 1920x1080.

SIN GUION EN LAS JUGADAS: cartas al azar y cada decisión la tomó el cerebro (truco3d/partido.py, semilla 124802,
ya con el arreglo del 15/12: nadie sube a una falta que vale menos que lo cantado). Acá solo se escriben las frases y
los pensamientos ENCIMA de lo que pasó; el script valida cartas, orden de tiradas, cantos y marcador contra
truco3d/partidos/partido5.json, y después hay que correr truco3d/revisar_puntos.py (falta envido y marcadores dichos).

Uso: python3 truco3d/guiones/partido5/armar.py  → m00.json … m09.json al lado de este archivo.
"""
import json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(AQUI, "..", "..", "partidos", "partido5.json")))
CENSURA = {"puta": "p*ta", "concha": "c*ncha", "pelotudo": "pel*tudo", "mierda": "m*erda", "carajo": "c*rajo",
           "orto": "*rto", "forro": "f*rro"}

def L(quien, texto, **kw):
    return dict(quien=quien, texto=texto, **kw)

def T(quien, texto, carta, **kw):
    return dict(quien=quien, texto=texto, accion="tirar", carta=carta, **kw)

def C(quien, texto, canto, **kw):
    return dict(quien=quien, texto=texto, canto=canto, **kw)

S, M, CE, SU, SA = {"sonrisa": 1}, {"mirada": 1}, {"ceja": 1}, {"sudor": 1, "mirada": 1}, {"sonrisa": 1, "salto": 1}
PA = "pensamiento_antes"
APODO = {"claude": "EL CALCULADOR", "gpt": "EL CHAMUYERO"}

INTRO = [
    L("narrador", "Domingo otra vez, mismo patio. La semana pasada el Calculador ganó dieciséis a catorce, y el "
                  "Chamuyero no durmió.", plano="wide_pre"),
    L("narrador", "Claude… El Calculador. Viene de ganar y se le nota.",
      plano="cu_claude", rotulo={"q": "claude", "l1": "CLAUDE", "l2": "EL CALCULADOR"}),
    L("narrador", "ChatGPT… El Chamuyero. Pidió la revancha, y esta vez dice que viene a mentir el doble.",
      plano="cu_gpt", rotulo={"q": "gpt", "l1": "CHATGPT", "l2": "EL CHAMUYERO"}),
    L("narrador", "A quince, sin flor. Y los tantos, en la mesa: si no se muestran, no valen.", plano="mesa"),
]

MANOS = {
 1: [
  L("claude", "Revancha. Cortá, que reparto yo", accion="repartir", pose=CE),
  C("gpt", "Envido", "ENVIDO", pose=S, **{PA: "veintiséis. De mano y en la primera, se canta"}),
  C("claude", "Envido, envido", "ENVIDO ENVIDO", pose=CE, **{PA: "cinco y siete de basto. Treinta y dos. Que venga"}),
  L("gpt", "Quiero", pose=CE, **{PA: "¿envido, envido? O tiene, o me está pescando. Veintiséis no es poco"}),
  L("gpt", "Veintiséis", pose=S),
  L("claude", "Treinta y dos, Chamuyero", pose=SA, puntos={"claude": 4}),
  T("gpt", "Diez de basto", "10b", pose=SU),
  C("claude", "Truco", "TRUCO", pose=CE, **{PA: "un dos de copa. Con el dos le gano a cualquier figura"}),
  L("gpt", "No quiero", pose=SU, puntos={"claude": 1}, **{PA: "un seis y un diez. Ni en pedo"}),
  L("claude", "Cinco a cero. ¿Esta era la revancha?", pose=S),
 ],
 2: [
  L("gpt", "Cinco a cero. Reparto yo, y se terminó la joda", accion="repartir", pose=CE),
  T("claude", "Cinco de oro", "5o", **{PA: "ancho de basto, un once y un cinco. Abro con el cinco"}),
  C("gpt", "¡Truco!", "TRUCO", pose=S, **{PA: "un dos, un tres y un doce. Esta es mía y se tiene que ir"}),
  L("claude", "No quiero", pose=M, puntos={"gpt": 1},
    **{PA: "el ancho gana una sola. La primera ya la pierdo, y con el once no gano nada"}),
  L("gpt", "Cinco a uno. Arrancó el Chamuyero", pose=SA),
 ],
 3: [
  L("claude", "Cinco a uno. Reparto", accion="repartir", pose=S),
  C("gpt", "Envido", "ENVIDO", pose=S, **{PA: "veintisiete. Cuatro y tres de oro"}),
  C("claude", "Real envido", "REAL ENVIDO", pose=CE, tension=1,
    **{PA: "veinticinco nomás. Pero si le subo, capaz se achica"}),
  L("gpt", "Quiero", pose=CE, **{PA: "¿real envido? Este viene mintiendo desde la semana pasada"}),
  L("gpt", "Veintisiete", pose=S),
  L("claude", "Son buenas…", pose=SU, puntos={"gpt": 5}),
  T("gpt", "Cuatro de oro", "4o", pose=S),
  T("claude", "Cinco de copa. Mía", "5c", pose=CE),
  C("claude", "Truco", "TRUCO", pose=CE, tension=1,
    **{PA: "me quedan dos onces. Nada. Pero gané la primera, y eso él no lo sabe"}),
  L("gpt", "No quiero", pose=SU, puntos={"claude": 1}, **{PA: "un tres y un siete de basto. Si tiene un dos, me liquida"}),
  L("claude", "Seis iguales. Con dos onces, Chamuyero", pose=SA),
 ],
 4: [
  L("gpt", "Seis iguales. Reparto", accion="repartir", pose=S),
  C("claude", "Envido", "ENVIDO", pose=CE, **{PA: "siete y dos de espada. Veintinueve"}),
  L("gpt", "Quiero", pose=CE, **{PA: "veintisiete. Que diga él primero"}),
  L("claude", "Veintinueve", pose=S),
  L("gpt", "Son buenas", pose=SU, puntos={"claude": 2}),
  T("claude", "Dos de espada", "2e", pose=M,
    **{PA: "tengo dos doses y el siete de espada. No canto nada: que cante él, voy a la pesca"}),
  C("gpt", "¡Truco!", "TRUCO", pose=S, **{PA: "siete de oro. Le gano el dos de espada, la primera es mía"}),
  L("claude", "Quiero", pose=CE, **{PA: "picó"}),
  T("gpt", "Siete de oro", "7o", pose=SA),
  T("gpt", "Siete de basto", "7b"),
  C("claude", "¡Quiero retruco!", "RETRUCO", pose=CE, tension=1,
    **{PA: "un dos de copa y el siete de espada. Las dos que quedan son mías"}),
  L("gpt", "Quiero", pose=CE),
  C("gpt", "¡Quiero vale cuatro!", "VALE CUATRO", pose=S, tension=1,
    **{PA: "me queda un diez. Si se asusta, los tres son míos"}),
  L("claude", "Quiero", pose=S, tension=1, **{PA: "¿vale cuatro con lo que tiró? Está mintiendo"}),
  T("claude", "Dos de copa", "2c"),
  T("claude", "Y el siete de espada", "7e", lenta=1, pose=CE),
  T("gpt", "Diez de basto…", "10b", pose=SU, puntos={"claude": 4}),
  L("claude", "Doce a seis. ¿Vale cuatro con un diez, Chamuyero?", pose=SA),
 ],
 5: [
  L("claude", "Doce a seis. Reparto", accion="repartir", pose=S),
  C("gpt", "¡Truco!", "TRUCO", pose=S, **{PA: "un tres y dos figuras de copa. Lo apuro de entrada"}),
  L("claude", "Quiero", pose=CE, **{PA: "ancho falso, un dos y un siete de copa. Se queda"}),
  T("gpt", "Diez de copa", "10c"),
  T("claude", "Ancho de oro", "1o", pose=S),
  T("claude", "Siete de copa", "7c", **{PA: "gané la primera. Tiro el siete y me guardo el dos"}),
  T("gpt", "Doce de copa", "12c", pose=CE),
  T("gpt", "Y el tres", "3c", pose=SA),
  T("claude", "Dos de oro… no llega", "2o", pose=SU, puntos={"gpt": 2}),
  L("gpt", "Ocho a doce. Acá estoy", pose=S),
 ],
 6: [
  L("gpt", "Ocho a doce. Reparto yo", accion="repartir", pose=CE),
  C("claude", "Envido", "ENVIDO", pose=CE, **{PA: "veintiséis. Con eso se canta"}),
  C("gpt", "¡Real envido!", "REAL ENVIDO", pose=S, tension=1,
    **{PA: "seis de envido. Pero si le subo, este se va al mazo"}),
  L("claude", "No quiero", pose=M, puntos={"gpt": 2}, **{PA: "si sube, tiene treinta. No me la juego"}),
  T("claude", "Diez de basto", "10b"),
  C("gpt", "¡Truco!", "TRUCO", pose=S, **{PA: "un tres y un doce. Contra un diez, alcanza"}),
  L("claude", "No quiero", pose=SU, puntos={"gpt": 1}, **{PA: "un doce y un seis. No le gano a nada"}),
  L("gpt", "Once a doce. Y con seis de envido, Calculador", pose=SA),
 ],
 7: [
  L("claude", "¿Con seis? Doce a once. Reparto", accion="repartir", pose=SU),
  C("gpt", "Envido", "ENVIDO", pose=S, **{PA: "veintiséis. Me pongo doce iguales"}),
  L("claude", "No quiero", pose=M, puntos={"gpt": 1}, **{PA: "cuatro de envido. Ni loco"}),
  C("gpt", "¡Y truco!", "TRUCO", pose=S, tension=1, **{PA: "un dos, un seis y un diez. Ya me creyó una, que me crea otra"}),
  L("claude", "Quiero", pose=CE, **{PA: "dos doses y un cuatro. Esta no me la corre"}),
  T("gpt", "Diez de basto", "10b"),
  T("claude", "Dos de basto", "2b", pose=S),
  T("claude", "Cuatro de copa", "4c"),
  T("gpt", "Seis de basto", "6b", pose=CE),
  T("gpt", "Dos de copa", "2c", pose=S),
  T("claude", "Dos de espada. Parda… y la primera es mía", "2e", pose=SA, puntos={"claude": 2}),
  L("claude", "Catorce a doce. Me falta uno", pose=S),
 ],
 8: [
  L("gpt", "Catorce a doce. Reparto", accion="repartir", pose=CE),
  C("claude", "¡Falta envido!", "FALTA ENVIDO", pose=CE, tension=1,
    **{PA: "siete de envido. Pero la falta vale uno: si no la quiere, gané el partido"}),
  L("gpt", "Quiero", pose=CE, tension=1, **{PA: "veintiocho. ¿Una falta de entrada con lo que tiene? Ni ahí le creo"}),
  L("claude", "Siete…", pose=SU),
  L("gpt", "Veintiocho, Calculador", pose=SA, puntos={"gpt": 1}),
  T("claude", "Seis de copa", "6c", pose=SU),
  C("gpt", "¡Truco!", "TRUCO", pose=S, tension=1, **{PA: "le falta uno. Si voy abajo, el truco se canta sí o sí"}),
  L("claude", "No quiero", pose=M, puntos={"gpt": 1}, **{PA: "un once y un siete de oro. No me alcanza"}),
  L("gpt", "Catorce iguales. La que viene, define", pose=S),
 ],
 9: [
  L("claude", "Catorce iguales. La última. Reparto", accion="repartir", pose=CE),
  C("gpt", "¡Falta envido!", "FALTA ENVIDO", pose=S, tension=1,
    **{PA: "veintiséis. La falta vale el partido. Que la quiera, si se anima"}),
  L("claude", "Quiero", pose=SU, tension=1, **{PA: "tres de envido. Si no la quiero, ya ganó. No hay nada que pensar"}),
  L("gpt", "Veintiséis", pose=S),
  L("claude", "Son buenas…", pose=SU, puntos={"gpt": 1}),
  C("gpt", "¡Y truco!", "TRUCO", pose=S),
  L("claude", "Quiero", pose=CE),
  C("claude", "¡Quiero retruco!", "RETRUCO", pose=CE, tension=1,
    **{PA: "ancho de basto, un tres y el ancho falso. Si se va sin mostrar los tantos, no valen"}),
  L("gpt", "Quiero", pose=CE),
  T("gpt", "Ancho de oro", "1o"),
  T("claude", "Tres de oro", "3o", pose=S),
  T("claude", "Ancho de copa", "1c", pose=CE),
  L("gpt", "Me voy al mazo", pose=M, **{PA: "un doce y un cinco. Este partido ya lo tengo"}),
  L("claude", "¡Pará! Mostrá los tantos, que si no, no valen", pose=CE, tension=1),
  L("gpt", "¡Quince a catorce! Los tantos se anotan primero, Calculador", pose=SA),
 ],
}

def prob(cl, gp):
    return max(5, min(95, 50 + 4 * (cl - gp)))

NUM = {25: "veinticinco", 26: "veintiséis", 27: "veintisiete", 28: "veintiocho", 29: "veintinueve", 30: "treinta",
       31: "treinta y uno", 32: "treinta y dos", 33: "treinta y tres"}
PAL = {"o": "oro", "c": "copa", "e": "espada", "b": "basto"}

def cartas_del_tanto(cartas):
    """Las cartas que forman el envido (dos del mismo palo, o la más alta si no hay par)."""
    val = lambda c: 0 if int(c[:-1]) >= 10 else int(c[:-1])
    mejor, par = -1, None
    for i in range(3):
        for j in range(i + 1, 3):
            a, b = cartas[i], cartas[j]
            if a[-1] == b[-1] and 20 + val(a) + val(b) > mejor:
                mejor, par = 20 + val(a) + val(b), [a, b]
    return par or [max(cartas, key=val)]

def tantos_en_mesa(n, ev, sim):
    """16/12 (Valentín): al terminar la mano, el que ganó el envido MUESTRA el tanto en la mesa y recién ahí se anota.
    (Reglamento de los Juegos Bonaerenses, 7.7: si se va sin mostrar, pierde los tantos y pasan al rival.)"""
    mo = next((e for e in sim["eventos"] if e["tipo"] == "mostrar"), None)
    if not mo:
        return ev
    q, tanto = mo["quien"], mo["tanto"]
    val = next(e["suma"] for e in sim["eventos"] if e["tipo"] == "puntos" and e["por"] == "envido")
    jugadas = {e["carta"] for e in ev if e.get("accion") == "tirar"}
    tc = cartas_del_tanto(sim["cartas"][q])
    bajar = [c for c in tc if c not in jugadas]
    # el punto del envido sale de la línea donde se dijo el tanto y pasa a cuando se muestra
    for e in ev:
        if e.get("puntos") == {q: val}:
            del e["puntos"]
            break
    else:
        raise AssertionError((n, "no encontré los puntos del envido"))
    texto = f"{NUM[tanto].capitalize()} en mesa" if bajar else f"Las de mesa: {NUM[tanto]}"
    linea = L(q, texto, accion="mostrar", cartas=bajar, tanto=tanto, puntos={q: val}, idx=900, pose=S)
    return ev[:-1] + [linea] + ev[-1:]

def base_guion(n):
    return {"formato": "h", "set": "patio", "estilo_video": "santi", "bebida": "fernet", "apodos": APODO,
            "a_cuantos": 15, "censura": CENSURA, "voz_gpt": "argentina", "voz_narrador": "argentina_relator",
            "estabilidad": 0.35, "cold_open": None, "ganador": P["ganador"], "estilo": "minimal",
            "render": {"alta": [1920, 1080, 32], "baja": [1920, 1080, 12]},
            "creditos": "Jugadas sin guion: cartas al azar · diálogos escritos después"}

def main():
    sim = {m["n"]: m for m in P["manos"]}
    g = base_guion(0)
    g.update({"base": "partido5_m00", "titulo": "Truco en el patio: la revancha", "intro": True,
              "puntos_inicio": {"claude": 0, "gpt": 0}, "mano": sim[1]["mano"], "manos": sim[1]["cartas"],
              "eventos": INTRO, "probabilidad": [[0, 50]]})
    json.dump(g, open(os.path.join(AQUI, "m00.json"), "w"), ensure_ascii=False, indent=1)
    marc = {"claude": 0, "gpt": 0}
    for n, ev in MANOS.items():
        m = sim[n]
        ev = [{"tipo": "titulo"}] + [dict(e, idx=e.get("idx", k + 1)) for k, e in enumerate(ev)]
        ev = tantos_en_mesa(n, ev, m)
        tir = [(e["quien"], e["carta"]) for e in ev if e.get("accion") == "tirar"]
        sim_tir = [(e["quien"], e["carta"]) for e in m["eventos"] if e["tipo"] == "tirar"]
        assert tir == sim_tir, (n, tir, sim_tir)
        cantos = [e["canto"] for e in ev if e.get("canto")]
        sim_c = [e["canto"] for e in m["eventos"] if e["tipo"] == "canto"]
        assert cantos == sim_c, (n, cantos, sim_c)
        pts = {"claude": 0, "gpt": 0}
        for e in ev:
            for k, v in e.get("puntos", {}).items():
                pts[k] += v
        fin = {k: marc[k] + pts[k] for k in marc}          # 16/12: sin tope en 15
        assert fin == m["marcador"], (n, fin, m["marcador"])
        assert m["mano"] != ev[1]["quien"], (n, "reparte el pie")
        ultima = n == max(MANOS)
        if ultima:
            ev.append({"tipo": "cierre"})
        gan = P["ganador"]
        g = base_guion(n)
        g.update({
            "base": f"partido5_m{n:02d}",
            "titulo": f"Truco en el patio, mano {n}",
            "titulo_mano": f"MANO {n}",
            "dur_titulo": 1.1,
            "subtitulo": "LA ÚLTIMA" if ultima else "",
            "puntos_inicio": dict(marc),
            "mano": m["mano"],
            "manos": m["cartas"],
            "eventos": ev,
            "probabilidad": [[0, prob(marc["claude"], marc["gpt"])], [len(ev) - 2, prob(fin["claude"], fin["gpt"])]],
            "cierre": {"linea1": f"GANÓ {'CLAUDE' if gan == 'claude' else 'CHATGPT'}",
                       "linea2": f"{fin[gan]} A {fin['gpt' if gan == 'claude' else 'claude']}",
                       "pregunta": "¿Revancha? Comentá"},
            "nota_reglas": f"partido5 (semilla {P['semilla']}), mano {n}: jugadas del cerebro sin tocar.",
        })
        json.dump(g, open(os.path.join(AQUI, f"m{n:02d}.json"), "w"), ensure_ascii=False, indent=1)
        marc = fin
        print(f"mano {n}: {len(ev)} eventos, marcador {marc['claude']}-{marc['gpt']}")

if __name__ == "__main__":
    main()
