"""Control aparte del motor: que en cada mano del video las cartas, los cantos, los tantos, el relato y el marcador sean los del partido
guardado. Rehace todas las cuentas desde las cartas, sin usar el código que jugó.  EPISODIO=guion_ep1 python3 controlar.py"""
import importlib, json, os, re, sys; os.environ.setdefault("EPISODIO", "guion_ep1")
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI]
import clip; from equipos import IAS
G = importlib.import_module(os.environ["EPISODIO"]); MAL = []
UN = "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete veintiocho veintinueve treinta".split() + ["treinta y uno", "treinta y dos", "treinta y tres"]
ORD = {"1e": 14, "1b": 13, "7e": 12, "7o": 11}; NUM = {3: 10, 2: 9, 1: 8, 12: 7, 11: 6, 10: 5, 7: 4, 6: 3, 5: 2, 4: 1}
fuerza = lambda c: ORD.get(c, NUM[int(c[:-1])]); val = lambda c: int(c[:-1]) if int(c[:-1]) < 10 else 0
def tanto(cs):
    p = {}
    for c in cs: p.setdefault(c[-1], []).append(val(c))
    return max(20 + sum(sorted(v)[-2:]) if len(v) > 1 else v[0] for v in p.values())
def numeros(tx):
    """Los números dichos en una frase, de mayor a menor largo para no partir 'treinta y tres'."""
    out, t = [], tx.lower()
    for w in sorted(UN, key=len, reverse=True):
        for _ in re.finditer(rf"\b{w}\b", t): out.append(UN.index(w))
        t = re.sub(rf"\b{w}\b", " ", t)
    return out
def mira(ok, *a):
    if not ok: MAL.append(a)
def relato(cl, r, pts, tt, suma, P, ini, antes):
    """Cada número que dice el relator tiene que ser algo que se ve en ese instante: el anotador, un tanto cantado, lo que se acaba de sumar."""
    t = " " + r.lower() + " "; N = "(" + "|".join(sorted(UN, key=len, reverse=True)) + ")"; par = sorted(pts.values())
    def saca(pat, f):
        nonlocal t
        for mm in re.finditer(pat, t): f([UN.index(x) for x in mm.groups() if x in UN], mm[0])
        t = re.sub(pat, " | ", t)
    saca(r"\b" + N + r" manos?\b", lambda n, x: None); saca(r"vale cuatro|siete de (?:oro|espada)|siete bravo|los cuatro|por uno|de uno|una sola", lambda n, x: None)
    saca(rf"\b{N} a {N}\b", lambda n, x: mira(sorted(n) == par, cl, "dice un marcador que no está en el anotador", r, pts))
    saca(rf"\b{N} iguales", lambda n, x: mira(par == n * 2, cl, "dice iguales y el anotador no", r, pts))
    saca(rf"\b{N} contra {N}\b", lambda n, x: mira(sorted(n) == sorted(tt.values()), cl, "los tantos no son esos", r, tt))
    saca(r"las tres pardas|la falta vale uno solo|a un punto", lambda n, x: None)          # las bazas las controla arbitro.py
    for k_, s_, l_ in ((P["uno"], "claude", "A"), (P["dos"], "gpt", "B")): saca(rf"\b{N} puntos para (?:{IAS[k_]['dice'].split()[0].lower()}|{ {'LA TÍA': 'la tía', 'EL VECINO': 'el vecino'}.get(IAS[k_]['alias'], '@')})", lambda n, x: mira(n[0] == pts[s_] - ini[l_], cl, "no sumó esos puntos en la mano", r, pts[s_] - ini[l_]))
    saca(rf"\b{N} puntos", lambda n, x: mira(n[0] == suma, cl, "no sumó eso", r, suma))
    saca(r"\bun (?:tres|dos)\b", lambda n, x: None)
    saca(r"\b(?:falta|a) uno?\b(?: punto)?", lambda n, x: mira(max(par) == 29, cl, "nadie está a uno", r, pts))
    saca(rf"\bempataron en {N}\b", lambda n, x: mira(list(tt.values()) == n * 2, cl, "no empataron en eso", r, tt))
    saca(rf"\bla falta vale {N}\b", lambda n, x: mira(n[0] == 30 - max(par), cl, "la falta no vale eso", r, pts))
    saca(r"\bun (?:tres|dos)\b|tres partidos,? tres victorias|ganó los tres partidos|sin ganar un partido|tres de tres", lambda n, x: None)          # los controla arbitro.py
    saca(r"dos partidos(?:,| y) dos derrotas", lambda n, x: None)       # la tabla la controla arbitro.py
    saca(rf"\bmano {N}\b", lambda n, x: mira(n[0] == P["mano_actual"], cl, "dice otro número de mano", r, P["mano_actual"]))
    alias = {k: rf"(?:{IAS[k]['dice'].split()[0].lower()}|{ {'LA TÍA': 'la tía', 'EL VECINO': 'el vecino'}.get(IAS[k]['alias'], '@')})" for k in (P["uno"], P["dos"])}
    for k, s, l in ((P["uno"], "claude", "A"), (P["dos"], "gpt", "B")):
        saca(rf"\b{N} para {alias[k]}", lambda n, x: mira(n[0] == pts[s] - ini[l], cl, "no sumó esos puntos en la mano", r, pts[s] - ini[l]))
    for lado, k, s in (("A", P["uno"], "claude"), ("B", P["dos"], "gpt")):
        ap = {"LA TÍA": "la tía(?: luzia)?", "EL VECINO": "el vecino"}.get(IAS[k]["alias"], "@")
        nom = rf"(?:{IAS[k]['dice'].split()[0].lower()}(?: ai| gpt)?|{ap})(?:, (?:el|la) [a-z]+,)?"
        saca(rf"{nom} (?:remó hasta |está en )?{N}\b", lambda n, x: mira(n[0] == pts[s], cl, "le pone a uno los puntos que no tiene", r, pts))
        saca(rf"\b{N} (?:tiene|tenía) {nom}", lambda n, x: mira(n[0] == tt[s], cl, "ese tanto no es suyo", r, tt))
    resto = [UN.index(x) for x in re.findall(r"\b" + N + r"\b", t)]; mira(all(x in tt.values() for x in resto) and not (antes and resto), cl, "un número suelto que no se ve en pantalla", r, resto)
