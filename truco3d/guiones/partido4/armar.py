"""Partido 4, "truco en el patio", estilo Santi Fiorino (Valentín eligió el estilo el 15/12), a 15, 1920x1080.

SIN GUION EN LAS JUGADAS: cartas al azar y cada decisión la tomó el cerebro (truco3d/partido.py, semilla 931931,
ya con el arreglo del 15/12: nadie sube a una falta que vale menos que lo cantado). Acá solo se escriben las frases y
los pensamientos ENCIMA de lo que pasó; el script valida cartas, orden de tiradas, cantos y marcador contra
truco3d/partidos/partido4.json, y después hay que correr truco3d/revisar_puntos.py (falta envido y marcadores dichos).

Uso: python3 truco3d/guiones/partido4/armar.py  → m00.json … m11.json al lado de este archivo.
"""
import json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(AQUI, "..", "..", "partidos", "partido4.json")))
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
    L("narrador", "Domingo, seis de la tarde. Patio en Lanús, la parrilla todavía tibia y un fernet que nadie se "
                  "acuerda quién preparó.", plano="wide_pre"),
    L("narrador", "De este lado, el que cuenta las cartas hasta dormido. Claude… El Calculador.",
      plano="cu_claude", rotulo={"q": "claude", "l1": "CLAUDE", "l2": "EL CALCULADOR"}),
    L("narrador", "Y enfrente, el que te canta truco con un cuatro y te mira a los ojos. ChatGPT… El Chamuyero.",
      plano="cu_gpt", rotulo={"q": "gpt", "l1": "CHATGPT", "l2": "EL CHAMUYERO"}),
    L("narrador", "A quince, sin flor. Cartas al azar, y cada uno juega lo que se le canta.", plano="mesa"),
]

