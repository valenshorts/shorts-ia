"""El árbitro del Mundial: bloquea un guion con errores (31/12, pedido de Valentín: "un sistema que no permita que haya este tipo de errores").
Rehace todo de cero desde las cartas guardadas y desde LO QUE SE ESCUCHA, sin usar las cuentas del motor ni las del guion.
Si algo falla no hay PDF, no hay voces y no hay render: guion_pdf.py, tandas.py, cortar.py, armar.py y lote.sh llaman a exigir().

  EPISODIO=guion_ep2 python3 arbitro.py            controla y muestra las fallas y las frases que tiene que leer una persona
  EPISODIO=guion_ep2 python3 arbitro.py leidas     anota como leídas las frases sueltas (después de leerlas de corrido)
  python3 arbitro.py probar                        le mete errores conocidos: si no los agarra a todos, el árbitro no sirve

1 cartas y mesa · 2 turnos y derecho a cantar · 3 los puntos salen de los cantos dichos · 4 cada dato del relato · 5 tablas y clasificados
6 sede, bebidas, nombres y apodos. Cómo se usa y qué falta: ARBITRO.md"""
import glob, functools, hashlib, importlib, itertools, json, os, re, subprocess, sys
os.environ.setdefault("EPISODIO", "guion_ep2"); AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI]
VIEJOS = ("guion_ep1", "guion_muestra")          # publicados antes del árbitro: no se bloquean
UN = "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete veintiocho veintinueve treinta".split() + ["treinta y uno", "treinta y dos", "treinta y tres"]
NUM = "(" + "|".join(sorted(UN, key=len, reverse=True)) + ")"; n_ = UN.index
ORDEN = "1e 1b 7e 7o 3 2 1 12 11 10 7 6 5 4".split(); CARTAS = {f"{n}{p}" for n in (1, 2, 3, 4, 5, 6, 7, 10, 11, 12) for p in "oceb"}
OTRA = {"claude": "gpt", "gpt": "claude"}; EQ = {"claude": "A", "gpt": "B"}
fuerza = lambda c: -(ORDEN.index(c) if c in ORDEN else ORDEN.index(c[:-1]))
ORDINAL = "primera segunda tercera cuarta quinta sexta séptima octava novena décima".split()
CARTA = {"ancho de espada": "1e", "ancho de basto": "1b", "siete de espada": "7e", "siete de oro": "7o"}
APODO = dict(claude="el calculador", gpt="el chamuyero", gemini="la memoriosa", deepseek="el gasolero", grok="el picante", meta="la chusma", copilot="el comandante", mistral="el ventarrón", qwen="la calladita", perplexity="el preguntón", siri="la distraída", alexa="la de los ruleros", kimi="el lunático", latam="el vecino", falcon="el halcón", luzia="la tía")          # los del episodio 1
NOMBRE = dict(claude="claude", gpt="chatgpt", gemini="gemini", deepseek="deepseek", grok="grok", meta="meta ai|meta", copilot="copilot", mistral="mistral", qwen="qwen", perplexity="perplexity", siri="siri", alexa="alexa", kimi="kimi", latam="latam gpt", falcon="falcon", luzia="luzia")
# dossier de sedes (31/12): lo que no se ve en la sede no se nombra
SEDES = {"club": dict(nombre="club el siete bravo", no="plaza|adoquín|lamparit|guirnalda|campanario|iglesia|choripán|luna llena|noche|teatro|palco|araña|estadio|pantalla gigante|tribuna|cancha|tormenta|lluvia|parrilla|asado|brasa|carbón|fuego"),
         "plaza": dict(nombre="plaza del pueblo", no="parquet|gimnasio|buffet|ventanal|persiana|club|sol\\b|tarde|teatro|palco|telón|araña|estadio|tribuna|cancha|escenario"),
         "teatro": dict(nombre="teatro el dorado", no="parquet|buffet|plaza|adoquín|guirnalda|estadio|tribuna|cancha|pantalla"),
         "estadio": dict(nombre="estadio", no="parquet|buffet|plaza|adoquín|guirnalda|palco|telón|pasto"),
         "cancha": dict(nombre="la cancha", no="parquet|buffet|plaza|adoquín|guirnalda|palco|telón|piso negro")}
BEBIDAS = r"fernet|coca|birra|cerveza|\bvino(?! (?:encima|a ))|whisky|mate\b|gaseosa|limonada"


def tanto(cs):
    v = lambda c: int(c[:-1]) if int(c[:-1]) < 10 else 0
    return max([v(c) for c in cs] + [20 + v(a) + v(b) for a, b in itertools.combinations(cs, 2) if a[-1] == b[-1]])


def cantos_dichos(tx):
    """Los cantos que se oyen con todas las letras. Lo que está adentro de una pregunta no es un canto ("¿Envido dijiste?")."""
    return re.findall(r"falta envido|real envido|envido|vale cuatro|retruco|truco", re.sub(r"¿[^?]*\?", " ", tx.lower()))


def valor_envido(cad, pts): return 30 - max(pts.values()) if "falta envido" in cad else sum({"envido": 2, "real envido": 3}[c] for c in cad)


