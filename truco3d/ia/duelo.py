"""Partido REAL entre dos Claude (Opus 5.6 vs Opus 5.5), sin API paga: cada uno juega desde su propio agente.

El árbitro queda corriendo en 127.0.0.1 y guarda las cartas SOLO en memoria hasta que termina el partido. A cada jugador
le contesta únicamente lo que ve desde su silla (usa las reglas de arbitro.Mano). El árbitro NUNCA juega por nadie: una
jugada ilegal se rechaza y se vuelve a pedir, y espera lo que haga falta.

  python3 truco3d/ia/duelo.py mesa <nombre> [--a 15] [--puerto 8765]      # imprime las dos claves de jugador
  python3 truco3d/ia/duelo.py reglas <opus56|opus55>                      # el mismo reglamento y manual para los dos
  python3 truco3d/ia/duelo.py ver <clave>                                 # espera mi turno y muestra lo que veo
  python3 truco3d/ia/duelo.py jugar <clave> <turno> "<jugada>" "<frase>" "<pensamiento>"   # juega y espera el siguiente

En el JSON del partido, "claude" es Opus 5.6 y "gpt" es Opus 5.5 (son las dos sillas que ya usa el pipeline del video).
"""
import argparse, http.client, json, random, secrets, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PUERTO = 8765
ESPERA = 90          # segundos que aguanta cada consulta antes de decir "seguí esperando"


class Silla:
    """Lugar de un jugador: el partido deja acá la pregunta y se queda esperando la jugada."""

    def __init__(self, quien, modelo):
        self.quien, self.modelo = quien, modelo
        self.cv = threading.Condition()
        self.turno, self.pregunta, self.legales, self.respuesta = 0, None, [], None
        self.novedades, self.fin, self.rechazos = [], None, 0

    def decidir(self, situacion, legales):
        with self.cv:
            self.turno += 1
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
        elif t in ("quiero", "no_quiero", "mazo", "tanto", "son_buenas"): L.append(f"  {quien}: {t.replace('_', ' ')}{dice}")
        elif t == "tirar": L.append(f"  {quien}: tira {e['nombre']}{dice}")
        elif t == "muestra": L.append(f"  {quien}: muestra {', '.join(nombre(c) for c in e['cartas'])} ({e['tanto']} en mesa)")
        elif t == "puntos": L.append(f"  {quien}: +{e['suma']} ({e['por']})")
    return "\n".join(L)


def mesa(x):
    sys.path.insert(0, str(AQUI))
    import arbitro as A
    from partido import envido, nombre
    A.NOMBRE.update(claude="Opus 5.6", gpt="Opus 5.5")

    class Mano(A.Mano):
        def anotar(self):
            """Como arbitro.Mano, pero los puntos se pasan de la meta (14 + truco = 16) y el tanto ganador se muestra."""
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

    sillas = {"claude": Silla("claude", "claude-opus-5-6"), "gpt": Silla("gpt", "claude-opus-5-5")}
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
        historial.append(f"mano {m.n}: {r['motivo']}, quedó Opus 5.6 {puntos['claude']} - Opus 5.5 {puntos['gpt']}")
        print(historial[-1], flush=True)
        for q in A.J:
            sillas[q].novedades.append(publico(r, q, A.NOMBRE, nombre))
        mano = A.OTRO[mano]
    gan = max(A.J, key=lambda q: puntos[q])
    P = dict(real=True, a=x.a, semilla=semilla, nombres=dict(A.NOMBRE), modelos={q: sillas[q].modelo for q in A.J},
             decisiones={q: sillas[q].turno for q in A.J}, rechazos={q: sillas[q].rechazos for q in A.J},
             final=dict(puntos), manos=manos, ganador=gan)
    sal = Path(x.salida) if x.salida else AQUI.parent / "partidos" / f"{x.nombre}.json"
    sal.write_text(json.dumps(P, ensure_ascii=False, indent=1), encoding="utf-8")
    txt = [f"PARTIDO REAL (nadie guionó nada): Opus 5.6 vs Opus 5.5, a {x.a}, semilla {semilla}"]
    txt += [A.texto(r).replace("→ Claude ", "→ Opus 5.6 ") for r in manos]
    txt.append(f"\nFINAL: Opus 5.6 {puntos['claude']} · Opus 5.5 {puntos['gpt']}")
    sal.with_suffix(".txt").write_text("\n".join(txt), encoding="utf-8")
    for q in A.J:
        with sillas[q].cv:
            sillas[q].fin = (f"FIN DEL PARTIDO: {'GANASTE' if q == gan else 'PERDISTE'}. Opus 5.6 {puntos['claude']} - "
                             f"Opus 5.5 {puntos['gpt']}.\n" + "\n".join(sillas[q].novedades))
            sillas[q].cv.notify_all()
    print(txt[-1].strip(), flush=True)
    threading.Event().wait(ESPERA + 30)      # deja que los dos se enteren del final


REGLAS_CASA = """
Reglas de la casa (iguales para los dos):
- Los puntos se pueden pasar de {a}: a 14, un truco ganado te deja en 16.
- El que gana un envido querido muestra esas cartas al terminar la mano (el árbitro lo hace por vos).
- Si el rival está a un punto de ganar, no querer su envido es regalarle el partido: querelo o subile a la falta.
- Si subís un envido, en la frase decí "Envido" una sola vez.
- Al cantar o contestar, la frase tiene que incluir el canto ("¡Truco!", "Quiero", "No quiero").
"""


def reglas(quien, a=15):
    sys.path.insert(0, str(AQUI))
    import arbitro as A
    A.NOMBRE.update(claude="Opus 5.6", gpt="Opus 5.5")
    q = {"opus56": "claude", "opus55": "gpt"}[quien]
    t = A.REGLAS.format(a=a, yo=A.NOMBRE[q], rival=A.NOMBRE[A.OTRO[q]],
                        personaje="Tenés estilo propio: jugá y hablá como te salga a vos.")
    t = t[:t.index("Respondé SOLO con un JSON")]
    print(t + REGLAS_CASA.format(a=a) + "\n" + (AQUI / "estrategia.md").read_text(encoding="utf-8"))


def pedir(puerto, **d):
    c = http.client.HTTPConnection("127.0.0.1", puerto, timeout=ESPERA + 20)
    c.request("POST", "/", json.dumps(d).encode())
    print(c.getresponse().read().decode())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--puerto", type=int, default=PUERTO)
    s = ap.add_subparsers(dest="que", required=True)
    p = s.add_parser("mesa")
    p.add_argument("nombre"); p.add_argument("--a", type=int, default=15)
    p.add_argument("--semilla", type=int); p.add_argument("--salida")
    p = s.add_parser("reglas"); p.add_argument("quien", choices=("opus56", "opus55"))
    p = s.add_parser("ver"); p.add_argument("clave")
    p = s.add_parser("jugar")
    p.add_argument("clave"); p.add_argument("turno", type=int)
    for k in ("jugada", "frase", "pensamiento"):
        p.add_argument(k)
    x = ap.parse_args()
    if x.que == "mesa":
        mesa(x)
    elif x.que == "reglas":
        reglas(x.quien)
    elif x.que == "ver":
        pedir(x.puerto, clave=x.clave)
    else:
        pedir(x.puerto, clave=x.clave, turno=x.turno, jugada=x.jugada, frase=x.frase, pensamiento=x.pensamiento)