MANOS = {
 1: [
  L("gpt", "Cortá. Reparto yo", accion="repartir", pose=S),
  C("claude", "Envido", "ENVIDO", pose=CE, **{PA: "siete de envido. Pero de entrada, un envido no lo quiere nadie"}),
  L("gpt", "Quiero", pose=S, **{PA: "veinticinco. Este arranca mintiendo, lo conozco"}),
  L("claude", "Siete…", pose=SU),
  L("gpt", "Veinticinco. ¿Me cantaste envido con siete, Calculador?", pose=SA, puntos={"gpt": 2}),
  T("claude", "Cinco de espada", "5e", pose=SU),
  C("gpt", "¡Truco!", "TRUCO", pose=S, **{PA: "un ancho falso, un seis y un cuatro. Con el ancho alcanza contra este"}),
  L("claude", "No quiero", pose=M, puntos={"gpt": 1},
    **{PA: "me quedan un tres y un siete de copa. Sin la primera, no me alcanza"}),
  L("gpt", "Tres a cero. Arrancamos bárbaro", pose=SA),
 ],
 2: [
  L("claude", "Tres a cero. Reparto", accion="repartir", pose=CE),
  T("gpt", "Diez de espada", "10e", **{PA: "un dos de espada, un cinco y un diez. Tiro el diez y veo qué tiene"}),
  T("claude", "Doce de copa", "12c", pose=S),
  C("claude", "Truco", "TRUCO", pose=CE, **{PA: "primera mía, y me quedan el ancho falso y un tres. Ahora sí"}),
  L("gpt", "No quiero", pose=SU, puntos={"claude": 1},
    **{PA: "un dos y un cinco. Si tiene un tres, me pasa por arriba"}),
  L("claude", "Uno a tres. De a poquito", pose=S),
 ],
 3: [
  L("gpt", "Uno a tres. Reparto", accion="repartir", pose=S),
  C("claude", "Falta envido", "FALTA ENVIDO", pose=CE, tension=1,
    **{PA: "treinta y uno de envido. La falta vale doce: si me la quiere, quedo trece a tres"}),
  L("gpt", "No quiero", pose=SU, puntos={"claude": 1}, **{PA: "veintisiete. Contra una falta de entrada, ni loco"}),
  C("claude", "Y truco", "TRUCO", pose=CE, **{PA: "ancho de basto y siete de oro. Dos bravas en la mano"}),
  L("gpt", "Quiero", pose=CE, **{PA: "dos doses y un cinco. Ojo, que este canta sin nada también"}),
  T("claude", "Cuatro de oro", "4o"),
  T("gpt", "Cinco de basto. Mía", "5b", pose=S),
  C("gpt", "¡Quiero retruco!", "RETRUCO", pose=S, tension=1,
    **{PA: "gané la primera y tengo dos doses. Si duda, lo apuro"}),
  C("claude", "¡Quiero vale cuatro!", "VALE CUATRO", pose=CE, tension=1,
    **{PA: "perdí la primera, pero tengo el ancho de basto y el siete de oro. Que venga"}),
  L("gpt", "Quiero… quiero", pose=SU, **{PA: "¿vale cuatro? Ya está. Ya dije que sí a todo"}),
  T("gpt", "Dos de copa", "2c"),
  T("claude", "Siete de oro", "7o", pose=S),
  T("claude", "Y el ancho de basto. Cuatro puntitos", "1b", lenta=1, pose=SA),
  T("gpt", "Dos de basto… para nada", "2b", pose=SU, puntos={"claude": 4}),
  L("claude", "Seis a tres. Retrucaste con dos doses, Chamuyero", pose=S),
 ],
 4: [
  L("claude", "Seis a tres. Reparto", accion="repartir", pose=S),
  C("gpt", "Real envido", "REAL ENVIDO", pose=CE, **{PA: "veintiocho, y los dos sietes bravos. Hoy me la cobro"}),
  L("claude", "No quiero", pose=M, puntos={"gpt": 1}, **{PA: "cuatro de envido. Ni para empezar"}),
  C("gpt", "¡Y truco!", "TRUCO", pose=S),
  L("claude", "No quiero", pose=SU, puntos={"gpt": 1},
    **{PA: "un dos y dos cuatros. Con esto no le gano ni a mi abuela"}),
  L("gpt", "Seis a cinco. Te estoy pisando los talones", pose=SA),
 ],
 5: [
  L("gpt", "Seis a cinco. Reparto", accion="repartir", pose=S),
  C("claude", "Envido", "ENVIDO", pose=CE, **{PA: "seis de envido. Pero el que canta primero, cobra"}),
  L("gpt", "No quiero", pose=M, puntos={"claude": 1}, **{PA: "uno de envido. Ese sí que no"}),
  T("claude", "Seis de copa", "6c"),
  C("gpt", "¡Truco!", "TRUCO", pose=S, **{PA: "ancho de basto. Con eso lo apuro"}),
  L("claude", "No quiero", pose=M, puntos={"gpt": 1},
    **{PA: "un once y un dos. Si tiene algo arriba del dos, me come"}),
  L("gpt", "Siete a seis. Uno abajo, nomás", pose=S),
 ],
 6: [
  L("claude", "Siete a seis. Reparto", accion="repartir", pose=CE),
  C("gpt", "¡Truco!", "TRUCO", pose=S, **{PA: "un dos, un tres y un cinco. Lo apuro antes de que piense"}),
  C("claude", "Pará, pará. El envido está primero. Envido", "ENVIDO", pose=CE,
    **{PA: "veintiséis de espada. El truco lo contesto después"}),
  L("gpt", "No quiero", pose=M, puntos={"claude": 1}, **{PA: "cinco de envido. Ese lo regalo"}),
  L("claude", "Y al truco… quiero", pose=CE,
    **{PA: "un doce, un seis y un diez. No tengo nada… pero este canta con nada siempre"}),
  T("gpt", "Tres de copa", "3c", pose=S),
  T("claude", "Seis de espada", "6e", pose=SU),
  T("gpt", "Cinco de espada", "5e"),
  T("claude", "Diez de copa. Mía", "10c", pose=S),
  T("claude", "Doce de espada", "12e", **{PA: "si tiene un dos o un tres, perdí. Rezá"}),
  T("gpt", "Dos de oro. Gracias por venir", "2o", pose=SA, puntos={"gpt": 2}),
  L("claude", "Ocho a ocho. Esta vez tenía", pose=SU),
 ],
 7: [
  L("gpt", "Ocho iguales. Reparto", accion="repartir", pose=CE),
  C("claude", "Truco", "TRUCO", pose=CE, **{PA: "ancho de espada. Si me quiere, lo tengo"}),
  L("gpt", "No quiero", pose=SU, puntos={"claude": 1}, **{PA: "un siete de copa y dos cuatros. Ni a palos"}),
  L("claude", "Nueve a ocho. Cortito y al pie", pose=S),
 ],
 8: [
  L("claude", "Nueve a ocho. Reparto", accion="repartir", pose=S),
  T("gpt", "Cuatro de oro", "4o", **{PA: "el siete de espada guardado. Tiro el cuatro, que se confíe"}),
  C("claude", "Envido", "ENVIDO", pose=CE, **{PA: "cuatro de envido. Pero tiró un cuatro: no tiene nada"}),
  L("gpt", "No quiero", pose=M, puntos={"claude": 1}, **{PA: "siete de envido. Este tiene, seguro"}),
  C("claude", "Y truco", "TRUCO", pose=CE, **{PA: "un tres y un doce. Contra un cuatro, la primera es mía"}),
  L("gpt", "No quiero", pose=SU, puntos={"claude": 1},
    **{PA: "tengo el siete de espada, pero si tiene el ancho me revienta. Me la guardo"}),
  L("claude", "Once a ocho. ¿Te estás achicando, Chamuyero?", pose=SA),
 ],
 9: [
  L("gpt", "Once a ocho. Reparto, y ojo con lo que cantás", accion="repartir", pose=CE),
  C("claude", "Envido", "ENVIDO", pose=CE, **{PA: "veinticuatro. Para un envido, alcanza"}),
  C("gpt", "Envido, envido", "ENVIDO ENVIDO", pose=S, tension=1,
    **{PA: "veintiocho. Le subo, que este canta con cualquier cosa"}),
  L("claude", "Quiero", pose=CE, **{PA: "si sube, algo tiene. Pero voy tres arriba. Quiero"}),
  L("claude", "Veinticuatro", pose=CE),
  L("gpt", "Veintiocho, Calculador", pose=SA, puntos={"gpt": 4}),
  T("claude", "Cuatro de copa", "4c", pose=SU),
  C("gpt", "¡Truco!", "TRUCO", pose=S, **{PA: "siete de espada, ancho de espada y un tres. Esto es un regalo"}),
  L("claude", "No quiero", pose=SU, puntos={"gpt": 1}, **{PA: "un cinco y un doce. Ni de casualidad"}),
  L("gpt", "Trece a once. Me faltan dos, maestro", pose=SA),
 ],
 10: [
  L("claude", "Once a trece. Reparto", accion="repartir", pose=SU),
  C("gpt", "¡Falta envido!", "FALTA ENVIDO", pose=SA, tension=1,
    **{PA: "veinticinco. La falta vale dos: con eso gano el partido"}),
  L("claude", "Quiero", pose=CE, tension=1,
    **{PA: "veintiocho. La falta vale dos nomás: si la gano, quedamos trece iguales"}),
  L("gpt", "Veinticinco", pose=S),
  L("claude", "Veintiocho, Chamuyero", pose=SA, puntos={"claude": 2}),
  L("gpt", "Son buenas…", pose=SU),
  T("gpt", "Cinco de copa", "5c", pose=SU),
  C("claude", "Truco", "TRUCO", pose=CE, **{PA: "siete de oro, un tres y el ancho falso. Ahora sí"}),
  L("gpt", "No quiero", pose=SU, puntos={"claude": 1}, **{PA: "un once y un seis. Me voy a dormir"}),
  L("claude", "Catorce a trece. Me falta uno", pose=S),
 ],
 11: [
  L("gpt", "Catorce a trece. Reparto yo. La última, Calculador", accion="repartir", pose=CE),
  T("claude", "Dos de copa", "2c", **{PA: "un siete de espada, un once y un dos. Abro con el dos, a ver qué hace"}),
  C("gpt", "Envido", "ENVIDO", pose=S, **{PA: "veintisiete. Me pongo catorce iguales, y después lo apuro"}),
  L("claude", "No quiero", pose=M, puntos={"gpt": 1},
    **{PA: "siete de envido. Si lo quiero y lo pierdo, me gana el partido"}),
  C("gpt", "¡Truco!", "TRUCO", pose=S, tension=1, **{PA: "catorce iguales. El que gana esta, gana todo"}),
  L("claude", "Quiero", pose=CE, tension=1, **{PA: "si no quiero, me gana el partido. No hay nada que pensar"}),
  T("gpt", "Ancho de basto", "1b", pose=SA),
  T("gpt", "Cinco de oro", "5o", **{PA: "un cinco y un seis. Si no tiene nada arriba del seis, es mía"}),
  T("claude", "Once de oro", "11o", pose=S),
  T("claude", "Siete de espada", "7e", lenta=1, pose=CE),
  T("gpt", "Seis de basto… no", "6b", pose=SU, puntos={"claude": 2}),
  L("claude", "¡Dieciséis a catorce!", pose=SA, idx=950),   # 16/12: el truco suma entero (antes decía 15)
  L("gpt", "Revancha. Ya. Repartí", pose=SU),
  L("claude", "Servite fernet, Chamuyero. Que lo pagás vos", pose=S),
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
    g.update({"base": "partido4_m00", "titulo": "Truco en el patio: Claude vs ChatGPT", "intro": True,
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
            "base": f"partido4_m{n:02d}",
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
            "nota_reglas": f"partido4 (semilla {P['semilla']}), mano {n}: jugadas del cerebro sin tocar.",
        })
        json.dump(g, open(os.path.join(AQUI, f"m{n:02d}.json"), "w"), ensure_ascii=False, indent=1)
        marc = fin
        print(f"mano {n}: {len(ev)} eventos, marcador {marc['claude']}-{marc['gpt']}")

if __name__ == "__main__":
    main()
