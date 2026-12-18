"""Partido REAL de truco entre dos IAs: Claude (API de Anthropic) vs ChatGPT (API de OpenAI).

Nadie guiona nada. El árbitro reparte al azar, y en cada decisión le pasa a la IA que tiene que jugar SOLO lo que
ve un jugador sentado a la mesa: sus 3 cartas, las cartas que ya están en la mesa, el marcador, lo que se cantó y lo
que dijo el rival. La IA elige UNA jugada de la lista de jugadas legales y devuelve también lo que dice en voz alta
y lo que piensa. El árbitro valida, aplica reglas y anota. Todo queda en partidos/<nombre>.json + <nombre>.txt.

Uso:  python3 truco3d/ia/arbitro.py [--a 15] [--semilla N] [--nombre real1] [--max-manos 40]
Env:  ANTHROPIC_API_KEY, OPENAI_API_KEY, (opcional) CLAUDE_MODEL, OPENAI_MODEL
"""
import argparse, json, os, random, sys, time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
from partido import rank, nombre, envido, num  # mismas reglas que el resto del pipeline

J = ("claude", "gpt")
OTRO = {"claude": "gpt", "gpt": "claude"}
NOMBRE = {"claude": "Claude", "gpt": "ChatGPT"}
PALOS, NUMS = "oceb", [1, 2, 3, 4, 5, 6, 7, 10, 11, 12]
TRUCOS = ["TRUCO", "RETRUCO", "VALE CUATRO"]

REGLAS = """Estás jugando un partido de TRUCO ARGENTINO 1 contra 1, sin flor, a {a} puntos, en un patio después del asado.
Tu rival es {rival}. Sos {yo}. Jugás para GANAR el partido: nadie te dice qué hacer, decidís vos.

Reglas (las de siempre):
- Orden de cartas de mayor a menor: ancho de espada > ancho de basto > siete de espada > siete de oro > treses > doses >
  anchos falsos (1 de copa/oro) > reyes (12) > caballos (11) > sotas (10) > sietes falsos (7 de copa/basto) > 6 > 5 > 4.
- Envido: dos cartas del mismo palo = 20 + sus valores (10, 11 y 12 valen 0). Si no tenés dos del mismo palo, vale la
  carta más alta (figuras 0). Empate de tanto: gana el que es mano. Se canta solo en la primera baza, antes de tirar tu
  primera carta. Envido 2, envido-envido +2, real envido +3, falta envido = lo que le falta al que va ganando para
  llegar a {a}. No querido: el que cantó se lleva lo que valía lo anterior (mínimo 1).
- Si te cantan truco en la primera baza y todavía no se cantó envido y vos no tiraste carta, podés decir
  cantar el envido antes de responder: "el envido está primero" (eso YA es el envido cantado, no se agrega nada atrás),
  o directamente "real envido" o "falta envido". Se resuelve el envido y después respondés el truco.
- Truco 2, retruco 3, vale cuatro 4. No querido: el que cantó se lleva lo anterior (truco no querido = 1).
  Solo puede subir el que tiene el quiero (el que aceptó el último canto).
- Bazas: gana la mano el que gana 2. Parda en la primera: define la segunda. Ganaste la primera y empatás otra: ganás vos.
  Todo pardo: gana el mano. El que gana una baza sale en la siguiente.
- Irse al mazo: el rival se lleva lo que vale la mano (1 si no hay truco querido; +1 si te vas en la primera baza sin
  que se haya cantado envido).
- Los puntos del envido se anotan antes que los del truco. El partido termina apenas alguien llega a {a}.
- El tanto se dice de verdad (lo canta el árbitro por vos). En todo lo demás podés mentir, apurar y farolear: es truco.

Cómo hablás: sos un jugador argentino de truco en un patio, rioplatense con voseo, con la jerga de siempre ("vení",
"quiero", "son buenas", "parda", "me voy al mazo", "arrugaste", "achicá"). Frases cortas y naturales, como en una mesa de
verdad (máximo ~15 palabras). Nunca digas "chatarra". En la frase NO reveles tus cartas (el rival te escucha); en el
pensamiento sí podés decir lo que tenés y por qué hacés lo que hacés (el rival no lo escucha).
{personaje}

Respondé SOLO con un JSON: {{"jugada": <una de las jugadas legales, copiada EXACTA>, "frase": "<lo que decís en voz alta, puede ser vacío>", "pensamiento": "<lo que pensás, 1-2 oraciones>"}}"""

