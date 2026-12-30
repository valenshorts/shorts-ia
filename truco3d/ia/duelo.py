"""Partido REAL entre dos Claude, sin API paga: cada uno juega desde su propio agente.

El árbitro queda corriendo en 127.0.0.1 y guarda las cartas SOLO en memoria hasta que termina el partido. A cada jugador
le contesta únicamente lo que ve desde su silla (usa las reglas de arbitro.Mano). El árbitro NUNCA juega por nadie: una
jugada ilegal se rechaza y se vuelve a pedir, y espera lo que haga falta.

  python3 truco3d/ia/duelo.py mesa <nombre> [--a 30] [--puerto 8765] --uno "Opus 5.6=claude-opus-5-6" --dos "Sonnet 5.6=claude-sonnet-5-6"
                                                                          # imprime las dos claves de jugador
  python3 truco3d/ia/duelo.py reglas <uno|dos> [--a 30]                   # el mismo reglamento y manual para los dos
  python3 truco3d/ia/duelo.py ver <clave>                                 # espera mi turno y muestra lo que veo
  python3 truco3d/ia/duelo.py jugar <clave> <turno> "<jugada>" "<frase>" "<pensamiento>"   # juega y espera el siguiente

En el JSON del partido, "claude" es la silla uno y "gpt" la dos (son los nombres que ya usa el pipeline del video).
25/12: la mesa además frena las frases que Valentín marcó como error (frase_mal): decir "envido" dos veces, nombrar un
canto sin cantar, decir una carta o el tanto en voz alta, pasarse de largo.
"""
import argparse, http.client, json, random, re, secrets, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PUERTO = 8765
A_CUANTOS = 30       # 30/12, Valentín: todos los partidos a 30 a partir de ahora
ESPERA = 90          # segundos que aguanta cada consulta antes de decir "seguí esperando"


LARGO_FRASE, LARGO_PIENSA = 60, 110
CANTO = re.compile(r"\b(truco|retruco|envido|vale cuatro|quiero)\b", re.I)
CARTA_ = re.compile(r"\b(ancho|bastoneta|espadita|hembra|macho|sota|sotita|caballo|rey|(as|dos|tres|cuatro|cinco|seis|siete|diez|once|doce) de (oro|copa|basto|espada)s?)\b", re.I)
TANTO_ = re.compile(r"\b(2\d|3[0-3]|veinti\w+|veinte|treinta\w*)\b", re.I)
PIDE = {"cantar envido": "envido", "cantar real envido": "real envido", "cantar falta envido": "falta envido", "cantar truco": "truco",
        "real envido": "real envido", "falta envido": "falta envido", "cantar retruco": "retruco", "cantar vale cuatro": "vale cuatro", "quiero": "quiero", "no quiero": "no quiero",
        "quiero retruco": "quiero retruco", "quiero vale cuatro": "quiero vale cuatro", "irse al mazo": "mazo"}


def frase_mal(jugada, frase, piensa):
    """25/12: por qué esa frase no puede ir en la mesa (o None). Son las reglas de habla de Valentín."""
    f = frase.lower().replace("¡", "").replace("!", "").replace("¿", "").replace("?", "")
    if len(frase) > LARGO_FRASE: return f"la frase tiene {len(frase)} letras: hasta {LARGO_FRASE}"
    if len(piensa) > LARGO_PIENSA: return f"el pensamiento tiene {len(piensa)} letras: hasta {LARGO_PIENSA}"
    # "el envido está primero" ya es el envido cantado; antes se buscaba un ": real envido" atrás y la mesa se caía (30/12)
    canto = "envido" if jugada == "el envido está primero" else PIDE.get(jugada)
    if jugada.startswith("tampoco"):
        return None if re.search(r"tampoco\W+quiero", f) and "no quiero" not in f else 'la frase tiene que decir "Tampoco... quiero"'
    if canto:
        ok = canto in f or (canto == "envido" and "el envido está primero" in f)
        if canto == "mazo": ok = "mazo" in f
        if not ok: return f'la frase tiene que incluir "{canto}"'
        if f.count("envido") > 1: return 'se dice "envido" una sola vez (repetirlo es de novato). También vale "¿Envido dijiste?"'
        resto = f.replace("el envido está primero", "", 1) if "el envido está primero" in f else f.replace(canto, "", 1)
        if CANTO.search(resto): return "la frase nombra otro canto además del que hacés"
    elif CANTO.search(f):
        return "la frase nombra un canto y no estás cantando: en la mesa decirlo es cantarlo"
    if CARTA_.search(f): return "la frase nombra una carta: eso no se dice en voz alta"
    if TANTO_.search(f): return "la frase dice un tanto en voz alta"
    return None


