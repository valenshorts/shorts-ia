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
VALE = {"TRUCO": (2, 1), "QUIERO RETRUCO": (3, 2), "QUIERO VALE CUATRO": (4, 3)}
for cl in G.CLIPS:
    n0 = len(MAL); D, P, m, ini = clip._mano(cl); g = clip.lineas("m_" + cl); cr = clip.crudo("m_" + cl); ev = cr["manos"][0]["eventos"]; ca = cr["manos"][0]["cartas"]; otro = {"claude": "gpt", "gpt": "claude"}; EQ = {"claude": "A", "gpt": "B"}; REAL = {"claude": "claude", "gpt": "deepseek"}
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
        if r:
            ok = {D["mano"]} | set(m["marcador"].values()) | set(pts.values()) | set(tt.values()) | {max(pts.values()) - min(pts.values()), abs(tt["claude"] - tt["gpt"]), 30 - max(pts.values()), sum(pts.values()) - sum(ini.values()), 4, 1, 3}
            mira(set(numeros(re.sub(r"\b(una|un|los dos)\b", "", r.lower()))) <= ok, cl, "el relato dice un número que no va", r, pts, tt)
    mira({EQ[s]: v for s, v in pts.items()} == m["marcador"], cl, "termina con otro marcador")
    r = g.RELATO.get((1, -1), ""); no = [x for x in numeros(r) if x != 1]; mira(set(no) <= {ini["A"], ini["B"], 30 - max(ini.values())}, cl, "el relato arranca con otro marcador", r, ini)
    for lado, k in (("A", P["uno"]), ("B", P["dos"])):
        for mm in re.finditer(rf"(?<!a ){IAS[k]['dice'].split()[0]}(?: AI| GPT)? (?:está )?((?:treinta y )?[a-zéó]+)", r):
            if mm[1] in UN and mm[1] not in ("uno",): mira(UN.index(mm[1]) == ini[lado], cl, "le pone a uno los puntos del otro", r, ini)
    mesa = "  ".join(f"{IAS[P['uno'] if q == 'claude' else P['dos']]['dice']} {c}" for q, c in tir); print("OK " if len(MAL) == n0 else "MAL", cl, f"{ini['A']}-{ini['B']} -> {pts['claude']}-{pts['gpt']}", "| tantos", tt["claude"], tt["gpt"], "| en la mesa:", mesa or "nada")
print(len(G.CLIPS), "manos,", len(MAL), "fallas"); [print("  ", *x) for x in MAL]; sys.exit(bool(MAL))