VISTO = {}
VALE = {"TRUCO": (2, 1), "QUIERO RETRUCO": (3, 2), "QUIERO VALE CUATRO": (4, 3)}
for cl in [x for tp, x, _ in G.ORDEN if tp == "mano"]:
    n0 = len(MAL); D, P, m, ini = clip._mano(cl); P = {**P, "mano_actual": D["mano"]}; g = clip.lineas("m_" + cl); cr = clip.crudo("m_" + cl); ev = cr["manos"][0]["eventos"]; ca = cr["manos"][0]["cartas"]; otro = {"claude": "gpt", "gpt": "claude"}; EQ = {"claude": "A", "gpt": "B"}; REAL = {"claude": "claude", "gpt": "deepseek"}
    for s in ca: mira(ca[s] == m["cartas"][REAL[s]], cl, "cartas distintas a las del partido", s)
    tt = {s: tanto(ca[s]) for s in ca}; mano = cr["manos"][0]["mano"]; pts = {s: ini[EQ[s]] for s in ca}; mira(len(set(ca["claude"] + ca["gpt"])) == 6, cl, "carta repetida")
    en, tr, env, envv, tru, truq, quiso, gana_env, tir, baz, sale, dichos, mazo, pend = {s: list(ca[s]) for s in ca}, [], [], None, None, None, None, None, [], [], mano, {}, None, None
    for i, e in enumerate(ev):
        q, t = e["quien"], e["tipo"]; tx = g.X.get((1, i), (None, None))[1] or ""; no = numeros(tx)
        if t == "tirar":
            mira(e["carta"] in en[q], cl, "tira una carta que no tiene", q, e["carta"]); en[q].remove(e["carta"]); tir.append((q, e["carta"])); mira(q == (sale if len(tir) % 2 else otro[sale]), cl, "tira fuera de turno", q)
        elif t == "baza":
            (a, x), (b, y) = tir[-2:]; w = a if fuerza(x) > fuerza(y) else b if fuerza(y) > fuerza(x) else "parda"; mira(w == e["gana"], cl, "baza mal dada", x, y); baz.append(w); sale = w if w != "parda" else a
        elif t == "canto":
            c = e["canto"]; mira(c.replace("QUIERO ", "").lower() in tx.lower(), cl, "no dice lo que canta", c, tx)
            if "ENVIDO" in c: env.append(c); pend = "e"
            else: tru, truq, pend = c, q, "t"
        elif t in ("quiero", "no_quiero"):
            mira(tx.lower().startswith("quiero" if t == "quiero" else "no quiero"), cl, "contesta otra cosa", t, tx)
            if pend == "e": envv = (t == "quiero", q)
            else: quiso = (t == "quiero", q)
        elif t in ("tanto", "son_buenas"):
            if t == "tanto": mira(no == [tt[q]], cl, "canta un tanto que no tiene", tx, tt[q]); dichos.setdefault(q, []).append(tt[q])
            else: mira(set(no) <= {1}, cl, "son buenas con número", tx)
        elif t == "muestra": mira(e["tanto"] == tt[q] == tanto(e["cartas"]) and set(e["cartas"]) <= set(ca[q]), cl, "muestra otras cartas"); mira(not (set(no) & set(dichos.get(q, []))), cl, "repite el tanto", tx)
        elif t == "mazo": mazo = q
        elif t == "puntos":
            if e["por"] == "envido":
                w = max(tt, key=lambda s: (tt[s], s == mano)); base = {"ENVIDO": 2, "REAL ENVIDO": 3}; s0 = sum(base.get(c, 0) for c in env)
                falta = 30 - max(pts.values()); espera = (falta if "FALTA ENVIDO" in env else s0) if envv[0] else max(1, sum(base.get(c, 0) for c in env[:-1])); quien = w if envv[0] else otro[envv[1]]
            else:
                tb = [b for b in baz if b != "parda"]
                if mazo: quien = otro[mazo]
                elif quiso and not quiso[0]: quien = otro[quiso[1]]
                else: quien = max(ca, key=lambda s: (tb.count(s), (baz[0] == s) if len(tb) == 2 else 0, s == mano))
                espera = 1 if not tru else VALE[tru][0] if quiso and quiso[0] else VALE[tru][1] if quiso else VALE[tru][1]
            mira(quien == q and espera == e["suma"], cl, "puntos mal", e["por"], (quien, espera), (q, e["suma"])); pts[q] += e["suma"]; mira(pts == e["marcador"], cl, "marcador mal", pts, e["marcador"])
        r = g.RELATO.get((1, i))
        if r: relato(cl, r, pts, tt, sum(e2["suma"] for e2 in ev[:i + 1] if e2["tipo"] == "puntos" and e2["quien"] == (q if t == "puntos" else None)), P, ini, False)
    mira({EQ[s]: v for s, v in pts.items()} == m["marcador"], cl, "termina con otro marcador")
    r = g.RELATO.get((1, -1), ""); relato(cl, r, {"claude": ini["A"], "gpt": ini["B"]}, tt, 0, P, ini, True)
    # al volver a un partido del que se saltearon manos, se avisa que pasaron y cómo van los dos (minuto 7:50 del episodio 1)
    if D["p"] in VISTO:
        salto = D["mano"] - VISTO[D["p"]] - 1; nn = numeros(r); mira(salto >= 0, cl, "va para atrás")
        if salto: mira(re.search(r"manos?\b", r) and set(nn) >= set(ini.values()), cl, f"se saltean {salto} manos y no se avisa cómo quedó", r, ini)
        for z in re.findall(r"([a-záéíóú]+(?: y [a-z]+)?) manos", r.lower()):
            if z in UN: mira(UN.index(z) == salto, cl, "dice mal cuántas manos pasaron", r, salto)
    VISTO[D["p"]] = D["mano"]
    mesa = "  ".join(f"{IAS[P['uno'] if q == 'claude' else P['dos']]['dice']} {c}" for q, c in tir); print("OK " if len(MAL) == n0 else "MAL", cl, f"{ini['A']}-{ini['B']} -> {pts['claude']}-{pts['gpt']}", "| tantos", tt["claude"], tt["gpt"], "| en la mesa:", mesa or "nada")
print(len(G.CLIPS), "manos,", len(MAL), "fallas"); [print("  ", *x) for x in MAL]; sys.exit(bool(MAL))
