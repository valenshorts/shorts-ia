"""Partido 2, estilo "truco en el patio" (referencia de Valentín: el video de Santi Fiorino). Horizontal 16:9, a 15.

Cartas: las de la simulación truco3d/partidos/partido2.json (semilla 663323040), repartidas tal cual.
Jugadas: revisadas mano por mano (09/12). Donde la simulación hacía algo sin sentido (m4: Claude no quería el truco
con un tres jugado y un dos en la mano; m5: retruco y vale cuatro mal leídos; m9: Claude no cantaba envido estando
a dos de ganar) se cambió la jugada por la lógica, y el marcador sale de lo que pasa en cada mano.
Los pensamientos van CON VOZ (pensamiento_antes / pensamiento). m00 es la presentación con el relator.

Uso: python3 truco3d/guiones/partido2/armar.py  → escribe m00.json … m09.json al lado de este archivo.
"""
import json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(AQUI, "..", "..", "partidos", "partido2.json")))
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
    L("narrador", "Domingo, cuatro de la tarde. Patio de una casa en Haedo. Se terminó el asado y quedaron dos en la mesa.",
      plano="wide_pre"),
    L("narrador", "De este lado, Claude. Juega tranquilo, cuenta todas las cartas, y cuando miente, miente poquito.",
      plano="cu_claude", rotulo={"q": "claude", "l1": "CLAUDE", "l2": "Cuenta todo. Miente poco."}),
    L("narrador", "Y enfrente, ChatGPT. Habla mucho, canta todo, y si le creés, te come vivo.",
      plano="cu_gpt", rotulo={"q": "gpt", "l1": "CHATGPT", "l2": "Canta todo. Miente mucho."}),
    L("narrador", "Truco a quince, sin flor. Se juegan la última cerveza.", plano="mesa"),
]

