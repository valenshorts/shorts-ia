"""Partido 3, "truco en el patio", horizontal 16:9 a 15, render nativo 1920x1080.

SIN GUION EN LAS JUGADAS: cartas al azar y cada decisión la tomó el cerebro (truco3d/partido.py, semilla 400293484),
cada jugador viendo solo sus cartas, la mesa y el marcador. Valentín (09/12): "dejala así". Acá solo se escriben
las frases y los pensamientos ENCIMA de lo que pasó; el script valida que las cartas, el orden de las tiradas y el
marcador sean exactamente los de truco3d/partidos/partido3.json.

Uso: python3 truco3d/guiones/partido3/armar.py  → m00.json … m09.json al lado de este archivo.
"""
import json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(AQUI, "..", "..", "partidos", "partido3.json")))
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

INTRO = [
    L("narrador", "Domingo a la tarde, patio de una casa en Ramos Mejía. Terminó el asado y quedaron dos en la mesa.",
      plano="wide_pre"),
    L("narrador", "De este lado, Claude. Juega tranquilo, cuenta todas las cartas, y cuando miente, miente poquito.",
      plano="cu_claude", rotulo={"q": "claude", "l1": "CLAUDE", "l2": "Cuenta todo. Miente poco."}),
    L("narrador", "Y enfrente, ChatGPT. Habla mucho, canta todo, y si le creés, te come vivo.",
      plano="cu_gpt", rotulo={"q": "gpt", "l1": "CHATGPT", "l2": "Canta todo. Miente mucho."}),
    L("narrador", "Truco a quince, sin flor. Esta vez nadie arregló nada: cartas al azar y cada uno juega lo que quiere.",
      plano="mesa"),
]