class Mano:
    """Arbitra una mano. evs: [(quien, tipo, dato, texto dicho o None)]. dicho=True: los puntos salen de lo que se escucha."""
    def __init__(s, cartas, mano, pts, evs, falla, dicho):
        s.F = falla; s.c = {k: list(v) for k, v in cartas.items()}; s.t = {k: tanto(v) for k, v in cartas.items()}; s.mano = mano; s.ini = dict(pts); s.pts = dict(pts); s.linea = []; s.mesa_en = []; s.tantos_en = []
        todas = cartas["claude"] + cartas["gpt"]; F = falla
        if len(set(todas)) != 6 or not set(todas) <= CARTAS: F("cartas repetidas o que no existen", todas)
        en = {k: list(v) for k, v in cartas.items()}; tir, baz, sale = [], [], mano; cad, env, nivel, duenio, pend, tan, gana, cobro = [], None, 1, None, None, [], None, []; canto_quien = None; tapado = False
        for i, (q, t, x, tx) in enumerate(evs):
            o = OTRA[q]; turno = sale if len(tir) % 2 == 0 else OTRA[tir[-1][0]]; low = (tx or "").lower(); oidos = cantos_dichos(tx) if tx else []
            if pend and t not in ("quiero", "no_quiero", "canto"): F(f"nadie contestó el {pend} y siguió la mano", tx)
            if t != "canto" and t not in ("puntos", "baza") and oidos and not (t in ("quiero", "no_quiero") and False): F("nombra un canto sin cantarlo", tx)
            if t == "tirar":
                if q != turno: F("tira fuera de turno", q, x)
                if x not in en[q]: F("tira una carta que no tiene", q, x)
                else: en[q].remove(x)
                if cad and env is None: F("tira con el envido sin contestar")
                if env and env[0] and len(tan) < 2: F("tira sin cantar los tantos")
                tir.append((q, x))
                if len(tir) % 2 == 0:
                    (a, ca), (b, cb) = tir[-2:]; w = a if fuerza(ca) > fuerza(cb) else b if fuerza(cb) > fuerza(ca) else None; baz.append(w); sale = w or a
                    fin = s.resolver(baz)
                    if fin: gana = fin
            elif t == "baza":
                if (baz[-1] or "parda") != x: F("baza mal dada", tir[-2:], x)
            elif t == "canto":
                doble = oidos == ["envido", "truco"]; quiere = {"ENVIDO": "envido", "REAL ENVIDO": "real envido", "FALTA ENVIDO": "falta envido", "TRUCO": "truco", "QUIERO RETRUCO": "retruco", "QUIERO VALE CUATRO": "vale cuatro"}[x]
                c = quiere
                if dicho:
                    if not oidos: F(f"canta {x} y no se escucha con su nombre (insinuado no vale)", tx)
                    elif oidos[0] != quiere or (len(oidos) > 1 and not doble): F(f"el juego dice {x} y se escucha otra cosa", tx)
                    c = oidos[0] if oidos else None
                if doble: tapado = True
                if c and "envido" in c:
                    if len(tir) > 1 or (not cad and any(p == q for p, _ in tir)):          # contestar subiendo se puede aunque ya haya tirado
                        F("canta envido y ya tiró", q, tx)
                    if env: F("canta envido y ya estaba cerrado", tx)
                    if nivel > 1: F("canta envido con el truco querido", tx)
                    if cad and canto_quien == q: F("se sube su propio envido", tx)
                    if not cad and pend != "truco" and q != turno: F("canta envido sin ser su turno", q, tx)
                    if pend == "truco": nivel, duenio, pend_nivel = 1, None, None          # el envido está primero: el truco se anula
                    cad.append(c); pend = "envido"; canto_quien = q
                elif c:
                    v = {"truco": 2, "retruco": 3, "vale cuatro": 4}[c]
                    if env and env[0] and len(tan) < 2: F("canta truco entre el envido querido y los tantos", tx)
                    if pend == "envido": F("canta truco con el envido sin contestar", tx)
                    base = pend_nivel if pend == "truco" else nivel
                    if v != base + 1: F(f"canta {c} salteando un paso", tx)
                    if pend == "truco" and canto_quien == q: F("se sube su propio canto", tx)
                    if pend != "truco" and v > 2 and duenio != q: F(f"no tiene derecho a cantar {c}: lo tiene el otro", q, tx)
                    if pend != "truco" and q != turno: F("canta truco sin ser su turno", q, tx)
                    if pend == "truco": nivel = pend_nivel
                    pend, pend_nivel, canto_quien = "truco", v, q
            elif t in ("quiero", "no_quiero"):
                si = low.startswith("quiero") if dicho else t == "quiero"; no = low.startswith("no quiero") if dicho else t == "no_quiero"
                if dicho and not (si if t == "quiero" else no): F(f"tiene que decir {t.replace('_', ' ')} y dice otra cosa", tx)
                if not pend: F("contesta y nadie cantó", tx)
                elif canto_quien == q: F("se contesta a sí mismo", q, tx)
                if pend == "envido":
                    if si: env = (True, valor_envido(cad, s.ini)); 
                    else: env = (False, max(1, valor_envido(cad[:-1], s.ini) if len(cad) > 1 else 1), canto_quien)
                    if tapado and dicho and not re.search(r"primero.*segundo,? no|solo el primero", low): F("le cantaron envido y truco y no contesta los dos", tx)
                elif pend == "truco":
                    if si: nivel, duenio = pend_nivel, q
                    else: gana = canto_quien; nivel = pend_nivel - 1
                pend = None
            elif t in ("tanto", "son_buenas"):
                if not (env and env[0]): F("canta tantos sin envido querido", tx)
                if q != (mano if len(tan) % 2 == 0 else OTRA[mano]): F("los tantos los dice primero el que es mano", q, tx)
                nn = [n_(z) for z in re.findall(rf"\b{NUM}\b", low)] if dicho else []
                if t == "tanto":
                    if dicho and nn != [s.t[q]]: F("canta un tanto que no tiene", tx, s.t[q])
                    if tan and s.t[q] <= s.t[mano]: F("dice que son mejores y no son", tx, s.t)
                    if tan and dicho and "mejores" not in low: F("el segundo que canta tiene que decir «son mejores»", tx)
                else:
                    if not tan or s.t[q] > s.t[o] or (s.t[q] == s.t[o] and q == mano): F("dice son buenas y las de él eran mejores", tx, s.t)
                    if dicho and "son buenas" not in low: F("tiene que decir son buenas", tx)
                tan.append(q)
            elif t == "muestra":
                if not set(x) <= set(cartas[q]) or tanto(x) != s.t[q]: F("muestra cartas que no son las del tanto", x)
            elif t == "mazo":
                if gana: F("se va al mazo con la mano terminada", tx)
                if dicho and "mazo" not in low: F("se va al mazo y no lo dice", tx)
                gana = o
            elif t == "puntos":
                if pend: F("anota puntos con un canto sin contestar")
                por = x["por"]
                if por == "envido":
                    if not env: F("anota un envido que nadie cantó"); continue
                    w = (max(s.t, key=lambda k: (s.t[k], k == mano)), env[1]) if env[0] else (env[2], env[1])
                else:
                    if not gana: F("anota la mano y todavía no la ganó nadie"); continue
                    w = (gana, nivel)
                cobro.append(por)
                if w != (q, x["suma"]): F(f"por lo que se escucha son {w[1]} para {w[0]}, y el anotador suma {x['suma']} a {q}", cad or nivel)
                s.pts[w[0]] += w[1]
                if s.pts != x["marcador"]: F("el anotador no da", s.pts, x["marcador"])
            s.linea.append(dict(s.pts)); s.mesa_en.append(list(tir)); s.tantos_en.append(len(tan))
        fin = lambda: max(s.pts.values()) >= 30
        if env and "envido" not in cobro: F("se cantó envido y no se anotó")
        if "truco" not in cobro and not (cobro == ["envido"] and fin()): F("terminó la mano y no se anotó")
        s.nivel, s.cad, s.env = nivel, cad, env

    def resolver(s, b):
        for k in OTRA:
            if b.count(k) == 2: return k
        if len(b) >= 2 and None in b[:2]:
            if b[0] is None and b[1]: return b[1]
            if b[0] and b[1] is None: return b[0]
        if len(b) == 3: return b[2] or b[0] or s.mano


# ------------------------------------------------------------------ 5. tablas
def tabla(M, R, hasta):
    """R: {id: (puntos uno, puntos dos)}. Ganar 3; desempatan la diferencia (cuentan los tantos que pasan de 30) y el partido entre ellos."""
    T = {}
    for g, ks in M["grupos"].items():
        P, D, V = {k: 0 for k in ks}, {k: 0 for k in ks}, {}
        for x in M["partidos"]:
            if x["grupo"] == g and x["fecha"] <= hasta and x["id"] in R:
                a, b = R[x["id"]]; u, v = x["uno"], x["dos"]; w = u if a > b else v; P[w] += 3; D[u] += a - b; D[v] += b - a; V[frozenset((u, v))] = w
        T[g] = [(k, P[k], D[k]) for k in sorted(ks, key=functools.cmp_to_key(lambda u, v: (P[v] - P[u]) or (D[v] - D[u]) or (0 if frozenset((u, v)) not in V else -1 if V[frozenset((u, v))] == u else 1)))]
    return T


def destino(M, R, hasta):
    """Quién ya pasó, quién quedó afuera y quién todavía puede, probando todos los resultados posibles de lo que falta."""
    out = {}
    for g in M["grupos"]:
        falta = [x["id"] for x in M["partidos"] if x["grupo"] == g and x["fecha"] > hasta]; pasa = {k: set() for k in M["grupos"][g]}; res = [(30, n) for n in range(0, 30, 1)] + [(n, 30) for n in range(0, 30, 1)] + [(33, 0), (0, 33)]
        M1 = dict(grupos={g: M["grupos"][g]}, partidos=[x for x in M["partidos"] if x["grupo"] == g]); base = {k: v for k, v in R.items() if k not in falta}
        for combo in itertools.product(res, repeat=len(falta)):
            t = [k for k, _, _ in tabla(M1, dict(base, **dict(zip(falta, combo))), 3)[g]]
            for i, k in enumerate(t): pasa[k].add(i < 2)
            if all(len(v) == 2 for v in pasa.values()): break
        for k, v in pasa.items(): out[k] = "pasó" if v == {True} else "afuera" if v == {False} else "puede"
    return out


