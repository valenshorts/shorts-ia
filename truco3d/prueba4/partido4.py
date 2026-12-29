"""Partido de truco de a 4 (2 contra 2, sin flor), a 30, con cartas al azar de verdad.

Uso:  python3 truco3d/prueba4/partido4.py [--a 30] [--semilla N] [--salida truco3d/partidos/p4.json]

Equipos: A = Claude + Gemini, B = GPT + Grok. Sentados en orden de juego: claude, gpt, gemini, grok
(cada uno juega después del de su derecha). Reparte uno y es mano el siguiente; el reparto rota.

Reglas (las del truco argentino de a 4; regla de la casa de Valentín: el envido lo canta SOLO EL PIE):
- Pie = el último de cada pareja en jugar (el que reparte y el de su derecha). Solo el pie canta el envido,
  lo responde y lo sube, y solo antes de tirar su primera carta. Si le cantan truco en la primera baza
  antes de que juegue, puede decir "el envido está primero".
- Los tantos se dicen desde el mano en orden; el compañero se calla si su pareja ya va ganando, y el
  último de una pareja que no puede ganar dice "son buenas". Empate: gana el más cerca del mano.
- Truco lo canta cualquiera en su turno. Contesta el pie de la otra pareja. Retruco y vale cuatro solo
  los sube la pareja que tiene el quiero. Con la mano ganada sí o sí, se sube (no hay nada que perder).
- Las parejas se pasan las cartas por señas: cada uno sabe las suyas y las del compañero.
  19/12 (Valentín, para los próximos videos): eso cambia. Nadie sabe las cartas del compañero: solo lo que le
  señó (y la seña la puede ver un rival). Pendiente en el motor: vistas()/sortear() con la mano del compañero
  sorteada según las señas. Mientras tanto guion_partido.py frena los pensamientos que saben cartas sin seña.
- Bazas: gana la pareja de la carta más alta; si empatan cartas de distinta pareja, parda.
  Sale en la siguiente el que ganó la baza (en parda, el primero que tiró la carta empatada).
- Envido antes que truco al anotar. La falta envido vale lo que le falta a la pareja que va ganando para llegar
  a 30 (en las buenas y en las malas).
- 18/12 (6, Valentín): a la pareja que le falta 1 punto para ganar, el pie le canta SIEMPRE la falta envido (si no
  se la quieren, es el punto que le falta) y sube a la falta si le cantan envido; no canta truco ni lo sube (solo
  le da chances al rival). La pareja que va perdiendo contra uno que está a 1 punto no tiene nada que perder:
  canta truco siempre. La que va perdiendo no canta la falta cuando la falta vale 3 o menos (vale lo que le falta
  al que va ganando): como mucho real envido.
- "Son buenas" lo dice uno solo por pareja; no lo dice el que tiene un compañero que todavía no habló y le gana
  al mejor tanto dicho (ese se calla y deja hablar al compañero).
- Con 28 o más de tanto, el envido se quiere. Faroles: el último de la primera mano a veces canta la falta sin
  nada si el otro pie no cantó (el pie miente, pedido 18/12; ver "roba"); ya no se va a la pesca (19/12); se disimula
  (envido normal en vez de la falta, para que se lo quieran).
"""
import argparse, json, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cerebro as CB

J = ["claude", "gpt", "gemini", "grok"]
EQ = {"claude": "A", "gemini": "A", "gpt": "B", "grok": "B"}
COMP = {"claude": "gemini", "gemini": "claude", "gpt": "grok", "grok": "gpt"}
OTRO_EQ = {"A": "B", "B": "A"}
MAZO = CB.MAZO
rank, envido, num = CB.rank, CB.envido, CB.num
NOM_PALO = {"o": "oro", "c": "copa", "e": "espada", "b": "basto"}
BRAVAS = ("1e", "1b", "7e", "7o")

# personalidad: umbrales de chance de ganar la mano para cantar truco/retruco/vale4, y faroles
PERS = {
    "claude": dict(truco=(0.66, 0.78, 0.9), farol=0.02, farol_env=0.01, farol_falta=0.12, pesca=0.45, disimula=0.6),
    "gpt":    dict(truco=(0.58, 0.72, 0.86), farol=0.13, farol_env=0.06, farol_falta=0.3, pesca=0.3, disimula=0.4),
    "gemini": dict(truco=(0.64, 0.76, 0.88), farol=0.04, farol_env=0.02, farol_falta=0.12, pesca=0.4, disimula=0.5),
    "grok":   dict(truco=(0.55, 0.7, 0.84), farol=0.11, farol_env=0.08, farol_falta=0.35, pesca=0.3, disimula=0.4),
}

def nombre(c):
    esp = {"1e": "ancho de espada", "1b": "ancho de basto", "7e": "siete de espada", "7o": "siete de oro"}
    return esp.get(c, f"{num(c)} de {NOM_PALO[c[-1]]}")