MANOS = {
 1: [
  L("gpt", "Cortá. Reparto yo", accion="repartir", pose=S),
  C("claude", "Envido", "ENVIDO", pose=CE, **{PA: "veintiséis de entrada. Para arrancar, alcanza"}),
  L("gpt", "No quiero. Tomá, ahí tenés uno", pose=M, puntos={"claude": 1}, **{PA: "siete de envido. Ni en pedo"}),
  T("claude", "Diez de copa", "10c"),
  C("gpt", "¡Truco!", "TRUCO", pose=S, **{PA: "un cinco, un siete de copa y un cuatro. No tengo nada. Justamente por eso"}),
  L("claude", "No quiero", pose=M, puntos={"gpt": 1}, **{PA: "me queda un seis y un dos. No me da para bancarlo"}),
  L("gpt", "Uno a uno. Andá acostumbrándote", pose=SA),
 ],
 2: [
  L("claude", "Uno a uno. Reparto", accion="repartir", pose=CE),
  C("gpt", "Envido", "ENVIDO", pose=CE, **{PA: "tengo seis. Pero si lo canto seguro, se achica"}),
  L("claude", "Quiero", pose=CE, **{PA: "veintiséis. Este canta envido hasta con la boleta de la luz"}),
  L("gpt", "Seis…", pose=SU),
  L("claude", "Veintiséis. ¿Con seis me cantás envido?", pose=S, puntos={"claude": 2}),
  T("gpt", "Doce de copa", "12c", pose=SU),
  C("claude", "Truco", "TRUCO", pose=CE, **{PA: "tengo un tres y un doce de espada. Le gano el doce y me sobra"}),
  L("gpt", "No quiero, no quiero", pose=SU, puntos={"claude": 1}, **{PA: "un seis y un once. Me tiene de hijo"}),
  L("claude", "Cuatro a uno. Seguí mintiendo, que me hace bien", pose=S),
 ],
 3: [
  L("gpt", "Cuatro a uno… dame que reparto", accion="repartir", pose=CE),
  C("claude", "Envido", "ENVIDO", pose=CE, **{PA: "cinco de envido. Pero tengo el ancho de espada. Le meto miedo"}),
  C("gpt", "¡Envido!", "ENVIDO ENVIDO", pose=SA, tension=1, **{PA: "treinta y uno. ¿Me cantás envido a mí? Vení"}),
  L("claude", "No, no quiero", pose=M, puntos={"gpt": 2}, **{PA: "si me lo devuelve así, tiene treinta y pico. Me bajo"}),
  T("claude", "Cinco de basto", "5b"),
  C("gpt", "¡Truco!", "TRUCO", pose=S, **{PA: "un tres, un siete de copa y un cuatro. Lo apuro igual"}),
  L("claude", "No quiero", pose=M, puntos={"gpt": 1},
    **{PA: "tengo el ancho… pero el otro es un cinco. Si tiene un tres y algo, me gana. Me voy"}),
  L("gpt", "¡Cuatro a cuatro! Y vos con el ancho guardado, ¿no?", pose=SA),
 ],
 4: [
  L("claude", "Cuatro a cuatro. Reparto yo", accion="repartir", pose=CE),
  C("gpt", "¡Truco!", "TRUCO", pose=S, **{PA: "dos treses. Esto lo canto de entrada"}),
  L("claude", "Quiero", pose=CE, **{PA: "un ancho falso, un cinco y un once. Algo hay. Vamos a ver qué tiene"}),
  T("gpt", "Tres de basto", "3b", pose=S),
  T("claude", "Cinco de oro. Llevátela", "5o", **{PA: "con el tres no puedo. Le regalo el cinco y guardo el ancho"}),
  T("gpt", "Doce de copa", "12c"),
  T("claude", "Uno de oro. Una y una", "1o", pose=S),
  T("claude", "Once de basto…", "11b", pose=SU),
  T("gpt", "Y el otro tres. Gracias, vuelva prontos", "3o", lenta=1, pose=SA, puntos={"gpt": 2}),
  L("claude", "Seis a cuatro. Dos treses tenía, la puta madre", pose=SU),
 ],
 5: [
  L("gpt", "Seis a cuatro. Reparto, campeón", accion="repartir", pose=S),
  C("claude", "Envido", "ENVIDO", pose=CE, **{PA: "veintiséis otra vez. Lo canto"}),
  L("gpt", "No quiero", pose=M, puntos={"claude": 1}, **{PA: "siete. No me hago el loco"}),
  T("claude", "Cuatro de basto", "4b"),
  C("gpt", "¡Truco!", "TRUCO", pose=CE, **{PA: "tengo el ancho de basto. Ahora sí canto con algo"}),
  L("claude", "No quiero", pose=M, puntos={"gpt": 1}, **{PA: "un dos y un cuatro. Ya me comí uno de estos. Me voy"}),
  L("gpt", "Siete a cinco. Esta vez tenía, eh. Por si te quedaba la duda", pose=S),
 ],
 6: [
  L("claude", "Siete a cinco. Reparto", accion="repartir", pose=CE),
  C("gpt", "Envido", "ENVIDO", pose=S, **{PA: "veintiocho de oro. Este envido es de verdad"}),
  L("claude", "No quiero", pose=M, puntos={"gpt": 1}, **{PA: "seis de envido. No le creo, pero no tengo con qué"}),
  T("gpt", "Cinco de oro", "5o"),
  T("claude", "Seis de copa", "6c", pose=S),
  C("claude", "Truco", "TRUCO", pose=CE, **{PA: "primera mía, y me queda un tres y un ancho falso. Ahora sí"}),
  L("gpt", "No quiero", pose=SU, puntos={"claude": 1}, **{PA: "un diez y un tres. Si tiene un tres también, me pasa por arriba"}),
  L("claude", "Seis a ocho. Te sigo de cerca", pose=S),
 ],
 7: [
  L("gpt", "Ocho a seis. Reparto, y prestá atención", accion="repartir", pose=CE),
  C("claude", "Falta envido", "FALTA ENVIDO", pose=CE, tension=1,
    **{PA: "treinta de envido. Si me la quiere, me pongo arriba. Va la falta"}),
  L("gpt", "No… no quiero", pose=SU, puntos={"claude": 1}, **{PA: "veintiocho. Contra una falta de entrada, no da"}),
  C("claude", "Y truco", "TRUCO", pose=CE, **{PA: "un tres, un ancho falso y un siete. Lo apuro"}),
  C("gpt", "¡Quiero retruco!", "RETRUCO", pose=S, tension=1,
    **{PA: "el ancho de espada y el siete de espada. Me cantaste truco a mí, papá"}),
  L("claude", "Quiero", pose=CE, **{PA: "si retruca, algo tiene. Pero yo tengo el tres. Vamos"}),
  T("claude", "Uno de oro", "1o"),
  T("gpt", "Once de oro. Llevátela", "11o", pose=S, **{PA: "le regalo la primera. Me guardo las dos bravas"}),
  C("claude", "¡Quiero vale cuatro!", "VALE CUATRO", pose=CE, tension=1,
    **{PA: "primera mía y me queda el tres. Si no tiene las dos bravas, es mía"}),
  L("gpt", "Quiero. Tirá", pose=SA),
  T("claude", "Siete de basto", "7b"),
  T("gpt", "Siete de espada", "7e", pose=S),
  T("gpt", "Y el ancho de espada. Cuatro puntitos", "1e", lenta=1, pose=SA),
  T("claude", "Tres de basto… para nada", "3b", pose=SU, puntos={"gpt": 4}),
  L("claude", "Doce a siete. Tenía las dos bravas, la concha de la lora", pose=SU),
 ],
 8: [
  L("claude", "Doce a siete. Reparto", accion="repartir", pose=SU),
  C("gpt", "¡Truco!", "TRUCO", pose=S, **{PA: "el siete de oro y un tres. Estoy a tres de ganar: lo apuro"}),
  C("claude", "Pará, pará. El envido está primero. ¡Falta envido!", "FALTA ENVIDO", pose=CE, tension=1,
    **{PA: "treinta y uno. Si me la quiere, la gano y quedo arriba"}),
  L("gpt", "No quiero", pose=M, puntos={"claude": 1}, **{PA: "veintitrés. Contra una falta, ni loco"}),
  L("claude", "Y al truco… no quiero", pose=SU, puntos={"gpt": 1}, **{PA: "un cinco, un seis y un cuatro. No tengo nada para el truco"}),
  L("gpt", "Trece a ocho. Me faltan dos, maestro", pose=SA),
 ],
 9: [
  L("gpt", "Trece a ocho. Reparto. Andá rezando", accion="repartir", pose=S),
  T("claude", "Once de oro", "11o", **{PA: "siete de envido y un tres. Callado, como si nada"}),
  C("gpt", "¡Falta envido!", "FALTA ENVIDO", pose=SA, tension=1,
    **{PA: "veintinueve. Me faltan dos y la falta vale dos. Se terminó"}),
  L("claude", "Quiero", pose=CE,
    **{PA: "me apura después de que tiré… este miente siempre. Si no la quiero, queda a uno igual"}),
  L("claude", "Siete…", pose=SU),
  L("gpt", "Veintinueve, papá. ¡Quince!", pose=SA, puntos={"gpt": 2}),
  L("claude", "No puede ser. La única vez que dice la verdad…", pose=SU),
  L("gpt", "Quince a ocho. Abrí la cerveza, que la pagás vos", pose=SA),
 ],
}
FINAL_ESPERADO = {1: (1, 1), 2: (4, 1), 3: (4, 4), 4: (4, 6), 5: (5, 7), 6: (6, 8), 7: (7, 12), 8: (8, 13), 9: (8, 15)}