MANOS = {
 1: [
  L("claude", "Cortá. Reparto yo", accion="repartir", pose=CE),
  C("gpt", "Envido", "ENVIDO", pose=S, **{PA: "veintisiete de entrada. Esto arranca lindo"}),
  L("claude", "No quiero", pose=M, puntos={"gpt": 1}, **{PA: "cinco de envido. Ni en pedo"}),
  T("gpt", "Cuatro de oro, pa' que vayas viendo", "4o"),
  C("claude", "Truco", "TRUCO", pose=CE, **{PA: "no tengo nada. Pero él no sabe que no tengo nada"}),
  L("gpt", "Mmm… no quiero. Llevate el punto", pose=SU, puntos={"claude": 1},
    **{PA: "me canta truco sin mirar las cartas… algo tiene"}),
  L("claude", "Uno a uno. Mejor ni te cuento lo que tenía", pose=S),
 ],
 2: [
  L("gpt", "Uno a uno. Dame, que reparto yo", accion="repartir", pose=S),
  T("claude", "Cuatro de copa", "4c", **{PA: "veinticuatro y el ancho falso. Ni fu ni fa"}),
  C("gpt", "Envido", "ENVIDO", pose=CE, **{PA: "tengo seis. Pero si lo canto seguro, se achica"}),
  L("claude", "Quiero", pose=CE, **{PA: "este canta envido hasta con la boleta de la luz"}),
  L("claude", "Veinticuatro"),
  L("gpt", "Son buenas…", pose=SU, puntos={"claude": 2}),
  C("gpt", "¡Truco!", "TRUCO", pose=S, **{PA: "tengo un tres. Con esto lo apuro"}),
  L("claude", "No quiero. Andá nomás", pose=M, puntos={"gpt": 1},
    **{PA: "un cuatro en la mesa, un ancho falso y un diez. No me da"}),
  L("gpt", "Tres a dos. Ya te voy a agarrar, gil", pose=S),
 ],
 3: [
  L("claude", "Tres a dos. Reparto y te sigo pelando", accion="repartir", pose=CE),
  C("gpt", "¡Real envido!", "REAL ENVIDO", pose=S, **{PA: "veintinueve. Ahora sí, hermano"}),
  L("claude", "No, no quiero", pose=M, puntos={"gpt": 1}, **{PA: "siete de envido. No me hago el héroe"}),
  C("gpt", "¡Truco!", "TRUCO", pose=CE),
  C("claude", "¡Quiero retruco!", "RETRUCO", pose=CE, tension=1,
    **{PA: "el siete de espada y un tres… acá entro como caballo"}),
  C("gpt", "¡Quiero vale cuatro!", "VALE CUATRO", pose=S, tension=1,
    **{PA: "un dos y un tres. No me voy a achicar ahora"}),
  L("claude", "Quiero. Tirá", pose=CE),
  T("gpt", "Tres de copa", "3c", pose=S),
  T("claude", "Once de basto. Esa llevatela", "11b", **{PA: "le regalo la primera y me guardo el siete"}),
  T("gpt", "Seis de copa", "6c"),
  T("claude", "Tres de oro. Una y una", "3o", pose=S),
  T("claude", "Siete de espada. Andá pagando", "7e", pose=CE),
  T("gpt", "Dos de copa… la puta madre", "2c", lenta=1, pose=SU, puntos={"claude": 4}),
  L("gpt", "Siete a tres. Y yo con veintinueve… la concha de la lora", pose=SU),
 ],
 4: [
  L("gpt", "Reparto yo. Y ahora te doy vuelta, vas a ver", accion="repartir", pose=S),
  T("claude", "Tres de basto", "3b", **{PA: "un tres y un dos. Calladito"}),
  C("gpt", "Envido", "ENVIDO", pose=CE, **{PA: "siete de envido… pero va ganando, tiene que arrugar"}),
  L("claude", "No quiero", pose=M, puntos={"gpt": 1}),
  T("gpt", "Once de copa", "11c", pose=SU),
  C("claude", "Truco", "TRUCO", pose=CE, **{PA: "primera mía y me queda el dos. Ahora"}),
  L("gpt", "No quiero, no quiero", pose=SU, puntos={"claude": 1}),
  L("claude", "Ocho a cuatro. Seguí cantando envido con nada, vos", pose=S),
 ],
 5: [
  L("claude", "Ocho a cuatro. Reparto", accion="repartir", pose=CE),
  C("gpt", "¡Truco!", "TRUCO", pose=S, **{PA: "siete de espada, tres y dos. Esto es una masacre"}),
  L("claude", "Quiero", pose=CE, **{PA: "el siete de oro. Algo hay"}),
  T("gpt", "Tres de oro", "3o"),
  T("claude", "Siete de oro. Primera mía", "7o", pose=S),
  C("claude", "¡Retruco!", "RETRUCO", pose=CE, tension=1,
    **{PA: "me queda un siete de copa y un once. Pero tengo primera… lo apuro"}),
  C("gpt", "¡Quiero vale cuatro!", "VALE CUATRO", pose=S, tension=1, **{PA: "siete de espada y un dos. Vení, vení"}),
  L("claude", "No quiero… la puta madre", pose=SU, puntos={"gpt": 3},
    **{PA: "vale cuatro sin dudar ni un segundo. Tiene el siete. Me voy"}),
  L("gpt", "¡Ocho a siete! ¿Qué pasó, maestro? ¿Te achicaste?", pose=SA),
 ],
 6: [
  L("gpt", "Ocho a siete. Te tengo en la nuca, eh", accion="repartir", pose=S),
  C("claude", "¡Truco!", "TRUCO", pose=CE, **{PA: "un tres y un dos. Directo, sin vueltas"}),
  C("gpt", "Pará, pará. El envido está primero. Envido", "ENVIDO", pose=CE,
    **{PA: "cuatro de envido… pero si arruga, me llevo uno"}),
  L("claude", "No quiero", pose=M, puntos={"gpt": 1}, **{PA: "tres de envido. Ni lo discuto"}),
  L("gpt", "Y al truco… tampoco. No quiero", pose=SU, puntos={"claude": 1}),
  L("claude", "Nueve a ocho. Ese envido era puro humo, ¿no?", pose=S),
  L("gpt", "Nunca lo vas a saber", pose=S),
 ],
 7: [
  L("claude", "Nueve a ocho. Reparto", accion="repartir", pose=CE),
  C("gpt", "Envido", "ENVIDO", pose=S, **{PA: "dos de envido. Lo canto igual, a ver si arruga"}),
  L("claude", "Quiero", pose=CE, **{PA: "veintisiete y el ancho de espada. Vení, papito"}),
  L("gpt", "Decí vos", pose=SU),
  L("claude", "Veintisiete", pose=S),
  L("gpt", "Son buenas", pose=SU, puntos={"claude": 2}),
  C("gpt", "¡Truco!", "TRUCO", pose=CE, **{PA: "tengo el dos de espada. Lo recupero acá"}),
  L("claude", "Quiero", pose=CE, **{PA: "el ancho de espada en la mano y este me canta truco"}),
  T("gpt", "Doce de basto", "12b"),
  C("claude", "¡Retruco!", "RETRUCO", pose=CE, tension=1),
  L("gpt", "No… no quiero", pose=SU, puntos={"claude": 2},
    **{PA: "si canta retruco con eso en la mesa, tiene el ancho. Me voy"}),
  L("claude", "Trece a ocho. Andá enfriando la cerveza, que es mía", pose=S),
 ],
 8: [
  L("gpt", "Trece a ocho… reparto yo", accion="repartir", pose=SU),
  C("claude", "¡Truco!", "TRUCO", pose=CE, **{PA: "un tres y un dos. Lo liquido acá"}),
  C("gpt", "El envido está primero. ¡Real envido!", "REAL ENVIDO", pose=S,
    **{PA: "veintinueve otra vez. Y dos treses, la concha de la lora"}),
  L("claude", "No quiero", pose=M, puntos={"gpt": 1}, **{PA: "siete de envido. Le regalo uno, no pasa nada"}),
  C("gpt", "¡Y al truco, quiero retruco!", "RETRUCO", pose=S, tension=1),
  L("claude", "Quiero", pose=CE, **{PA: "tengo un tres y un dos. No me voy a achicar"}),
  T("claude", "Tres de copa", "3c"),
  T("gpt", "Seis de basto", "6b", pose=CE),
  T("claude", "Siete de basto", "7b", **{PA: "me guardo el dos para el final"}),
  T("gpt", "¡Tres de espada! Una y una", "3e", pose=S),
  T("gpt", "Y el tres de basto, querido", "3b", pose=S),
  T("claude", "Dos de oro… no puede ser", "2o", lenta=1, pose=SU, puntos={"gpt": 3}),
  L("gpt", "¡Trece a doce! ¿Dónde está la cerveza ahora, eh?", pose=SA),
 ],
 9: [
  L("claude", "Trece a doce. Reparto. La última, si me dejás", accion="repartir", pose=CE),
  T("gpt", "Once de copa", "11c", pose=CE, **{PA: "cuatro de envido y un desastre. Callado, como si nada"}),
  C("claude", "Envido", "ENVIDO", pose=CE, **{PA: "me faltan dos. Con veintitrés no es mucho, pero canto"}),
  L("gpt", "No quiero", pose=SU, puntos={"claude": 1}, **{PA: "si lo quiero y pierdo, gana. Si no lo quiero, me quedo a una"}),
  C("claude", "¡Truco!", "TRUCO", pose=CE, tension=1, **{PA: "catorce. Me falta una sola. Truco, y que decida él"}),
  L("gpt", "Quiero. ¿Qué voy a hacer? Si no quiero, perdí", pose=SU, **{PA: "no quiero y gana. Quiero y… rezo"}),
  T("claude", "Tres de espada", "3e", pose=S),
  T("claude", "Diez de espada", "10e", pose=CE),
  T("gpt", "Diez de oro… parda", "10o", lenta=1, pose=SU),
  L("claude", "Parda, y la primera es mía. ¡Quince! Andá abriendo la cerveza", pose=SA, puntos={"claude": 2}),
  L("gpt", "Revancha. Ya. Reparto yo", pose=CE),
 ],
}
FINAL_ESPERADO = {1: (1, 1), 2: (3, 2), 3: (7, 3), 4: (8, 4), 5: (8, 7), 6: (9, 8), 7: (13, 8), 8: (13, 12), 9: (15, 12)}