def resolver(bz, mano_eq):
    """bz: lista de 'A'/'B'/None (parda). Devuelve la pareja que ganó la mano o None si sigue."""
    for q in "AB":
        if bz.count(q) >= 2:
            return q
    if len(bz) >= 2:
        if bz[0] is None and bz[1]:
            return bz[1]
        if bz[0] and bz[1] is None:
            return bz[0]
    if len(bz) == 3:
        if bz[0] is None and bz[1] is None:
            return bz[2] or mano_eq
        return bz[2] or bz[0]
    return None

def ganador_baza(trick):
    """trick: [(jugador, carta)] -> (pareja o None, jugador que sale después)."""
    top = max(rank(c) for _, c in trick)
    tops = [(p, c) for p, c in trick if rank(c) == top]
    eqs = {EQ[p] for p, _ in tops}
    if len(eqs) == 2:
        return None, tops[0][0]
    return eqs.pop(), tops[0][0]

def orden_desde(p):
    i = J.index(p)
    return [J[(i + k) % 4] for k in range(4)]

# ------------------------------------------------------------------ política simple (para las simulaciones)
def greedy(p, mano, trick, quedan_trick):
    m = sorted(mano, key=rank)
    if len(m) == 1:
        return m[0]
    if not trick:
        return m[len(m) // 2] if len(m) == 3 else m[0]
    best = max(trick, key=lambda x: rank(x[1]))
    rb = rank(best[1])
    rivales_despues = any(EQ[x] != EQ[p] for x in quedan_trick)
    comp_despues = COMP[p] in quedan_trick
    if EQ[best[0]] == EQ[p] and (not rivales_despues or rb >= 11):
        return m[0]
    gana = [c for c in m if rank(c) > rb]
    if gana:
        if rivales_despues and comp_despues and rank(gana[0]) < 10:
            return m[0]
        return gana[0]
    return m[0]

def simular(manos, bazas, trick, orden, mano_eq):
    """Juega lo que falta con la política simple. manos: {jugador: cartas que le quedan}. Devuelve la pareja ganadora."""
    manos = {k: list(v) for k, v in manos.items()}
    bazas, trick, orden = list(bazas), list(trick), list(orden)
    while True:
        while orden:
            p = orden.pop(0)
            c = greedy(p, manos[p], trick, orden)
            manos[p].remove(c)
            trick.append((p, c))
        eq, sale = ganador_baza(trick)
        bazas.append(eq)
        g = resolver(bazas, mano_eq)
        if g:
            return g
        if not any(manos.values()):
            return resolver(bazas + [None] * (3 - len(bazas)), mano_eq) or mano_eq
        trick, orden = [], orden_desde(sale)


class Mano4:
    def __init__(self, rng, srng, puntos, n, reparte, a=30, cartas=None):
        self.rng, self.puntos, self.n, self.a = rng, puntos, n, a
        self.reparte = reparte
        self.seq = orden_desde(J[(J.index(reparte) + 1) % 4])
        self.mano = self.seq[0]
        self.mano_eq = EQ[self.mano]
        self.pie = {EQ[self.seq[2]]: self.seq[2], EQ[self.seq[3]]: self.seq[3]}
        mazo = list(MAZO)
        srng.shuffle(mazo)                      # cartas al azar de verdad (SystemRandom)
        self.cartas = {p: [] for p in J}
        for _ in range(3):
            for p in self.seq:
                self.cartas[p].append(mazo.pop())
        if cartas:                              # 18/12 (5): se repiten las cartas de un partido ya jugado
            self.cartas = {p: list(cartas[p]) for p in J}
        # 18/12 (5): lo que cada uno dijo de tantos en voz alta (lo saben todos): r -> ("=", n) o ("<=", n)
        self.info = {}
        self.combo = None
        self.quedan = {p: list(v) for p, v in self.cartas.items()}
        self.jugadas = {p: [] for p in J}
        self.eventos = []
        self.env_cerrado = False
        self.env_paso = set()
        self.env_res = None
        self.pesca = None
        self.truco_val, self.truco_quiero, self.truco_nivel = 1, None, 0
        self.truco_anulado = False
        self.bazas, self.trick, self.orden = [], [], []
        self.ganador = None
        self.ev(reparte, "reparte", mano=self.mano)

    def ev(self, quien, tipo, **kw):
        self.eventos.append(dict(quien=quien, tipo=tipo, **kw))

    # -------------------------------------------------------------- valores (chance de ganar el partido)
    def base(self):
        b = dict(self.puntos)
        if self.env_res:
            b[self.env_res["ganador"]] += self.env_res["valor"]
        return b

    def V(self, eq, mio=0, suyo=0):
        return CB.valor(self.base(), eq, self.a, mio, suyo)

    def falta_vale(self):
        return self.a - max(self.puntos.values())      # lo que le falta al que va ganando

    def a_uno(self, eq):
        """18/12 (6): a esta pareja le falta 1 punto (o nada) para ganar el partido."""
        return self.base()[eq] >= self.a - 1

    def desesperado(self, eq):
        """El rival está a 1 punto y esta pareja no: perder la mano es perder el partido."""
        return self.a_uno(OTRO_EQ[eq]) and not self.a_uno(eq)

    def falta_inutil(self, eq):
        """18/12 (6): para la pareja que va perdiendo, la falta que vale 3 o menos no sirve (como mucho, real envido)."""
        return self.puntos[eq] < max(self.puntos.values()) and self.falta_vale() <= 3

    # -------------------------------------------------------------- lo que ve cada uno
    def jugadas_todas(self):
        return {c for v in self.jugadas.values() for c in v}

    def vistas(self, q):
        return set(self.cartas[q]) | set(self.cartas[COMP[q]]) | self.jugadas_todas()

    def sortear(self, q, n=70, filtro_rival=None):
        """Manos completas posibles de los dos rivales de q (lo que les queda), respetando lo visto."""
        rivales = [p for p in J if EQ[p] != EQ[q]]
        resto = [c for c in MAZO if c not in self.vistas(q)]
        out = []
        f0 = filtro_rival
        if any(r in self.info for r in rivales):
            # 18/12 (5): lo que el rival dijo de tantos vale. Si dijo 28 y tiró el 7 de espada y el 7 de basto, la que
            # le queda es un ancho. Valentín: "no tiene sentido" cantar retruco sin hacer esa cuenta.
            def filtro_rival(d, f0=f0):
                for r in rivales:
                    if r in self.info:
                        op, v = self.info[r]
                        e = envido(self.jugadas[r] + d[r])
                        if (op == "=" and e != v) or (op == "<=" and e > v) or (op == ">=" and e < v):
                            return False
                return f0 is None or f0(d)
        for _ in range(n * (60 if f0 is not filtro_rival else 6)):
            pool = self.rng.sample(resto, sum(len(self.quedan[r]) for r in rivales))
            d, i = {}, 0
            for r in rivales:
                k = len(self.quedan[r])
                d[r] = pool[i:i + k]
                i += k
            if filtro_rival is None or filtro_rival(d):
                out.append(d)
            if len(out) >= n:
                break
        if not out and f0 is not filtro_rival:
            out = self._sortear_tantos(q, rivales, resto, n)
        if not out:
            for _ in range(n // 2):
                pool = self.rng.sample(resto, sum(len(self.quedan[r]) for r in rivales))
                d, i = {}, 0
                for r in rivales:
                    k = len(self.quedan[r]); d[r] = pool[i:i + k]; i += k
                out.append(d)
        return out

    def _sortear_tantos(self, q, rivales, resto, n):
        """Si al azar no sale ninguna mano que cuadre con los tantos dichos, se arman a mano (todas las combinaciones)."""
        import itertools
        por = {}
        for r in rivales:
            k = len(self.quedan[r])
            ok = []
            for comb in itertools.combinations(resto, k):
                if r in self.info:
                    op, v = self.info[r]
                    e = envido(self.jugadas[r] + list(comb))
                    if (op == "=" and e != v) or (op == "<=" and e > v) or (op == ">=" and e < v):
                        continue
                ok.append(list(comb))
            por[r] = ok
        out = []
        for _ in range(n * 20):
            d = {r: self.rng.choice(por[r]) for r in rivales if por[r]}
            if len(d) == len(rivales) and not set(d[rivales[0]]) & set(d[rivales[1]]):
                out.append(d)
            if len(out) >= n:
                break
        return out

    def p_mano(self, q, filtro_rival=None, n=70):
        """Chance de que la pareja de q gane las bazas desde acá."""
        eq = EQ[q]
        g = 0
        mu = self.sortear(q, n, filtro_rival)
        for d in mu:
            manos = {p: (self.quedan[p] if EQ[p] == eq else d[p]) for p in J}
            g += simular(manos, [b["eq"] for b in self.bazas], self.trick, self.orden, self.mano_eq) == eq
        return g / len(mu)

    def filtro_fuerte(self, eq_canto, prob_farol):
        """Lo creíble después de un canto: la pareja que cantó tiene algo (o miente)."""
        def f(d):
            rs = sorted([rank(c) for r in d for c in d[r]], reverse=True) + [0, 0]
            ya = [b["eq"] for b in self.bazas].count(eq_canto)
            return rs[0] >= 11 or rs[0] + rs[1] >= 19 or (ya and rs[0] >= 9) or self.rng.random() < prob_farol + 0.08
        return f

    # -------------------------------------------------------------- envido (solo el pie)
    def env_jugador(self, p):
        return envido(self.cartas[p])

    def ganador_envido(self):
        mx = max(self.env_jugador(p) for p in J)
        for p in self.seq:
            if self.env_jugador(p) == mx:
                return EQ[p], p

    def p_envido(self, q, filtro=None, n=150):
        eq = EQ[q]
        mio = max(self.env_jugador(q), self.env_jugador(COMP[q]))
        mio_pos = min(self.seq.index(x) for x in (q, COMP[q]) if self.env_jugador(x) == mio)
        rivales = [p for p in J if EQ[p] != eq]
        resto = [c for c in MAZO if c not in set(self.cartas[q]) | set(self.cartas[COMP[q]]) | self.jugadas_todas()]
        gana = tot = 0
        for _ in range(n * 3):
            pool = self.rng.sample(resto, sum(3 - len(self.jugadas[r]) for r in rivales))
            i, vals = 0, {}
            for r in rivales:
                k = 3 - len(self.jugadas[r])
                vals[r] = envido(self.jugadas[r] + pool[i:i + k]); i += k
            if filtro and not filtro(max(vals.values())):
                continue
            su = max(vals.values())
            su_pos = min(self.seq.index(r) for r in rivales if vals[r] == su)
            gana += mio > su or (mio == su and mio_pos < su_pos)
            tot += 1
            if tot >= n:
                break
        return gana / max(1, tot)

    def valor_envido(self, cadena):
        v = 0
        for c in cadena:
            if c == "falta envido":
                return self.falta_vale()
            v += {"envido": 2, "envido envido": 2, "real envido": 3}[c]
        return v

    def ronda_envido(self, q, combo_ok=True):
        """q es pie, todavía no tiró: decide si canta el envido."""
        if self.env_cerrado or self.truco_quiero or self.jugadas[q] or self.pie[EQ[q]] != q:
            return False
        eq = EQ[q]
        e_mio = max(self.env_jugador(q), self.env_jugador(COMP[q]))
        if self.a_uno(eq) and not self.a_uno(OTRO_EQ[eq]):
            return self._cadena_envido(q, "falta envido", False, "le_falta_uno")
        # 18/12 (5, Valentín): con 29 o más y cartas para el truco, se canta "envido y truco" todo junto
        if combo_ok and self.truco_nivel == 0 and self.env_jugador(q) >= 29 and self.p_mano(q) >= PERS[q]["truco"][0]:
            return self.ronda_combo(q)
        no_canto = self.V(eq)
        opciones = {}
        for canto in ("envido", "real envido", "falta envido"):
            val = self.valor_envido([canto])
            thr = 26 if val <= 2 else 27 if val == 3 else 28 if val < 8 else 29
            pw = self.p_envido(q, lambda su, t=thr: su >= t, 80)
            # chance de que el otro pie quiera: que tenga al menos thr (con su compañero)
            acc = 1 - self.p_envido_sin(q, thr)
            opciones[canto] = acc * (pw * self.V(eq, val) + (1 - pw) * self.V(eq, 0, val)) + (1 - acc) * self.V(eq, 1)
        caro = self.falta_vale() >= self.a // 2
        if (e_mio < 28 and self.valor_envido(["falta envido"]) > 3) or (caro and e_mio < 31) or self.falta_inutil(eq):
            opciones.pop("falta envido")
        if e_mio < 27:
            opciones.pop("real envido")
        mejor = max(opciones, key=opciones.get)
        canto, farol, marca = None, False, None
        otro_pie = self.pie[OTRO_EQ[eq]]
        # 19/12 (Valentín, 10:20 de la sexta prueba): con 30 o más en la pareja no se va "a la pesca" cantando truco
        # primero: se canta los puntos (real envido). Ya no hay pesca.
        if opciones[mejor] > no_canto + 0.002 and e_mio >= 25:
            canto = mejor
            if e_mio >= 30 and canto != "envido" and self.rng.random() < PERS[q]["disimula"]:
                canto, marca = "envido", "disimula"         # envido normal para que se lo quieran
        elif (q == self.seq[3] and otro_pie in self.env_paso and e_mio <= 24
              and 2 < self.falta_vale() < 12 and not self.falta_inutil(eq) and self.rng.random() < PERS[q]["farol_falta"]):
            canto, farol, marca = "falta envido", True, "roba"   # el último se la juega sin nada
        elif e_mio <= 20 and self.rng.random() < PERS[q]["farol_env"]:
            canto, farol = ("real envido" if self.rng.random() < 0.6 else "envido"), True
        if not canto and e_mio >= 28:
            # 18/12 (Valentín): con 28 o más se canta igual. Si le suben la falta y no le sirve, no quiere y
            # se lleva los dos del envido.
            canto = "envido"
        if not canto:
            return False
        return self._cadena_envido(q, canto, farol, marca)

    def _cadena_envido(self, q, canto, farol, marca):
        cadena = [(q, canto, farol, marca)]
        actual = q
        while True:
            resp = self.pie[OTRO_EQ[EQ[actual]]]
            ult = cadena[-1][1]
            vals = [c[1] for c in cadena]
            v_q = self.valor_envido(vals)
            v_no = max(1, self.valor_envido(vals[:-1])) if len(vals) > 1 else 1
            piso = {"envido": 24, "real envido": 26, "falta envido": 28}[ult]
            pf = PERS[actual]["farol_env"] * 3
            pw = self.p_envido(resp, lambda su: su >= piso or self.rng.random() < pf, 120)
            er = EQ[resp]
            ev_q = pw * self.V(er, v_q) + (1 - pw) * self.V(er, 0, v_q)
            ev_no = self.V(er, 0, v_no)
            sube = None
            e_r = max(self.env_jugador(resp), self.env_jugador(COMP[resp]))
            pescador = self.pesca == resp and ult != "falta envido"
            if ult != "falta envido" and self.a_uno(er) and not self.a_uno(EQ[actual]):
                cadena.append((resp, "falta envido", False, "le_falta_uno")); actual = resp
                continue
            if ult != "falta envido" and (pw > 0.62 or pescador):
                subidas = (["real envido"] if ult == "envido" else []) + ["falta envido"]
                if (self.falta_vale() >= self.a // 2 and e_r < 31) or self.falta_inutil(er):
                    subidas = [x for x in subidas if x != "falta envido"]
                if pescador and subidas:
                    s2 = subidas[-1] if e_r >= 31 or len(subidas) == 1 else subidas[0]
                    cadena.append((resp, s2, False, "pesca")); actual = resp; self.pesca = None
                    continue
                for s2 in subidas:
                    v2 = self.valor_envido(vals + [s2])
                    if v2 <= v_q:
                        continue
                    ev2 = 0.5 * (pw * self.V(er, v2) + (1 - pw) * self.V(er, 0, v2)) + 0.5 * self.V(er, v_q)
                    if ev2 > max(ev_q, ev_no) + 0.01:
                        sube = s2
                        break
            if sube:
                cadena.append((resp, sube, False, None)); actual = resp
                continue
            quiere = ev_q >= ev_no or (ult in ("envido", "real envido") and e_r >= 28)   # con 28 se quiere
            self.env_cerrado = True
            for (p, c, f, m) in cadena:
                self.ev(p, "canto", canto=c.upper(), farol=f, marca=m)
            if quiere:
                self.ev(resp, "quiero")
                gan_eq, gan_p = self.ganador_envido()
                self.env_res = dict(querido=True, valor=v_q, ganador=gan_eq, jugador=gan_p, cadena=vals,
                                    falta=self.falta_vale() if "falta envido" in vals else None)
                self.decir_tantos()
            else:
                self.ev(resp, "no_quiero")
                self.env_res = dict(querido=False, valor=v_no, ganador=EQ[cadena[-1][0]], cadena=vals)
            return True

    def ronda_combo(self, q):
        """ "¡Envido y truco!" Respuestas: "Quiero los dos", "No quiero", "Paso el primero, quiero el segundo"
        (solo el truco) o "Paso el segundo, quiero el primero" (solo el envido)."""
        eq = EQ[q]
        resp = self.pie[OTRO_EQ[eq]]
        er = EQ[resp]
        self.ev(q, "canto", canto="ENVIDO Y TRUCO", farol=False, marca=None, chance=round(self.p_mano(q), 2))
        self.info[q] = (">=", 29)     # todos saben que el que canta envido y truco tiene 29 o más
        # el envido
        pw = self.p_envido(resp, lambda su: su >= 26, 120)
        ev_q = pw * self.V(er, 2) + (1 - pw) * self.V(er, 0, 2)
        e_r = max(self.env_jugador(resp), self.env_jugador(COMP[resp]))
        env_si = ev_q >= self.V(er, 0, 1) or e_r >= 28
        # el truco: lo contesta junto con el envido, antes de oír los tantos
        pr = self.p_mano(resp, self.filtro_fuerte(eq, PERS[q]["farol"]))
        truco_si = pr * self.V(er, 2) + (1 - pr) * self.V(er, 0, 2) >= self.V(er, 0, 1)
        self.ev(resp, "respuesta_doble", envido=env_si, truco=truco_si)
        self.env_cerrado = True
        if env_si:
            gan_eq, gan_p = self.ganador_envido()
            self.env_res = dict(querido=True, valor=2, ganador=gan_eq, jugador=gan_p, cadena=["envido"], falta=None)
            self.decir_tantos()
        else:
            self.env_res = dict(querido=False, valor=1, ganador=eq, cadena=["envido"])
        if truco_si:
            self.truco_val, self.truco_quiero, self.truco_nivel = 2, er, 1
        else:
            self.ganador = eq
            self.valor_final, self.motivo = 1, "no quiso el truco"
        return True

    def p_envido_sin(self, q, thr):
        """Chance de que la otra pareja NO llegue a thr de envido (desde los ojos de q)."""
        return 1 - self._p_rival_llega(q, thr)

    def _p_rival_llega(self, q, thr, n=80):
        eq = EQ[q]
        rivales = [p for p in J if EQ[p] != eq]
        resto = [c for c in MAZO if c not in set(self.cartas[q]) | set(self.cartas[COMP[q]]) | self.jugadas_todas()]
        ok = 0
        for _ in range(n):
            pool = self.rng.sample(resto, sum(3 - len(self.jugadas[r]) for r in rivales))
            i, mx = 0, 0
            for r in rivales:
                k = 3 - len(self.jugadas[r])
                mx = max(mx, envido(self.jugadas[r] + pool[i:i + k])); i += k
            ok += mx >= thr
        return ok / n

    def cartas_tanto(self, p):
        """Las cartas que forman el tanto de p (las dos del mismo palo, o la más alta si no tiene)."""
        m = self.cartas[p]
        v = lambda c: 0 if num(c) >= 10 else num(c)
        e = envido(m)
        for i in range(3):
            for j in range(i + 1, 3):
                a, b = m[i], m[j]
                if a[-1] == b[-1] and 20 + v(a) + v(b) == e:
                    return [a, b]
        return [max(m, key=v)]

    def decir_tantos(self):
        """18/12 (Valentín): los tantos se dicen en orden de mano. El primero dice "tengo N"; cada uno de los que
        siguen, si tiene más que el mejor dicho hasta ahí, dice "N son mejores"; si no, "paso". Empate: gana el
        más cerca del mano (el que habló antes), así que con igual se dice "paso"."""
        # 18/12 (5): el que no puede ganar y su pareja va perdiendo dice "son buenas" (sin decir cuánto tiene).
        # Si su compañero ya va ganando, dice "paso". Lo que se dice en voz alta lo saben todos (self.info).
        mejor, mejor_p = -1, None
        ini = len(self.eventos)
        rendidos = set()
        for j, p in enumerate(self.seq):
            e = self.env_jugador(p)
            if EQ[p] in rendidos:
                continue        # 18/12 (6): su compañero ya dijo "son buenas": no habla
            if mejor_p is None:
                self.ev(p, "tanto", tanto=e)
                mejor, mejor_p = e, p
                self.info[p] = ("=", e)
            elif e > mejor:
                self.ev(p, "son_mejores", tanto=e, contra=mejor)
                mejor, mejor_p = e, p
                self.info[p] = ("=", e)
            elif EQ[mejor_p] == EQ[p]:
                self.ev(p, "paso", tanto=e, contra=mejor)
            elif COMP[p] in self.seq[j + 1:] and self.env_jugador(COMP[p]) > mejor:
                self.ev(p, "paso", tanto=e, contra=mejor)    # le deja hablar al compañero, que le gana
            else:
                self.ev(p, "son_buenas", tanto=e, contra=mejor)
                self.info[p] = ("<=", mejor)
                rendidos.add(EQ[p])
                break           # 18/12 (6): dicho "son buenas", el envido está resuelto: nadie más habla
        # 18/12 (5): todo envido termina con un "son buenas" del que pierde
        if not any(e["tipo"] == "son_buenas" for e in self.eventos[ini:]):
            p = self.pie[OTRO_EQ[EQ[mejor_p]]]
            self.ev(p, "son_buenas", tanto=self.env_jugador(p), contra=mejor)
        self.ev(mejor_p, "gana_tanto", tanto=mejor)
        self.tanto_gana = (mejor_p, mejor)

    # -------------------------------------------------------------- truco
    def ronda_truco(self, q):
        eq = EQ[q]
        if self.ganador or self.truco_nivel >= 3 or (self.truco_quiero and self.truco_quiero != eq):
            return
        if CB.al_ultimo_4(len(self.bazas), [dict(self.trick).get(p) for p in self.seq if EQ[p] != eq]):
            return
        # en la primera baza, antes de que los pies decidan el envido, no se canta truco (se respeta el envido)
        if not self.bazas and not self.env_cerrado and len(self.env_paso) < 2 and q not in self.seq[2:]:
            return
        if self.a_uno(eq):
            return          # 18/12 (6): a 1 punto de ganar no se canta truco (solo le da chances al rival)
        pt = self.p_mano(q)
        nivel = self.truco_nivel
        segura = pt >= 0.999
        farol = False
        if segura or self.desesperado(eq):
            pass
        elif pt >= PERS[q]["truco"][nivel] and (nivel == 0 or any(c in BRAVAS for c in self.quedan[q] + self.quedan[COMP[q]]) or self.bazas):
            pass
        elif nivel == 0 and pt < 0.35 and self.rng.random() < PERS[q]["farol"]:
            farol = True
        else:
            return
        while True:
            canto = ["TRUCO", "RETRUCO", "VALE CUATRO"][nivel]
            self.ev(q, "canto", canto=canto if nivel == 0 else "QUIERO " + canto, farol=farol, chance=round(pt, 2))
            resp = self.pie[OTRO_EQ[EQ[q]]]
            if nivel == 0 and not self.bazas and not self.env_cerrado and not self.jugadas[resp]:
                n0 = len(self.eventos)
                if self.ronda_envido(resp, combo_ok=False):
                    e0 = self.eventos[n0]
                    if e0.get("tipo") == "canto" and e0.get("canto") == "ENVIDO" and e0.get("quien") == resp:
                        e0["primero"] = True     # "¡Pará! El envido está primero" YA es el envido cantado
                    self.eventos.insert(n0, dict(quien=resp, tipo="envido_primero"))
                    # 18/12 (Valentín): el envido resetea todo. El truco cantado antes queda sin efecto; si
                    # quiere el truco, lo tiene que cantar de nuevo (y lo decide otra vez, con lo que ya sabe).
                    self.ev(q, "truco_anulado")
                    self.truco_anulado = True
                    if self.gano_con_envido():
                        return
                    return self.ronda_truco(q)
            vq, vno = nivel + 2, nivel + 1
            er = EQ[resp]
            pr = self.p_mano(resp, self.filtro_fuerte(EQ[q], PERS[q]["farol"]))
            ev_q = pr * self.V(er, vq) + (1 - pr) * self.V(er, 0, vq)
            ev_n = self.V(er, 0, vno)
            if nivel < 2 and not self.a_uno(er) and (pr >= 0.999 or pr >= PERS[resp]["truco"][nivel + 1]
                                                     or self.desesperado(er)):
                q, nivel, farol, pt = resp, nivel + 1, False, pr      # "¡Quiero retruco!" / "¡Quiero vale cuatro!"
                self.truco_val, self.truco_quiero, self.truco_nivel = nivel + 1, er, nivel
                continue
            if ev_q >= ev_n:
                self.ev(resp, "quiero")
                self.truco_val, self.truco_quiero, self.truco_nivel = vq, er, nivel + 1
                return
            self.ev(resp, "no_quiero")
            self.ganador = EQ[q]
            self.valor_final, self.motivo = vno, "no quiso el " + canto.lower()
            return

    # -------------------------------------------------------------- cartas
    def elegir_carta(self, q):
        mano = sorted(self.quedan[q], key=rank)
        if len(mano) == 1:
            return mano[0]
        eq = EQ[q]
        if len(self.orden) == 1 and self.trick:      # último de la baza: no hay nada que adivinar
            top = max(self.trick, key=lambda x: rank(x[1]))
            if EQ[top[0]] == eq and all(rank(c) != rank(top[1]) or EQ[p] == eq for p, c in self.trick):
                return mano[0]                     # la baza ya es nuestra: la más baja
            gana = [c for c in mano if rank(c) > rank(top[1])]
            if gana:
                return gana[0]                     # la más baja que gana
        mu = self.sortear(q, 160)
        mejor, pm = None, -1
        for c in mano:
            g = 0
            for d in mu:
                manos = {p: (list(self.quedan[p]) if EQ[p] == eq else d[p]) for p in J}
                manos[q].remove(c)
                trick = self.trick + [(q, c)]
                orden = self.orden[1:]
                if orden:
                    g += simular(manos, [b["eq"] for b in self.bazas], trick, orden, self.mano_eq) == eq
                else:
                    e2, sale = ganador_baza(trick)
                    bz = [b["eq"] for b in self.bazas] + [e2]
                    r = resolver(bz, self.mano_eq)
                    if r is None and any(manos.values()):
                        r = simular(manos, bz, [], orden_desde(sale), self.mano_eq)
                    g += (r or self.mano_eq) == eq
            p = g / len(mu)
            if p > pm + 0.02:          # a casi igual chance, la más baja (se guardan las buenas)
                mejor, pm = c, p
        return mejor

    def jugar(self):
        sale = self.mano
        for nb in range(3):
            self.trick, self.orden = [], orden_desde(sale)
            while self.orden:
                q = self.orden[0]
                if nb == 0 and q in self.seq[2:]:
                    self.ronda_envido(q)
                    self.env_paso.add(q)
                    if self.ganador:
                        return
                    if self.gano_con_envido():
                        return
                self.ronda_truco(q)
                if self.ganador or self.gano_con_envido():
                    return
                c = self.elegir_carta(q)
                self.quedan[q].remove(c)
                self.jugadas[q].append(c)
                self.trick.append((q, c))
                self.orden.pop(0)
                self.ev(q, "tirar", carta=c, nombre=nombre(c), baza=nb + 1)
            eq, sale_p = ganador_baza(self.trick)
            self.bazas.append(dict(eq=eq, cartas=list(self.trick), sale=sale_p))
            gan_p = sale_p if eq else None
            self.ev(gan_p or sale_p, "baza", n=nb + 1, gana=eq or "parda", jugador=gan_p)
            g = resolver([b["eq"] for b in self.bazas], self.mano_eq)
            if g:
                self.ganador, self.valor_final, self.motivo = g, self.truco_val, "ganó las bazas"
                return
            sale = sale_p
        self.ganador, self.valor_final, self.motivo = self.mano_eq, self.truco_val, "todo pardo"

    def gano_con_envido(self):
        """18/12 (6): si el envido querido le da el partido a una pareja, la mano termina ahí (muestra y gana)."""
        e = self.env_res
        if e and e.get("querido") and self.base()[e["ganador"]] >= self.a:
            self.ganador, self.valor_final, self.motivo = e["ganador"], 0, "ganó el partido con el envido"
            return True
        return False

    def mostrar_tanto(self):
        """18/12 (5): el que ganó el envido querido muestra las cartas en la mesa ("veintiocho en mesa").
        Si no las muestra, todo lo cantado va para el rival: acá siempre las muestra."""
        if self.env_res and self.env_res.get("querido") and getattr(self, "tanto_gana", None):
            p, t = self.tanto_gana
            self.ev(p, "muestra", tanto=t, cartas=self.cartas_tanto(p))

    def anotar(self):
        self.mostrar_tanto()
        fin = False
        if self.env_res:
            e = self.env_res
            self.puntos[e["ganador"]] += e["valor"]       # 18/12: se anota todo, aunque pase de 30
            self.ev(e["ganador"], "puntos", suma=e["valor"], por="envido", marcador=dict(self.puntos))
            fin = self.puntos[e["ganador"]] >= self.a
        if not fin:
            g = self.ganador
            self.puntos[g] += self.valor_final
            self.ev(g, "puntos", suma=self.valor_final, por="truco" if self.truco_nivel else "mano", marcador=dict(self.puntos))

    def resumen(self):
        return dict(n=self.n, reparte=self.reparte, mano=self.mano, pies=self.pie,
                    cartas=self.cartas, envido={p: self.env_jugador(p) for p in J},
                    eventos=self.eventos, ganador=self.ganador, valor=self.valor_final, motivo=self.motivo,
                    marcador=dict(self.puntos))


def texto(m):
    L = [f"— Mano {m['n']} (reparte {m['reparte']}, es mano {m['mano']}, pies {m['pies']}) —"]
    for q in J:
        L.append(f"  {q:6s} [{EQ[q]}]: {', '.join(nombre(c) for c in m['cartas'][q])}  [envido {m['envido'][q]}]")
    for e in m["eventos"]:
        q, t = e["quien"], e["tipo"]
        if t == "canto": L.append(f"  {q}: ¡{e['canto']}!" + ("  (farol)" if e.get("farol") else "") + (f"  [{e['marca']}]" if e.get("marca") else ""))
        elif t in ("quiero", "no_quiero"): L.append(f"  {q}: {t.replace('_', ' ')}")
        elif t == "tanto": L.append(f"  {q}: {e['tanto']}")
        elif t == "son_mejores": L.append(f"  {q}: {e['tanto']} son mejores")
        elif t == "paso": L.append(f"  {q}: paso ({e['tanto']})")
        elif t == "son_buenas": L.append(f"  {q}: son buenas ({e['tanto']})")
        elif t == "muestra": L.append(f"  {q}: {e['tanto']} en mesa {e['cartas']}")
        elif t == "respuesta_doble": L.append(f"  {q}: envido {'sí' if e['envido'] else 'no'}, truco {'sí' if e['truco'] else 'no'}")
        elif t == "truco_anulado": L.append(f"  ({q}: el truco quedó sin cantar)")
        elif t == "gana_tanto": L.append(f"    → envido para {q} con {e['tanto']}")
        elif t == "envido_primero": L.append(f"  {q}: ¡el envido está primero!")
        elif t == "tirar": L.append(f"  {q} tira {e['nombre']}")
        elif t == "baza": L.append(f"    → baza {e['n']}: {e['gana']} ({e['jugador']})")
        elif t == "puntos": L.append(f"  +{e['suma']} {q} ({e['por']}) → A {e['marcador']['A']} · B {e['marcador']['B']}")
    return "\n".join(L)


def partido(a=30, semilla=None, repetir=None):
    srng = random.SystemRandom()
    viejas = [m["cartas"] for m in json.load(open(repetir))["manos"]] if repetir else []
    semilla = semilla if semilla is not None else srng.randrange(10 ** 9)
    rng = random.Random(semilla)
    puntos = {"A": 0, "B": 0}
    reparte = "grok"
    manos = []
    while max(puntos.values()) < a and len(manos) < 80:
        k = len(manos)
        m = Mano4(rng, srng, puntos, k + 1, reparte, a, viejas[k] if k < len(viejas) else None)
        m.jugar()
        m.anotar()
        manos.append(m.resumen())
        reparte = J[(J.index(reparte) + 1) % 4]
    gan = max("AB", key=lambda q: puntos[q])
    return dict(a=a, semilla=semilla, ganador=gan, final=dict(puntos), manos=manos)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", type=int, default=30)
    ap.add_argument("--semilla", type=int)
    ap.add_argument("--salida")
    ap.add_argument("--repetir", help="partido .json del que se toman las mismas cartas")
    x = ap.parse_args()
    P = partido(x.a, x.semilla, x.repetir)
    for m in P["manos"]:
        print(texto(m))
    print(f"\nFINAL: A {P['final']['A']} · B {P['final']['B']} — gana {P['ganador']} ({len(P['manos'])} manos)")
    if x.salida:
        os.makedirs(os.path.dirname(os.path.abspath(x.salida)), exist_ok=True)
        json.dump(P, open(x.salida, "w"), ensure_ascii=False, indent=1)
        print("guardado:", x.salida)