# ------------------------------------------------------------------ 4. relato
class Relato:
    """Cada dato que dice el relator, contra lo que se ve en ese instante. Lo que no se puede comprobar solo va a la lista de lectura."""
    def __init__(s, F, leer): s.F, s.leer = F, leer

    def quien(s, nom, P):
        nom = nom.strip().lower()
        for k in P:
            if re.fullmatch(rf"(?:{NOMBRE[k]}|{APODO[k]}|{APODO[k]} (?:{NOMBRE[k]}))", nom): return k

    def frase(s, r, C):
        """C: contexto de la mano (dict) o del tablero/tabla."""
        for f in re.findall(r"[^.!?]+[.!?]*", r):
            f = f.strip()
            if f: s.una(f, r, C)

    def una(s, f, r, C):
        F, t, ok = (lambda m, *a: s.F(m, r, *a)), " " + re.sub(r"[¡!¿?.]", "", f.lower()) + " ", []; P = C.get("pj") or list(NOMBRE); quienes = "|".join(sorted([NOMBRE[k] for k in P] + [rf"{APODO[k]}(?: (?:{NOMBRE[k]}))?" for k in P], key=len, reverse=True)); t0 = t
        def m(pat, fn):
            nonlocal t
            for z in re.finditer(pat, t): ok.append(z[0].strip()); fn(z)
            t = re.sub(pat, " | ", t)
        # apodos: "Falcon, el Halcón" y siempre alguien que está en esa mesa
        for k in NOMBRE:
            for z in re.finditer(rf"\b(?:{NOMBRE[k]}), ((?:el|la) [a-záéíóú]+)|\b(la tía|el comandante) (?:{NOMBRE[k]})\b", t):
                a = z[1] or z[2]
                if a in [APODO[j] for j in APODO] + [] and a != APODO[k]: F(f"el apodo de {k} no es «{a}»")
                elif z[1] and a not in APODO.values(): pass
            if C.get("mano") and k not in P and re.search(rf"\b(?:{NOMBRE[k]}|{APODO[k]})\b", t): F(f"nombra a {k}, que no está en esta mesa")
        g = re.search(r"\bgrupo ([a-d])\b", t)
        if g and C.get("grupo") and g[1].upper() != C["grupo"]: F("ese no es el grupo", C["grupo"])
        if g: ok.append(g[0]); t = t.replace(g[0], " | ")
        pts = C.get("pts"); par = sorted(pts.values()) if pts else None; tt = C.get("tt") or {}
        if C.get("mano"):          # "Falcon tenía el ancho de espada": la carta que quedó en la mano, cuando la mano ya terminó
            m(rf"\b({quienes}) tenía el ({'|'.join(CARTA)})\b", lambda z: (CARTA[z[2]] in C["cartas"][C["silla"][s.quien(z[1], P)]] and (C["termino"] or (C["mesa"] and CARTA[z[2]] in [c for _, c in C["mesa"]]))) or F("no tenía esa carta, o todavía no se sabe"))
            m(rf"\b({quienes}) tenía el de (basto|espada)\b", lambda z: dict(basto="1b", espada="1e")[z[2]] in C["cartas"][C["silla"][s.quien(z[1], P)]] or F("no tenía ese ancho"))
        # cartas: tienen que estar recién tiradas (o en la mesa)
        for nom, c in CARTA.items():
            if nom in t:
                if C.get("mano"):
                    if not C["mesa"] or c != C["mesa"][-1][1]: F(f"nombra el {nom} y no es la carta que se acaba de tirar", C["mesa"][-1:])
                    else:
                        q = C["real"][C["mesa"][-1][0]]; z = re.search(rf"{nom} de ({quienes})\b", t)
                        if z and s.quien(z[1], P) != q: F(f"ese {nom} es de {q}")
                        n = 1 + sum(1 for a in C["antes"] if (q, c) in a["cartas_jugadas"])
                        if "otra vez" in t: m(r"y? ?otra vez", lambda z: n >= 2 or F(f"dice otra vez el {nom} y es la primera"))
                        C["ultima"] = (nom, n)
                ok.append(nom); t = t.replace(nom, " | ")
        m(r"\btercera vez\b", lambda z: C.get("ultima", ("", 0))[1] == 3 or F("no es la tercera vez", C.get("ultima"))); m(r"\bsegunda vez\b", lambda z: C.get("ultima", ("", 0))[1] == 2 or F("no es la segunda vez"))
        if C.get("mano"):
            m(rf"\b(?:{quienes})(?:, (?:el|la) [a-záéíóú]+,)? contra (?:{quienes})(?:, (?:el|la) [a-záéíóú]+)?", lambda z: None)
            uno = lambda M_: M_["tantos"] and abs(M_["tt"]["claude"] - M_["tt"]["gpt"]) == 1
            m(r"\botra vez por uno\b", lambda z: (uno(C) and any(a["pj"] == P and uno(a) for a in C["antes"])) or F("«otra vez por uno» no es cierto: entre estos dos no había pasado"))
            m(r"\bpor uno\b", lambda z: uno(C) or F("no fue por uno", tt))
            m(rf"\botra vez ({quienes}) con el (vale cuatro|retruco)", lambda z: any((s.quien(z[1], P), z[2]) in a["cantos"] for a in C["antes"]) or F("no es otra vez: no se lo vio cantar eso antes"))
            m(rf"\bvolvemos con ({quienes})", lambda z: any(s.quien(z[1], P) in a["pj"] for a in C["antes"]) or F("vuelve con alguien que no salió"))
            m(rf"\b{NUM} manos después|\bpasaron {NUM} manos|\b{NUM} manos después", lambda z: n_([x for x in z.groups() if x][0]) == C["salto"] or F("dice mal cuántas manos pasaron", C["salto"]))
            m(r"\bmano siguiente\b", lambda z: C["salto"] == 0 or F("no es la mano siguiente", C["salto"])); m(rf"\b({'|'.join(ORDINAL)}) mano\b", lambda z: ORDINAL.index(z[1]) + 1 == C["n"] or F("no es esa mano", C["n"]))
            m(rf"\bmano {NUM}\b", lambda z: n_(z[1]) == C["n"] or F("no es esa mano", C["n"]))
            m(rf"\b(dos|tres|cuatro|cinco|seis|siete|ocho|nueve) para ({quienes})", lambda z: pts[C["silla"][s.quien(z[2], P)]] - C["ini"][C["silla"][s.quien(z[2], P)]] == n_(z[1]) or F("no sumó eso", pts, C["ini"]))
            m(rf"\b({quienes}) ganó el envido\b", lambda z: C["tantos"] and C["env_gana"] == C["silla"][s.quien(z[1], P)] or F("el envido no lo ganó ese", tt)); m(rf"\ba ({quienes}) le alcanza con el envido", lambda z: s.quien(z[1], P) in {C["real"][k] for k, v in C["final"].items() if v >= 30} or F("no gana con el envido"))
            m(rf"\bpara ({quienes}), dos partidos y dos derrotas", lambda z: (lambda k: len(C["hist"][k]) == 2 and all(x["gana"] != k for x in C["hist"][k]))(s.quien(z[1], P)) or F("no perdió los dos"))
            m(rf"\brecién van {NUM} manos", lambda z: n_(z[1]) == C["n"] or F("no van esas manos", C["n"])); m(r"\b(?:muchas )?manos\b", lambda z: C["salto"] > 0 or F("no pasaron manos"))
            m(rf"\b(el )?vale cuatro\b", lambda z: C["nivel_dicho"] == 4 or F("nadie cantó vale cuatro todavía"))
            m(rf"\b{NUM} a {NUM}\b(?: (?:arriba|gana) ({quienes}))?", lambda z: (sorted((n_(z[1]), n_(z[2]))) == par or F("el anotador no dice eso", pts), z[3] and (pts[C["silla"][s.quien(z[3], P)]] == par[1] or F("el que va arriba es el otro"))))
            m(rf"\b(?:los )?{NUM} iguales\b", lambda z: par == [n_(z[1])] * 2 or F("el anotador no está igualado en eso", pts))
            m(rf"\b{NUM} contra {NUM}\b", lambda z: F("dos números sueltos suenan al marcador: aclarar que son del envido"))
            m(rf"\b{NUM} de envido contra {NUM}\b", lambda z: (sorted((n_(z[1]), n_(z[2]))) == sorted(tt.values()) and C["tantos"]) or F("los tantos no son esos", tt))
            m(rf"\b{NUM} puntos\b", lambda z: n_(z[1]) == C["suma"] or F("no sumó eso en la mano", C["suma"]))
            m(rf"\b({quienes})(?:, (?:el|la) [a-záéíóú]+,)? (?:tiene|tenía) {NUM}\b|\b{NUM} (?:tiene|tenía) ({quienes})", lambda z: tt[C["silla"][s.quien(z[1] or z[4], P)]] == n_(z[2] or z[3]) or F("no tiene ese tanto", tt))
            m(rf"\b({quienes})(?:, (?:el|la) [a-záéíóú]+,?)?(?: ya)?(?: remó hasta| está en|,)? {NUM}\b", lambda z: pts[C["silla"][s.quien(z[1], P)]] == n_(z[2]) or F(f"{z[1]} no tiene esos puntos", pts))
            m(rf"\b({quienes}),?(?: está)? a uno\b", lambda z: pts[C["silla"][s.quien(z[1], P)]] == 29 or F("no está a uno", pts)); m(r"\ble falta un punto\b", lambda z: par[1] == 29 or F("a nadie le falta un punto"))
            m(rf"\bni con {NUM}\b", lambda z: n_(z[1]) in tt.values() and C["tantos"] or F("ese tanto no está", tt))
            gana = max(pts, key=pts.get) if par[1] >= 30 else None
            gg = C["gana_mano"]; llega = {C["real"][k] for k, v in C["final"].items() if v >= 30}
            m(rf"\b(?:lo |y lo |se lo lleva |ganó |gana |lo ganó )({quienes})\b", lambda z: s.quien(z[1], P) in llega or F("ese no gana el partido en esta mano", C["final"])); m(rf"\bperdió ({quienes})\b", lambda z: (llega and s.quien(z[1], P) not in llega) or F("ese no perdió"))
            m(r"\bse terminó\b", lambda z: llega or F("no terminó el partido"))
            m(r"\ble ganó el tanto\b", lambda z: C["tantos"] or F("todavía no se cantaron los tantos")); m(r"\bse fue al mazo\b", lambda z: C["mazo"] or F("nadie se fue al mazo"))
            m(rf"(?:lo )?dio vuelta(?: ({quienes}))?|pasa al frente", lambda z: (sorted(C["ini"].values())[0] == C["ini"][max(pts, key=pts.get)] and par[0] != par[1]) or F("no lo dio vuelta: ya iba arriba", C["ini"], pts))
            m(r"gana el que es mano|tenían lo mismo", lambda z: tt["claude"] == tt["gpt"] or F("los tantos no eran iguales", tt))
            m(rf"\bempataron en {NUM}\b", lambda z: list(tt.values()) == [n_(z[1])] * 2 or F("no empataron en eso", tt)); m(r"\bparda la primera\b", lambda z: C["parda1"] or F("la primera no fue parda"))
            m(r"\bparda la segunda\b", lambda z: C["bazas"].get(2) == "parda" or F("la segunda no fue parda", C["bazas"])); m(r"\blas tres pardas\b", lambda z: [C["bazas"].get(i) for i in (1, 2, 3)] == ["parda"] * 3 or F("no fueron las tres pardas", C["bazas"]))
            m(rf"\bgana (?:la mano )?el que es mano: ({quienes})", lambda z: ([C["bazas"].get(i) for i in (1, 2, 3)] == ["parda"] * 3 and C["silla"][s.quien(z[1], P)] == C["es_mano"]) or F("la mano no se gana por eso", C["bazas"], C["es_mano"]))
            m(r"\bgana la mano el que hizo la primera\b", lambda z: (C["bazas"].get(1) not in (None, "parda") and "parda" in (C["bazas"].get(2), C["bazas"].get(3))) or F("no se gana por la primera", C["bazas"]))
            m(r"\bpasó una mano\b", lambda z: C["salto"] == 1 or F("no pasó una mano sola", C["salto"])); m(r"\bno existe un tanto más alto\b", lambda z: max(tt.values()) == 33 or F("hay tantos más altos", tt))
            m(rf"\b(?:y )?se va ({quienes}),? que venía invicto", lambda z: (lambda k: llega and k not in llega and all(x["gana"] == k for x in C["hist"][k][:-1]) and len(C["hist"][k]) > 1)(s.quien(z[1], P)) or F("no venía invicto o no se va"))
            m(rf"\b({quienes}) canta con {NUM}\b|\bcon {NUM}(?= +$)", lambda z: (tt[C["silla"][s.quien(z[1], P)]] == n_(z[2]) if z[1] else n_(z[3]) in tt.values()) or F("no canta con ese tanto", tt))
            m(rf"\b({quienes}) estaba obligado\b", lambda z: max(C["ini"].values()) == 29 and C["ini"][C["silla"][s.quien(z[1], P)]] < 29 or F("no estaba obligado", C["ini"])); m(r"\bahora define la mano\b", lambda z: (min(C["ini"].values()) == 28 and max(C["ini"].values()) == 29 and C["tantos"]) or F("la mano no define", C["ini"]))
            m(r"\bla falta vale uno solo\b", lambda z: par[1] == 29 or F("la falta no vale uno", pts)); m(r"\bpor una pluma\b", lambda z: uno(C) or F("no fue por uno", tt)); m(r"^ si dice que no,? pierde\b(?! igual)", lambda z: par[1] == 29 or F("no estaba obligado", pts))
            m(rf"\b({quienes}),? a un punto\b", lambda z: pts[C["silla"][s.quien(z[1], P)]] == 29 or F("no está a un punto", pts))
            m(rf"\bsi dice que no,? pierde igual", lambda z: par[1] == 29 or F("no estaba obligado", pts))
            m(r"\bel primero en semifinales\b", lambda z: (C["fecha"] == 4 and llega and C["cerrados"] == 0) or F("no es el primero en llegar", C["cerrados"])); m(r"^ a semifinales|\ba semifinales\b", lambda z: (C["fecha"] == 4 and llega) or F("nadie pasó a semifinales"))
            m(rf"\bcon {NUM} de envido\b", lambda z: (C["canta_env"] and tt[C["canta_env"]] == n_(z[1])) or F("el que cantó no tenía ese envido", tt)); m(rf"\bde envido ganaba ({quienes})", lambda z: C["env_gana"] == C["silla"][s.quien(z[1], P)] or F("de envido no ganaba ese", tt))
            m(rf"\b({quienes}) es el campeón\b", lambda z: (C["fecha"] == 6 and s.quien(z[1], P) in llega) or F("ese no es el campeón")); m(rf"\b({quienes}) está en la final\b", lambda z: (C["fecha"] == 5 and s.quien(z[1], P) in llega) or F("ese no está en la final")); m(r"^ a la final\b", lambda z: (C["fecha"] == 5 and llega) or F("nadie pasó a la final")); m(r"\ba un punto de la final\b", lambda z: (C["fecha"] == 5 and max(pts.values()) == 29) or F("no está a un punto de la final", pts))
            m(rf"\b(?:por un solo tanto)\b", lambda z: uno(C) or F("no fue por uno", tt)); m(r"\b(?:queda una sola|última) mesa\b", lambda z: C["siguen"] == 1 or F("siguen jugando más mesas", C["siguen"]))
            m(rf"\bla falta vale {NUM}\b", lambda z: n_(z[1]) == 30 - par[1] or F("la falta no vale eso", pts))
            m(r"\btres partidos,? tres victorias\b|\bganó los tres partidos\b|\btres de tres\b", lambda z: any(k in llega and len(C["hist"][k]) == 3 and all(x["gana"] == k for x in C["hist"][k]) for k in P) or F("no ganó los tres"))
            m(r"\bun (tres|dos)\b", lambda z: any(int(c[:-1]) == n_(z[1]) for k in C["real"] for c in C["cartas"][k]) or F("nadie tiene esa carta"))
            m(rf"dos partidos, dos derrotas", lambda z: any(all(k in x["pj"] and x["gana"] != k for x in C["hist"][k]) and len(C["hist"][k]) == 2 for k in P) or F("ninguno de los dos perdió dos veces"))
            m(r"al mejor de la primera fecha", lambda z: C["mejor1"] in P and C["mejor1"] not in llega or F("ese no era el mejor de la primera", C["mejor1"]))
            m(r"queda una sola mesa", lambda z: C["siguen"] == 1 or F("siguen jugando más mesas", C["siguen"])); m(rf"quedan {NUM} mesas", lambda z: C["siguen"] == n_(z[1]) or F("no quedan esas mesas", C["siguen"]))
        else:
            H = C["marca"]          # {ia: puntos en el partido de esta fecha} con el tablero en ese instante
            m(rf"\b({quienes}) le lleva {NUM} (?:al?|a la) ([a-záéíóú ]+)", lambda z: (lambda a, b: a and b and H[a] - H[b] == n_(z[2]) and C["rival"][a] == b or F("no le lleva eso", a, b))(s.quien(z[1], P), s.quien({"vecino": "el vecino"}.get(z[3].strip(), z[3].strip()), P) or s.quien("la " + z[3].strip(), P)))
            m(rf"\b({quienes}) le saca ventaja a ({quienes})", lambda z: (lambda a, b: H[a] > H[b] and C["rival"][a] == b or F("no va arriba de ese", H))(s.quien(z[1], P), s.quien(z[2], P)))
            m(rf"\b(?:las dos|los dos) van {NUM} a {NUM}", lambda z: F("comprobar a mano no alcanza"))
            nombres = lambda x: [k for k in NOMBRE if re.search(rf"\b(?:{NOMBRE[k]})\b", x)]
            m(r"[a-záéíóú ,]+ últimos en sus grupos", lambda z: all(any(T_[-1][0] == k for T_ in C["tabla"].values()) for k in nombres(z[0])) or F("no están últimos"))
            m(r"[a-záéíóú ,]+ ya están en cuartos", lambda z: all(C["destino"][k] == "pasó" for k in nombres(z[0])) or F("no están clasificados", {k: C["destino"][k] for k in nombres(z[0])}))
            m(r"[a-záéíóú ,]+, afuera", lambda z: all(C["destino"][k] == "afuera" for k in nombres(z[0])) or F("todavía pueden pasar"))
            if C.get("destino"):
                fuera = {k for k, v in C["destino"].items() if v == "afuera"}; paso = {k for k, v in C["destino"].items() if v == "pasó"}; C.setdefault("dicho", set()); C["dicho"] |= set(sum((nombres(x) for x in ok if "cuartos" in x or "afuera" in x), []))
            m(r"en el grupo ([a-d])|en \|", lambda z: None)
            if g and re.search(rf"los cuatro tienen {NUM} puntos", t): m(rf"los cuatro tienen {NUM} puntos", lambda z: all(p == n_(z[1]) for _, p, _ in C["tabla"][g[1].upper()]) or F("no tienen todos lo mismo"))
            m(rf"\bquedan {NUM} lugares\b", lambda z: n_(z[1]) == 8 - sum(v == "pasó" for v in C["destino"].values()) or F("no quedan esos lugares"))
            T3 = {k: (p, d) for L in C["tabla"].values() for k, p, d in L}; ganado = lambda a, b, fe: any({x["uno"], x["dos"]} == {a, b} and x["fecha"] == fe and C["R"].get(x["id"], (0,))[0] == a for x in C["M"]["partidos"])
            m(rf"[a-záéíóú ,]+ terminan con {NUM} puntos", lambda z: all(T3[k][0] == n_(z[1]) for k in nombres(z[0])) and C["hasta"] == 3 or F("no terminan con eso"))
            m(rf"\b({quienes}) tiene la peor diferencia", lambda z: T3[s.quien(z[1], P)][1] < min(T3[k][1] for k in nombres(r.lower()) if k != s.quien(z[1], P)) or F("no es la peor diferencia"))
            m(rf"\b({quienes}) y ({quienes}) empatan hasta en la diferencia", lambda z: T3[s.quien(z[1], P)] == T3[s.quien(z[2], P)] or F("no empatan"))
            m(rf"\bpasa ({quienes}),? que le ganó a ({quienes}) en la (primera|segunda) fecha", lambda z: (C["destino"][s.quien(z[1], P)] == "pasó" and ganado(s.quien(z[1], P), s.quien(z[2], P), dict(primera=1, segunda=2)[z[3]])) or F("ese desempate no es así"))
            if C["hasta"] == 3 and C["fecha"] < 4:
                gr = {g_: [k for k, _, _ in L] for g_, L in C["tabla"].items()}; CR = [{gr[a][0], gr[b][1]} for a, b in ("AB", "BA", "CD", "DC")]          # 1A-2B, 1B-2A, 1C-2D, 1D-2C
                m(rf"\b({quienes}) contra ({quienes})\b", lambda z: {s.quien(z[1], P), s.quien(z[2], P)} in CR or F("ese cruce de cuartos no es", CR))
            if C.get("cruces"):
                m(rf"\b({quienes}) contra ({quienes})\b", lambda z: {s.quien(z[1], P), s.quien(z[2], P)} in [set(c) for c in C["cruces"]] or F("ese cruce no es el que sale de las tablas", C["cruces"]))
                m(rf"\b({quienes}):? está a un punto", lambda z: H.get(s.quien(z[1], P)) == 29 or F("no está a un punto", H)); m(r"\bcuartos de final\b", lambda z: C["fecha"] == 4 or F("no son los cuartos")); m(r"\blas semifinales\b", lambda z: C["fecha"] in (4, 5) or F("no son las semifinales")); m(r"\bla final\b", lambda z: True)
            m(r"\b([a-z]+) (?:contra|se la juega con(?:tra)?) ([a-z]+)", lambda z: any({x["uno"], x["dos"]} == {s.quien(z[1], P), s.quien(z[2], P)} and x["fecha"] == C["hasta"] + 1 for x in C["M"]["partidos"]) or F("ese cruce no es el de la fecha que viene"))
            m(r"\bse salva\b", lambda z: (nombres(r.lower()) and C["destino"][nombres(r.lower())[0]] == "puede") or F("ya no se puede salvar"))
            m(rf"\bquedan {NUM}(?= +$)", lambda z: C["fecha"] > 3 and n_(z[1]) == 2 * len({x["id"] for x in C["M"]["partidos"] if x["fecha"] == C["fecha"]}) or F("no quedan esos jugadores")); m(rf"\bganó los {NUM} partidos que jugó\b", lambda z: (lambda w: all(x["uno"] != w and x["dos"] != w or C["R"].get(x["id"], (0,))[0] == w for x in C["M"]["partidos"]) and n_(z[1]) == sum(w in (x["uno"], x["dos"]) and x["id"] in C["R"] for x in C["M"]["partidos"]))(C["R"].get("f6_F1", (0,))[0]) or F("no ganó esos partidos")); m(rf"\b{NUM} focos\b", lambda z: C["sede"] == "estadio" and n_(z[1]) == 2 or F("en esta sede no hay esos focos"))
            m(rf"\b{NUM} mesas\b", lambda z: n_(z[1]) == len({x["id"] for x in C["M"]["partidos"] if x["fecha"] == C["fecha"]}) or F("no son esas mesas"))
            m(rf"\b{NUM} (?:vienen|personajes|jugadores)\b", lambda z: n_(z[1]) == 16 or F("son dieciséis")); m(rf"\b{NUM} ya perdieron una vez\b", lambda z: n_(z[1]) == 8 or F("son ocho los que perdieron"))
            m(r"\b(primera|segunda|tercera|última) fecha\b", lambda z: (dict(primera=1, segunda=2, tercera=3, última=3)[z[1]] in (C["fecha"], C["fecha"] + 1)) or F("esa no es la fecha"))
        t = t.replace("siete bravo", " | ")
        resto = re.findall(rf"\b{NUM}\b", re.sub(r"\b(?:una|un)\b", " ", t))
        if resto: F("dice un número que no se puede comprobar en pantalla", resto)
        if re.search(r"otra vez|de nuevo|siempre|nunca|récord|primer[ao]?\b|último|única", t): s.leer.append((f, "afirma algo que el árbitro no sabe comprobar"))
        elif not ok or len(re.findall(r"[a-záéíóúñ]{4,}", t)) > 2: s.leer.append((f, "leer"))