def ya_jugado(ruta, corte):
    """Lo que cada silla decidió en un partido cortado, hasta corte = "mano:eventos" (30/12: para seguir desde una falla de la mesa
    con las mismas cartas, sin cambiar nada de lo ya jugado)."""
    n, k = map(int, corte.split(":")); P = json.loads(Path(ruta).read_text(encoding="utf-8")); cola = {"claude": [], "gpt": []}
    for m in P["manos"][:n]:
        for e in m["eventos"][:k] if m["n"] == n else m["eventos"]:
            if "pensamiento" in e: cola[e["quien"]].append(e)
    return P["semilla"], cola


def jugada_de(e, legales):
    """La jugada legal que corresponde a un evento guardado."""
    t = e["tipo"]
    if t == "tirar": op = [l for l in legales if l.startswith(f"tirar {e['carta']} ")]
    elif t == "canto": c = e["canto"].lower(); op = [l for l in legales if l in (f"cantar {c}", f"quiero {c}", c)]
    elif t == "quiero" and e.get("viveza"): op = [l for l in legales if l.startswith("tampoco")]
    else: op = [l for l in legales if l == {"quiero": "quiero", "no_quiero": "no quiero", "mazo": "irse al mazo", "envido_primero": "el envido está primero"}.get(t)]
    if len(op) != 1: raise SystemExit(f"no puedo repetir {e}: {legales}")
    return op[0]


class Silla:
    """Lugar de un jugador: el partido deja acá la pregunta y se queda esperando la jugada."""

    def __init__(self, quien, modelo):
        self.quien, self.modelo = quien, modelo
        self.cv = threading.Condition()
        self.turno, self.pregunta, self.legales, self.respuesta = 0, None, [], None
        self.novedades, self.fin, self.rechazos, self.frases_mal = [], None, 0, 0
        self.repite = []        # decisiones ya tomadas que se repiten al seguir un partido cortado

    def decidir(self, situacion, legales):
        with self.cv:
            self.turno += 1
            if self.repite:
                e = self.repite.pop(0)
                return dict(jugada=jugada_de(e, legales), frase=e["frase"], pensamiento=e["pensamiento"])
            nov = "\n".join(self.novedades)
            self.novedades = []
            self.pregunta = (f"TURNO {self.turno}\n" + (f"{nov}\n\n" if nov else "") + situacion
                             + "\n\nJugadas legales (copiá una EXACTA):\n" + "\n".join(f"- {l}" for l in legales))
            self.legales, self.respuesta = legales, None
            self.cv.notify_all()
            while self.respuesta is None:
                self.cv.wait()
            r, self.respuesta, self.pregunta = self.respuesta, None, None
            return r

    def ver(self):
        with self.cv:
            self.cv.wait_for(lambda: self.pregunta or self.fin, timeout=ESPERA)
            return self.pregunta or self.fin or "TODAVÍA NO TE TOCA. Volvé a correr el comando `ver`."

    def jugar(self, turno, jugada, frase, pensamiento):
        with self.cv:
            if self.pregunta is None or turno != self.turno:
                return f"RECHAZADA: no es tu turno {turno}. Corré `ver`."
            if jugada not in self.legales:
                # se acepta el nombre corto de la carta ("tirar 3o"), que es inequívoco
                corta = [l for l in self.legales if l.startswith("tirar ") and l.split(" (")[0] == jugada]
                if not corta:
                    self.rechazos += 1
                    return "RECHAZADA: copiá la jugada exacta de la lista.\n\n" + self.pregunta
                jugada = corta[0]
            mal = frase_mal(jugada, frase.strip(), pensamiento.strip())
            if mal:
                self.frases_mal += 1
                return f"FRASE RECHAZADA: {mal}. La jugada vale, mandala de nuevo con otra frase.\n\n" + self.pregunta
            self.respuesta = dict(jugada=jugada, frase=frase.strip(), pensamiento=pensamiento.strip())
            self.pregunta = None
            self.cv.notify_all()
        return None