PERSONAJE = {
    "claude": "Tu estilo: tranquilo, calculador, con humor seco. Mentís poco pero cuando mentís es a matar.",
    "gpt": "Tu estilo: agrandado, charlatán, canchero. Te encanta apurar y farolear.",
}


# ============================================================================ jugadores
class Jugador:
    def __init__(self, quien, a):
        self.quien = quien
        self.sistema = REGLAS.format(a=a, yo=NOMBRE[quien], rival=NOMBRE[OTRO[quien]], personaje=PERSONAJE[quien])
        self.uso = {"llamadas": 0, "entrada": 0, "salida": 0}

    def decidir(self, situacion, legales):
        texto = situacion + "\n\nJugadas legales (elegí una, copiada exacta):\n" + "\n".join(f"- {l}" for l in legales)
        for intento in range(3):
            try:
                raw = self._llamar(texto if intento == 0 else texto + "\n\nOJO: la jugada tiene que ser EXACTAMENTE una de la lista.")
                d = json.loads(raw[raw.find("{"): raw.rfind("}") + 1])
                if d.get("jugada") in legales:
                    return dict(jugada=d["jugada"], frase=str(d.get("frase", "")).strip(),
                                pensamiento=str(d.get("pensamiento", "")).strip(), intentos=intento + 1)
            except Exception as e:  # red, JSON roto, etc.
                print(f"  [{self.quien}] intento {intento + 1} falló: {e}", flush=True)
                time.sleep(3)
        # tres veces mal: el árbitro juega la carta más baja y lo deja registrado (no inventa cantos)
        tiradas = [l for l in legales if l.startswith("tirar ")]
        j = min(tiradas, key=lambda l: rank(l.split()[1])) if tiradas else ("no quiero" if "no quiero" in legales else legales[0])
        return dict(jugada=j, frase="", pensamiento="", intentos=3, arbitro=True)


ESQUEMA = {"type": "object", "additionalProperties": False, "required": ["jugada", "frase", "pensamiento"],
           "properties": {"jugada": {"type": "string"}, "frase": {"type": "string"}, "pensamiento": {"type": "string"}}}


class Claude(Jugador):
    def __init__(self, a):
        super().__init__("claude", a)
        import anthropic
        self.cli = anthropic.Anthropic(max_retries=5)
        self.modelo = os.environ.get("CLAUDE_MODEL") or "claude-opus-5-5"

    def _llamar(self, texto):
        r = self.cli.messages.create(
            model=self.modelo, max_tokens=16000, system=self.sistema,
            output_config={"effort": os.environ.get("CLAUDE_EFFORT", "medium"),
                           "format": {"type": "json_schema", "schema": ESQUEMA}},
            messages=[{"role": "user", "content": texto}])
        self.uso["llamadas"] += 1
        self.uso["entrada"] += r.usage.input_tokens
        self.uso["salida"] += r.usage.output_tokens
        if r.stop_reason == "refusal":
            raise RuntimeError("refusal")
        return next(b.text for b in r.content if b.type == "text")