# ------------------------------------------------------------------ todo junto
def controlar(ep, G=None):
    os.environ["EPISODIO"] = ep; import clip; clip.EP = ep; G = G or importlib.import_module(ep); sys.modules[ep] = G; M = json.load(open(f"{AQUI}/mundial.json")); MAL, LEER = [], []
    # todos los partidos jugados, enteros: cartas, turnos, puntos y anotador de punta a punta
    R, JUG = {}, {}
    for x in M["partidos"]:
        f = f"{AQUI}/partidos/{x['id']}.json"
        if not os.path.exists(f) or x["fecha"] > G.FECHA: continue          # los partidos que vienen después se controlan con su propio guion
        P = json.load(open(f)); pts = {"claude": 0, "gpt": 0}; prev = None
        for m in P["manos"]:
            evs = [(e["quien"], e["tipo"], e.get("carta") or e.get("canto") or (e.get("cartas") if e["tipo"] == "muestra" else None) or (e.get("gana") if e["tipo"] == "baza" else e if e["tipo"] == "puntos" else None), None) for _, e in clip.convertir(m)]
            mano = clip.SILLA[m["mano"]]; F = lambda t, *a, w=f"{x['id']} mano {m['n']}": MAL.append((w, "partido guardado: " + t, *a))
            if mano == prev: F("el mano no se alternó")
            if max(pts.values()) >= 30: F("se siguió jugando después de 30")
            prev = mano; A = Mano({"claude": m["cartas"]["claude"], "gpt": m["cartas"]["deepseek"]}, mano, pts, evs, F, False); pts = A.pts
            if {EQ[k]: v for k, v in pts.items()} != m["marcador"]: F("el marcador guardado no da", pts, m["marcador"])
        if max(pts.values()) < 30: MAL.append((x["id"], "el partido no llegó a 30"))
        if x["fecha"] <= G.FECHA: R[x["id"]] = (pts["claude"], pts["gpt"])
        JUG[x["id"]] = P
    # el guion, en el orden en que se ve
    sede = SEDES.get(getattr(G, "SEDE", None)); textos, antes, visto, cerrados = [], [], {}, set(); rel = lambda donde: Relato(lambda t, *a: MAL.append((donde, t, *a)), LEER)
    for f in sorted(glob.glob(f"{AQUI}/guion_ep*.py")):          # dos episodios con el mismo nombre de mano se pisan las voces (pasó con D2_30)
        otro = os.path.basename(f)[:-3]
        if otro != ep: [MAL.append((c, "ese nombre de mano ya es de " + otro)) for c in G.CLIPS if re.search(rf'^\s*"{re.escape(c)}":', open(f).read(), re.M)]
    largo = lambda i: len(JUG[i]["manos"]); fecha = [x["id"] for x in M["partidos"] if x["fecha"] == G.FECHA]
    import clasificados; fase = [x for x in M["partidos"] if x["fecha"] == G.FECHA]; R0 = {k: v for k, v in R.items() if not any(x["id"] == k for x in fase)}          # quién puede estar: 31/12, "Claude no pasó a cuartos y vos pusiste a Claude"
    [MAL.append(("partidos de la fase", f)) for f in clasificados.fallas(G.FECHA, [(x["uno"], x["dos"]) for x in fase], M, R0)]
    import portada; MAL += [("portada", *f) for f in portada.fallas(G, M)]          # 31/12: "Ocho partidos" en la portada de la final
    if getattr(G, "MESAS", None): [MAL.append(("mesas del guion", f)) for f in clasificados.fallas(G.FECHA, G.MESAS, M, R0)]
    vivos = {k for p in clasificados.cruces(G.FECHA, M, R0) or [] for k in p}
    for c, D in G.CLIPS.items():
        x = next((x for x in M["partidos"] if x["id"] == D["p"]), None)
        if not x or x["fecha"] != G.FECHA: MAL.append((c, "ese partido no es de esta fase", D["p"]))
        elif {x["uno"], x["dos"]} - vivos: MAL.append((c, "se sienta alguien que no está clasificado", sorted({x["uno"], x["dos"]} - vivos)))
    if G.FECHA > 3:          # en las llaves, nombrar a un eliminado solo si la frase dice que está eliminado
        for d, r in [(tp, r) for tp, _, e in G.ORDEN if tp != "mano" for r in e.get("relato", [])] + [(c, r) for c, D in G.CLIPS.items() for r in list(D.get("relato", {}).values()) + list(D.get("dice", {}).values())]:
            for k in NOMBRE:
                if k not in vivos and re.search(rf"\b(?:{NOMBRE[k]}|{APODO[k]})\b", r.lower()) and not re.search(r"eliminad|quedó afuera|quedaron afuera|desde la platea", r.lower()): MAL.append((d, f"nombra a {k}, que no está clasificado para esta fase", r))
    T1 = tabla(M, R, 1); mejor1 = max((z for L in T1.values() for z in L), key=lambda z: z[2])[0]; reloj = 0
    for tp, cl, e in G.ORDEN:
        if tp != "mano":
            hasta = min(3, e.get("hasta", G.FECHA if tp in ("tablas", "cruces") else G.FECHA - 1)); av = e.get("avance", (0, reloj))[1]; marca, rival = {}, {}
            for i in fecha:
                x = next(y for y in M["partidos"] if y["id"] == i); z = JUG[i]["manos"][min(av, largo(i)) - 1]["marcador"] if av else dict(A=0, B=0); marca[x["uno"]], marca[x["dos"]] = z["A"], z["B"]; rival[x["uno"]], rival[x["dos"]] = x["dos"], x["uno"]
            if av < reloj and tp == "tablero": MAL.append((tp, "el tablero va para atrás", av, reloj))
            C = dict(sede=getattr(G, "SEDE", None), marca=marca, rival=rival, tabla=tabla(M, R, hasta), M=M, R={i: (x_["uno"] if a > b else x_["dos"],) for i, (a, b) in R.items() for x_ in M["partidos"] if x_["id"] == i}, hasta=hasta, fecha=G.FECHA, destino=destino(M, R, hasta) if hasta > 1 and tp in ("tablas", "cruces") and G.FECHA < 4 else {k: "puede" for k in NOMBRE}, cruces=clasificados.cruces(e.get("fase", G.FECHA) if tp == "cruces" else G.FECHA, M, R) if G.FECHA > 3 else None)
            for r in e.get("relato", []): textos.append(("relator", r)); rel(f"{tp} {cl if tp == 'plano' else ''}").frase(r, C)
            continue
        D, P, m, ini = clip._mano(cl); g = clip.lineas("m_" + cl); cv = clip.crudo("m_" + cl)["manos"][0]; ev = cv["eventos"]; real = {"claude": P["uno"], "gpt": P["dos"]}; silla = {v: k for k, v in real.items()}; F = lambda t, *a, w=cl: MAL.append((w, t, *a)); i0 = {"claude": ini["A"], "gpt": ini["B"]}
        if cv["cartas"] != {"claude": m["cartas"]["claude"], "gpt": m["cartas"]["deepseek"]}: F("las cartas del video no son las del partido")
        dice = [g.X[(1, i)][1] for i in range(len(ev))]
        evs = [(x["quien"], x["tipo"], x.get("carta") or x.get("canto") or (x.get("cartas") if x["tipo"] == "muestra" else None) or (x.get("gana") if x["tipo"] == "baza" else x if x["tipo"] == "puntos" else None), dice[i] or ("Son buenas." if x["tipo"] == "son_buenas" else None)) for i, x in enumerate(ev)]
        A = Mano(cv["cartas"], cv["mano"], i0, evs, F, True); fin = A.pts
        if {EQ[k]: v for k, v in fin.items()} != m["marcador"]: F("la mano no termina en el marcador del partido", fin, m["marcador"])
        salto = D["mano"] - visto.get(D["p"], 0) - 1; reloj = max(reloj, D["mano"]); siguen = sum(largo(i) >= D["mano"] for i in fecha)
        hist = {k: [dict(pj=(x["uno"], x["dos"]), gana=x["uno"] if R[x["id"]][0] > R[x["id"]][1] else x["dos"]) for x in M["partidos"] if x["id"] in R and k in (x["uno"], x["dos"])] for k in real.values()}
        base = dict(fecha=G.FECHA, cerrados=len(cerrados), es_mano=cv["mano"], parda1=any(e["tipo"] == "baza" and e.get("gana") == "parda" and e.get("n", 1) == 1 for e in ev), mano=True, cartas=cv["cartas"], n=D["mano"], pj=list(real.values()), real=real, silla=silla, grupo=D["p"].split("_")[1][0], ini=i0, final=fin, tt=A.t, salto=salto, antes=antes, hist=hist, mejor1=mejor1, siguen=siguen, gana_mano=None, env_gana=max(A.t, key=lambda k: (A.t[k], k == cv["mano"])))
        if any(e["tipo"] == "baza" and e.get("gana") == "parda" for e in ev) and not any(re.search(r"\bparda|empat", t.lower()) for t in g.RELATO.values()): F("hubo parda y nadie lo dice: no se entiende quién gana la mano")
        r = g.RELATO.get((1, -1), "")
        if D["p"] in visto:
            if salto < 0: F("vuelve para atrás en el partido")
            nn = {n_(z) for z in re.findall(rf"\b{NUM}\b", r.lower())}
            if salto and not (re.search(r"\bmanos?\b", r.lower()) and nn >= set(i0.values())): F(f"se saltean {salto} manos y el relator no avisa que pasaron y cómo van", r, i0)
        elif D["mano"] > 1 and not re.search(r"\bmanos?\b", r.lower()): F("primera vez que se ve este partido y no dice en qué mano van", r)
        elif max(i0.values()) and not {n_(z) for z in re.findall(rf"\b{NUM}\b", r.lower())} >= set(i0.values()) and D["mano"] > 2: F("presenta un partido empezado y no dice cómo van", r, i0)
        visto[D["p"]] = D["mano"]; cerrados |= {D["p"]} if max(fin.values()) >= 30 else set(); niv = 1; cantos = set()
        for i in range(-1, len(ev)):
            if i >= 0:
                if ev[i]["tipo"] == "canto": niv = {"TRUCO": 2, "QUIERO RETRUCO": 3, "QUIERO VALE CUATRO": 4}.get(ev[i]["canto"], niv); cantos.add((real[ev[i]["quien"]], (cantos_dichos(dice[i] or "") or [""])[0]))
                if dice[i]: textos.append((real[ev[i]["quien"]], dice[i]))
            r = g.RELATO.get((1, i))
            if not r: continue
            textos.append(("relator", r)); suma = max(A.linea[i][k] - i0[k] for k in i0) if i >= 0 else 0
            C = dict(base, termino=i >= 0 and all(x["tipo"] in ("puntos", "muestra") for x in ev[i + 1:]), bazas={x["n"]: x["gana"] for x in ev[:i + 1] if x["tipo"] == "baza"}, pts=A.linea[i] if i >= 0 else i0, mesa=A.mesa_en[i] if i >= 0 else [], tantos=i >= 0 and A.tantos_en[i] >= 2, canta_env=next((x["quien"] for x in reversed(ev[:i + 1]) if x["tipo"] == "canto" and "ENVIDO" in x["canto"]), None), suma=suma, nivel_dicho=niv, mazo=any(x["tipo"] == "mazo" for x in ev[:i + 1]))
            if i < 0 or not A.tantos_en[i]:          # un tanto que nadie cantó: el relator lo puede contar solo si el que mira ve las cartas
                C["tantos"] = False
            rel(cl).frase(r, C)
        if max(fin.values()) >= 30:          # el que termina, termina con el nombre del ganador y el marcador
            w = real[max(fin, key=fin.get)]; tx = " ".join(v for (_, i), v in g.RELATO.items() if i > 0).lower(); nn = {n_(z) for z in re.findall(rf"\b{NUM}\b", tx)}
            if not re.search(rf"(?:ganó|gana|se lo lleva|volteó|perdió) (?:la tía )?(?:{NOMBRE[w]}|{APODO[w]})|(?:{NOMBRE[w]}) volteó|perdió (?:{NOMBRE[real[min(fin, key=fin.get)]]})", tx): F("termina el partido y el relator no dice quién ganó", tx)
            if not nn >= set(fin.values()): F("termina el partido y no dice cómo quedó", tx, fin)
        antes = antes + [dict(pj=list(real.values()), tt=A.t, tantos=A.tantos_en[-1] >= 2, cartas_jugadas={(real[a], c) for a, c in A.mesa_en[-1]}, cantos=cantos)]
    # 6. sede, bebidas, repeticiones, marca del canal
    for q, tx in textos:
        if re.search(BEBIDAS, tx.lower()): MAL.append((q, "nombra una bebida que no está en la mesa", tx))
        prox = any(v["nombre"] in tx.lower() for k, v in SEDES.items() if k != getattr(G, "SEDE", None))          # anuncia la sede que viene
        if sede and not prox and (z := re.search(sede["no"], tx.lower())): MAL.append((q, f"en esta sede no hay «{z[0]}»", tx))
        if len(tx) > 46 and q != "relator": MAL.append((q, "línea demasiado larga", tx))
    if sede and not any(sede["nombre"] in tx.lower() for q, tx in textos): MAL.append(("sede", "nadie presenta la sede"))
    if G.FECHA > 1 and not getattr(G, "SEDE", None): MAL.append(("sede", "el guion no dice en qué sede se juega"))
    corto = re.compile(r"^(¡?envido[.!]|¡?quiero[.!]|no quiero\.|¡?truco!?|son buenas\.|tengo |.*son mejores\.|falta envido\.|¡falta envido!|quiero, papá\.|quiero retruco\.|¡quiero retruco!|al mazo\.)", re.I); rep = {}
    for q, tx in textos: rep[(q, tx)] = rep.get((q, tx), 0) + 1
    for (q, tx), n in rep.items():
        if n > 1 and not corto.match(tx): MAL.append((q, "frase repetida en el episodio", tx))
    if G.FECHA > 1 and sum("suscrib" in tx.lower() for q, tx in textos if q == "relator") != 2: MAL.append(("suscripción", "tienen que ser dos recordatorios"))
    return MAL, LEER, R, M


