"""Simulador de un partido de truco completo (1 vs 1, sin flor), con cartas al azar de verdad.

Uso (desde la raíz del repo):
  python3 truco3d/partido.py [--a 15|30] [--semilla N] [--salida truco3d/partidos/<nombre>.json]

Juega mano por mano con reglas reales y dos jugadores con personalidad (Claude calculador, ChatGPT agrandado
y mentiroso), y deja un JSON con TODO lo que pasó (cartas, cantos, respuestas, bazas, puntos) más un puntaje de
"picante" por mano para elegir cuáles van completas en el video largo y cuáles salen como Short.
Los diálogos NO los escribe esto: el JSON es la base sobre la que se escriben los guiones (ver README).

Reglas (las del README):
- Orden: 1e > 1b > 7e > 7o > 3 > 2 > 1c/1o > 12 > 11 > 10 > 7c/7b > 6 > 5 > 4.
- Envido: dos del mismo palo = 20 + valores (10-12 valen 0); si no, la carta más alta. Empate: gana el mano.
  Cadena: envido (2), envido-envido (+2), real envido (+3), falta envido. No querido: lo querido antes (mín. 1).
  Falta envido: a 15, lo que le falta al que va ganando para llegar a 15; a 30, en las malas vale el partido y
  en las buenas lo que le falta al que va ganando para llegar a 30.
- El envido se canta solo en la primera baza, antes de tirar la propia carta; si ya se quiso el truco, no.
- Truco 2, retruco 3, vale cuatro 4. No querido: lo anterior. Solo sube el que tiene el quiero.
- Irse al mazo: el otro se lleva lo que valía la mano (1 si no había truco querido); si es en la primera baza y
  no se cantó envido, el otro suma 1 más (el envido que no se jugó).
- Bazas: gana quien gana 2. Parda en la 1ra: define la 2da (y si es parda, la 3ra; todo pardo, el mano).
  Ganó la 1ra y parda en la 2da o 3ra: gana el de la 1ra. El que gana una baza sale en la siguiente.
- Los puntos del envido se anotan antes que los del truco; si alguien llega al final, el partido termina ahí.
"""
import argparse, json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PALOS = "oceb"
NUMS = [1, 2, 3, 4, 5, 6, 7, 10, 11, 12]
NOM_PALO = {"o": "oro", "c": "copa", "e": "espada", "b": "basto"}
J = ("claude", "gpt")
OTRO = {"claude": "gpt", "gpt": "claude"}

def num(c): return int(c[:-1])
def palo(c): return c[-1]

def rank(c):
    especiales = {"1e": 14, "1b": 13, "7e": 12, "7o": 11}
    if c in especiales:
        return especiales[c]
    return {3: 10, 2: 9, 1: 8, 12: 7, 11: 6, 10: 5, 7: 4, 6: 3, 5: 2, 4: 1}[num(c)]

def nombre(c):
    n = num(c)
    if c == "1e": return "ancho de espada"
    if c == "1b": return "ancho de basto"
    if c == "7e": return "siete de espada"
    if c == "7o": return "siete de oro"
    return f"{n} de {NOM_PALO[palo(c)]}"

def envido(m):
    v = lambda c: 0 if num(c) >= 10 else num(c)
    best = max(v(c) for c in m)
    for p in PALOS:
        s = sorted((v(c) for c in m if palo(c) == p), reverse=True)
        if len(s) >= 2:
            best = max(best, 20 + s[0] + s[1])
    return best

def fuerza(cartas):
    """0-1: qué tan buena es la mano para el truco (pesa las dos mejores)."""
    r = sorted((rank(c) for c in cartas), reverse=True) + [0, 0]
    return min(1.0, (r[0] * 0.55 + r[1] * 0.35 + r[2] * 0.10) / 12.5)

# personalidades: umbrales y ganas de mentir
PERS = {
    "claude": dict(envido=27, real=30, falta=32, acepta_env=27, truco=0.62, retruco=0.78, vale4=0.88,
                   acepta_tr=0.48, farol=0.10, farol_env=0.05, mazo=0.18),
    "gpt":    dict(envido=26, real=29, falta=31, acepta_env=26, truco=0.55, retruco=0.72, vale4=0.84,
                   acepta_tr=0.42, farol=0.22, farol_env=0.15, mazo=0.12),
}

