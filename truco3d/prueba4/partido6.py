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
  lo dicho en voz alta y las señas que vio (vistas / mundos).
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
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motor as MO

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
    # truco=(chance para cantar truco, retruco, vale cuatro). 23/12 (Valentín): cantan truco con chances de verdad;
    # la mentira (farol) es rara y con sentido
    "claude":   dict(truco=(0.64, 0.74, 0.86), farol=0.01, farol_env=0.01, farol_falta=0.12, disimula=0.6, mentira=0.015, ojo=0.028),
    "gpt":      dict(truco=(0.57, 0.70, 0.84), farol=0.07, farol_env=0.05, farol_falta=0.3, disimula=0.4, mentira=0.06, ojo=0.021),
    "gemini":   dict(truco=(0.61, 0.72, 0.86), farol=0.02, farol_env=0.02, farol_falta=0.12, disimula=0.5, mentira=0.025, ojo=0.07),
    # DeepSeek, el Gasolero: juega barato y gana igual (rara vez miente)
    "deepseek": dict(truco=(0.6, 0.72, 0.86), farol=0.025, farol_env=0.03, farol_falta=0.2, disimula=0.6, mentira=0.03, ojo=0.035),
    # Qwen, la Calladita: espera, casi nunca miente
    "qwen":     dict(truco=(0.65, 0.75, 0.86), farol=0.01, farol_env=0.01, farol_falta=0.1, disimula=0.7, mentira=0.015, ojo=0.035),
    # Mistral, el Ventarrón: canta mucho, de una
    "mistral":  dict(truco=(0.54, 0.68, 0.82), farol=0.09, farol_env=0.06, farol_falta=0.35, disimula=0.3, mentira=0.06, ojo=0.021),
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

def falta_de(puntos, a, duelo):
    """Lo que vale la falta envido: lo que le falta al que va ganando. En el pica pica, 6 como mucho (24/12, Valentín:
    "vale 6 solamente cuando está a más de 6 puntos de ganar; si no, se cuenta como una falta normal": a 29 vale 1)."""
    f = a - max(puntos.values())
    return min(6, f) if duelo else f

# 24/12 (Valentín): con cuánto tanto se quiere y con cuánto se sube. (sin ser mano, siendo mano)
#   "un envido, real envido no se suele aceptar si solamente tenés 27: con 29 para arriba, o 28 de mano"
#   "con 29, sin ser mano, no lo subiría a un real"
QUIERE = {"envido": (26, 26), "envido envido": (28, 27), "real envido": (29, 28)}
SUBE = {"envido envido": (29, 28), "real envido": (30, 29)}

def minimo_quiere(vals, vale, mano):
    """vals: la cadena cantada; vale: lo que suma si se quiere."""
    m = max(QUIERE.get(c, (0, 0))[mano] for c in vals)
    if "falta envido" in vals:
        m = max(m, 26 if vale <= 2 else (29, 28)[mano] if vale <= 8 else (31, 30)[mano])
    return m

def minimo_sube(canto, vale, mano, duelo=False):
    if canto == "falta envido":
        if duelo and 2 < vale <= 8:          # 25/12 (Valentín): en el pica pica la falta se canta mucho
            return (30, 29)[mano]
        return 29 - mano if vale <= 2 else (31, 30)[mano] if vale <= 8 else (32, 31)[mano]
    return SUBE[canto][mano]

def una_brava_sola(quedan, conocidas, ganadas):
    """25/12 (Valentín, 10:40 del a6e): con 5, 6 y ancho de espada no se quiere el truco. Una sola carta buena gana una baza,
    y hacen falta dos: sin una baza ya ganada (o parda) ni un compañero con algo, no alcanza."""
    buenas = [c for c in list(quedan) + list(conocidas) if rank(c) >= R2 - 1]      # un ancho falso acompaña
    return not ganadas and len(quedan) >= 2 and len(buenas) <= 1

