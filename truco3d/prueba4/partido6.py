"""Partido de truco de a 6 (3 contra 3, sin flor), a 30, con pica pica y SEÑAS. Cartas al azar de verdad.

Uso:  python3 truco3d/prueba4/partido6.py [--a 30] [--semilla N] [--salida truco3d/partidos/a6.json]

"Yanquis contra el resto del mundo" (20/12, pedido de Valentín): A = Claude + ChatGPT + Gemini,
B = DeepSeek + Qwen + Mistral. Sentados alternados, en orden de juego: claude, deepseek, gpt, qwen, gemini, mistral
(cada uno juega después del de su derecha). Enfrente de cada uno queda un rival (i y i+3).

Reglas (las de partido4.py, de a 6, más lo que pidió Valentín el 19/12):
- Pie = el último de cada equipo en jugar. Solo el pie canta, responde y sube el envido (regla de la casa).
- PICA PICA (como el sitio de truco): mientras el que va arriba tenga de 5 a 24 (a 30), se alternan una redonda y una
  de pica pica. En la pica pica cada uno juega un mano a mano contra el de enfrente, los tres uno detrás del otro
  (primero el mano de la vuelta), con las cartas ya repartidas, y cada punto va al equipo. En el mano a mano los dos
  son pie (los dos pueden cantar envido) y no hay señas (cada uno está solo).
- SEÑAS (19/12, Valentín): nadie sabe las cartas de sus compañeros. Al repartir, en la redonda, cada uno les hace a sus
  compañeros la seña de su mejor carta (ancho de espada: cejas; ancho de basto: guiño; siete de espada: boca a la
  derecha; siete de oro: boca a la izquierda; tres: se muerde el labio; dos: trompita) y frunce la nariz si tiene
  buenos tantos (27 o más). Sin seña = no tiene ninguna de esas cartas. La seña la ven los compañeros y, a veces, un
  rival atento (OJO). Todo lo que decide cada uno (cantos, cartas, pensamientos) sale solo de sus cartas, lo jugado,
  lo dicho en voz alta y las señas que vio (vistas / sortear).
- Los tantos se dicen en orden de mano: "tengo N", "N son mejores", "paso". El que no puede ganar dice "paso" si
  todavía le falta hablar a un compañero (puede tener más) y "son buenas" si es el último de su equipo. Uno solo por
  equipo dice "son buenas" y después ya nadie habla de tantos. El que gana el envido muestra las cartas ("N en mesa").
- Estrategia de puntos (18/12): con la pareja a 1 punto, solo la falta (y nada de truco); el que va perdiendo no canta
  una falta que vale 3 o menos; contra uno que está a 1, se sube siempre. Con 28 o más (o un compañero que frunció la
  nariz) se canta el envido. El pie a veces miente con los tantos ("roba").
"""
import argparse, itertools, json, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cerebro as CB

J = ["claude", "deepseek", "gpt", "qwen", "gemini", "mistral"]
EQ = {"claude": "A", "gpt": "A", "gemini": "A", "deepseek": "B", "qwen": "B", "mistral": "B"}
SOCIOS = {q: [p for p in J if EQ[p] == EQ[q] and p != q] for q in J}
FRENTE = {q: J[(J.index(q) + 3) % 6] for q in J}
OTRO_EQ = {"A": "B", "B": "A"}
MAZO = CB.MAZO
rank, envido, num = CB.rank, CB.envido, CB.num
NOM_PALO = {"o": "oro", "c": "copa", "e": "espada", "b": "basto"}
BRAVAS = ("1e", "1b", "7e", "7o")
R2 = rank("2o")                                  # de acá para arriba se hace seña (bravas, treses y doses)

def sena_de(c):
    """La seña de una carta (nombre interno del gesto) o None."""
    if c == "1e": return "cejas"
    if c == "1b": return "guino"
    if c == "7e": return "boca_der"
    if c == "7o": return "boca_izq"
    if num(c) == 3: return "labio"
    if num(c) == 2: return "trompita"
    return None

GESTO_TXT = {"cejas": "levanta las cejas", "guino": "guiña un ojo", "boca_der": "tuerce la boca a la derecha",
             "boca_izq": "tuerce la boca a la izquierda", "labio": "se muerde el labio", "trompita": "hace trompita",
             "nariz": "frunce la nariz"}
GESTO_CARTA = {"cejas": "el ancho de espada", "guino": "el ancho de basto", "boca_der": "el siete de espada",
               "boca_izq": "el siete de oro", "labio": "un tres", "trompita": "un dos", "nariz": "buenos tantos"}