def leidas(ep): f = f"{AQUI}/lectura_{ep}.json"; return json.load(open(f)) if os.path.exists(f) else []


def exigir(ep=None):
    """El bloqueo. Lo llaman el PDF, las voces y el render."""
    ep = pide = ep or os.environ["EPISODIO"]; ep = getattr(importlib.import_module(ep), "PRUEBA", ep)          # una prueba corta usa las manos de su episodio: se controla el episodio
    if ep in VIEJOS: return
    MAL, LEER, _, _ = controlar(ep); ya = set(leidas(ep)); sin = [f for f, _ in LEER if f not in ya]
    for otro in ("controlar.py", "controlar_puntajes.py"):          # las otras dos cuentas, escritas aparte: tienen que dar lo mismo
        c = subprocess.run([sys.executable, f"{AQUI}/{otro}"], env={**os.environ, "EPISODIO": ep}, capture_output=True, text=True)
        if c.returncode: MAL.append((otro, (c.stdout + c.stderr)[-1500:]))
    os.environ["EPISODIO"] = pide; sys.modules["clip"].EP = pide          # controlar() lo cambia, y los que se largan después (las partes del armado) armaban el episodio entero en vez de la prueba
    if MAL or sin: [print("  FALLA", *x) for x in MAL]; [print("  SIN LEER", f) for f in sin]; raise SystemExit(f"ÁRBITRO: {ep} no pasa ({len(MAL)} fallas, {len(sin)} frases sin leer). No se arma nada.")
    print(f"ÁRBITRO: {ep} aprobado, 0 fallas")