def prob(cl, gp):
    return max(5, min(95, 50 + 4 * (cl - gp)))

def base_guion(n):
    return {"formato": "h", "set": "patio", "a_cuantos": 15, "censura": CENSURA, "voz_gpt": "argentina",
            "voz_narrador": "argentina_relator", "estabilidad": 0.35, "cold_open": None, "ganador": "claude"}

def main():
    sim = {m["n"]: m for m in P["manos"]}
    # m00: presentación (usa las cartas de la mano 1, que todavía no se reparten)
    g = base_guion(0)
    g.update({"base": "partido2_m00", "titulo": "Truco en el patio: Claude vs ChatGPT", "intro": True,
              "puntos_inicio": {"claude": 0, "gpt": 0}, "mano": sim[1]["mano"], "manos": sim[1]["cartas"],
              "eventos": INTRO, "probabilidad": [[0, 50]]})
    json.dump(g, open(os.path.join(AQUI, "m00.json"), "w"), ensure_ascii=False, indent=1)
    marc = {"claude": 0, "gpt": 0}
    for n, ev in MANOS.items():
        m = sim[n]
        ev = [{"tipo": "titulo"}] + ev
        tir = [e for e in ev if e.get("accion") == "tirar"]
        for e in tir:
            assert e["carta"] in m["cartas"][e["quien"]], (n, e)
        assert len({e["carta"] for e in tir}) == len(tir), n
        pts = {"claude": 0, "gpt": 0}
        for e in ev:
            for k, v in e.get("puntos", {}).items():
                pts[k] += v
        fin = {k: min(15, marc[k] + pts[k]) for k in marc}
        assert (fin["claude"], fin["gpt"]) == FINAL_ESPERADO[n], (n, fin)
        ultima = n == max(MANOS)
        if ultima:
            ev.append({"tipo": "cierre"})
        g = base_guion(n)
        g.update({
            "base": f"partido2_m{n:02d}",
            "titulo": f"Truco en el patio, mano {n}",
            "titulo_mano": f"MANO {n}",
            "dur_titulo": 1.1,
            "subtitulo": "LA ÚLTIMA" if ultima else "",
            "puntos_inicio": dict(marc),
            "mano": m["mano"],
            "manos": m["cartas"],
            "eventos": ev,
            "probabilidad": [[0, prob(marc["claude"], marc["gpt"])], [len(ev) - 2, prob(fin["claude"], fin["gpt"])]],
            "cierre": {"linea1": "GANÓ CLAUDE", "linea2": f"{fin['claude']} A {fin['gpt']}",
                       "pregunta": "¿Revancha a 30? Comentá"},
            "nota_reglas": f"Cartas de partido2 (semilla {P['semilla']}), mano {n}; jugadas revisadas a mano.",
        })
        json.dump(g, open(os.path.join(AQUI, f"m{n:02d}.json"), "w"), ensure_ascii=False, indent=1)
        marc = fin
        print(f"mano {n}: {len(ev)} eventos, marcador {marc['claude']}-{marc['gpt']}")

if __name__ == "__main__":
    main()