class Mano6:
    dif = False          # 31/12 (Valentín): en los grupos del Mundial desempata la diferencia de tantos (lo prende mundial/jugar.py)

    def comodo(self, eq):
        """El que está por ganar, lejos del otro (su ejemplo: 29 a 20): perder esta mano, aunque sea cara, no le hace perder el
        partido. Con cartas muy seguras juega por la mayor diferencia; con cartas flojas, como siempre."""
        b = self.base()
        return self.dif and b[eq] >= self.a - 3 and b[OTRO_EQ[eq]] <= self.a - 9

    def tanto_seguro(self, q):
        return self.comodo(EQ[q]) and self.env_jugador(q) >= 30 - int(self.mano_eq == EQ[q]) and self.p_envido(q) >= 0.88

    def mano_segura(self, q, p=None):
        return self.comodo(EQ[q]) and self.con_cartas(q) and (self.p_mano(q) if p is None else p) >= 0.85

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
        self.cantaron = {}      # equipo -> (chance de que mienta, cartas jugadas cuando cantó o quiso el truco)
        self.ev(reparte, "reparte", mano=self.mano, duelo=duelo, act=list(self.seq))
        if not duelo:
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
            for p in self.socios(q):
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
                self.ev(q, "sena", gesto=g, carta=c, a=self.socios(q), vio=vio, mentira=False)
                for p in self.socios(q) + vio:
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
        return falta_de(self.puntos, self.a, self.duelo)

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

    def _tanto_posible(self, q, p):
        """Entre qué y qué puede estar el tanto de p según lo que sabe q (nariz, lo que dijo en voz alta, lo cantado)."""
        s = self.sabe[q].get(p) or {}
        lo, hi = 0, 33
        if s.get("nariz") is True: lo = 27
        if s.get("nariz") is False: hi = 26
        if s.get("pesca"): lo = 30
        d = s.get("env_dicho")
        if p in self.info:
            op, v = self.info[p]
            lo, hi = (v, v) if op == "=" else (lo, min(hi, v)) if op == "<=" else (max(lo, v), hi)
        elif d is not None and s.get("nariz") is not True:
            a, b = {0: (0, 23), 24: (24, 25), 26: (26, 29), 30: (30, 33)}[d]
            lo, hi = max(lo, a), min(hi, b)
        return (lo, hi) if lo <= hi else (0, 33)

    def par(self, q, libre=False):
        par, sen = [], []
        for p in J:
            if p not in self.seq:
                par += [0] * 13; sen.append(0); continue
            con = self.conocidas(q, p) if p != q else []
            jug = self.jugadas[p]
            s = self.sabe[q].get(p) or {}
            cota = s.get("cota") if s.get("cota") is not None and not libre else -1
            lo, hi = (0, 33) if libre or p == q else self._tanto_posible(q, p)
            c = [MO.IDX[x] for x in con] + [0] * 3
            k = [MO.IDX[x] for x in jug] + [0] * 3
            par += [1, len(self.quedan[p]), len(con)] + c[:3] + [len(jug)] + k[:3] + [cota, lo, hi]
            sen.append(sum(1 << MO.IDX[x] for x in s.get("cartas", ())))
        return par, sen

    def mundos(self, q, n=200, creer=True, canto=None):
        """Manos posibles de todos los demás, según lo que sabe q. creer: si los rivales cantaron o quisieron el truco,
        q cuenta con que tienen algo (salvo que ya hayan tirado lo bueno). canto=(equipo, chance de mentira): recién
        cantado."""
        par, sen = self.par(q)
        vis = self.vistas(q)
        resto = [MO.IDX[c] for c in MAZO if c not in vis]
        rival = OTRO_EQ[EQ[q]]
        fu, pf = -1, 0.0
        if canto and canto[0] == rival:
            fu, pf = "AB".index(rival), canto[1]
        elif creer and rival in self.cantaron:
            pf, antes = self.cantaron[rival]
            if not any(rank(c) >= 10 for p in self.rivales(q) for c in self.jugadas[p] if c not in antes):
                fu = "AB".index(rival)
        gan = [b["eq"] for b in self.bazas].count(rival)
        qi = J.index(q)
        w, k = MO.mundos(qi, n, par, sen, resto, fu, pf, gan)
        if k < max(8, n // 8):              # nada cuadra con lo dicho (alguien mintió): se olvida de los tantos y señas
            w, k = MO.mundos(qi, n, self.par(q, True)[0], sen, resto, fu, max(pf, 0.3), gan)
        if k == 0:
            w, k = MO.mundos(qi, n, self.par(q, True)[0], sen, resto)
        assert k, "sin mundos"
        return w, k

    def est(self, trick=None, orden=None):
        trick = self.trick if trick is None else trick
        orden = self.orden if orden is None else orden
        ei = lambda e: -1 if e is None else "AB".index(e)
        cic = [J.index(p) for p in self.ciclo]
        bz = [ei(b["eq"]) for b in self.bazas]
        t = [(J.index(p), MO.IDX[c]) for p, c in trick]
        o = [J.index(p) for p in orden]
        z = lambda v, k: (list(v) + [0] * 6)[:k]
        return [len(cic)] + z(cic, 6) + [ei(self.mano_eq), len(bz)] + z(bz, 3) + [len(t)] + z([a for a, _ in t], 6) + z([b for _, b in t], 6) + [len(o)] + z(o, 6)

    def p_mano(self, q, canto=None, n=240, dividir=False):
        """Chance de que el equipo de q gane la mano desde acá (solo con lo que sabe q). dividir=True: además, qué tan
        seguido el pie rival tiene cartas para querer, y la chance de q en esos casos."""
        w, k = self.mundos(q, n, canto=canto)
        p, res = MO.p_mano(self.est(), J.index(q), [MO.IDX[c] for c in self.quedan[q]], w, k)
        if not dividir:
            return p
        riv = [J.index(x) for x in self.rivales(q)]
        gan = [b["eq"] for b in self.bazas].count(OTRO_EQ[EQ[q]])
        si, pg = 0, 0.0
        for i in range(k):
            r = sorted((rank(MO.CARTA[int(c)]) for x in riv for c in w[i * 18 + x * 3:i * 18 + x * 3 + 3] if c >= 0), reverse=True) + [0, 0]
            if r[0] >= 11 or (r[0] >= 9 and r[1] >= 9) or (gan and r[0] >= 9):
                si += 1; pg += res[i] / 2
        return p, si / k, (pg / si if si else p)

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

    def preguntar_tantos(self, q, contesta=False):
        """22/12 (Valentín): siempre se les pregunta a los compañeros si tienen tantos. Contestan en clave:
        24-25 "Navidad", 26-29 "algo tengo", 30 o más "Año Nuevo", lo demás "nada"."""
        socios = [p for p in self.socios(q)]
        self.pregunto = getattr(self, "pregunto", set())
        if not socios or EQ[q] in self.pregunto:
            return
        self.pregunto.add(EQ[q])
        self.ev(q, "pregunta_tantos", a=socios)
        eq = EQ[q]
        for p in socios:
            e = self.env_jugador(p)
            cod, lo = ("anio_nuevo", 30) if e >= 30 else ("algo", 26) if e >= 26 else ("navidad", 24) if e in (24, 25) else ("nada", 0)
            # 23/12 (Valentín): a veces el que tiene mucho dice "nada" para ir a la pesca (que los rivales canten y
            # subirles). Solo si ya le frunció la nariz al que pregunta (así su compañero sabe que es mentira), si
            # nadie está a uno y si la falta no es un regalo
            # (y si el pie rival todavía no habló: si no, no hay a quién pescar)
            pesca = (e >= 30 and self.sabe[q].get(p, {}).get("nariz") and not self.a_uno(eq)
                     and not self.a_uno(OTRO_EQ[eq]) and self.pie[OTRO_EQ[eq]] not in self.env_paso
                     and not contesta and self.rng.random() < 0.7)
            if pesca:
                cod = "nada"
                self.pesca = eq
            self.ev(p, "responde_tantos", codigo=cod, tanto=e, a=q, pesca=bool(pesca))
            s = self.sabe[q].setdefault(p, dict(cartas=set(), cota=None, nariz=None))
            s["env_min"] = 30 if pesca else lo      # 24/12: frunció la nariz y dice que nada: el pie entiende que tiene 30 o más
            s["pesca"] = bool(pesca)
            if not pesca:
                # lo que dice en voz alta lo oyen todos (los rivales también)
                for r in self.seq:
                    if r != p:
                        self.sabe[r].setdefault(p, dict(cartas=set(), cota=None, nariz=None))["env_dicho"] = lo
            else:
                for r in self.seq:
                    if EQ[r] != eq:
                        self.sabe[r].setdefault(p, dict(cartas=set(), cota=None, nariz=None))["env_dicho"] = 0

    def nariz_socio(self, q):
        return any(self.sabe[q].get(p, {}).get("nariz") for p in self.socios(q))

    def _tantos_mundos(self, q, n):
        """[(mejor tanto de mi equipo, el del rival, si empatados gana mi equipo)] en cada mundo posible para q."""
        w, k = self.mundos(q, n)
        t = MO.tantos(self.par(q)[0], J.index(q), w, k)
        eq, out = EQ[q], []
        for fila in t:
            v = {p: (self.env_jugador(q) if p == q else int(fila[J.index(p)])) for p in self.seq}
            mio = max(x for p, x in v.items() if EQ[p] == eq); su = max(x for p, x in v.items() if EQ[p] != eq)
            primero = next(p for p in self.seq if v[p] == max(mio, su))
            out.append((mio, su, EQ[primero] == eq))
        return out

    def p_envido(self, q, filtro=None, n=300):
        """Chance de que el equipo de q gane el envido (con lo que sabe q). filtro(mejor del rival)."""
        m = self._tantos_mundos(q, n)
        f = [x for x in m if not filtro or filtro(x[1])]
        if len(f) < 5:           # contra lo que se cree, casi imposible: el que canta igual tiene algo
            f = sorted(m, key=lambda x: -x[1])[:max(5, len(m) // 20)]
        return sum(a > b or (a == b and g) for a, b, g in f) / len(f)

    def _p_rival_llega(self, q, thr, n=200):
        m = self._tantos_mundos(q, n)
        return sum(b >= thr for _, b, _ in m) / len(m)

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
            if self.tanto_seguro(q):
                return self._cadena_envido(q, "real envido", False, "diferencia")
            if self.mano_segura(q):
                return False          # se calla el tanto: con esas cartas gana más con el truco
            return self._cadena_envido(q, "falta envido", False, "le_falta_uno")
        if self.a_uno(eq):       # 23/12: 29 iguales. Nadie puede decir que no: se canta la falta solo si es más probable ganarla
            if self.p_envido(q) > max(0.6, self.p_mano(q)):
                return self._cadena_envido(q, "falta envido", False, "le_falta_uno")
            return False
        # 25/12 (Valentín): más pesca, sobre todo en el pica pica. El que es mano y tiene mucho tanto se calla, para que el
        # otro (que juega último) cante, y ahí le sube
        if (self.duelo and q == self.seq[0] and e_mio >= 29 and not self.a_uno(OTRO_EQ[eq]) and self.pie[OTRO_EQ[eq]] not in self.env_paso
                and getattr(self, "pesca", None) is None and self.rng.random() < 0.5):
            self.pesca = eq
            self.ev(q, "calla_tanto", pesca=True, tanto=e_mio)
        if getattr(self, "pesca", None) == eq:
            return False          # 23/12: el compañero fue a la pesca: se calla y espera que canten los rivales
        # con 29 o más y cartas para el truco, "envido y truco" todo junto
        # (contra uno que fue a la pesca, no: así el pie rival siempre le puede subir el envido)
        if combo_ok and getattr(self, "pesca", None) is None and self.truco_nivel == 0 and self.env_jugador(q) >= 29 and self.p_mano(q) >= PERS[q]["truco"][0]:
            return self.ronda_combo(q)
        no_canto = self.V(eq)
        opciones, soy_mano = {}, int(self.mano_eq == eq)
        for canto in ("envido", "real envido", "falta envido"):
            val = self.valor_envido([canto])
            thr = minimo_quiere([canto], val, 1 - soy_mano)
            pw = self.p_envido(q, lambda su, t=thr: su >= t)
            acc = 1 - self.p_envido_sin(q, thr)
            opciones[canto] = acc * (pw * self.V(eq, val) + (1 - pw) * self.V(eq, 0, val)) + (1 - acc) * self.V(eq, 1)
        caro = self.falta_vale() >= self.a // 2
        if e_mio < minimo_sube("falta envido", self.falta_vale(), soy_mano, self.duelo) or (caro and self.env_jugador(q) < 32) or self.falta_inutil(eq):
            opciones.pop("falta envido")
        if e_mio < SUBE["real envido"][soy_mano]:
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
        elif (self.duelo and e_mio <= 24 and 3 <= self.falta_vale() <= 6 and not self.falta_inutil(eq) and not self.a_uno(otro_pie and EQ[otro_pie])
              and self.rng.random() < 0.10 + PERS[q]["farol_falta"] * 0.35):
            canto, farol, marca = "falta envido", True, "roba"   # 25/12: en el pica pica la falta también se tira sin nada, para correr al otro
        elif e_mio <= 20 and self.rng.random() < PERS[q]["farol_env"]:
            canto, farol = "envido", True
        if not canto and e_mio >= 27:
            canto = "envido"       # 22/12: con 27 o más (suyo o de un compañero) se canta el envido
        if not canto:
            # 25/12 (Valentín, 9:45 del a6e): un compañero dijo "tengo algo" y nadie cantó. Se canta, o se le pregunta
            algo = [p for p in self.socios(q) if (self.sabe[q].get(p, {}).get("env_min") or 0) >= 26]
            if algo:
                p = max(algo, key=lambda x: self.sabe[q][x]["env_min"])
                si = self.env_jugador(p) >= 27 or self.rng.random() < 0.5
                self.ev(q, "pregunta_canto", a=p); self.ev(p, "responde_canto", si=si, a=q)
                if si:
                    canto = "envido"
        if not canto:
            return False
        return self._cadena_envido(q, canto, farol, marca)

    def _cadena_envido(self, q, canto, farol, marca):
        cadena = [(q, canto, farol, marca)]
        actual = q
        self.ev(q, "canto", canto=canto.upper(), farol=farol, marca=marca)
        while True:
            resp = self.pie[OTRO_EQ[EQ[actual]]]
            # 23/12: el que tiene que contestar también les pregunta a los compañeros (si todavía no lo hizo)
            if not self.a_uno(EQ[resp]) and not self.desesperado(EQ[resp]):
                self.preguntar_tantos(resp, contesta=True)
            ult = cadena[-1][1]
            vals = [c[1] for c in cadena]
            v_q = self.valor_envido(vals)
            v_no = max(1, self.valor_envido(vals[:-1])) if len(vals) > 1 else 1
            piso = {"envido": 25, "envido envido": 28, "real envido": 29, "falta envido": 29}[ult]
            soy_mano = int(self.mano_eq == EQ[resp])
            pf = PERS[actual]["farol_env"] * 3
            pw = self.p_envido(resp, lambda su: su >= piso or self.rng.random() < pf)
            er = EQ[resp]
            ev_q = pw * self.V(er, v_q) + (1 - pw) * self.V(er, 0, v_q)
            ev_no = self.V(er, 0, v_no)
            sube = None
            e_r = self.e_mio(resp)
            if self.a_uno(er) and ult in ("envido", "envido envido") and self.tanto_seguro(resp):
                cadena.append((resp, "real envido", False, "diferencia")); actual = resp
                self.ev(resp, "canto", canto="REAL ENVIDO", farol=False, marca="diferencia")
                continue
            # (a uno de ganar: subir a la falta solo si la falta no vale más que lo que ya está cantado; en el pica
            # pica vale 6 y no conviene)
            if (ult != "falta envido" and self.a_uno(er) and not self.a_uno(EQ[actual])
                    and self.falta_vale() <= max(v_q, 1) and not self.mano_segura(resp)):
                cadena.append((resp, "falta envido", False, "le_falta_uno")); actual = resp
                self.ev(resp, "canto", canto="FALTA ENVIDO", farol=False, marca="le_falta_uno")
                continue
            # 24/12 (Valentín, mano 2 del a6c): "cuando vas a la pesca es para subirle el envido". Si el rival picó, el
            # pie sube SIEMPRE: querer y nada más no tiene sentido. Real envido, o la falta si vale más y conviene.
            # (la única excepción: que con lo ya cantado alcance para ganar el partido)
            if self.base()[er] + v_q < self.a and getattr(self, "pesca", None) == er and ult != "falta envido" and not any(EQ[c[0]] == er for c in cadena):
                def ev_sube(s2):
                    v2 = self.valor_envido(vals + [s2])
                    llega = 1 - self.p_envido_sin(resp, minimo_quiere(vals + [s2], v2, 1 - soy_mano))       # chance de que la quieran
                    return llega * (pw * self.V(er, v2) + (1 - pw) * self.V(er, 0, v2)) + (1 - llega) * self.V(er, v_q)
                ops = [x for x in ("envido envido", "real envido") if (ult == "envido" or (ult, x) == ("envido envido", "real envido"))]
                caro = self.falta_vale() > 8 and self.env_jugador(resp) < 32      # una falta que vale medio partido, no
                if not ops or (self.valor_envido(vals + ["falta envido"]) > v_q and not self.falta_inutil(er) and not caro):
                    ops.append("falta envido")
                sube = max(ops, key=ev_sube)
                cadena.append((resp, sube, False, "pesca")); actual = resp
                self.ev(resp, "canto", canto=sube.upper(), farol=False, marca="pesca")
                continue
            if ult != "falta envido" and pw > 0.62:
                subidas = {"envido": ["envido envido", "real envido", "falta envido"],
                           "envido envido": ["real envido", "falta envido"], "real envido": ["falta envido"]}[ult]
                if (self.falta_vale() > 8 and self.env_jugador(resp) < 32) or self.falta_inutil(er):
                    subidas = [x for x in subidas if x != "falta envido"]
                mejor2 = max(ev_q, ev_no) + 0.004
                for s2 in subidas:
                    v2 = self.valor_envido(vals + [s2])
                    if v2 <= v_q or e_r < minimo_sube(s2, v2, soy_mano, self.duelo):
                        continue
                    thr = minimo_quiere(vals + [s2], v2, 1 - soy_mano)
                    llega = 1 - self.p_envido_sin(resp, thr)
                    pw2 = self.p_envido(resp, lambda su, t=thr: su >= t)
                    ev2 = llega * (pw2 * self.V(er, v2) + (1 - pw2) * self.V(er, 0, v2)) + (1 - llega) * self.V(er, v_q)
                    if ev2 > mejor2:
                        sube, mejor2 = s2, ev2
            if sube:
                cadena.append((resp, sube, False, None)); actual = resp
                self.ev(resp, "canto", canto=sube.upper(), farol=False, marca=None)
                continue
            minimo = minimo_quiere(vals, v_q, soy_mano)
            quiere = ev_q >= ev_no or (ult != "falta envido" and e_r >= max(minimo, 28))
            if not self.desesperado(er) and e_r < minimo:       # 24/12: los mínimos de Valentín
                quiere = False
            # 23/12: si decir que no les da el partido, se quiere con lo que haya
            if self.base()[OTRO_EQ[er]] + v_no >= self.a:
                quiere = True
            self.env_cerrado = True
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
        pw = self.p_envido(resp, lambda su: su >= 26)
        ev_q = pw * self.V(er, 2) + (1 - pw) * self.V(er, 0, 2)
        env_si = ev_q >= self.V(er, 0, 1) or self.env_jugador(resp) >= 28
        pr = self.p_mano(resp, canto=(eq, PERS[q]["farol"] + 0.08))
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
            elif mejor == 33:                    # 24/12 (Valentín): con 33 ya ganó. Nadie más dice "paso": un rival dice "son buenas"
                if EQ[p] != EQ[mejor_p]:
                    self.ev(p, "son_buenas", tanto=e, contra=mejor)
                    self.info[p] = ("<=", mejor)
                    break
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
        para arriba con una baza ya ganada (o ganándola: la mejor carta de la mesa es de su equipo)."""
        eq = EQ[q]
        mias = list(self.quedan[q]) + [c for p in self.socios(q) for c in self.conocidas(q, p)]
        altas = [c for c in mias if rank(c) >= R2]
        ganadas = [b["eq"] for b in self.bazas].count(eq)
        if self.trick:
            top_p, top = max(self.trick, key=lambda x: rank(x[1]))
            if EQ[top_p] == eq and rank(top) >= 10:
                ganadas += 1
        r = sorted((rank(c) for c in mias), reverse=True) + [0, 0]
        parda = any(b["eq"] is None for b in self.bazas)
        if una_brava_sola(self.quedan[q], [c for p in self.socios(q) for c in self.conocidas(q, p)], ganadas or parda):
            return False
        falso = bool(self.duelo) and r[0] >= 9 and r[0] + r[1] >= 18       # mano a mano: un tres con un as alcanza
        return any(c in BRAVAS for c in mias) or len(altas) >= 2 or bool(ganadas and altas) or falso

    def perder_es_perder(self, eq):
        """Si perder esta mano como está es perder el partido, no hay nada que cuidar."""
        return self.base()[OTRO_EQ[eq]] + self.truco_val >= self.a

    def se_anota(self, eq, farol):
        self.cantaron[eq] = (farol, self.jugadas_todas())

    def ronda_truco(self, q, forzado=False):
        """q tiene el turno: ¿canta (o sube)? 23/12 (Valentín, "cantan truco cuando no deben"): con chance real de ganar
        y cartas para bancarlo, o la mano segura; una mentira de vez en cuando, solo si en la mesa no hay nada bravo del
        rival; y si el rival está a uno, se aprieta siempre."""
        eq, otro = EQ[q], OTRO_EQ[EQ[q]]
        if self.ganador or self.truco_nivel >= 3 or (self.truco_quiero and self.truco_quiero != eq):
            return
        if CB.al_ultimo_4(len(self.bazas), [dict(self.trick).get(p) for p in self.seq if EQ[p] != eq]):
            return
        pies = set(self.pie.values())
        if not self.bazas and not self.env_cerrado and len(self.env_paso) < 2 and q not in pies:
            return
        apretar = self.perder_es_perder(eq) and self.a_uno(otro)
        nivel = self.truco_nivel
        sobra = (self.a_uno(eq) and not apretar) or (nivel and self.base()[eq] + self.truco_val >= self.a)
        if sobra and not self.comodo(eq):
            return                      # 22/12: lo querido ya le alcanza para ganar: subir regala un punto
        pt, qui, pq = self.p_mano(q, dividir=True)
        if sobra and not self.mano_segura(q, pt):
            return
        segura = pt >= 0.995
        cartas = self.con_cartas(q)
        b0 = self.V
        act, vq, vno = self.truco_val, nivel + 2, nivel + 1
        # cuánto vale cantar (si no quieren gano lo de ahora; si quieren, se juega por más) contra jugar callado
        ev_canto = (1 - qui) * b0(eq, vno) + qui * (pq * b0(eq, vq) + (1 - pq) * b0(eq, 0, vq))
        ev_callo = pt * b0(eq, act) + (1 - pt) * b0(eq, 0, act)
        farol = False
        if sobra or segura or forzado or (apretar and (nivel == 0 or cartas)):
            pass
        elif pt >= PERS[q]["truco"][nivel] and cartas and ev_canto >= ev_callo:
            pass
        elif (nivel == 0 and pt < 0.42 and not any(rank(c) >= 11 for p in self.rivales(q) for c in self.jugadas[p])
              and [b["eq"] for b in self.bazas].count(otro) == 0 and (self.bazas or self.trick)
              and self.base()[otro] + 2 < self.a and self.rng.random() < PERS[q]["farol"]):
            farol = True
        else:
            return
        while True:
            canto = ["TRUCO", "RETRUCO", "VALE CUATRO"][nivel]
            self.ev(q, "canto", canto=canto if nivel == 0 else "QUIERO " + canto, farol=farol, chance=round(pt, 2),
                    marca="diferencia" if sobra else "apretar" if apretar and not segura and pt < PERS[q]["truco"][0] else None)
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
            pf = PERS[q]["farol"] + (0.5 if self.a_uno(er) else 0.08)      # al que está a uno lo aprietan con cualquier cosa
            self.se_anota(EQ[q], pf)
            pr = self.p_mano(resp, canto=(EQ[q], pf))
            ev_q = pr * self.V(er, vq) + (1 - pr) * self.V(er, 0, vq)
            ev_n = self.V(er, 0, vno)
            alcanza = self.base()[er] + vq >= self.a      # 22/12: si con querer ya gana, no sube (regala un punto)
            perdido = ev_n <= 0                            # si no quiere, se termina el partido
            sobra = (self.a_uno(er) or alcanza) and self.mano_segura(resp, pr)
            if nivel < 2 and (sobra or (not self.a_uno(er) and not alcanza)) and (sobra or pr >= 0.995 or (perdido and self.con_cartas(resp)) or (
                    pr >= PERS[resp]["truco"][nivel + 1] and self.con_cartas(resp))):
                q, nivel, farol, pt = resp, nivel + 1, False, pr
                self.truco_val, self.truco_quiero, self.truco_nivel = nivel + 1, er, nivel
                eq, apretar = EQ[q], False
                segura = pr >= 0.995
                continue
            if perdido or (ev_q >= ev_n and (self.con_cartas(resp) or pr >= 0.75)):
                # 25/12 (Valentín): "tampoco quiero". Venía de no querer el envido: parece que se va, pero dijo "quiero"
                viveza = None
                er_ = self.env_res
                if (nivel == 0 and not self.bazas and er_ and not er_["querido"] and er_["ganador"] == EQ[q] and self.rng.random() < 0.6):
                    viveza = "tampoco"
                self.ev(resp, "quiero", chance=round(pr, 2), viveza=viveza, **({"cae": self.rng.random() < 0.5} if viveza else {}))
                self.truco_val, self.truco_quiero, self.truco_nivel = vq, er, nivel + 1
                self.se_anota(er, 0.1)
                return
            self.ev(resp, "no_quiero", chance=round(pr, 2))
            self.ganador = EQ[q]
            self.valor_final, self.motivo = vno, "no quiso el " + canto.lower()
            return

    # -------------------------------------------------------------- cartas
    def evaluar_cartas(self, q, n=500):
        """[(carta, chance de ganar la mano, chance de ganar esta baza)] con lo que sabe q."""
        mano = sorted(self.quedan[q], key=rank)
        w, k = self.mundos(q, n)
        r = MO.evaluar(self.est(), J.index(q), [MO.IDX[c] for c in mano], w, k)
        return [(c, (a + b) / 2, g) for c, (a, b, g) in zip(mano, r)]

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
            if gana and rank(gana[0]) <= 12:
                return gana[0]
        ev = self.evaluar_cartas(q)
        # 25/12 (Valentín, minuto 10 del a6e): la primera se parda solo con el ancho de espada (propio o de un compañero); si
        # no, y hay con qué, se intenta ganarla
        if not self.bazas and self.trick:
            tp = max(self.trick, key=lambda x: rank(x[1])); topr = rank(tp[1])
            espada = "1e" in self.quedan[q] or any("1e" in self.conocidas(q, p) for p in self.socios(q))
            if EQ[tp[0]] != eq and not espada and any(rank(c) > topr for c in mano):
                ev = [x for x in ev if rank(x[0]) != topr] or ev
        if not self.duelo and not self.trick and not self.bazas:      # de a 4 o 6 no se abre con una brava si no hace falta
            ev = [(c, p - (0.08 if rank(c) >= 11 else 0), g) for c, p, g in ev]
        elif not self.bazas and self.trick and len(self.orden) > 1:   # ni se gasta una brava en la primera si alcanza con otra
            top = max(rank(c) for _, c in self.trick)
            ev = [(c, p - (0.06 if rank(c) >= 11 and any(top < rank(x) < rank(c) for x in mano) else 0), g) for c, p, g in ev]
        # 23/12 (La Calladita tiró el 2 en vez del 7 de espada): si perder esta baza es perder la mano, a igual chance
        # va la que más chance tiene de ganar la baza; si no, a igual chance se guarda la buena
        necesita = resolver([b["eq"] for b in self.bazas] + [OTRO_EQ[eq]], self.mano_eq) == OTRO_EQ[eq]
        pm = max(p for _, p, _ in ev)
        if pm < 0.004:           # ya no la gana: si por lo menos puede llevarse la baza, que se vea que la pelea
            return max(ev, key=lambda x: (x[2] > 0.5, -rank(x[0])))[0] if necesita else mano[0]
        floja = bool(self.duelo) and pm < 0.12        # con cartas de nada, en el mano a mano, por lo menos hacer primera
        buenas = [x for x in ev if x[1] >= pm - (0.03 if necesita or floja else 0.012)]
        if necesita or floja:
            top_g = max(g for _, _, g in buenas)
            buenas = [x for x in buenas if x[2] >= top_g - 0.01]
        return buenas[0][0]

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
        if any(rank(c) > rank(top) for p in despues for c in self.conocidas(q, p)):
            return False             # ya sabe por la seña que un compañero la mata: no hace falta preguntar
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
        perdidos = self.perder_es_perder(eq)       # 23/12: si con esto se pierde el partido, se sube con lo que sea
        tapada = self.orden[1:] or any(self.quedan[p] for p in self.seq if p != q)
        # 25/12 (Valentín): tiraron el ancho de basto, no tenés nada y el de espada no salió: subirle como si lo tuvieras
        asusta = top == "1b" and "1e" not in self.jugadas_todas() and not any("1e" in self.conocidas(q, p) for p in self.rivales(q))
        puede_subir = (self.truco_nivel < (3 if perdidos or asusta else 2) and (rank(top) < 11 or perdidos or asusta)
                       and (self.truco_quiero in (None, eq)) and not self.a_uno(eq) and tapada
                       and not (self.truco_nivel and self.base()[eq] + self.truco_val >= self.a))
        if not perdidos and self.base()[OTRO_EQ[eq]] + self.truco_nivel + 2 >= self.a:
            puede_subir = False                    # si se la quieren, regala el partido: no se miente ahí
        if CB.al_ultimo_4(len(self.bazas), [dict(self.trick).get(p) for p in self.seq if EQ[p] != eq]):
            puede_subir = False
        # 25/12 (Valentín): a veces se sube en vez de irse al mazo
        if puede_subir and (perdidos or self.rng.random() < (0.55 if asusta else max(0.16, PERS[q]["farol"] * 3.5))):
            nivel = self.truco_nivel
            canto = ["TRUCO", "RETRUCO", "VALE CUATRO"][nivel]
            self.ev(q, "canto", canto=canto if nivel == 0 else "QUIERO " + canto, farol=True, chance=0.0,
                    marca="apretar" if perdidos else "asusta" if asusta else "sin_nada")
            resp = self.pie[OTRO_EQ[eq]]
            er = EQ[resp]
            vq, vno = nivel + 2, nivel + 1
            self.se_anota(eq, 0.5)
            pr = self.p_mano(resp, canto=(eq, 0.5))
            if pr * self.V(er, vq) + (1 - pr) * self.V(er, 0, vq) >= self.V(er, 0, vno):
                self.ev(resp, "quiero", chance=round(pr, 2))
                self.truco_val, self.truco_quiero, self.truco_nivel = vq, er, nivel + 1
                return False
            self.ev(resp, "no_quiero", chance=round(pr, 2))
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
            self.puntos[e["ganador"]] += e["valor"]      # 18/12: el anotador muestra todo lo que ganó, aunque pase de 30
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
        elif t in ("quiero", "no_quiero"): L.append(f"  {q}: {'tampoco... quiero' if e.get('viveza') == 'tampoco' else t.replace('_', ' ')}")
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
        elif t == "pregunta_canto": L.append(f"  {q} a {e['a']}: ¿lo canto entonces?")
        elif t == "responde_canto": L.append(f"  {q}: {'dale' if e['si'] else 'no, dejá'}")
        elif t == "calla_tanto": L.append(f"  {q} se calla con {e['tanto']} (a la pesca)")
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
    MO.semilla(semilla)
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