class Mano:
    def __init__(self, rng, puntos, mano, a, n):
        self.rng, self.puntos, self.mano, self.a, self.n = rng, puntos, mano, a, n
        mazo = [f"{x}{p}" for x in NUMS for p in PALOS]
        rng.shuffle(mazo)
        pie = OTRO[mano]
        self.cartas = {mano: mazo[0:6:2], pie: mazo[1:6:2]}   # se reparte alternado, empezando por el mano
        self.quedan = {k: list(v) for k, v in self.cartas.items()}
        self.eventos = []
        self.env_cantado = False
        self.env_cerrado = False
        self.env_res = None
        self.truco_val, self.truco_quiero, self.truco_nivel = 1, None, 0
        self.bazas = []
        self.ganador = None
        self.puntos_mano = {"claude": 0, "gpt": 0}
        self.fin_partido = False

    def ev(self, quien, tipo, **kw):
        self.eventos.append(dict(quien=quien, tipo=tipo, **kw))

    # ------------------------------------------------------------- envido
    def falta_vale(self):
        lider = max(self.puntos.values())
        if self.a == 30 and lider < 15:
            return self.a                 # en las malas: el partido
        return self.a - lider

    def _envido_primero(self, n0, resp):
        """"El envido está primero" YA es el envido cantado (regla de Valentín, 17/12): solo se dice si el canto es envido,
        y en el guion es UNA sola línea con ese canto (nunca "el envido está primero: envido" ni "...: real envido").
        Real o falta envido cortando el truco se cantan directo ("¡Pará! Real envido")."""
        e = self.eventos[n0]
        if e.get("tipo") == "canto" and e.get("canto") == "ENVIDO" and e.get("quien") == resp:
            e["primero"] = True
            self.eventos.insert(n0, dict(quien=resp, tipo="envido_primero"))

    def ronda_envido(self, quien):
        """quien decide si canta envido (antes de su primera carta)."""
        if self.env_cerrado or self.truco_quiero:
            return
        p, e = PERS[quien], envido(self.cartas[quien])
        r = self.rng.random()
        canto = None
        gana_con_falta = self.puntos[quien] + self.falta_vale() >= self.a
        if e >= p["falta"] or (e >= p["real"] + 1 and self.falta_vale() <= 4) or (gana_con_falta and e >= 29):
            canto = "falta envido"            # si la falta te da el partido y tenés con qué, se canta la falta
        elif e >= p["real"]:
            canto = "real envido"
        elif e >= p["envido"] or r < p["farol_env"]:
            canto = "envido"
        if not canto:
            return
        self.env_cantado = True
        cadena = [(quien, canto)]
        actual = quien
        while True:
            resp = OTRO[actual]
            pr, er = PERS[resp], envido(self.cartas[resp])
            ult = cadena[-1][1]
            sube = None
            if ult != "falta envido":
                if er >= pr["falta"] and ult != "falta envido":
                    sube = "falta envido"
                elif er >= pr["real"] and ult in ("envido", "envido envido"):
                    sube = "real envido"
                elif er >= pr["envido"] + 3 and ult == "envido" and len(cadena) == 1:
                    sube = "envido envido"
                elif self.rng.random() < pr["farol_env"] * 0.5 and ult == "envido":
                    sube = "real envido"
            umbral = pr["acepta_env"] + (2 if ult == "falta envido" else 1 if ult == "real envido" else 0)
            if ult == "falta envido" and self.puntos[actual] + self.falta_vale() >= self.a:
                umbral = max(umbral, 31)       # si la pierdo, pierdo el partido: solo con mucho
            if not sube and ult == "envido" and len(cadena) == 1 and pw < 0.35 and self.miente(resp, 0.02):
                sube = "real envido"              # 16/12: correrlo con poco: subir a real envido para que arrugue
                self.faroles_env = getattr(self, "faroles_env", set()) | {1}
            if sube:
                cadena.append((resp, sube)); actual = resp
                continue
            quiere = er >= umbral or (self.rng.random() < 0.12 and ult == "envido")
            self.env_cerrado = True
            for j, (q, c) in enumerate(cadena):
                self.ev(q, "canto", canto=c.upper(), farol=j in getattr(self, "faroles_env", set()))
            valor_querido = self.valor_envido([c for _, c in cadena])
            valor_no = max(1, self.valor_envido([c for _, c in cadena[:-1]])) if len(cadena) > 1 else 1
            if quiere:
                self.ev(resp, "quiero")
                em, ep = envido(self.cartas[self.mano]), envido(self.cartas[OTRO[self.mano]])
                gan = self.mano if em >= ep else OTRO[self.mano]
                self.env_res = dict(querido=True, valor=valor_querido, ganador=gan,
                                    tantos={self.mano: em, OTRO[self.mano]: ep}, cadena=[c for _, c in cadena])
                self.ev(self.mano, "tanto", tanto=em)
                if gan == self.mano:
                    self.ev(OTRO[self.mano], "son_buenas", tanto=ep)
                else:
                    self.ev(OTRO[self.mano], "tanto", tanto=ep)
            else:
                self.ev(resp, "no_quiero")
                self.env_res = dict(querido=False, valor=valor_no, ganador=cadena[-1][0], cadena=[c for _, c in cadena])
            return

    def fin_envido_corta(self):
        return False

    def pendiente(self, q):
        """Puntos del envido que q ya tiene asegurados en esta mano (se anotan antes que el truco)."""
        r = self.env_res
        return r["valor"] if r and r["ganador"] == q else 0

    def valor_envido(self, cadena):
        v = 0
        for c in cadena:
            if c == "falta envido":
                return self.falta_vale()
            v += {"envido": 2, "envido envido": 2, "real envido": 3}[c]
        return v

    # ------------------------------------------------------------- truco
    def mano_actual(self, q):
        return fuerza(self.quedan[q] + [c for b in self.bazas for c in ([b[q]] if b.get(q) else [])])

    def eval_truco(self, q):
        """Qué tan bien está q para el truco, mirando las bazas ganadas y lo que le queda."""
        g = sum(1 for b in self.bazas if b["gana"] == q)
        pe = sum(1 for b in self.bazas if b["gana"] == OTRO[q])
        f = fuerza(self.quedan[q]) if self.quedan[q] else 0
        return max(0.0, min(1.0, f + 0.28 * g - 0.3 * pe))

    def ronda_truco(self, quien):
        """quien, en su turno y antes de tirar, puede cantar (o subir) el truco."""
        if self.truco_nivel >= 3 or (self.truco_quiero and self.truco_quiero != quien) or self.ganador:
            return
        if CB.al_ultimo_4(len(self.bazas), [self.baza_actual.get(OTRO[quien])]):
            return
        p = PERS[quien]
        umbral = [p["truco"], p["retruco"], p["vale4"]][self.truco_nivel]
        v = self.eval_truco(quien)
        farol = self.rng.random() < p["farol"] * (1.5 if self.truco_nivel == 0 else 0.6)
        falta_mia = self.a - self.puntos[quien] - self.pendiente(quien)
        falta_otro = self.a - self.puntos[OTRO[quien]] - self.pendiente(OTRO[quien])
        if falta_mia <= self.truco_val:
            farol = False                 # con lo que ya vale la mano gano: no tiene sentido arriesgar
            umbral = max(umbral, 0.9)
        elif falta_mia <= self.truco_val + 1:
            farol = False                 # me falta poco: subir solo con mano de verdad, nunca de farol
            umbral = max(umbral, 0.72)
        if falta_otro <= self.truco_val + 1:
            umbral = max(umbral, 0.75)    # si el otro sube y me gana, se lleva el partido
            farol = farol and self.rng.random() < 0.3
        if v < umbral and not farol:
            return
        nivel = self.truco_nivel
        while True:
            canto = ["TRUCO", "RETRUCO", "VALE CUATRO"][nivel]
            self.ev(quien, "canto", canto=canto, farol=bool(v < umbral))
            resp = OTRO[quien]
            if nivel == 0 and not self.bazas and not self.env_cerrado and resp not in self.baza_actual:
                n0 = len(self.eventos)
                self.ronda_envido(resp)          # "¡el envido está primero!"
                if len(self.eventos) > n0:
                    self._envido_primero(n0, resp)
                    if self.fin_envido_corta():
                        return
            pr = PERS[resp]
            vr = self.eval_truco(resp)
            acepta = pr["acepta_tr"] + 0.08 * nivel
            if self.a - self.puntos[resp] - self.pendiente(resp) <= nivel + 1:
                acepta = max(acepta, 0.5)        # no querer me deja a un punto: igual, quiero con algo decente
            if self.a - self.puntos[quien] - self.pendiente(quien) <= nivel + 2 and vr < 0.7:
                acepta = max(acepta, 0.62)       # si lo quiero y pierdo, él gana el partido
            if vr >= acepta or self.rng.random() < pr["farol"] * 0.4:
                umbral_sube = [pr["retruco"], pr["vale4"], 9][nivel]
                if nivel < 2 and (vr >= umbral_sube or self.rng.random() < pr["farol"] * 0.25):
                    nivel += 1
                    self.truco_val, self.truco_quiero, self.truco_nivel = nivel + 1, resp, nivel
                    self.ev(resp, "quiero")
                    quien = resp
                    v = vr
                    continue
                self.ev(resp, "quiero")
                self.truco_val, self.truco_quiero, self.truco_nivel = nivel + 2, resp, nivel + 1
                return
            self.ev(resp, "no_quiero")
            self.cerrar(quien, nivel + 1, "no quiso el " + canto.lower())
            return

    # ------------------------------------------------------------- jugar
    def elegir_carta(self, q, sale):
        mia = sorted(self.quedan[q], key=rank)
        if sale:
            if len(self.bazas) == 0:
                return mia[len(mia) // 2] if len(mia) == 3 else mia[0]
            gane = self.bazas[-1]["gana"] == q
            return mia[0] if gane and len(mia) > 1 else mia[-1]
        rival = self.baza_actual[OTRO[q]]
        gana = [c for c in mia if rank(c) > rank(rival)]
        iguala = [c for c in mia if rank(c) == rank(rival)]
        if gana:
            return gana[0]
        if iguala and len(self.bazas) == 0 and rank(mia[-1]) >= 9:
            return iguala[0]                     # parda con algo bueno guardado
        return mia[0]

    def resolver_bazas(self):
        b = [x["gana"] for x in self.bazas]
        for q in J:
            if b.count(q) >= 2:
                return q
        if len(b) >= 2:
            if b[0] is None and b[1]:
                return b[1]                       # parda la 1ra: define la 2da
            if b[0] and b[1] is None:
                return b[0]                       # ganó la 1ra y parda la 2da
        if len(b) == 3:
            if b[0] is None and b[1] is None:
                return b[2] or self.mano          # todo pardo: el mano
            return b[2] or b[0]                   # 1 y 1: la 3ra; parda la 3ra: el de la 1ra
        return None

    def mazo(self, q):
        extra = 1 if (len(self.bazas) == 0 and not self.env_cantado and self.env_res is None) else 0
        self.ev(q, "mazo")
        self.cerrar(OTRO[q], self.truco_val if self.truco_quiero else 1, "se fue al mazo", extra_env=extra)

    def cerrar(self, gan, val, motivo, extra_env=0):
        self.ganador = gan
        self.truco_ganado = dict(ganador=gan, valor=val, motivo=motivo, extra_env=extra_env)

    def jugar(self):
        sale = self.mano
        for nb in range(3):
            self.baza_actual = {}
            for turno in (sale, OTRO[sale]):
                if self.ganador:
                    break
                if nb == 0:
                    self.ronda_envido(turno)
                self.ronda_truco(turno)
                if self.ganador:
                    break
                # irse al mazo: truco querido en contra, ya perdió una baza y lo que le queda no alcanza
                if self.truco_quiero and any(x["gana"] == OTRO[turno] for x in self.bazas) \
                        and self.eval_truco(turno) < PERS[turno]["mazo"] \
                        and not (turno != sale and any(rank(c) > rank(self.baza_actual[sale]) for c in self.quedan[turno])):
                    self.mazo(turno)
                    break
                c = self.elegir_carta(turno, turno == sale)
                self.quedan[turno].remove(c)
                self.baza_actual[turno] = c
                self.ev(turno, "tirar", carta=c, nombre=nombre(c), baza=nb + 1)
            if self.ganador:
                break
            a, b = self.baza_actual[sale], self.baza_actual[OTRO[sale]]
            gana = sale if rank(a) > rank(b) else OTRO[sale] if rank(b) > rank(a) else None
            self.bazas.append(dict(self.baza_actual, gana=gana))
            self.ev(gana, "baza", n=nb + 1, gana=gana or "parda")
            g = self.resolver_bazas()
            if g:
                self.cerrar(g, self.truco_val, "ganó las bazas")
                break
            if gana:
                sale = gana
        if not self.ganador:
            self.cerrar(self.mano, self.truco_val, "todo pardo, gana el mano")

    def anotar(self):
        """El envido primero, después el truco; corta si alguien llega al final."""
        orden = []
        if self.env_res:
            orden.append((self.env_res["ganador"], self.env_res["valor"], "envido"))
            if self.env_res.get("querido"):
                self.ev(self.env_res["ganador"], "mostrar", tanto=self.env_res["tantos"][self.env_res["ganador"]],
                        cartas=self.cartas[self.env_res["ganador"]])
        t = self.truco_ganado
        if t["extra_env"]:
            orden.append((t["ganador"], t["extra_env"], "envido no cantado (mazo)"))
        orden.append((t["ganador"], t["valor"], "truco" if self.truco_quiero else "la mano"))
        for q, v, que in orden:
            if self.fin_partido:
                break
            self.puntos[q] += v          # 16/12: el truco suma entero aunque pase de 15 (16 a 14)
            self.puntos_mano[q] += v
            self.ev(q, "puntos", suma=v, por=que, marcador=dict(self.puntos))
            if self.puntos[q] >= self.a:
                self.fin_partido = True

    def picante(self):
        s = 0
        for e in self.eventos:
            if e["tipo"] == "canto":
                s += {"ENVIDO": 1, "ENVIDO ENVIDO": 2, "REAL ENVIDO": 2, "FALTA ENVIDO": 4,
                      "TRUCO": 1, "RETRUCO": 3, "VALE CUATRO": 5}[e["canto"]] + (2 if e.get("farol") else 0)
            if e["tipo"] == "quiero":
                s += 1
        if any(b["gana"] is None for b in self.bazas):
            s += 2
        if any(e["tipo"] == "tirar" and e["carta"] in ("1e", "1b") for e in self.eventos):
            s += 1
        return s + sum(self.puntos_mano.values()) // 2

    def resumen(self):
        return dict(n=self.n, mano=self.mano, cartas=self.cartas,
                    envido={q: envido(self.cartas[q]) for q in J},
                    eventos=self.eventos, puntos_mano=self.puntos_mano, marcador=dict(self.puntos),
                    picante=self.picante())


# =========================================================================== cerebro (decisiones calculadas)
import cerebro as CB

# personalidad: cuánto miente cada uno y cuánta chance de partido está dispuesto a regalar por mentir
MENTIRA = {"claude": dict(prob=0.12, costo=0.025), "gpt": dict(prob=0.24, costo=0.045)}
# 16/12 (Valentín: "más viveza"): ir a la pesca con mano brava (callarse y esperar que el otro cante para subirle)
PESCA = {"claude": 0.45, "gpt": 0.30}

class ManoCerebro(Mano):
    """Misma mano y mismas reglas, pero cada decisión maximiza la chance de ganar el PARTIDO (ver cerebro.py)."""

    # ------------------------------------------------------------- utilidades
    def publicas(self):
        jug = [b[k] for b in self.bazas for k in J if k in b]
        mesa = list(self.baza_actual.values()) if hasattr(self, "baza_actual") else []
        return set(jug) | set(mesa)

    def vistas(self, q):
        return set(self.cartas[q]) | self.publicas()

    def base(self):
        """Puntos ya asegurados: marcador + envido resuelto (se anota antes que el truco)."""
        b = dict(self.puntos)
        if self.env_res:
            b[self.env_res["ganador"]] += self.env_res["valor"]
        return b

    def V(self, q, mio=0, suyo=0):
        return CB.valor(self.base(), q, self.a, mio, suyo)

    def miente(self, q, perdida):
        """Se manda la mentira solo si es de su estilo y le cuesta poca chance de partido."""
        m = MENTIRA[q]
        return self.rng.random() < m["prob"] and perdida <= m["costo"]

    # ------------------------------------------------------------- envido
    def _envido_primero(self, n0, resp):
        """"El envido está primero" YA es el envido cantado (regla de Valentín, 17/12): solo se dice si el canto es envido,
        y en el guion es UNA sola línea con ese canto (nunca "el envido está primero: envido" ni "...: real envido").
        Real o falta envido cortando el truco se cantan directo ("¡Pará! Real envido")."""
        e = self.eventos[n0]
        if e.get("tipo") == "canto" and e.get("canto") == "ENVIDO" and e.get("quien") == resp:
            e["primero"] = True
            self.eventos.insert(n0, dict(quien=resp, tipo="envido_primero"))

    def ronda_envido(self, quien):
        if self.env_cerrado or self.truco_quiero:
            return
        mano = quien == self.mano
        no_canto = self.V(quien)
        muestras = CB.sortear_rival(self.rng, self.vistas(quien), 3)
        opciones = {}
        for canto in ("envido", "real envido", "falta envido"):
            val = self.valor_envido([canto])
            thr = 26 if val <= 2 else 27 if val == 3 else 28 if val < 8 else 29   # el otro mira cuánto vale, no el nombre
            q_acc = sum(1 for m in muestras if CB.envido(m) >= thr) / len(muestras)
            pw = CB.p_envido(self.rng, self.cartas[quien], self.vistas(quien), mano, lambda m, t=thr: CB.envido(m) >= t)
            opciones[canto] = q_acc * (pw * self.V(quien, val) + (1 - pw) * self.V(quien, 0, val)) + (1 - q_acc) * self.V(quien, 1)
        e_mio = CB.envido(self.cartas[quien])
        nadie_canto = not self.env_cantado and self.truco_nivel == 0
        if nadie_canto and e_mio >= 31 and not getattr(self, "pesco_env", False) and self.rng.random() < PESCA[quien]:
            self.pesco_env = True                 # a la pesca: me callo con 31 o más y espero que cante el otro
            self.ev(quien, "pesca", que="envido", tanto=e_mio)
            return
        # como juega una persona: la falta solo con mucho tanto (o si vale poco), el real con algo; los faroles, con envido
        if not (e_mio >= 28 or self.valor_envido(["falta envido"]) <= 3):
            opciones.pop("falta envido")
        if not (e_mio >= 26):
            opciones.pop("real envido")
        mejor = max(opciones, key=opciones.get)
        if "falta envido" in opciones and opciones["falta envido"] >= opciones[mejor] - 0.01:
            mejor = "falta envido"            # a (casi) igual valor, la falta: es lo que canta cualquiera
        canto = None
        if opciones[mejor] > no_canto + 0.002 and (e_mio >= 24 or mejor == "envido" and opciones[mejor] > no_canto + 0.02):
            canto = mejor
        elif self.miente(quien, max(0.0, no_canto - opciones["envido"])):
            # 16/12: el farol de envido va con real o falta (envido pelado con nada no asusta a nadie)
            r = self.rng.random()
            falta_ok = self.valor_envido(["falta envido"]) <= 5
            canto = "falta envido" if (falta_ok and r < 0.3) else "real envido" if r < 0.75 else "envido"
            self.faroles_env = getattr(self, "faroles_env", set()) | {0}
        if not canto:
            return
        self.env_cantado = True
        cadena = [(quien, canto)]
        actual = quien
        while True:
            resp = OTRO[actual]
            ult = cadena[-1][1]
            vals = [c for _, c in cadena]
            v_q = self.valor_envido(vals)
            v_no = max(1, self.valor_envido(vals[:-1])) if len(vals) > 1 else 1
            filtro = CB.filtro_canto(ult.upper(), MENTIRA[actual]["prob"])
            pw = CB.p_envido(self.rng, self.cartas[resp], self.vistas(resp), resp == self.mano, filtro)
            ev_q = pw * self.V(resp, v_q) + (1 - pw) * self.V(resp, 0, v_q)
            ev_no = self.V(resp, 0, v_no)
            sube = None
            if ult != "falta envido" and pw > 0.6:
                subidas = (["envido envido"] if ult == "envido" and len(cadena) == 1 else []) + \
                          (["real envido"] if ult in ("envido", "envido envido") else []) + ["falta envido"]
                for s2 in subidas:
                    v2 = self.valor_envido(vals + [s2])
                    if v2 <= v_q:
                        continue      # 15/12: subir a una falta que vale MENOS que lo ya cantado es regalar puntos
                    ev2 = 0.5 * (pw * self.V(resp, v2) + (1 - pw) * self.V(resp, 0, v2)) + 0.5 * self.V(resp, v_q)
                    if ev2 > max(ev_q, ev_no) + 0.01:
                        sube = s2
                        break
            if not sube and ult == "envido" and len(cadena) == 1 and pw < 0.35 and self.miente(resp, 0.02):
                sube = "real envido"              # 16/12: correrlo con poco: subir a real envido para que arrugue
                self.faroles_env = getattr(self, "faroles_env", set()) | {1}
            if sube:
                cadena.append((resp, sube)); actual = resp
                continue
            quiere = ev_q >= ev_no
            self.env_cerrado = True
            for j, (q, c) in enumerate(cadena):
                self.ev(q, "canto", canto=c.upper(), farol=j in getattr(self, "faroles_env", set()))
            if quiere:
                self.ev(resp, "quiero")
                em, ep = CB.envido(self.cartas[self.mano]), CB.envido(self.cartas[OTRO[self.mano]])
                gan = self.mano if em >= ep else OTRO[self.mano]
                self.env_res = dict(querido=True, valor=v_q, ganador=gan,
                                    tantos={self.mano: em, OTRO[self.mano]: ep}, cadena=vals)
                self.ev(self.mano, "tanto", tanto=em)
                if gan == self.mano:
                    self.ev(OTRO[self.mano], "son_buenas", tanto=ep)
                else:
                    self.ev(OTRO[self.mano], "tanto", tanto=ep)
            else:
                self.ev(resp, "no_quiero")
                self.env_res = dict(querido=False, valor=v_no, ganador=cadena[-1][0], cadena=vals)
            return

    # ------------------------------------------------------------- truco
    def muestras(self, q, n=60):
        """[(mano posible del rival, ¿gano yo?, chance que él mismo se da)] desde la situación actual.
        La chance del rival se calcula desde SUS ojos (sorteando mis cartas posibles): así el modelo de
        cuándo me quiere es el de un jugador que también piensa."""
        otro = OTRO[q]
        bz = [("A" if b["gana"] == q else "B" if b["gana"] else None) for b in self.bazas]
        bz_o = [("B" if x == "A" else "A" if x == "B" else None) for x in bz]
        sale = self.bazas[-1]["gana"] if self.bazas and self.bazas[-1]["gana"] else self._sale
        mesa = self.baza_actual.get(otro) if q not in self.baza_actual else None
        mesa_mia = self.baza_actual.get(q) if otro not in self.baza_actual else None
        pub = self.publicas()
        out = []
        for m in CB.sortear_rival(self.rng, self.vistas(q), len(self.quedan[otro]))[:n]:
            gano = CB.jugar_resto(self.quedan[q], m, bz, "A" if sale == q else "B", "A" if self.mano == q else "B", mesa)
            p_el = CB.p_truco(self.rng, m, set(m) | pub, len(self.quedan[q]), bz_o, "A" if sale == otro else "B",
                              "A" if self.mano == otro else "B", mesa_mia)
            out.append((m, gano, p_el))
        return out

    def acepta(self, el, p_el, vq, vno):
        """El rival quiere si a él le conviene, con la chance que él se da."""
        return p_el * self.V(el, vq) + (1 - p_el) * self.V(el, 0, vq) >= self.V(el, 0, vno)

    def puede_subir(self, q):
        """Retruco / vale cuatro: con una carta brava en la mano, o cuando la mano ya se fue desarrollando
        (ya se jugó una baza y q no la perdió). Nada de vale cuatro con un 2 y un 3 de entrada."""
        brava = any(c in ("1e", "1b", "7e", "7o") for c in self.quedan[q])
        desarrollo = bool(self.bazas) and self.bazas[0]["gana"] != OTRO[q]
        return brava or desarrollo

    def ronda_truco(self, quien):
        if self.truco_nivel >= 3 or (self.truco_quiero and self.truco_quiero != quien) or self.ganador:
            return
        if CB.al_ultimo_4(len(self.bazas), [self.baza_actual.get(OTRO[quien])]):
            return
        if self.truco_nivel >= 1 and not self.puede_subir(quien):
            return
        v = self.truco_val
        el = OTRO[quien]
        mu = self.muestras(quien)
        pt = sum(g for _, g, _ in mu) / len(mu)
        ev_no = pt * self.V(quien, v) + (1 - pt) * self.V(quien, 0, v)
        ev_si = sum((self.V(quien, v + 1) if g else self.V(quien, 0, v + 1)) if self.acepta(el, pe, v + 1, v)
                    else self.V(quien, v) for _, g, pe in mu) / len(mu)
        farol = False
        obligado = self.truco_nivel == 0 and self.a - self.base()[el] <= 1   # el rival está a un punto: hay que cantar
        brava = any(c in ("1e", "1b", "7e", "7o") for c in self.quedan[quien])
        if (self.truco_nivel == 0 and not obligado and pt >= 0.8 and brava and len(self.bazas) < 2
                and not getattr(self, "pesco_tr", False) and self.rng.random() < PESCA[quien]):
            self.pesco_tr = True                  # a la pesca: con la mano ganada no canto, que cante él y le retruco
            self.ev(quien, "pesca", que="truco", chance=round(pt, 2))
            return
        if ev_si <= ev_no + 0.003 and not obligado:
            if self.truco_nivel >= 1 or not self.miente(quien, ev_no - ev_si):
                return
            farol = True
        nivel = self.truco_nivel
        while True:
            canto = ["TRUCO", "RETRUCO", "VALE CUATRO"][nivel]
            self.ev(quien, "canto", canto=canto, farol=farol)
            resp = OTRO[quien]
            if nivel == 0 and not self.bazas and not self.env_cerrado and resp not in self.baza_actual:
                n0 = len(self.eventos)
                self.ronda_envido(resp)                 # "¡el envido está primero!"
                if len(self.eventos) > n0:
                    self._envido_primero(n0, resp)
            vq, vno = nivel + 2, nivel + 1
            mu_r = self.muestras(resp)
            creible = [x for x in mu_r if x[2] >= 0.5 or self.rng.random() < MENTIRA[quien]["prob"] * 2]
            mu_r = creible or mu_r
            pr = sum(g for _, g, _ in mu_r) / len(mu_r)
            ev_q = pr * self.V(resp, vq) + (1 - pr) * self.V(resp, 0, vq)
            ev_n = self.V(resp, 0, vno)
            ev_sube = -1.0
            if nivel < 2:   # si subo, el otro quiere solo si le conviene
                ev_sube = sum((self.V(resp, vq + 1) if g else self.V(resp, 0, vq + 1)) if self.acepta(quien, pe, vq + 1, vq)
                              else self.V(resp, vq) for _, g, pe in mu_r) / len(mu_r)
            sube_bien = ev_sube > max(ev_q, ev_n) + 0.01
            if nivel < 2 and self.puede_subir(resp) and (sube_bien or (ev_q >= ev_n and self.miente(resp, max(0.0, ev_q - ev_sube)))):
                self.ev(resp, "quiero")
                nivel += 1
                self.truco_val, self.truco_quiero, self.truco_nivel = nivel + 1, resp, nivel
                quien, farol = resp, not sube_bien
                continue
            if ev_q >= ev_n:
                self.ev(resp, "quiero")
                self.truco_val, self.truco_quiero, self.truco_nivel = vq, resp, nivel + 1
                return
            self.ev(resp, "no_quiero")
            self.cerrar(quien, vno, "no quiso el " + canto.lower())
            return

    # ------------------------------------------------------------- cartas y mazo
    def elegir_carta(self, q, sale):
        otro = OTRO[q]
        bz = [("A" if b["gana"] == q else "B" if b["gana"] else None) for b in self.bazas]
        mesa = None if sale else self.baza_actual[otro]
        return CB.mejor_carta(self.rng, self.quedan[q], self.vistas(q), len(self.quedan[otro]),
                              bz, "A" if sale else "B", "A" if self.mano == q else "B", mesa)

    def jugar(self):
        sale = self.mano
        for nb in range(3):
            self.baza_actual = {}
            self._sale = sale
            for turno in (sale, OTRO[sale]):
                if self.ganador:
                    break
                if nb == 0:
                    self.ronda_envido(turno)
                self.ronda_truco(turno)
                if self.ganador:
                    break
                if self.truco_quiero and any(x["gana"] == OTRO[turno] for x in self.bazas) \
                        and sum(g for _, g, _ in self.muestras(turno, 30)) == 0:
                    self.mazo(turno)
                    break
                c = self.elegir_carta(turno, turno == sale)
                self.quedan[turno].remove(c)
                self.baza_actual[turno] = c
                self.ev(turno, "tirar", carta=c, nombre=nombre(c), baza=nb + 1)
            if self.ganador:
                break
            a, b = self.baza_actual[sale], self.baza_actual[OTRO[sale]]
            gana = sale if rank(a) > rank(b) else OTRO[sale] if rank(b) > rank(a) else None
            self.bazas.append(dict(self.baza_actual, gana=gana))
            self.ev(gana, "baza", n=nb + 1, gana=gana or "parda")
            g = self.resolver_bazas()
            if g:
                self.cerrar(g, self.truco_val, "ganó las bazas")
                break
            if gana:
                sale = gana
        if not self.ganador:
            self.cerrar(self.mano, self.truco_val, "todo pardo, gana el mano")


def texto(m):
    L = [f"— Mano {m['n']} (es mano {m['mano']}) —"]
    for q in J:
        L.append(f"  {q:6s}: {', '.join(nombre(c) for c in m['cartas'][q])}  [envido {m['envido'][q]}]")
    for e in m["eventos"]:
        q, t = e["quien"], e["tipo"]
        if t == "canto":
            L.append(f"  {q}: ¡{e['canto']}!" + ("  (farol)" if e.get("farol") else ""))
        elif t == "quiero": L.append(f"  {q}: Quiero.")
        elif t == "no_quiero": L.append(f"  {q}: No quiero.")
        elif t == "tanto": L.append(f"  {q}: {e['tanto']}.")
        elif t == "son_buenas": L.append(f"  {q}: Son buenas. ({e['tanto']})")
        elif t == "tirar": L.append(f"  {q} tira {e['nombre']} (baza {e['baza']})")
        elif t == "baza": L.append(f"    → baza {e['n']}: {e['gana']}")
        elif t == "envido_primero": L.append(f"  {q}: ¡El envido está primero!")
        elif t == "mazo": L.append(f"  {q}: Me voy al mazo.")
        elif t == "pesca": L.append(f"  ({q} va a la pesca con el {e['que']})")
        elif t == "mostrar": L.append(f"  {q} muestra el {e['tanto']}")
        elif t == "puntos": L.append(f"  +{e['suma']} {q} ({e['por']}) → claude {e['marcador']['claude']} · gpt {e['marcador']['gpt']}")
    L.append(f"  picante: {m['picante']}")
    return "\n".join(L)

def partido(a=15, semilla=None, cerebro=True):
    semilla = semilla if semilla is not None else random.SystemRandom().randrange(10 ** 9)
    rng = random.Random(semilla)
    puntos = {"claude": 0, "gpt": 0}
    mano = rng.choice(J)
    manos = []
    while max(puntos.values()) < a and len(manos) < 60:
        m = (ManoCerebro if cerebro else Mano)(rng, puntos, mano, a, len(manos) + 1)
        m.jugar()
        m.anotar()
        manos.append(m.resumen())
        mano = OTRO[mano]
    gan = max(J, key=lambda q: puntos[q])
    return dict(a=a, semilla=semilla, ganador=gan, final=dict(puntos), manos=manos)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", type=int, default=15, choices=(15, 30))
    ap.add_argument("--semilla", type=int)
    ap.add_argument("--salida")
    ap.add_argument("--sin-cerebro", action="store_true", help="la IA vieja de umbrales")
    x = ap.parse_args()
    P = partido(x.a, x.semilla, not x.sin_cerebro)
    for m in P["manos"]:
        print(texto(m))
    top = sorted(P["manos"], key=lambda m: -m["picante"])[:4]
    print(f"\nFINAL: claude {P['final']['claude']} · gpt {P['final']['gpt']} — gana {P['ganador']} "
          f"({len(P['manos'])} manos, semilla {P['semilla']})")
    print("Manos más picantes (candidatas a Short):", ", ".join(f"{m['n']} ({m['picante']})" for m in top))
    if x.salida:
        os.makedirs(os.path.dirname(os.path.abspath(x.salida)), exist_ok=True)
        json.dump(P, open(x.salida, "w"), ensure_ascii=False, indent=1)
        print("guardado:", x.salida)