def publico(m, q, nombres, nombre):
    """Cómo terminó la mano, contado con lo que se vio en la mesa (más las cartas del tanto ganador)."""
    L = [f"--- Terminó la mano {m['n']}: {m['motivo']} ---"]
    for e in m["eventos"]:
        quien, t = ("vos" if e["quien"] == q else nombres.get(e["quien"], "")), e["tipo"]
        dice = f' «{e["frase"]}»' if e.get("frase") else ""
        if t == "canto": L.append(f"  {quien}: {e['canto']}{dice}")
        elif t == "cayo": L.append(f"  {quien}: creyó que el otro se iba al mazo{dice}. Pero \"tampoco quiero\" es QUIERO: se jugó por 2")
        elif t == "no_cayo": L.append(f"  {quien}: no se la creyó{dice}")
        elif t in ("quiero", "no_quiero", "mazo", "tanto", "son_buenas"): L.append(f"  {quien}: {t.replace('_', ' ')}{dice}")
        elif t == "tirar": L.append(f"  {quien}: tira {e['nombre']}{dice}")
        elif t == "muestra": L.append(f"  {quien}: muestra {', '.join(nombre(c) for c in e['cartas'])} ({e['tanto']} en mesa)")
        elif t == "puntos": L.append(f"  {quien}: +{e['suma']} ({e['por']})")
    return "\n".join(L)