# personalidad: umbrales de chance de ganar la mano para cantar truco/retruco/vale4, faroles y qué tan atento es a
# las señas de los rivales (OJO)
PERS = {
    "claude":   dict(truco=(0.66, 0.78, 0.9), farol=0.02, farol_env=0.01, farol_falta=0.12, disimula=0.6, mentira=0.015, ojo=0.028),
    "gpt":      dict(truco=(0.58, 0.72, 0.86), farol=0.13, farol_env=0.06, farol_falta=0.3, disimula=0.4, mentira=0.06, ojo=0.021),
    "gemini":   dict(truco=(0.64, 0.76, 0.88), farol=0.04, farol_env=0.02, farol_falta=0.12, disimula=0.5, mentira=0.025, ojo=0.07),
    # DeepSeek, el Gasolero: juega barato y gana igual (canta con poco, rara vez farolea)
    "deepseek": dict(truco=(0.6, 0.74, 0.88), farol=0.05, farol_env=0.03, farol_falta=0.2, disimula=0.6, mentira=0.03, ojo=0.035),
    # Qwen, la Paciente: espera, casi nunca miente
    "qwen":     dict(truco=(0.7, 0.8, 0.9), farol=0.02, farol_env=0.01, farol_falta=0.1, disimula=0.7, mentira=0.015, ojo=0.035),
    # Mistral, el Ventarrón: canta todo, de una
    "mistral":  dict(truco=(0.52, 0.68, 0.82), farol=0.16, farol_env=0.08, farol_falta=0.35, disimula=0.3, mentira=0.06, ojo=0.021),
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
    """trick: [(jugador, carta)] -> (equipo o None, jugador que sale después)."""
    top = max(rank(c) for _, c in trick)
    tops = [(p, c) for p, c in trick if rank(c) == top]
    eqs = {EQ[p] for p, _ in tops}
    if len(eqs) == 2:
        return None, tops[0][0]
    return eqs.pop(), tops[0][0]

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
    comp_despues = any(EQ[x] == EQ[p] for x in quedan_trick)
    if EQ[best[0]] == EQ[p] and (not rivales_despues or rb >= 11):
        return m[0]
    gana = [c for c in m if rank(c) > rb]
    if gana:
        if rivales_despues and comp_despues and rank(gana[0]) < 10:
            return m[0]
        return gana[0]
    return m[0]

def simular(manos, bazas, trick, orden, mano_eq, ciclo):
    """Juega lo que falta con la política simple. manos: {jugador: cartas que le quedan}. Devuelve el equipo ganador."""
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
        if not any(manos[p] for p in ciclo):
            return resolver(bazas + [None] * (3 - len(bazas)), mano_eq) or mano_eq
        i = ciclo.index(sale)
        trick, orden = [], [ciclo[(i + k) % len(ciclo)] for k in range(len(ciclo))]


class Mano6:
    def __init__(self, rng, srng, puntos, n, reparte, a=30, cartas=None, act=None, duelo=None):
        self.rng, self.puntos, self.n, self.a = rng, puntos, n, a
        self.reparte, self.duelo = reparte, duelo
        if act:                                  # mano a mano de la pica pica: [mano, el de enfrente]
            self.seq = list(act)
        else:
            i = (J.index(reparte) + 1) % 6
            self.seq = [J[(i + k) % 6] for k in range(6)]
        self.ciclo = [p for p in J if p in self.seq]          # orden de la mesa entre los que juegan
        self.mano = self.seq[0]
        self.mano_eq = EQ[self.mano]
        self.pie = {}
        for p in self.seq:
            self.pie[EQ[p]] = p                  # el último de cada equipo
        if cartas:
            self.cartas = {p: list(cartas[p]) for p in J}
        else:
            mazo = list(MAZO)
            srng.shuffle(mazo)                   # cartas al azar de verdad (SystemRandom)
            self.cartas = {p: [] for p in J}
            for _ in range(3):
                for p in self.seq:
                    self.cartas[p].append(mazo.pop())
        self.info = {}          # lo dicho en voz alta de tantos: r -> ("=", n) | ("<=", n) | (">=", n)
        self.quedan = {p: list(v) for p, v in self.cartas.items()}
        self.jugadas = {p: [] for p in J}
        self.eventos = []
        self.env_cerrado = False
        self.env_paso = set()
        self.env_res = None
        self.truco_val, self.truco_quiero, self.truco_nivel = 1, None, 0
        self.truco_anulado = False
        self.bazas, self.trick, self.orden = [], [], []
        self.ganador = None
        # lo que sabe cada uno de los demás (señas): sabe[q][p] = {"cartas": set, "cota": rank|None, "nariz": bool|None}
        self.sabe = {q: {} for q in J}
        self.ev(reparte, "reparte", mano=self.mano, duelo=duelo, act=list(self.seq))
        if not act:
            self.hacer_senas()

    def ev(self, quien, tipo, **kw):
        self.eventos.append(dict(quien=quien, tipo=tipo, **kw))

    def socios(self, q):
        return [p for p in SOCIOS[q] if p in self.seq]

    def rivales(self, q):
        return [p for p in self.seq if EQ[p] != EQ[q]]

    def orden_desde(self, p):
        i = self.ciclo.index(p)
        return [self.ciclo[(i + k) % len(self.ciclo)] for k in range(len(self.ciclo))]

    # -------------------------------------------------------------- señas (solo en la redonda)
    def hacer_senas(self):
        """Cada uno le hace a sus compañeros la seña de su mejor carta y frunce la nariz con 27 o más de tanto.
        Los compañeros la ven siempre; cada rival la ve con su chance de OJO."""
        for q in self.seq:
            for p in SOCIOS[q]:
                self.sabe[p][q] = dict(cartas=set(), cota=R2 - 1, nariz=False)
        for q in self.seq:
            senables = sorted([c for c in self.cartas[q] if rank(c) >= R2], key=rank, reverse=True)
            gestos = []
            if senables:
                gestos.append((sena_de(senables[0]), senables[0]))
            if envido(self.cartas[q]) >= 27:
                gestos.append(("nariz", None))
            for g, c in gestos:
                vio = [r for r in self.rivales(q) if self.rng.random() < PERS[r]["ojo"]]
                self.ev(q, "sena", gesto=g, carta=c, a=list(SOCIOS[q]), vio=vio, mentira=False)
                for p in SOCIOS[q] + vio:
                    s = self.sabe[p].setdefault(q, dict(cartas=set(), cota=None, nariz=None))
                    if c:
                        s["cartas"].add(c)
                        s["cota"] = rank(c)          # es su mejor carta: las otras no la pasan
                    else:
                        s["nariz"] = True
            # 22/12 (Valentín): a veces una seña de mentira, hecha para que la vean los rivales. Los compañeros saben
            # que es mentira; el rival que la ve se la cree (salvo que esa carta la tenga él).
            if self.rng.random() < PERS[q].get("mentira", 0.06):
                falsas = [c for c in BRAVAS if c not in self.cartas[q]
                          and (not senables or rank(c) > rank(senables[0]))]
                if falsas:
                    c = self.rng.choice(falsas)
                    vio = [r for r in self.rivales(q) if self.rng.random() < 0.55]
                    if vio:
                        self.ev(q, "sena", gesto=sena_de(c), carta=c, a=[], vio=vio, mentira=True,
                                descubre=[r for r in vio if c in self.cartas[r]])
                        for r in vio:
                            if c in self.cartas[r]:
                                continue
                            s = self.sabe[r].setdefault(q, dict(cartas=set(), cota=None, nariz=None))
                            s["cartas"].add(c)
                            s["cota"] = max(s.get("cota") or 0, rank(c))

    # -------------------------------------------------------------- valores (chance de ganar el partido)
    def base(self):
        b = dict(self.puntos)
        if self.env_res:
            b[self.env_res["ganador"]] += self.env_res["valor"]
        return b

    def V(self, eq, mio=0, suyo=0):
        return CB.valor(self.base(), eq, self.a, mio, suyo)

    def falta_vale(self):
        # 23/12 (Valentín): en el pica pica la falta envido vale 6 puntos
        if self.duelo:
            return 6
        return self.a - max(self.puntos.values())

    def a_uno(self, eq):
        return self.base()[eq] >= self.a - 1

    def desesperado(self, eq):
        return self.a_uno(OTRO_EQ[eq]) and not self.a_uno(eq)

    def falta_inutil(self, eq):
        return self.puntos[eq] < max(self.puntos.values()) and self.falta_vale() <= 3

    # -------------------------------------------------------------- lo que ve cada uno
    def jugadas_todas(self):
        return {c for v in self.jugadas.values() for c in v}

    def conocidas(self, q, p):
        """Cartas de p que q cree que p todavía tiene (por señas; puede ser una seña de mentira)."""
        if p == q:
            return list(self.quedan[q])
        s = self.sabe[q].get(p)
        fuera = self.jugadas_todas() | set(self.cartas[q])
        cs = [c for c in (s["cartas"] if s else ()) if c not in fuera]
        return sorted(cs, key=rank, reverse=True)[:len(self.quedan[p])]

    def vistas(self, q):
        v = set(self.cartas[q]) | self.jugadas_todas()
        for p in self.seq:
            if p != q:
                v |= set(self.conocidas(q, p))
        return v

    def _ok_jugador(self, q, p, mano_p):
        """¿La mano completa de p (lo que le queda) cuadra con lo que q sabe de p?"""
        s = self.sabe[q].get(p)
        full = self.jugadas[p] + mano_p
        if s:
            if s.get("cota") is not None:
                for c in mano_p:
                    if c not in s["cartas"] and rank(c) > s["cota"]:
                        return False
            if s.get("nariz") is True and envido(full) < 27:
                return False
            if s.get("nariz") is False and envido(full) >= 27:
                return False
            # 23/12: lo que dijo en voz alta al compañero ("nada", "Navidad", "algo", "Año Nuevo"); el rival se lo cree
            d = s.get("env_dicho")
            if d is not None:
                e = envido(full)
                if (d == 0 and e >= 24) or (d == 24 and e not in (24, 25)) or (d == 27 and not 27 <= e <= 29) or (d == 30 and e < 30):
                    return False
        if p in self.info:
            op, v = self.info[p]
            e = envido(full)
            if (op == "=" and e != v) or (op == "<=" and e > v) or (op == ">=" and e < v):
                return False
        return True

    def sortear(self, q, n=70, filtro_rival=None):
        """Manos posibles (lo que les queda) de todos los demás que juegan, según lo que vio q."""
        otros = [p for p in self.seq if p != q]
        resto = [c for c in MAZO if c not in self.vistas(q)]
        out = []
        intentos = 0
        while len(out) < n and intentos < n * 40:
            intentos += 1
            pool = list(resto)
            self.rng.shuffle(pool)
            d, ok = {}, True
            for p in otros:
                fijas = self.conocidas(q, p)
                k = len(self.quedan[p]) - len(fijas)
                hecho = False
                for _ in range(60):
                    cand = self.rng.sample(pool, k) if k else []
                    if self._ok_jugador(q, p, fijas + cand):
                        hecho = True
                        break
                if not hecho:
                    ok = False
                    break
                for c in cand:
                    pool.remove(c)
                d[p] = fijas + cand
            if ok and (filtro_rival is None or filtro_rival(d)):
                out.append(d)
        if not out:          # nada cuadra (pasa muy poco): se sortea sin las restricciones de tantos
            for _ in range(max(10, n // 3)):
                pool = list(resto)
                self.rng.shuffle(pool)
                d = {}
                for p in otros:
                    fijas = self.conocidas(q, p)
                    k = len(self.quedan[p]) - len(fijas)
                    d[p] = fijas + pool[:k]
                    pool = pool[k:]
                out.append(d)
        return out

    def p_mano(self, q, filtro_rival=None, n=70):
        """Chance de que el equipo de q gane las bazas desde acá (solo con lo que sabe q)."""
        eq = EQ[q]
        g = 0
        mu = self.sortear(q, n, filtro_rival)
        for d in mu:
            manos = dict(d)
            manos[q] = list(self.quedan[q])
            g += simular(manos, [b["eq"] for b in self.bazas], self.trick, self.orden, self.mano_eq, self.ciclo) == eq
        return g / len(mu)

    def filtro_fuerte(self, eq_canto, prob_farol):
        """Lo creíble después de un canto: el equipo que cantó tiene algo (o miente)."""
        def f(d):
            rs = sorted([rank(c) for r in d if EQ[r] == eq_canto for c in d[r]], reverse=True) + [0, 0]
            ya = [b["eq"] for b in self.bazas].count(eq_canto)
            return rs[0] >= 11 or rs[0] + rs[1] >= 19 or (ya and rs[0] >= 9) or self.rng.random() < prob_farol + 0.08
        return f

    # -------------------------------------------------------------- envido (solo el pie)
    def env_jugador(self, p):
        return envido(self.cartas[p])

    def ganador_envido(self):
        mx = max(self.env_jugador(p) for p in self.seq)
        for p in self.seq:
            if self.env_jugador(p) == mx:
                return EQ[p], p

    def e_mio(self, q):
        """El tanto del equipo según q: el suyo, o lo que le dijeron sus compañeros (en clave) o la nariz."""
        e = self.env_jugador(q)
        for p in self.socios(q):
            s = self.sabe[q].get(p, {})
            if s.get("nariz"):
                e = max(e, 27)
            if s.get("env_min") is not None:
                e = max(e, s["env_min"])
        return e

    def preguntar_tantos(self, q):
        """22/12 (Valentín): siempre se les pregunta a los compañeros si tienen tantos. Contestan en clave:
        24-25 "Navidad", 27-29 "algo tengo", 30 o más "Año Nuevo", lo demás "nada"."""
        socios = [p for p in self.socios(q)]
        if not socios or getattr(self, "pregunto", None) == EQ[q]:
            return
        self.pregunto = EQ[q]
        self.ev(q, "pregunta_tantos", a=socios)
        eq = EQ[q]
        for p in socios:
            e = self.env_jugador(p)
            cod, lo = ("anio_nuevo", 30) if e >= 30 else ("algo", 27) if e >= 27 else ("navidad", 24) if e in (24, 25) else ("nada", 0)
            # 23/12 (Valentín): a veces el que tiene mucho dice "nada" para ir a la pesca (que los rivales canten y
            # subirles). Solo si ya le frunció la nariz al que pregunta (así su compañero sabe que es mentira), si
            # nadie está a uno y si la falta no es un regalo
            pesca = (e >= 30 and self.sabe[q].get(p, {}).get("nariz") and not self.a_uno(eq)
                     and not self.a_uno(OTRO_EQ[eq]) and self.rng.random() < 0.35)
            if pesca:
                cod = "nada"
                self.pesca = eq
            self.ev(p, "responde_tantos", codigo=cod, tanto=e, a=q, pesca=bool(pesca))
            self.sabe[q].setdefault(p, dict(cartas=set(), cota=None, nariz=None))["env_min"] = lo
            if not pesca:
                # lo que dice en voz alta lo oyen todos (los rivales también)
                for r in self.seq:
                    if EQ[r] != eq:
                        self.sabe[r].setdefault(p, dict(cartas=set(), cota=None, nariz=None))["env_dicho"] = lo
            else:
                for r in self.seq:
                    if EQ[r] != eq:
                        self.sabe[r].setdefault(p, dict(cartas=set(), cota=None, nariz=None))["env_dicho"] = 0

    def nariz_socio(self, q):
        return any(self.sabe[q].get(p, {}).get("nariz") for p in self.socios(q))

    def _envidos(self, q, d):
        vals = {p: envido(self.jugadas[p] + d[p]) for p in d}
        vals[q] = self.env_jugador(q)
        return vals

    def p_envido(self, q, filtro=None, n=120):
        """Chance de que el equipo de q gane el envido (con lo que sabe q). filtro(mejor del rival)."""
        eq = EQ[q]
        gana = tot = 0
        for d in self.sortear(q, n):
            vals = self._envidos(q, d)
            su = max(v for p, v in vals.items() if EQ[p] != eq)
            if filtro and not filtro(su):
                continue
            mio = max(v for p, v in vals.items() if EQ[p] == eq)
            mio_pos = min(self.seq.index(p) for p, v in vals.items() if EQ[p] == eq and v == mio)
            su_pos = min(self.seq.index(p) for p, v in vals.items() if EQ[p] != eq and v == su)
            gana += mio > su or (mio == su and mio_pos < su_pos)
            tot += 1
        return gana / max(1, tot)

    def _p_rival_llega(self, q, thr, n=80):
        eq = EQ[q]
        ok = tot = 0
        for d in self.sortear(q, n):
            vals = self._envidos(q, d)
            ok += max(v for p, v in vals.items() if EQ[p] != eq) >= thr
            tot += 1
        return ok / max(1, tot)

    def p_envido_sin(self, q, thr):
        return 1 - self._p_rival_llega(q, thr)

    def valor_envido(self, cadena):
        v = 0
        for c in cadena:
            if c == "falta envido":
                return self.falta_vale()
            v += {"envido": 2, "envido envido": 2, "real envido": 3}[c]
        return v

    def ronda_envido(self, q, combo_ok=True, preguntar=True):
        """q es pie, todavía no tiró: decide si canta el envido."""
        if self.env_cerrado or self.truco_quiero or self.jugadas[q] or self.pie[EQ[q]] != q:
            return False
        eq = EQ[q]
        if preguntar and not self.a_uno(eq):
            self.preguntar_tantos(q)
        e_mio = self.e_mio(q)
        if self.a_uno(eq) and not self.a_uno(OTRO_EQ[eq]):
            return self._cadena_envido(q, "falta envido", False, "le_falta_uno")
        if getattr(self, "pesca", None) == eq:
            return False          # 23/12: el compañero fue a la pesca: se calla y espera que canten los rivales
        # con 29 o más y cartas para el truco, "envido y truco" todo junto
        if combo_ok and self.truco_nivel == 0 and self.env_jugador(q) >= 29 and self.p_mano(q) >= PERS[q]["truco"][0]:
            return self.ronda_combo(q)
        no_canto = self.V(eq)
        opciones = {}
        for canto in ("envido", "real envido", "falta envido"):
            val = self.valor_envido([canto])
            thr = 26 if val <= 2 else 27 if val == 3 else 28 if val < 8 else 29
            pw = self.p_envido(q, lambda su, t=thr: su >= t, 70)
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
        if opciones[mejor] > no_canto + 0.002 and e_mio >= 25:
            canto = mejor
            if e_mio >= 30 and canto != "envido" and self.rng.random() < PERS[q]["disimula"]:
                canto, marca = "envido", "disimula"
        elif (q == self.seq[-1] and otro_pie in self.env_paso and e_mio <= 24
              and 2 < self.falta_vale() < 12 and not self.falta_inutil(eq) and self.rng.random() < PERS[q]["farol_falta"]):
            canto, farol, marca = "falta envido", True, "roba"   # el último se la juega sin nada
        elif e_mio <= 20 and self.rng.random() < PERS[q]["farol_env"]:
            canto, farol = ("real envido" if self.rng.random() < 0.6 else "envido"), True
        if not canto and e_mio >= 27:
            canto = "envido"       # 22/12: con 27 o más (suyo o de un compañero) se canta el envido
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
            pw = self.p_envido(resp, lambda su: su >= piso or self.rng.random() < pf, 100)
            er = EQ[resp]
            ev_q = pw * self.V(er, v_q) + (1 - pw) * self.V(er, 0, v_q)
            ev_no = self.V(er, 0, v_no)
            sube = None
            e_r = self.e_mio(resp)
            # (a uno de ganar: subir a la falta solo si la falta no vale más que lo que ya está cantado; en el pica
            # pica vale 6 y no conviene)
            if (ult != "falta envido" and self.a_uno(er) and not self.a_uno(EQ[actual])
                    and self.falta_vale() <= max(v_q, 1)):
                cadena.append((resp, "falta envido", False, "le_falta_uno")); actual = resp
                continue
            if ult != "falta envido" and pw > 0.62:
                subidas = (["real envido"] if ult == "envido" else []) + ["falta envido"]
                if (self.falta_vale() >= self.a // 2 and e_r < 31) or self.falta_inutil(er):
                    subidas = [x for x in subidas if x != "falta envido"]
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
            quiere = ev_q >= ev_no or (ult in ("envido", "real envido") and self.e_mio(resp) >= 28)
            # 22/12: un real envido no se quiere con menos de 27, ni una falta que vale mucho con menos de 28
            if not self.desesperado(er) and ((ult == "real envido" and e_r < 27) or
                                             (ult == "falta envido" and v_q > 2 and e_r < 28)):
                quiere = False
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
        """ "Envido y truco." Respuestas: "Quiero", "No quiero", "Paso el primero, quiero el segundo"
        (solo el truco) o "Paso el segundo, quiero el primero" (solo el envido)."""
        eq = EQ[q]
        resp = self.pie[OTRO_EQ[eq]]
        er = EQ[resp]
        self.ev(q, "canto", canto="ENVIDO Y TRUCO", farol=False, marca=None, chance=round(self.p_mano(q), 2))
        self.info[q] = (">=", 29)
        pw = self.p_envido(resp, lambda su: su >= 26, 100)
        ev_q = pw * self.V(er, 2) + (1 - pw) * self.V(er, 0, 2)
        env_si = ev_q >= self.V(er, 0, 1) or self.env_jugador(resp) >= 28
        pr = self.p_mano(resp, self.filtro_fuerte(eq, PERS[q]["farol"]))
        truco_si = (pr * self.V(er, 2) + (1 - pr) * self.V(er, 0, 2) >= self.V(er, 0, 1)
                    and (self.con_cartas(resp) or pr >= 0.75 or self.desesperado(er)))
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

    def cartas_tanto(self, p):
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
        """En orden de mano: el primero "tengo N"; el que tiene más que el mejor dicho, "N son mejores"; el que no,
        "paso" si su equipo ya gana o si todavía le falta hablar a un compañero (puede tener más), y "son buenas" si es
        el último de su equipo en hablar. Después del "son buenas" no habla nadie más. Empate: gana el más cerca del mano."""
        mejor, mejor_p = -1, None
        ini = len(self.eventos)
        for j, p in enumerate(self.seq):
            e = self.env_jugador(p)
            falta_socio = any(s in self.seq[j + 1:] for s in self.socios(p))
            if mejor_p is None:
                self.ev(p, "tanto", tanto=e)
                mejor, mejor_p = e, p
                self.info[p] = ("=", e)
            elif e > mejor:
                self.ev(p, "son_mejores", tanto=e, contra=mejor)
                mejor, mejor_p = e, p
                self.info[p] = ("=", e)
            elif EQ[mejor_p] == EQ[p] or falta_socio:
                self.ev(p, "paso", tanto=e, contra=mejor)
                self.info[p] = ("<=", mejor)
            else:
                self.ev(p, "son_buenas", tanto=e, contra=mejor)
                self.info[p] = ("<=", mejor)
                break
        if not any(e["tipo"] == "son_buenas" for e in self.eventos[ini:]):
            p = self.pie[OTRO_EQ[EQ[mejor_p]]]
            self.ev(p, "son_buenas", tanto=self.env_jugador(p), contra=mejor)
        self.ev(mejor_p, "gana_tanto", tanto=mejor)
        self.tanto_gana = (mejor_p, mejor)

    # -------------------------------------------------------------- truco
    def con_cartas(self, q):
        """22/12 (Valentín): no se quiere un truco "sin nada" (3-sota-10, sota-rey-6, 5-6-caballo). Hace falta una
        brava, o dos cartas del dos para arriba, en lo que le queda a q más lo que sabe de sus compañeros; o una del dos
        para arriba con una baza ya ganada."""
        eq = EQ[q]
        mias = list(self.quedan[q]) + [c for p in self.socios(q) for c in self.conocidas(q, p)]
        altas = [c for c in mias if rank(c) >= R2]
        ganadas = [b["eq"] for b in self.bazas].count(eq)
        return any(c in BRAVAS for c in mias) or len(altas) >= 2 or (ganadas and altas)

    def ronda_truco(self, q):
        eq = EQ[q]
        if self.ganador or self.truco_nivel >= 3 or (self.truco_quiero and self.truco_quiero != eq):
            return
        pies = set(self.pie.values())
        if not self.bazas and not self.env_cerrado and len(self.env_paso) < 2 and q not in pies:
            return
        apretar = self.a_uno(OTRO_EQ[eq])          # 23/12 (Valentín): rival a uno de ganar: hay que apretarlos
        if self.a_uno(eq) and not apretar:
            return
        if self.truco_nivel and self.base()[eq] + self.truco_val >= self.a:
            return                      # 22/12: lo querido ya le alcanza para ganar: subir regala un punto
        pt = self.p_mano(q)
        nivel = self.truco_nivel
        segura = pt >= 0.999
        farol = False
        buenas = [c for p in [q] + self.socios(q) for c in self.conocidas(q, p)]
        if segura or self.desesperado(eq) or apretar:
            pass
        elif pt >= PERS[q]["truco"][nivel] and (nivel == 0 or any(c in BRAVAS for c in buenas) or self.bazas):
            pass
        elif nivel == 0 and pt < 0.35 and self.rng.random() < PERS[q]["farol"]:
            farol = True
        else:
            return
        while True:
            canto = ["TRUCO", "RETRUCO", "VALE CUATRO"][nivel]
            self.ev(q, "canto", canto=canto if nivel == 0 else "QUIERO " + canto, farol=farol, chance=round(pt, 2),
                    marca="apretar" if apretar and not segura else None)
            resp = self.pie[OTRO_EQ[EQ[q]]]
            if nivel == 0 and not self.bazas and not self.env_cerrado and not self.jugadas[resp]:
                n0 = len(self.eventos)
                if self.ronda_envido(resp, combo_ok=False, preguntar=False):
                    e0 = self.eventos[n0]
                    if e0.get("tipo") == "canto" and e0.get("canto") == "ENVIDO" and e0.get("quien") == resp:
                        e0["primero"] = True
                    self.eventos.insert(n0, dict(quien=resp, tipo="envido_primero"))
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
            alcanza = self.base()[er] + vq >= self.a      # 22/12: si con querer ya gana, no sube (regala un punto)
            if nivel < 2 and not self.a_uno(er) and not alcanza and (pr >= 0.999 or self.desesperado(er) or (
                    pr >= PERS[resp]["truco"][nivel + 1] and self.con_cartas(resp))):
                q, nivel, farol, pt = resp, nivel + 1, False, pr
                self.truco_val, self.truco_quiero, self.truco_nivel = nivel + 1, er, nivel
                continue
            if ev_q >= ev_n and (self.con_cartas(resp) or pr >= 0.75 or self.desesperado(er)):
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
        if len(self.orden) == 1 and self.trick:      # último de la baza
            top = max(self.trick, key=lambda x: rank(x[1]))
            if EQ[top[0]] == eq and all(rank(c) != rank(top[1]) or EQ[p] == eq for p, c in self.trick):
                return mano[0]
            gana = [c for c in mano if rank(c) > rank(top[1])]
            if gana:
                return gana[0]
        mu = self.sortear(q, 300)
        # 23/12 (Valentín: La Calladita tiró el 2 en vez del 7 de espada y perdieron): además de la chance de ganar la
        # mano, cuenta la chance de ganar esta baza cuando perderla es perder la mano
        necesita = resolver([b["eq"] for b in self.bazas] + [OTRO_EQ[eq]], self.mano_eq) == OTRO_EQ[eq]
        mejor, pm = None, -1
        for c in mano:
            g = gb = 0
            for d in mu:
                if necesita:
                    mm = {k: list(v) for k, v in d.items()}
                    tr = self.trick + [(q, c)]
                    od = list(self.orden[1:])
                    while od:
                        x = od.pop(0)
                        cx = greedy(x, mm[x], tr, od)
                        mm[x].remove(cx)
                        tr.append((x, cx))
                    gb += ganador_baza(tr)[0] == eq
                manos = dict(d)
                manos[q] = [x for x in self.quedan[q] if x != c]
                trick = self.trick + [(q, c)]
                orden = self.orden[1:]
                if orden:
                    g += simular(manos, [b["eq"] for b in self.bazas], trick, orden, self.mano_eq, self.ciclo) == eq
                else:
                    e2, sale = ganador_baza(trick)
                    bz = [b["eq"] for b in self.bazas] + [e2]
                    r = resolver(bz, self.mano_eq)
                    if r is None and any(manos[p] for p in self.ciclo):
                        r = simular(manos, bz, [], self.orden_desde(sale), self.mano_eq, self.ciclo)
                    g += (r or self.mano_eq) == eq
            p = g / len(mu) + (0.15 * gb / len(mu) if necesita else 0.0)
            if p > pm + 0.01:
                mejor, pm = c, p
        return mejor

    def ver_mazo(self, q, nb):
        """22/12 (Valentín): si en la mesa hay una carta del rival que le gana a todo lo que le queda a q y perder esta
        baza es perder la mano, primero le pregunta a un compañero que todavía juega ("¿tenés para darle a eso?"). Si
        nadie tiene, se van al mazo (dan vuelta las cartas, sin mostrarlas). A veces mienten y suben el truco igual."""
        if not self.trick or (nb == 0 and not self.env_cerrado):
            return False
        eq = EQ[q]
        top_p, top = max(self.trick, key=lambda x: rank(x[1]))
        if EQ[top_p] == eq or any(rank(c) >= rank(top) for c in self.quedan[q]):
            return False
        if resolver([b["eq"] for b in self.bazas] + [OTRO_EQ[eq]], self.mano_eq) != OTRO_EQ[eq]:
            return False
        if any(EQ[p] == eq and rank(c) == rank(top) for p, c in self.trick):
            return False
        despues = [p for p in self.orden[1:] if EQ[p] == eq]
        clave = (len(self.bazas), eq)
        if despues and clave in getattr(self, "ya_pregunto", set()):
            return False             # ya preguntaron en esta baza y un compañero dijo que tiene
        if despues:
            self.ya_pregunto = getattr(self, "ya_pregunto", set()) | {clave}
            self.ev(q, "pregunta_mazo", a=despues, carta=top)
            for p in despues:
                tiene = any(rank(c) > rank(top) for c in self.quedan[p])
                self.ev(p, "responde_mazo", si=tiene, a=q)
                if tiene:
                    return False
        # mentira: suben el truco sin nada (si el truco está en sus manos)
        # (nunca con una brava del rival en la mesa, ni hasta el vale cuatro: regalaría un punto)
        puede_subir = (self.truco_nivel < 2 and rank(top) < 11 and (self.truco_quiero in (None, eq)) and not self.a_uno(eq)
                       and not (self.truco_nivel and self.base()[eq] + self.truco_val >= self.a))
        if puede_subir and self.rng.random() < PERS[q]["farol"] * 2.5:
            nivel = self.truco_nivel
            canto = ["TRUCO", "RETRUCO", "VALE CUATRO"][nivel]
            self.ev(q, "canto", canto=canto if nivel == 0 else "QUIERO " + canto, farol=True, chance=0.0, marca="sin_nada")
            resp = self.pie[OTRO_EQ[eq]]
            er = EQ[resp]
            vq, vno = nivel + 2, nivel + 1
            pr = self.p_mano(resp, self.filtro_fuerte(eq, 0.5))
            if pr * self.V(er, vq) + (1 - pr) * self.V(er, 0, vq) >= self.V(er, 0, vno):
                self.ev(resp, "quiero")
                self.truco_val, self.truco_quiero, self.truco_nivel = vq, er, nivel + 1
                return False
            self.ev(resp, "no_quiero")
            self.ganador = eq
            self.valor_final, self.motivo = vno, "no quiso el " + canto.lower()
            return True
        if self.rng.random() < 0.85:
            self.ev(q, "al_mazo", con=[p for p in self.seq if EQ[p] == eq])
            self.ganador = OTRO_EQ[eq]
            self.valor_final, self.motivo = self.truco_val, "se fueron al mazo"
            return True
        return False

    def jugar(self):
        sale = self.mano
        pies = set(self.pie.values())
        for nb in range(3):
            self.trick, self.orden = [], self.orden_desde(sale)
            while self.orden:
                q = self.orden[0]
                if nb == 0 and q in pies:
                    self.ronda_envido(q)
                    self.env_paso.add(q)
                    if self.ganador or self.gano_con_envido():
                        return
                self.ronda_truco(q)
                if self.ganador or self.gano_con_envido():
                    return
                if self.ver_mazo(q, nb):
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
        e = self.env_res
        if e and e.get("querido") and self.base()[e["ganador"]] >= self.a:
            self.ganador, self.valor_final, self.motivo = e["ganador"], 0, "ganó el partido con el envido"
            return True
        return False

    def mostrar_tanto(self):
        if self.env_res and self.env_res.get("querido") and getattr(self, "tanto_gana", None):
            p, t = self.tanto_gana
            self.ev(p, "muestra", tanto=t, cartas=self.cartas_tanto(p))

    def anotar(self):
        self.mostrar_tanto()
        fin = False
        if self.env_res:
            e = self.env_res
            self.puntos[e["ganador"]] += e["valor"]
            self.ev(e["ganador"], "puntos", suma=e["valor"], por="envido", querido=e["querido"],
                    cadena=e["cadena"], marcador=dict(self.puntos))
            fin = self.puntos[e["ganador"]] >= self.a
        if not fin:
            g = self.ganador
            self.puntos[g] += self.valor_final
            self.ev(g, "puntos", suma=self.valor_final, por="truco" if self.truco_nivel else "mano",
                    motivo=self.motivo, marcador=dict(self.puntos))

    def resumen(self):
        return dict(n=self.n, tipo="pica" if self.duelo else "redonda", duelo=self.duelo, act=list(self.seq),
                    reparte=self.reparte, mano=self.mano, pies=self.pie,
                    cartas={p: self.cartas[p] for p in J}, envido={p: self.env_jugador(p) for p in J},
                    eventos=self.eventos, ganador=self.ganador, valor=self.valor_final, motivo=self.motivo,
                    marcador=dict(self.puntos))


def texto(m):
    t = f"pica pica {m['duelo']}/3" if m["tipo"] == "pica" else "redonda"
    L = [f"— Mano {m['n']} ({t}; reparte {m['reparte']}, es mano {m['mano']}, pies {m['pies']}) —"]
    for q in m["act"]:
        L.append(f"  {q:8s} [{EQ[q]}]: {', '.join(nombre(c) for c in m['cartas'][q])}  [envido {m['envido'][q]}]")
    for e in m["eventos"]:
        q, t = e["quien"], e["tipo"]
        if t == "sena": L.append(f"  {q} {GESTO_TXT[e['gesto']]}" + ("  [MENTIRA]" if e.get("mentira") else "") + (f"  (lo vio {', '.join(e['vio'])})" if e["vio"] else ""))
        elif t == "canto": L.append(f"  {q}: ¡{e['canto']}!" + ("  (farol)" if e.get("farol") else "") + (f"  [{e['marca']}]" if e.get("marca") else ""))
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
        elif t == "pregunta_tantos": L.append(f"  {q}: ¿tienen tantos? (a {', '.join(e['a'])})")
        elif t == "responde_tantos": L.append(f"  {q}: {e['codigo']} ({e['tanto']})")
        elif t == "pregunta_mazo": L.append(f"  {q} a {', '.join(e['a'])}: ¿tenés para darle a eso? ({e['carta']})")
        elif t == "responde_mazo": L.append(f"  {q}: {'sí' if e['si'] else 'no'}")
        elif t == "al_mazo": L.append(f"  {q}: me voy al mazo")
        elif t == "puntos": L.append(f"  +{e['suma']} {q} ({e['por']}) → A {e['marcador']['A']} · B {e['marcador']['B']}")
    return "\n".join(L)


def en_pica(puntos, a):
    """Como el sitio: de a 6 hay pica pica mientras el que va arriba tiene de 5 a 24 (a 30; a 15, de 3 a 11)."""
    desde, hasta = (5, 25) if a == 30 else (3, 12)
    return desde <= max(puntos.values()) < hasta


def partido(a=30, semilla=None):
    srng = random.SystemRandom()
    semilla = semilla if semilla is not None else srng.randrange(10 ** 9)
    rng = random.Random(semilla)
    puntos = {"A": 0, "B": 0}
    reparte = "mistral"
    manos, ultima, vuelta = [], "pica", 0
    while max(puntos.values()) < a and vuelta < 60:
        vuelta += 1
        k = len(manos)
        if en_pica(puntos, a) and ultima == "redonda":
            ultima = "pica"
            d = (J.index(reparte) + 1) % 6           # el mano de la vuelta
            mazo = list(MAZO); srng.shuffle(mazo)
            cartas = {p: [] for p in J}
            orden = [J[(d + i) % 6] for i in range(6)]
            for _ in range(3):
                for p in orden:
                    cartas[p].append(mazo.pop())
            for i in range(3):
                act = [J[(d + i) % 6], J[(d + i + 3) % 6]]
                m = Mano6(rng, srng, puntos, len(manos) + 1, reparte, a, cartas, act=act, duelo=i + 1)
                m.vuelta = vuelta
                m.jugar(); m.anotar()
                r = m.resumen(); r["vuelta"] = vuelta
                manos.append(r)
                if max(puntos.values()) >= a:
                    break
        else:
            ultima = "redonda"
            m = Mano6(rng, srng, puntos, k + 1, reparte, a)
            m.jugar(); m.anotar()
            r = m.resumen(); r["vuelta"] = vuelta
            manos.append(r)
        reparte = J[(J.index(reparte) + 1) % 6]
    gan = max("AB", key=lambda q: puntos[q])
    return dict(a=a, semilla=semilla, ganador=gan, final=dict(puntos), manos=manos, jugadores=J, equipos=EQ)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", type=int, default=30)
    ap.add_argument("--semilla", type=int)
    ap.add_argument("--salida")
    ap.add_argument("--quieto", action="store_true")
    x = ap.parse_args()
    P = partido(x.a, x.semilla)
    if not x.quieto:
        for m in P["manos"]:
            print(texto(m))
    nv = len({m["vuelta"] for m in P["manos"]})
    print(f"\nFINAL: A {P['final']['A']} · B {P['final']['B']} — gana {P['ganador']} ({len(P['manos'])} manos, {nv} vueltas)")
    if x.salida:
        os.makedirs(os.path.dirname(os.path.abspath(x.salida)), exist_ok=True)
        json.dump(P, open(x.salida, "w"), ensure_ascii=False, indent=1)
        print("guardado:", x.salida)