class ChatGPT(Jugador):
    PREFERIDOS = ["gpt-5.6", "gpt-5.5", "gpt-5.4", "gpt-5.3", "gpt-5.2", "gpt-5.1", "gpt-5", "gpt-4.1", "gpt-4o"]

    def __init__(self, a):
        super().__init__("gpt", a)
        from openai import OpenAI
        self.cli = OpenAI(max_retries=5)
        self.modelo = os.environ.get("OPENAI_MODEL") or self._elegir()

    def _elegir(self):
        try:
            hay = {m.id for m in self.cli.models.list()}
            for p in self.PREFERIDOS:
                if p in hay:
                    return p
        except Exception as e:
            print("no pude listar modelos de OpenAI:", e)
        return "gpt-5"

    def _llamar(self, texto):
        r = self.cli.chat.completions.create(
            model=self.modelo, response_format={"type": "json_object"},
            messages=[{"role": "system", "content": self.sistema}, {"role": "user", "content": texto}])
        self.uso["llamadas"] += 1
        if r.usage:
            self.uso["entrada"] += r.usage.prompt_tokens
            self.uso["salida"] += r.usage.completion_tokens
        return r.choices[0].message.content


# ============================================================================ una mano
class Mano:
    def __init__(self, rng, puntos, mano, a, n, jug, historial):
        self.puntos, self.mano, self.pie, self.a, self.n, self.jug = puntos, mano, OTRO[mano], a, n, jug
        self.historial = historial
        mazo = [f"{x}{p}" for x in NUMS for p in PALOS]
        rng.shuffle(mazo)
        self.cartas = {mano: mazo[0:6:2], self.pie: mazo[1:6:2]}
        self.quedan = {k: list(v) for k, v in self.cartas.items()}
        self.bazas, self.baza_actual = [], {}
        self.eventos = []
        self.env_cadena, self.env_cerrado, self.env_res = [], False, None
        self.truco_nivel, self.truco_quiero = 0, None    # nivel 0 = nada querido; truco_quiero = quién tiene el quiero
        self.ganador = None
        self.fin_partido = False

    # ---------------------------------------------------------------- utilidades
    def ev(self, quien, tipo, **kw):
        e = dict(quien=quien, tipo=tipo, **kw)
        self.eventos.append(e)
        return e

    def truco_val(self):
        return self.truco_nivel + 1 if self.truco_nivel else 1

    def falta_vale(self):
        return self.a - max(self.puntos.values())

    def valor_envido(self, cadena):
        v = 0
        for c in cadena:
            if c == "falta envido":
                return self.falta_vale()
            v += {"envido": 2, "real envido": 3}[c]
        return v

    def nb(self):
        return len(self.bazas)

    def puede_envido(self, q):
        return self.nb() == 0 and not self.env_cadena and not self.env_cerrado and q not in self.baza_actual \
            and self.truco_nivel == 0

    def subidas_envido(self):
        c = self.env_cadena
        if not c or c[-1] == "falta envido":
            return []
        out = []
        if c == ["envido"]:
            out.append("envido")
        if c[-1] in ("envido",) or c == ["envido", "envido"]:
            out.append("real envido")
        out.append("falta envido")
        return list(dict.fromkeys(out))

    def resolver_bazas(self):
        b = [x["gana"] for x in self.bazas]
        for q in J:
            if b.count(q) >= 2:
                return q
        if len(b) >= 2:
            if b[0] is None and b[1]:
                return b[1]
            if b[0] and b[1] is None:
                return b[0]
        if len(b) == 3:
            if b[0] is None and b[1] is None:
                return b[2] or self.mano
            return b[2] or b[0]
        return None

    # ---------------------------------------------------------------- lo que ve cada uno
    def situacion(self, q, aviso):
        o = OTRO[q]
        L = [f"MANO {self.n}. Marcador: vos ({NOMBRE[q]}) {self.puntos[q]} — {NOMBRE[o]} {self.puntos[o]} (a {self.a}).",
             f"{'Sos mano' if q == self.mano else 'Sos pie'} (es mano {NOMBRE[self.mano]}).",
             f"Tus cartas: {', '.join(nombre(c) for c in self.quedan[q]) or '(ninguna)'}."
             f" Tu envido: {envido(self.cartas[q])}."]
        jugadas = [c for c in self.cartas[q] if c not in self.quedan[q]]
        if jugadas:
            L.append(f"Ya tiraste: {', '.join(nombre(c) for c in jugadas)}.")
        for i, b in enumerate(self.bazas):
            g = "parda" if b["gana"] is None else ("la ganaste vos" if b["gana"] == q else f"la ganó {NOMBRE[o]}")
            L.append(f"Baza {i + 1}: vos {nombre(b[q])}, {NOMBRE[o]} {nombre(b[o])} → {g}.")
        if self.baza_actual:
            L.append(f"Baza {self.nb() + 1} en curso: " + ", ".join(
                f"{'vos' if k == q else NOMBRE[o]} tiró {nombre(c)}" for k, c in self.baza_actual.items()) + ".")
        if self.env_res:
            r = self.env_res
            if r["querido"]:
                L.append(f"Envido ({' / '.join(r['cadena'])}) querido: tanto de {NOMBRE[self.mano]} {r['tantos'][self.mano]}, "
                         f"{NOMBRE[self.pie]} {r['tantos'][self.pie] if r['ganador'] == self.pie else 'son buenas'} → lo ganó "
                         f"{'vos' if r['ganador'] == q else NOMBRE[o]} ({r['valor']} puntos).")
            else:
                L.append(f"Envido ({' / '.join(r['cadena'])}) no querido → {r['valor']} para {'vos' if r['ganador'] == q else NOMBRE[o]}.")
        if self.truco_nivel:
            L.append(f"Truco: está querido {TRUCOS[self.truco_nivel - 1]} (vale {self.truco_val()}). El quiero lo tiene "
                     f"{'vos' if self.truco_quiero == q else NOMBRE[o]}.")
        # lo último que se dijo en la mesa (lo que escuchó, no lo que pensó el otro)
        dichos = [e for e in self.eventos if e.get("frase")][-6:]
        if dichos:
            L.append("Lo último que se dijo en la mesa:")
            L += [f"  {'Vos' if e['quien'] == q else NOMBRE[o]}: \"{e['frase']}\"" for e in dichos]
        if self.historial:
            L.append("Manos anteriores: " + " | ".join(self.historial[-4:]))
        L.append("")
        L.append(aviso)
        return "\n".join(L)

    def preguntar(self, q, aviso, legales):
        d = self.jug[q].decidir(self.situacion(q, aviso), legales)
        print(f"  {NOMBRE[q]:8s} → {d['jugada']:22s} «{d['frase']}»  ({d['pensamiento']})", flush=True)
        return d

    # ---------------------------------------------------------------- envido
    def jugar_envido(self, quien, canto, d, primero=False):
        self.env_cadena = [canto]
        if primero:  # "el envido está primero" es el canto del envido: un solo evento, sin "envido" aparte
            self.ev(quien, "envido_primero", canto="ENVIDO", frase=d["frase"], pensamiento=d["pensamiento"])
        else:
            self.ev(quien, "canto", canto=canto.upper(), frase=d["frase"], pensamiento=d["pensamiento"])
        actual = quien
        while True:
            resp = OTRO[actual]
            legales = ["quiero", "no quiero"] + [f"cantar {s}" for s in self.subidas_envido()]
            aviso = f"{NOMBRE[actual]} te cantó {self.env_cadena[-1].upper()} (cadena: {' / '.join(self.env_cadena)}; " \
                    f"querido vale {self.valor_envido(self.env_cadena)})."
            r = self.preguntar(resp, aviso, legales)
            if r["jugada"].startswith("cantar "):
                s = r["jugada"][7:]
                self.env_cadena.append(s)
                self.ev(resp, "canto", canto=s.upper(), frase=r["frase"], pensamiento=r["pensamiento"])
                actual = resp
                continue
            self.env_cerrado = True
            cad = list(self.env_cadena)
            if r["jugada"] == "quiero":
                self.ev(resp, "quiero", frase=r["frase"], pensamiento=r["pensamiento"])
                em, ep = envido(self.cartas[self.mano]), envido(self.cartas[self.pie])
                gan = self.mano if em >= ep else self.pie
                self.env_res = dict(querido=True, valor=self.valor_envido(cad), ganador=gan,
                                    tantos={self.mano: em, self.pie: ep}, cadena=cad)
                self.ev(self.mano, "tanto", tanto=em, frase=f"Tengo {em}.")
                if gan == self.mano:
                    self.ev(self.pie, "son_buenas", tanto=ep, frase="Son buenas.")
                else:
                    self.ev(self.pie, "tanto", tanto=ep, frase=f"{ep} son mejores.")
            else:
                self.ev(resp, "no_quiero", frase=r["frase"], pensamiento=r["pensamiento"])
                v_no = max(1, self.valor_envido(cad[:-1])) if len(cad) > 1 else 1
                self.env_res = dict(querido=False, valor=v_no, ganador=actual, cadena=cad)
            # si el envido ya da el partido, se corta la mano
            g = self.env_res["ganador"]
            if self.puntos[g] + self.env_res["valor"] >= self.a:
                self.ganador = g
                self.truco_ganado = dict(ganador=g, valor=0, motivo="el envido le dio el partido", extra_env=0)
            return

    # ---------------------------------------------------------------- truco
    def jugar_truco(self, quien, d):
        """quien canta el siguiente nivel; sigue la cadena de respuestas."""
        nivel = self.truco_nivel  # 0 = canta truco
        self.ev(quien, "canto", canto=TRUCOS[nivel], frase=d["frase"], pensamiento=d["pensamiento"])
        while True:
            resp = OTRO[quien]
            legales = ["quiero", "no quiero"]
            if nivel < 2:
                legales.append(f"quiero {TRUCOS[nivel + 1].lower()}")
            primero = nivel == 0 and self.nb() == 0 and not self.env_cadena and not self.env_cerrado \
                and resp not in self.baza_actual
            if primero:
                # "el envido está primero" ya es el envido cantado (regla de Valentín, 17/12): no lleva otro canto atrás
                legales += ["el envido está primero", "real envido", "falta envido"]
            aviso = f"{NOMBRE[quien]} te cantó {TRUCOS[nivel]} (querido vale {nivel + 2}; no querido, {nivel + 1} para él)."
            r = self.preguntar(resp, aviso, legales)
            if r["jugada"] in ("el envido está primero", "real envido", "falta envido"):
                canto = "envido" if r["jugada"] == "el envido está primero" else r["jugada"]
                self.jugar_envido(resp, canto, r, primero=r["jugada"] == "el envido está primero")
                if self.ganador:
                    return
                r = self.preguntar(resp, f"Terminado el envido, falta tu respuesta al {TRUCOS[nivel]} de {NOMBRE[quien]}.",
                                   [l for l in legales if not l.startswith("el envido")])
            if r["jugada"] == "no quiero":
                self.ev(resp, "no_quiero", frase=r["frase"], pensamiento=r["pensamiento"])
                self.ganador = quien
                self.truco_ganado = dict(ganador=quien, valor=nivel + 1, motivo=f"no quiso el {TRUCOS[nivel].lower()}", extra_env=0)
                return
            if r["jugada"] == "quiero":
                self.ev(resp, "quiero", frase=r["frase"], pensamiento=r["pensamiento"])
                self.truco_nivel, self.truco_quiero = nivel + 1, resp
                return
            # quiero retruco / quiero vale cuatro
            self.ev(resp, "quiero")
            nivel += 1
            self.truco_nivel, self.truco_quiero = nivel, resp
            self.ev(resp, "canto", canto=TRUCOS[nivel], frase=r["frase"], pensamiento=r["pensamiento"])
            quien = resp

    # ---------------------------------------------------------------- la mano
    def turno(self, q):
        """q tiene que tirar: puede antes cantar envido / truco / irse al mazo. Devuelve cuando tiró o terminó la mano."""
        while not self.ganador:
            legales = [f"tirar {c} ({nombre(c)})" for c in self.quedan[q]]
            if self.puede_envido(q):
                legales += ["cantar envido", "cantar real envido", "cantar falta envido"]
            if self.truco_nivel == 0 or (self.truco_quiero == q and self.truco_nivel < 3):
                legales.append(f"cantar {TRUCOS[self.truco_nivel].lower()}")
            legales.append("irse al mazo")
            d = self.preguntar(q, "Te toca jugar.", legales)
            j = d["jugada"]
            if j.startswith("tirar "):
                c = j.split()[1]
                self.quedan[q].remove(c)
                self.baza_actual[q] = c
                self.ev(q, "tirar", carta=c, nombre=nombre(c), baza=self.nb() + 1, frase=d["frase"], pensamiento=d["pensamiento"])
                return
            if j == "irse al mazo":
                extra = 1 if (self.nb() == 0 and not self.env_cadena and not self.env_cerrado) else 0
                self.ev(q, "mazo", frase=d["frase"], pensamiento=d["pensamiento"])
                self.ganador = OTRO[q]
                self.truco_ganado = dict(ganador=OTRO[q], valor=self.truco_val(), motivo="se fue al mazo", extra_env=extra)
                return
            if j in ("cantar envido", "cantar real envido", "cantar falta envido"):
                self.jugar_envido(q, j[7:], d)
                continue
            self.jugar_truco(q, d)

    def jugar(self):
        sale = self.mano
        for _ in range(3):
            self.baza_actual = {}
            for q in (sale, OTRO[sale]):
                self.turno(q)
                if self.ganador:
                    return
            a, b = self.baza_actual[sale], self.baza_actual[OTRO[sale]]
            gana = sale if rank(a) > rank(b) else OTRO[sale] if rank(b) > rank(a) else None
            self.bazas.append(dict(self.baza_actual, gana=gana))
            self.ev(gana, "baza", n=self.nb(), gana=gana or "parda")
            g = self.resolver_bazas()
            if g:
                self.ganador = g
                self.truco_ganado = dict(ganador=g, valor=self.truco_val(), motivo="ganó las bazas", extra_env=0)
                return
            if gana:
                sale = gana
        self.ganador = self.mano
        self.truco_ganado = dict(ganador=self.mano, valor=self.truco_val(), motivo="todo pardo, gana el mano", extra_env=0)

    def anotar(self):
        orden = []
        if self.env_res:
            orden.append((self.env_res["ganador"], self.env_res["valor"], "envido"))
        t = self.truco_ganado
        if t["extra_env"]:
            orden.append((t["ganador"], t["extra_env"], "envido no cantado (mazo)"))
        if t["valor"]:
            orden.append((t["ganador"], t["valor"], "truco" if self.truco_nivel else "la mano"))
        for q, v, que in orden:
            if self.fin_partido:
                break
            self.puntos[q] = min(self.a, self.puntos[q] + v)
            self.ev(q, "puntos", suma=v, por=que, marcador=dict(self.puntos))
            if self.puntos[q] >= self.a:
                self.fin_partido = True

    def resumen(self):
        return dict(n=self.n, mano=self.mano, cartas=self.cartas, envido={q: envido(self.cartas[q]) for q in J},
                    eventos=self.eventos, motivo=self.truco_ganado["motivo"], marcador=dict(self.puntos))