def mesa(x):
    sys.path.insert(0, str(AQUI))
    import arbitro as A
    from partido import envido, nombre
    (n1, m1), (n2, m2) = x.uno.split("="), x.dos.split("=")
    A.NOMBRE.update(claude=n1, gpt=n2)

    class Mano(A.Mano):
        def anotar(self):
            """Como arbitro.Mano, pero los puntos se pasan de la meta (29 + truco = 31) y el tanto ganador se muestra."""
            r, t, orden = self.env_res, self.truco_ganado, []
            if r and r["querido"]:
                g = r["ganador"]
                cs = min((c for c in ([a, b] for i, a in enumerate(self.cartas[g]) for b in self.cartas[g][i + 1:])
                          if envido(c) == r["tantos"][g]), default=self.cartas[g], key=lambda c: sum(k in self.quedan[g] for k in c))
                self.ev(g, "muestra", cartas=cs, tanto=r["tantos"][g])
            if r:
                orden.append((r["ganador"], r["valor"], "envido"))
            if t["extra_env"]:
                orden.append((t["ganador"], t["extra_env"], "envido no cantado (mazo)"))
            if t["valor"]:
                orden.append((t["ganador"], t["valor"], "truco" if self.truco_nivel or "no quiso" in t["motivo"] else "la mano"))
            for q, v, que in orden:
                if self.fin_partido:
                    break
                self.puntos[q] += v
                self.ev(q, "puntos", suma=v, por=que, marcador=dict(self.puntos))
                self.fin_partido = self.puntos[q] >= self.a

    sillas = {"claude": Silla("claude", m1), "gpt": Silla("gpt", m2)}
    claves = {f"{q[0]}{secrets.token_hex(6)}": q for q in A.J}

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            q = claves.get(d.get("clave"))
            if not q:
                out = "Clave desconocida."
            else:
                out = sillas[q].jugar(d["turno"], d["jugada"], d["frase"], d["pensamiento"]) if "jugada" in d else None
                out = out or sillas[q].ver()
            b = out.encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)

        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", x.puerto), H)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    for k, q in claves.items():
        print(f"CLAVE {A.NOMBRE[q]}: {k}", flush=True)

    if x.seguir:
        x.semilla, cola = ya_jugado(x.seguir, x.corte)
        for q in A.J: sillas[q].repite = cola[q]
    semilla = x.semilla if x.semilla is not None else random.SystemRandom().randrange(10 ** 9)
    rng = random.Random(semilla)
    puntos, mano, manos, historial = {"claude": 0, "gpt": 0}, rng.choice(A.J), [], []
    while max(puntos.values()) < x.a:
        m = Mano(rng, puntos, mano, x.a, len(manos) + 1, sillas, historial)
        # la consola solo cuenta el marcador: nada de cartas ni pensamientos hasta el final
        m.preguntar = lambda q, aviso, legales, m=m: sillas[q].decidir(m.situacion(q, aviso), legales)
        m.jugar()
        m.anotar()
        r = m.resumen()
        # "el envido está primero" YA es cantar envido; real o falta cortando el truco se cantan directo (regla de Valentín)
        evs = r["eventos"]
        r["eventos"] = [e for i, e in enumerate(evs) if not (e["tipo"] == "envido_primero" and evs[i + 1].get("canto") != "ENVIDO")]
        manos.append(r)
        historial.append(f"mano {m.n}: {r['motivo']}, quedó {n1} {puntos['claude']} - {n2} {puntos['gpt']}")
        print(historial[-1], flush=True)
        for q in A.J:
            sillas[q].novedades.append(publico(r, q, A.NOMBRE, nombre))
        mano = A.OTRO[mano]
    gan = max(A.J, key=lambda q: puntos[q])
    P = dict(real=True, a=x.a, semilla=semilla, nombres=dict(A.NOMBRE), modelos={q: sillas[q].modelo for q in A.J},
             decisiones={q: sillas[q].turno for q in A.J}, rechazos={q: sillas[q].rechazos for q in A.J},
             frases_rechazadas={q: sillas[q].frases_mal for q in A.J},
             **({"seguido_desde": x.corte} if x.seguir else {}), final=dict(puntos), manos=manos, ganador=gan)
    sal = Path(x.salida) if x.salida else AQUI.parent / "partidos" / f"{x.nombre}.json"
    sal.write_text(json.dumps(P, ensure_ascii=False, indent=1), encoding="utf-8")
    txt = [f"PARTIDO REAL (nadie guionó nada): {n1} vs {n2}, a {x.a}, semilla {semilla}"]
    txt += [A.texto(r).replace("→ Claude ", f"→ {n1} ") for r in manos]
    txt.append(f"\nFINAL: {n1} {puntos['claude']} · {n2} {puntos['gpt']}")
    sal.with_suffix(".txt").write_text("\n".join(txt), encoding="utf-8")
    for q in A.J:
        with sillas[q].cv:
            sillas[q].fin = (f"FIN DEL PARTIDO: {'GANASTE' if q == gan else 'PERDISTE'}. {n1} {puntos['claude']} - "
                             f"{n2} {puntos['gpt']}.\n" + "\n".join(sillas[q].novedades))
            sillas[q].cv.notify_all()
    print(txt[-1].strip(), flush=True)
    threading.Event().wait(ESPERA + 30)      # deja que los dos se enteren del final