def prob(cl, gp):
    return max(5, min(95, 50 + 4 * (cl - gp)))

def base_guion(n):
    return {"formato": "h", "set": "patio", "a_cuantos": 15, "censura": CENSURA, "voz_gpt": "argentina",
            "voz_narrador": "argentina_relator", "estabilidad": 0.35, "cold_open": None, "ganador": "gpt",
            "estilo": "minimal", "render": {"alta": [1920, 1080, 32], "baja": [1920, 1080, 12]},
            "creditos": "Jugadas sin guion: cartas al azar · diálogos escritos después"}

def main():
    sim = {m["n"]: m for m in P["manos"]}
    g = base_guion(0)
    g.update({"base": "partido3_m00", "titulo": "Truco en el patio: Claude vs ChatGPT", "intro": True,
              "puntos_inicio": {"claude": 0, "gpt": 0}, "mano": sim[1]["mano"], "manos": sim[1]["cartas"],
              "eventos": INTRO, "probabilidad": [[0, 50]]})
    json.dump(g, open(os.path.join(AQUI, "m00.json"), "w"), ensure_ascii=False, indent=1)
    marc = {"claude": 0, "gpt": 0}
    for n, ev in MANOS.items():
        m = sim[n]
        ev = [{"tipo": "titulo"}] + ev
        # las tiradas, en el mismo orden y por el mismo jugador que en la simulación
        tir = [(e["quien"], e["carta"]) for e in ev if e.get("accion") == "tirar"]
        sim_tir = [(e["quien"], e["carta"]) for e in m["eventos"] if e["tipo"] == "tirar"]
        if n == 9:
            sim_tir = sim_tir[:1]       # el partido se terminó con la falta envido; lo demás no se juega en el video
        assert tir == sim_tir, (n, tir, sim_tir)
        # los cantos, en el mismo orden
        cantos = [e["canto"] for e in ev if e.get("canto")]
        sim_c = [e["canto"] for e in m["eventos"] if e["tipo"] == "canto"]
        if n == 9:
            sim_c = sim_c[:1]
        assert cantos == sim_c, (n, cantos, sim_c)
        pts = {"claude": 0, "gpt": 0}
        for e in ev:
            for k, v in e.get("puntos", {}).items():
                pts[k] += v
        fin = {k: min(15, marc[k] + pts[k]) for k in marc}
        assert (fin["claude"], fin["gpt"]) == FINAL_ESPERADO[n] == (m["marcador"]["claude"], m["marcador"]["gpt"]), (n, fin)
        assert m["mano"] != ev[1]["quien"], (n, "reparte el pie")
        ultima = n == max(MANOS)
        if ultima:
            ev.append({"tipo": "cierre"})
        g = base_guion(n)
        g.update({
            "base": f"partido3_m{n:02d}",
            "titulo": f"Truco en el patio, mano {n}",
            "titulo_mano": f"MANO {n}",
            "dur_titulo": 1.1,
            "subtitulo": "LA ÚLTIMA" if ultima else "",
            "puntos_inicio": dict(marc),
            "mano": m["mano"],
            "manos": m["cartas"],
            "eventos": ev,
            "probabilidad": [[0, prob(marc["claude"], marc["gpt"])], [len(ev) - 2, prob(fin["claude"], fin["gpt"])]],
            "cierre": {"linea1": "GANÓ CHATGPT", "linea2": f"{fin['gpt']} A {fin['claude']}",
                       "pregunta": "¿Revancha? Comentá"},
            "nota_reglas": f"partido3 (semilla {P['semilla']}), mano {n}: jugadas del cerebro sin tocar.",
        })
        json.dump(g, open(os.path.join(AQUI, f"m{n:02d}.json"), "w"), ensure_ascii=False, indent=1)
        marc = fin
        print(f"mano {n}: {len(ev)} eventos, marcador {marc['claude']}-{marc['gpt']}")

if __name__ == "__main__":
    main()