# ============================================================================ texto para leer
def texto(m):
    L = [f"\n=== MANO {m['n']} — es mano {NOMBRE[m['mano']]} ==="]
    for q in J:
        L.append(f"  {NOMBRE[q]:8s}: {', '.join(nombre(c) for c in m['cartas'][q])}  (envido {m['envido'][q]})")
    for e in m["eventos"]:
        q, t = NOMBRE.get(e["quien"], "—"), e["tipo"]
        dice = f"  «{e['frase']}»" if e.get("frase") else ""
        piensa = f"\n      💭 {e['pensamiento']}" if e.get("pensamiento") else ""
        if t == "canto": L.append(f"  {q}: ¡{e['canto']}!{dice}{piensa}")
        elif t == "quiero": L.append(f"  {q}: quiero.{dice}{piensa}")
        elif t == "no_quiero": L.append(f"  {q}: no quiero.{dice}{piensa}")
        elif t in ("tanto", "son_buenas"): L.append(f"  {q}:{dice}")
        elif t == "envido_primero": L.append(f"  {q}: ¡el envido está primero!{dice}{piensa}")
        elif t == "tirar": L.append(f"  {q} tira el {e['nombre']}.{dice}{piensa}")
        elif t == "baza": L.append(f"    → baza {e['n']}: {'parda' if e['gana'] == 'parda' else NOMBRE[e['gana']]}")
        elif t == "mazo": L.append(f"  {q}: me voy al mazo.{dice}{piensa}")
        elif t == "puntos": L.append(f"  +{e['suma']} {q} ({e['por']}) → Claude {e['marcador']['claude']} · ChatGPT {e['marcador']['gpt']}")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", type=int, default=15)
    ap.add_argument("--semilla", type=int)
    ap.add_argument("--nombre", default="real1")
    ap.add_argument("--max-manos", type=int, default=40)
    x = ap.parse_args()
    semilla = x.semilla if x.semilla is not None else random.SystemRandom().randrange(10 ** 9)
    rng = random.Random(semilla)
    jug = {"claude": Claude(x.a), "gpt": ChatGPT(x.a)}
    print(f"Claude = {jug['claude'].modelo} · ChatGPT = {jug['gpt'].modelo} · semilla {semilla}", flush=True)
    puntos = {"claude": 0, "gpt": 0}
    mano = rng.choice(J)
    manos, historial = [], []
    salida = AQUI.parent / "partidos" / f"{x.nombre}.json"
    salida.parent.mkdir(exist_ok=True)
    while max(puntos.values()) < x.a and len(manos) < x.max_manos:
        m = Mano(rng, puntos, mano, x.a, len(manos) + 1, jug, historial)
        print(f"\n--- mano {m.n} (mano {NOMBRE[mano]}) ---", flush=True)
        m.jugar()
        m.anotar()
        r = m.resumen()
        manos.append(r)
        print(texto(r), flush=True)
        historial.append(f"mano {m.n}: {m.truco_ganado['motivo']}, quedó Claude {puntos['claude']} - ChatGPT {puntos['gpt']}")
        P = dict(real=True, a=x.a, semilla=semilla, modelos={q: jug[q].modelo for q in J},
                 uso={q: jug[q].uso for q in J}, final=dict(puntos), manos=manos,
                 ganador=max(J, key=lambda q: puntos[q]) if max(puntos.values()) >= x.a else None)
        salida.write_text(json.dumps(P, ensure_ascii=False, indent=1), encoding="utf-8")
        mano = OTRO[mano]
    txt = [f"PARTIDO REAL entre IAs (nadie guionó nada) — Claude ({jug['claude'].modelo}) vs ChatGPT ({jug['gpt'].modelo})",
           f"a {x.a}, semilla {semilla}"] + [texto(m) for m in manos]
    txt.append(f"\nFINAL: Claude {puntos['claude']} · ChatGPT {puntos['gpt']}")
    salida.with_suffix(".txt").write_text("\n".join(txt), encoding="utf-8")
    print(txt[-1])


if __name__ == "__main__":
    main()