REGLAS_CASA = """
Reglas de la casa (iguales para los dos):
- Los puntos se pueden pasar de {a}: a {uno}, un truco ganado te deja en {pasa}.
- El que gana un envido querido muestra esas cartas al terminar la mano (el árbitro lo hace por vos).
- Si el rival está a un punto de ganar, no querer su envido es regalarle el partido: querelo o subile a la falta.
- Si subís un envido, decí "envido" una sola vez, o "¿Envido dijiste?". Repetirlo es de novato.
- Al cantar o contestar, la frase tiene que incluir el canto ("¡Truco!", "Quiero", "No quiero"). Fuera de un canto, en voz
  alta no se dice ni "truco", ni "envido", ni "quiero", ni una carta, ni tu tanto. La mesa rechaza esas frases.
- Frases cortas: hasta {f} letras, y mejor si son de menos de 40. Si no tenés nada bueno para decir, mandá la frase vacía "".
- El pensamiento, hasta {p} letras: qué tenés y por qué hacés eso. Nunca digas que sabés una carta que no viste.
- No repitas chistes ni muletillas: cada frase, distinta de las anteriores. Contestá a lo que el otro acaba de decir o hacer.

Vivezas de mesa (son legales y al público le encantan; usalas cuando den, no siempre):
- "Tampoco... quiero": si dijiste que no al envido y enseguida te cantan truco, podés contestar así. Suena a que te vas al
  mazo, pero dijiste QUIERO. El otro decide si se la cree. Ojo cuando te lo hagan a vos: escuchá bien.
- Retrucarle al ancho: te tiran el ancho de basto (o cantan con él en la mesa), el ancho de espada todavía no salió, y vos
  subís igual, sin nada. Casi nadie lo hace, y por eso a veces se la comen.
- A la pesca: con tanto alto, callate o dudá para que cante el otro, y ahí subile. Si fuiste a la pesca y picó, nunca contestes
  "quiero" y nada más.
- En vez de irte siempre al mazo contra una carta que no matás, a veces subí.

Errores que no se perdonan:
- Querer un truco con una sola brava y dos cartas muertas (5, 6 y ancho de espada pierde casi siempre).
- Buscar la parda en la primera sin tener el ancho de espada: si no lo tenés, intentá ganarla.
- Cantar o querer sin nada y sin motivo. Una mentira tiene que contar una historia que el otro pueda creer.
"""


def reglas(x):
    a = x.a
    sys.path.insert(0, str(AQUI))
    import arbitro as A
    A.NOMBRE.update(claude=x.uno.split("=")[0], gpt=x.dos.split("=")[0])
    q = {"uno": "claude", "dos": "gpt"}[x.quien]
    t = A.REGLAS.format(a=a, yo=A.NOMBRE[q], rival=A.NOMBRE[A.OTRO[q]],
                        personaje="Tenés estilo propio: jugá y hablá como te salga a vos.")
    t = t[:t.index("Respondé SOLO con un JSON")].replace(", en un patio después del asado", "").replace("en un patio, ", "").replace(" (máximo ~15 palabras)", "")
    print(t + REGLAS_CASA.format(a=a, uno=a - 1, pasa=a + 1, f=LARGO_FRASE, p=LARGO_PIENSA) + "\n" + (AQUI / "estrategia.md").read_text(encoding="utf-8"))


def pedir(puerto, **d):
    c = http.client.HTTPConnection("127.0.0.1", puerto, timeout=ESPERA + 20)
    c.request("POST", "/", json.dumps(d).encode())
    print(c.getresponse().read().decode())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--puerto", type=int, default=PUERTO)
    ap.add_argument("--uno", default="Opus 5.6=claude-opus-5-6")
    ap.add_argument("--dos", default="Sonnet 5.6=claude-sonnet-5-6")
    s = ap.add_subparsers(dest="que", required=True)
    p = s.add_parser("mesa")
    p.add_argument("nombre"); p.add_argument("--a", type=int, default=A_CUANTOS)
    p.add_argument("--semilla", type=int); p.add_argument("--salida")
    p.add_argument("--seguir", help="json de un partido cortado por una falla"); p.add_argument("--corte", help="mano:eventos que se conservan")
    p = s.add_parser("reglas"); p.add_argument("quien", choices=("uno", "dos")); p.add_argument("--a", type=int, default=A_CUANTOS)
    p = s.add_parser("ver"); p.add_argument("clave")
    p = s.add_parser("jugar")
    p.add_argument("clave"); p.add_argument("turno", type=int)
    for k in ("jugada", "frase", "pensamiento"):
        p.add_argument(k)
    x = ap.parse_args()
    if x.que == "mesa":
        mesa(x)
    elif x.que == "reglas":
        reglas(x)
    elif x.que == "ver":
        pedir(x.puerto, clave=x.clave)
    else:
        pedir(x.puerto, clave=x.clave, turno=x.turno, jugada=x.jugada, frase=x.frase, pensamiento=x.pensamiento)