def probar():
    """Errores de verdad (los que se nos escaparon) y otros inventados. Cada uno tiene que saltar con su motivo."""
    import copy, types
    def con(ep, f):
        G0 = importlib.import_module(ep); G = types.ModuleType(ep); [setattr(G, k, copy.deepcopy(v) if k in ("CLIPS", "ORDEN") else v) for k, v in vars(G0).items() if not k.startswith("__")]; f(G); r = controlar(ep, G)[0]; sys.modules[ep] = G0; return r
    ep = "guion_ep2"; base = {repr(x) for x in controlar(ep)[0]}; OKS = []
    def caso(nom, busca, f, e=ep, b=None):
        r = [x for x in con(e, f) if repr(x) not in (base if b is None else b)]; hit = [x for x in r if re.search(busca, " ".join(map(str, x)))]; OKS.append(bool(hit)); print("AGARRA " if hit else "SE ESCAPA", nom, "->", hit[0][:3] if hit else r[:2])
    def D(cl, k, v, d="dice"): return lambda G: G.CLIPS[cl][d].__setitem__(k, v)
    caso("ep. 1, «veintiocho iguales» con 26 a 28", "igualado", lambda G: None, "guion_ep1", set())
    caso("guion 2, envido envido insinuado", "insinuado", D("B2_13", 2, "¿Envido dijiste? Acercá la silla."))
    def viejo(G): import clip; clip.DOBLE_JUNTO, clip.TRUCO_ANTES = False, True; G.CLIPS["D1_32"]["dice"] = {1: "Envido.", 2: "Quiero.", 2.1: "¡Y el truco también!", 2.2: "No quiero.", 3: "Tengo treinta.", 4: "Son buenas. Qué bronca.", 6: "Te lo dejo anotado."}
    caso("guion 2, truco entre el envido y los tantos", "entre el envido", viejo); import clip; clip.DOBLE_JUNTO, clip.TRUCO_ANTES = True, False
    caso("guion 2, «otra vez por uno» que no era", "otra vez por uno", D("B1_34", 4, "¡Por uno! ¡Otra vez por uno!", "relato"))
    caso("puntaje cambiado", "anotador no dice", D("A1_14", 13, "¡Pasa al frente! Catorce a once.", "relato")); caso("saltea manos sin avisar", "saltean", D("B2_26", -1, "Grok veintinueve, y le falta un punto.", "relato"))
    caso("cuenta mal las manos", "cuántas manos", D("D2_22", -1, "Pasaron veinte manos: dieciocho iguales.", "relato")); caso("tanto que no tiene", "tanto que no tiene", D("A1_30", 4, "Tengo veintiocho."))
    caso("carta que no salió", "no es la carta", D("A1_14", 11, "¡Ancho de basto!", "relato")); caso("apodo de otro", "apodo", D("A2_3", -1, "Grupo A. Falcon, el Vecino, contra Meta, la Chusma. Dos a cero gana Meta.", "relato"))
    caso("tantos que suenan a marcador", "suenan al marcador", D("B1_34", 4, "¡Veintinueve contra veintiocho! ¡Por uno!", "relato")); caso("no dice quién ganó", "no dice quién ganó", D("B1_34", 7, "Treinta a veintiocho. ¡Cómo se le escapó!", "relato"))
    caso("partido empezado sin decir la mano", "en qué mano van", D("A1_14", -1, "Claude contra Perplexity, el Preguntón. Nueve a once.", "relato"))
    caso("bebida", "bebida", D("D2_2", 11, "¡Quiero vale cuatro! Con fernet.")); caso("algo de otra sede", "en esta sede", D("D2_2", 1, "Envido. Qué linda plaza."))
    caso("clasificado que no lo está", "clasificados", lambda G: G.ORDEN[-1][2]["relato"].__setitem__(0, "Claude y Grok ya están en cuartos.")); caso("eliminado que puede pasar", "todavía pueden", lambda G: G.ORDEN[-1][2]["relato"].__setitem__(0, "Claude y Qwen, afuera."))
    caso("el que gana es el otro", "no gana el partido", D("A2_27", 11, "¡Ganó Meta! Treinta a veinticinco.", "relato")); caso("tercera vez que es la segunda", "tercera", D("D2_22", 11, "¡El ancho de basto! ¡Tercera vez!", "relato"))
    caso("dice quiero y era no quiero", "tiene que decir", D("C2_7", 3, "Quiero. Despegamos igual.")); caso("canta otra cosa", "se escucha otra cosa", D("C2_7", 7, "¡Quiero retruco! Cambio de rumbo."))
    e3 = "guion_ep3"; b3 = {repr(x) for x in con(e3, lambda G: None)}
    caso("parda sin avisar", "parda", lambda G: G.CLIPS["A1_9"]["relato"].pop(5), e3, b3); caso("falta mal valuada", "la falta no vale", D("C1_14", 5, "¡La falta vale veinte!", "relato"), e3, b3)
    caso("cruce equivocado", "cruce de cuartos", lambda G: G.ORDEN[-1][2]["relato"].__setitem__(0, "Los cuartos: Perplexity contra Falcon."), e3, b3); caso("dice que ganó los tres y no", "no ganó los tres", D("D2_31", 9, "¡Ganó Mistral! Treinta a veintisiete. ¡Tres de tres!", "relato"), e3, b3)
    caso("desempate inventado", "desempate", lambda G: G.ORDEN[-2][2]["relato"].__setitem__(1, "Pasa Falcon, que le ganó a Meta en la primera fecha."), e3, b3)
    if os.path.exists(f"{AQUI}/guion_ep4.py"):          # 31/12, el que no clasificó y el cruce inventado
        e4 = "guion_ep4"; b4 = {repr(x) for x in con(e4, lambda G: None)}
        caso("sienta a Claude en cuartos", "claude no está clasificado", lambda G: setattr(G, "MESAS", [("claude", "latam"), ("grok", "falcon"), ("copilot", "luzia"), ("gemini", "gpt")]), e4, b4)
        caso("mesa con el cruce cambiado", "no es un cruce", lambda G: setattr(G, "MESAS", [("perplexity", "falcon"), ("grok", "latam"), ("copilot", "luzia"), ("gemini", "gpt")]), e4, b4)
        caso("falta uno y otro va dos veces", "dos veces|falta", lambda G: setattr(G, "MESAS", [("perplexity", "latam"), ("grok", "falcon"), ("copilot", "luzia"), ("gemini", "copilot")]), e4, b4)
        caso("nombra a un eliminado en una mano", "no está clasificado", D("Q1_27", 7, "¡Ganó el Vecino! Treinta a veintiocho. ¡Lo espera Claude!", "relato"), e4, b4); caso("un personaje le habla a un eliminado", "no está clasificado", D("Q4_31", 4, "Son buenas. Te toca a vos, Meta."), e4, b4)
        caso("cruce de cuartos equivocado", "no es el que sale", lambda G: G.ORDEN[1][2]["relato"].__setitem__(0, "Perplexity contra Falcon."), e4, b4); caso("cruce de semis equivocado", "no es el que sale", lambda G: G.ORDEN[-1][2]["relato"].__setitem__(0, "Las semifinales: Latam GPT contra Grok, y Copilot contra Gemini."), e4, b4)
        caso("una mano de otra fase", "no es de esta fase", lambda G: G.CLIPS["Q1_7"].__setitem__("p", "f3_A1"), e4, b4); caso("tres pardas que no fueron", "no fueron las tres", D("Q2_28", 16, "¡Las tres pardas!", "relato"), e4, b4)
    if os.path.exists(f"{AQUI}/guion_ep5.py"):
        e5 = "guion_ep5"; b5 = {repr(x) for x in con(e5, lambda G: None)}
        caso("envido que no tenía", "no tenía ese envido", D("S2_7", 2, "¡Con ocho de envido! Mintió y le salió.", "relato"), e5, b5); caso("a la final el que perdió", "está en la final|no gana", D("S2_21", 12, "¡Ganó Grok! Treinta a catorce. ¡Gemini está en la final!", "relato"), e5, b5)
        caso("final equivocada", "no es el que sale", lambda G: G.ORDEN[-1][2]["relato"].__setitem__(0, "¡La final del Mundial! Latam GPT contra Grok."), e5, b5); caso("a un punto y no", "a un punto de la final", D("S1_25", 12, "Veintisiete a dieciocho. ¡A un punto de la final!", "relato"), e5, b5)
    if os.path.exists(f"{AQUI}/guion_ep6.py"):
        e6 = "guion_ep6"; b6 = {repr(x) for x in con(e6, lambda G: None)}
        caso("campeón equivocado", "no es el campeón|no gana", D("F1_26", 7, "¡Ganó Grok! Treinta a veintidós. ¡Copilot es el campeón del Mundial de Truco!", "relato"), e6, b6); caso("invicto de más", "no ganó esos", lambda G: G.ORDEN[-1][2]["relato"].__setitem__(0, "Ganó los siete partidos que jugó."), e6, b6)
    if os.path.exists(f"{AQUI}/guion_ep6.py"):
        viejo = lambda txt: (lambda G: setattr(G, "RESUMEN", txt)); caso("portada de la final con ocho partidos", "otra cantidad de partidos", viejo("Ocho partidos a 30 al mismo tiempo, en la cancha. Se ven 13 manos: cómo arranca cada partido."), e6, b6)
        caso("portada con otra cantidad de manos", "otra cantidad de manos", viejo("Un solo partido a 30, en la cancha. Se ven 14 manos."), e6, b6); caso("título de otra fecha", "título no es", lambda G: setattr(G, "TITULO", "Episodio 5: las semifinales"), e6, b6)
    print(sum(OKS), "de", len(OKS)); return all(OKS)


if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else ""
    if a == "probar": sys.exit(not probar())
    if a == "exigir": exigir(); sys.exit(0)
    ep = os.environ["EPISODIO"]; MAL, LEER, R, M = controlar(ep)
    if a == "leidas": json.dump([f for f, _ in LEER], open(f"{AQUI}/lectura_{ep}.json", "w"), ensure_ascii=False, indent=0)
    ya = set(leidas(ep)); [print("FALLA", *x) for x in MAL]; [print("LEER ", "(ya leída)" if f in ya else "", f, "" if p == "leer" else f"[{p}]") for f, p in LEER]; print(f"{ep}: {len(R)} partidos arbitrados de punta a punta, {len(MAL)} fallas, {len([1 for f, _ in LEER if f not in ya])} frases por leer")
    for g, L in tabla(M, R, importlib.import_module(ep).FECHA).items(): print(g, L)
    sys.exit(bool(MAL))
