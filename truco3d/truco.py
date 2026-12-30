#!/usr/bin/env python3
"""truco.py: lo mecánico de Proyecto Truco con un comando, sin gastar uso de Claude ni créditos.

  truco.py estado                       qué sale y cuándo, qué falta en la cola y qué partidos no tienen shorts
  truco.py reglas    <partido>          revisa el partido y su guion: solo lista lo que hay que mirar
  truco.py voces     <partido> [--lanzar]   caracteres que va a cobrar ElevenLabs y las líneas más caras; con --lanzar las graba
  truco.py shorts    <partido> [--max 6] [--todas]  elige las manos y escribe duo/shorts_<partido>.json: tramo, gancho, textos y portada
  truco.py lanzar    <partido> largo|shorts [--lugar parque]   manda el render a GitHub (commit y push de la rama claude/...)
  truco.py corridas                     cómo van los renders en GitHub
  truco.py traer     <partido> [--largo]    baja lo terminado a canal/videos y canal/miniaturas (con --largo, el partido entero: control y miniatura incluidos)
  truco.py sonido    <partido> <largo.mp4> <carpeta de mudos> <salida>   pega el sonido del largo a shorts mudos
  truco.py control   <mp4> [más mp4]    volumen, negros, imagen quieta, silencios y medidas; si hay algo, UNA imagen con esos cuadros
  truco.py miniatura <partido> <largo.mp4> [--t 4.05] [--cartas 11o 5o 12c]   miniatura sin texto: los dos en la mesa y 2 o 3 cartas, sin repetir las de los últimos largos
  truco.py cola      <partido> [--largo] [--desde 2027-01-02] [--escribir]   arma las entradas en los horarios libres

Sin --escribir ni --lanzar no cambia ni gasta nada. Nada publica solo: sale cuando la cola está en main.
Los textos de shorts_<partido>.json son un borrador hecho con las jugadas: leerlos y mejorar los que no tengan gracia.
"""
import argparse, collections, datetime as dt, glob, json, os, re, subprocess as sp, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

AQUI = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(AQUI); CANAL = f"{AQUI}/canal"; DUO = f"{AQUI}/duo"
GH = "valenshorts/shorts-ia"
AR = dt.timezone(dt.timedelta(hours=-3))
D_FIN = 1.8                                # placa del final de cada short (shorts.py)
OTRO = {"claude": "gpt", "gpt": "claude"}
UNI = "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete veintiocho veintinueve treinta".split() + ["treinta y uno", "treinta y dos", "treinta y tres"]
PALO = {"e": "espada", "b": "basto", "o": "oro", "c": "copa"}
BRAVAS = {"1e": "el ancho de espada", "1b": "el ancho de basto", "7e": "el siete de espada", "7o": "el siete de oro"}
VOCES = {"claude": "argentina_5", "gpt": "argentina_mujer", "narrador": "argentina_relator"}     # las de gemini3; se cambian con VOCES en lineas_<partido>.py


def leer(p, defecto=None):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else defecto


def guardar(p, x):
    with open(p, "w", encoding="utf-8") as f: json.dump(x, f, ensure_ascii=False, indent=1); f.write("\n")


def corre(*a, **k):
    r = sp.run([str(x) for x in a], capture_output=True, text=True, **k)
    if r.returncode: sys.exit(f"truco: falló {' '.join(map(str, a))[:160]}\n{(r.stdout + r.stderr)[-1500:]}")
    return r.stdout


def partido(p):
    return leer(f"{AQUI}/partidos/{p}.json") or sys.exit(f"truco: no está truco3d/partidos/{p}.json")


def lineas(p):
    """El módulo lineas_<partido>.py (textos, apodos, rival), o None si todavía no hay guion."""
    if not os.path.exists(f"{AQUI}/prueba4/lineas_{p}.py"): return None
    sys.path.insert(0, f"{AQUI}/prueba4"); return __import__("lineas_" + p)


def fuerza(c):
    n, p = int(c[:-1]), c[-1]
    return {"1e": 14, "1b": 13, "7e": 12, "7o": 11}.get(c) or {3: 10, 2: 9, 1: 8, 12: 7, 11: 6, 10: 5, 7: 4, 6: 3, 5: 2, 4: 1}[n]


def nombre(c):
    return BRAVAS.get(c) or {1: "un ancho falso", 2: "un dos", 3: "un tres", 4: "un cuatro", 5: "un cinco", 6: "un seis", 7: "un siete falso", 10: "un diez", 11: "un once", 12: "un doce"}[int(c[:-1])]


# ---------------------------------------------------------------- reglas
def en_mano(m, hasta):
    """Lo que le queda a cada uno antes del evento número `hasta`."""
    q = {k: list(m["cartas"][k]) for k in OTRO}
    for e in m["eventos"][:hasta]:
        if e["tipo"] == "tirar": q[e["quien"]].remove(e["carta"])
    return q


def avisos(P):
    """[(grave, mano, texto)]. Grave = Valentín lo prohibió. El resto son jugadas discutibles: en un partido real se dejan."""
    out, a, pts = [], P["a"], {"claude": 0, "gpt": 0}
    for m in P["manos"]:
        canto_env = canto_tru = False; mesa = {}
        for i, e in enumerate(m["eventos"]):
            t, q = e["tipo"], e["quien"]; N = P["nombres"].get(q, q); qm = en_mano(m, i)
            if t == "tirar": mesa.setdefault(e["baza"], {})[q] = e["carta"]
            if t == "canto" and "ENVIDO" in e["canto"]: canto_env = True
            if t == "canto" and e["canto"] in ("TRUCO", "RETRUCO", "VALE CUATRO"):
                canto_tru = True; rival = mesa.get(3, {}).get(OTRO[q])
                if rival and rival[:-1] == "4": out.append((True, m["n"], f"{N} le canta {e['canto'].lower()} al último 4"))
                if pts[q] == a - 1 and e["canto"] == "TRUCO": out.append((False, m["n"], f"{N} canta truco con {a - 1}: le alcanzaba con uno"))
                if e["canto"] == "VALE CUATRO" and qm[q] and max(map(fuerza, m["cartas"][q])) <= 10: out.append((False, m["n"], f"{N} canta vale cuatro sin ninguna carta brava"))
                if e["canto"] == "TRUCO" and not canto_env and not mesa.get(1) and m["envido"][q] >= 29 and max(map(fuerza, m["cartas"][q])) <= 7: out.append((False, m["n"], f"{N} canta truco con {m['envido'][q]} de tanto y nada para el truco"))
            if t == "quiero" and any(x["tipo"] == "canto" and x["canto"] in ("TRUCO", "RETRUCO", "VALE CUATRO") for x in m["eventos"][max(0, i - 1):i]) and max(map(fuerza, m["cartas"][q])) <= 5:
                out.append((False, m["n"], f"{N} quiere el truco sin nada"))
            if t == "puntos":
                pts[q] += e["suma"]
                if pts != e["marcador"]: out.append((True, m["n"], f"el marcador no cierra: {pts} y dice {e['marcador']}"))
        antes = {k: P["manos"][m["n"] - 2]["marcador"][k] if m["n"] > 1 else 0 for k in OTRO}
        for q in OTRO:
            if antes[OTRO[q]] == a - 1 and antes[q] < a - 1 and not canto_tru: out.append((False, m["n"], f"{P['nombres'][OTRO[q]]} está a un punto y {P['nombres'][q]} no canta truco"))
    if pts != P["final"]: out.append((True, len(P["manos"]), f"el final no cierra: {pts} y dice {P['final']}"))
    return out


def reglas(a):
    P = partido(a.partido); av = avisos(P); graves = 0
    for g, n, t in av: print("MAL   " if g else "mirar ", f"mano {n}: {t}"); graves += g
    if lineas(a.partido):
        r = sp.run([sys.executable, "-B", "-c", "import sys; sys.path[:0]=[sys.argv[1]+'/prueba4', sys.argv[1]]; import guion_duelo", AQUI], capture_output=True, text=True, env=dict(os.environ, PARTIDO=a.partido, REVISAR="1"))
        f = [l for l in r.stdout.splitlines() if l.startswith("FALLA")]; graves += len(f); print("\n".join(f) if f else "guion: sin fallas")
        if r.returncode: print(r.stderr[-600:]); graves += 1
    else: print("todavía no hay guion (prueba4/lineas_%s.py)" % a.partido)
    print(f"{'FRENAR' if graves else 'OK'}: {graves} graves, {len([x for x in av if not x[0]])} para mirar"); return 1 if graves else 0


# ---------------------------------------------------------------- voces
def voces(a):
    G = lineas(a.partido) or sys.exit("truco: falta el guion"); v = dict(VOCES, **getattr(G, "VOCES", {})); carpeta = f"demo/truco/{a.partido}"
    print(corre(sys.executable, "-B", f"{AQUI}/prueba4/guion_duelo.py", env=dict(os.environ, PARTIDO=a.partido, PYTHONPATH=AQUI)).strip())
    L = leer(f"{REPO}/{carpeta}/lineas.json"); tx = {(l["quien"], l["texto"]) for l in L}
    ya = leer(f"{REPO}/{carpeta}/voces/tiempos.json", {}); car = sum(len(t) for _, t in tx)
    print(f"{len(tx)} textos, {car} caracteres (~{car} créditos). Voces: {v}")
    if ya: print(f"OJO: {len(ya)} de estas líneas ya tienen audio. Grabar de nuevo es pagar dos veces.")
    print("Las más largas (acortarlas es lo que más ahorra):"); [print(f"  {len(l['texto']):3d}  {l['quien']:8s} {l['texto']}") for l in sorted(L, key=lambda l: -len(l["texto"]))[:5]]
    if not a.lanzar: return
    if ya: sys.exit("truco: no lanzo: ya hay voces de este partido")
    rama = corre("git", "branch", "--show-current", cwd=REPO).strip()
    corre("git", "add", "-f", f"{carpeta}/lineas.json", cwd=REPO)
    if sp.run(["git", "diff", "--cached", "--quiet"], cwd=REPO).returncode: corre("git", "commit", "-qm", f"Truco: líneas de {a.partido}", cwd=REPO)
    corre("git", "push", "-q", "-u", "origin", rama, cwd=REPO)
    ent = dict(carpeta=carpeta, voz_gpt=v["gpt"], voz_narrador=v["narrador"], estabilidad="0.35", voces_extra=json.dumps({k: x for k, x in v.items() if k not in ("gpt", "narrador")}), max_caracteres=str(car))
    corre("gh", "api", "-X", "POST", f"repos/{GH}/actions/workflows/voces_truco.yml/dispatches", "-f", f"ref={rama}", *[x for k, s in ent.items() for x in ("-f", f"inputs[{k}]={s}")]); print("grabando en GitHub, rama", rama)


# ---------------------------------------------------------------- shorts
def segmentos(p):
    """Los tiempos del video tal como los calcula el motor, sin Blender."""
    v = f"{REPO}/demo/truco/{p}/voces"
    if not os.path.exists(f"{v}/tiempos.json"): sys.exit(f"truco: faltan las voces en demo/truco/{p}/voces")
    cod = ("import sys,json; sys.path[:0]=[sys.argv[1]+'/duo',sys.argv[1]+'/prueba4',sys.argv[1]]; A=sys.argv; sys.argv=['p',A[2],A[3],'nada']; import partido as X; "
           "json.dump([dict({k:s.get(k) for k in ('mano_n','tipo','quien','canto','piensa','tira','respuesta','muestra','mazo','final','texto')},t0=s['t0'],t1=s['t1'],v0=s.get('voz0',s['t0']),dv=s.get('dv',0),ev=s.get('ev')) for s in X.SEGS],open(A[4],'w'),default=str)")
    with tempfile.TemporaryDirectory() as d:
        corre(sys.executable, "-B", "-c", cod, AQUI, v, d, f"{d}/s.json", env=dict(os.environ, PARTIDO=p)); return leer(f"{d}/s.json")


def jugadas(P, m):
    """Lo que tiene de bueno la mano, de más a menos: (puntaje, tipo, quién, evento de la portada, textos)."""
    N, ev, out = P["nombres"], m["eventos"], []; cantos = [(i, e) for i, e in enumerate(ev) if e["tipo"] == "canto"]
    tr = [(i, e) for i, e in cantos if e["canto"] in ("TRUCO", "RETRUCO", "VALE CUATRO")]; tir = [(i, e) for i, e in enumerate(ev) if e["tipo"] == "tirar"]
    suma = sum(e["suma"] for e in ev if e["tipo"] == "puntos"); base = 6 * suma + 4 * len(tr) + 3 * len(cantos) + 2 * len(tir)
    def va(pt, tipo, q, i, titulo, gancho, portada, texto, preg, cierre, tags): out.append((base + pt, tipo, q, i, dict(titulo=titulo, gancho=gancho, portada=portada, texto=texto, pregunta=preg, cierre=cierre, tags=tags)))
    def salio(i):          # qué contestaron al canto i
        return next((x["tipo"] for x in ev[i + 1:] if x["quien"] != ev[i]["quien"] and x["tipo"] in ("quiero", "no_quiero", "mazo", "canto") and not (x["tipo"] == "canto" and "ENVIDO" in x["canto"])), None)
    for i, e in tr:
        q, r = e["quien"], OTRO[e["quien"]]; quedan = en_mano(m, i)[q]; mejor = max(quedan, key=fuerza) if quedan else None; c = e["canto"].lower(); s = salio(i)
        if c == "vale cuatro": va(60, "vale4", q, i, "¡Quiero vale cuatro!", ["SE CANTÓ EL", "VALE CUATRO"], ["VALE", "CUATRO"], f"{N[q]} le canta vale cuatro a {N[r]} 🃏🔥", "¿Vos querías el vale cuatro?", "¿VOS QUERÍAS EL VALE CUATRO?", ["vale cuatro"])
        if mejor and fuerza(mejor) <= 4 and s:
            if s == "no_quiero" or s == "mazo": va(45, "mentira", q, i, f"Cantó {c} con {nombre(mejor)}", [f"CANTÓ {c.upper()}", "SIN NADA"], [c.upper(), "SIN NADA"], f"A {N[q]} le queda {nombre(mejor)}. Canta {c} igual, y {N[r]} se lo cree 🃏😏", "¿Vos querías?", "¿VOS QUERÍAS?", ["mentira", "truco con nada"])
            else: va(38, "mentira_mal", q, i, f"Mintió con {nombre(mejor)} y no le creyeron", ["MINTIÓ Y NO", "LE CREYERON"], ["MINTIÓ Y", "SALIÓ MAL"], f"A {N[q]} le queda {nombre(mejor)} y canta {c}. {N[r]} no se corre 🃏💀", "¿Vos te lo creías?", "¿VOS TE LO CREÍAS?", ["mentira"])
        if c == "truco" and s in ("quiero", "canto"):
            suyas = [x for x in en_mano(m, i)[r] if x in ("1e", "1b")]
            if suyas: va(50, "callado", r, next((j for j, x in enumerate(ev) if j > i and x["quien"] == r and x["tipo"] in ("canto", "quiero") and not ("ENVIDO" in x.get("canto", ""))), i), f"Se guardó {BRAVAS[suyas[0]]} y se calló", ["TENÍA EL ANCHO", "Y SE CALLÓ"], ["EL ANCHO", "ESCONDIDO"], f"{N[q]} canta truco. {N[r]} tiene {BRAVAS[suyas[0]]} y no dice nada 🃏🤫", "¿Vos cantabas antes?", "¿VOS CANTABAS ANTES?", ["ancho de " + PALO[suyas[0][-1]]])
    for q in OTRO:
        b = [c for c in m["cartas"][q] if c in BRAVAS]
        prim = next((i for i, e in tir if e["quien"] == q), tir[0][0] if tir else 0); i = next((i for i, e in tr if e["quien"] == q), prim)
        if {"1e", "1b"} <= set(b): va(48, "anchos", q, i, "Le tocaron los dos anchos juntos", ["LOS DOS", "ANCHOS JUNTOS"], ["LOS DOS", "ANCHOS"], f"A {N[q]} le tocan los dos anchos en la misma mano 🃏💀", "¿Vos cómo los jugabas?", "¿VOS CÓMO LOS JUGABAS?", ["ancho de espada", "ancho de basto"])
        elif len(b) >= 2: va(24, "bravas", q, i, "Dos cartas bravas en la misma mano", ["DOS BRAVAS", "EN LA MANO"], ["DOS CARTAS", "BRAVAS"], f"A {N[q]} le tocan {BRAVAS[b[0]]} y {BRAVAS[b[1]]} juntos 🃏🔥", "¿Vos cómo los jugabas?", "¿VOS CÓMO LAS JUGABAS?", ["cartas bravas"])
        if m["envido"][q] >= 29 and not any("ENVIDO" in e["canto"] for _, e in cantos): va(34, "pesca", q, prim, f"Tenía {m['envido'][q]} y no lo cantó", [f"{m['envido'][q]} DE TANTO", "Y SE CALLÓ"], ["A LA PESCA", f"CON {m['envido'][q]}"], f"{N[q]} tiene {m['envido'][q]} de tanto y no lo canta: espera que hable {N[r_] if (r_ := OTRO[q]) else ''} 🃏🎣", "¿Vos cantabas el envido?", "¿VOS CANTABAS EL ENVIDO?", ["a la pesca"])
    for b in (1, 2, 3):          # una brava que muere
        par = [(i, e) for i, e in tir if e["baza"] == b]
        if len(par) == 2:
            (i0, x), (i1, y) = sorted(par, key=lambda z: fuerza(z[1]["carta"]))
            if fuerza(x["carta"]) >= 11 and fuerza(y["carta"]) > fuerza(x["carta"]): va(46, "muere", y["quien"], i1, f"Le mató {BRAVAS[x['carta']]}", ["LE MATÓ", "LA CARTA BRAVA"], ["LE MATÓ", f"EL SIETE" if x["carta"][0] == "7" else "EL ANCHO"], f"{N[x['quien']]} se juega con {BRAVAS[x['carta']]}. {N[y['quien']]} tenía {BRAVAS[y['carta']]} 🃏💥", "¿Vos lo veías venir?", "¿VOS LO VEÍAS VENIR?", [BRAVAS[x["carta"]][3:], BRAVAS[y["carta"]][3:]])
    tan = [(i, e) for i, e in enumerate(ev) if e["tipo"] == "tanto"]
    if len(tan) == 2:
        (i0, x), (i1, y) = tan; pt = 26 if abs(x["tanto"] - y["tanto"]) <= 3 else 12
        if any(e["canto"] == "FALTA ENVIDO" for _, e in cantos): pt += 30
        va(pt, "envido", y["quien"], i1, f"{UNI[y['tanto']].capitalize()} contra {UNI[x['tanto']]}", [f"{y['tanto']} CONTRA {x['tanto']}"], [f"{y['tanto']} CONTRA", str(x["tanto"])], f"{N[x['quien']]} canta {x['tanto']} y {N[y['quien']]} contesta {y['tanto']} 🃏👀", "¿Vos querías el envido?", "¿VOS QUERÍAS EL ENVIDO?", ["envido querido"])
    if m is P["manos"][-1]: g = P["ganador"]; va(30, "final", g, (tr or tir)[-1][0], "La última mano define todo", ["LA ÚLTIMA", "MANO"], ["LA ÚLTIMA", "MANO"], f"{N['claude']} y {N['gpt']}, a una mano de terminar el partido 🃏🏆", "¿Vos cómo la jugabas?", "¿VOS CÓMO LA JUGABAS?", ["última mano", "final"])
    if not out and (tr or tir): i, e = (tr or tir)[-1]; va(0, "mano", e["quien"], i, "¿Quién se llevó esta mano?", ["¿QUIÉN SE LLEVA", "ESTA MANO?"], ["¿QUIÉN", "GANA?"], f"{N['claude']} contra {N['gpt']}, mano a mano 🃏", "¿Vos cómo la jugabas?", "¿VOS CÓMO LA JUGABAS?", [])
    return sorted(out, key=lambda x: -x[0])


def shorts(a):
    P = partido(a.partido); f = f"{DUO}/shorts_{a.partido}.json"
    if os.path.exists(f) and not a.forzar: sys.exit(f"truco: ya existe {os.path.relpath(f, REPO)} (con --forzar se rehace y se pierden los textos corregidos)")
    S = segmentos(a.partido); malas = {n for g, n, _ in avisos(P) if g}; cand, usados = [], collections.Counter()
    for m in P["manos"]:
        ss = [s for s in S if s["mano_n"] == m["n"] and not s["final"] and s["tipo"] not in ("narra", "cierre")]; rep = next(s for s in ss if s["tipo"] == "reparto")
        de, h = rep["t1"], ss[-1]["t1"]; d = h - de + D_FIN
        if m["n"] in malas: print(f"mano {m['n']}: afuera, tiene una jugada prohibida"); continue
        if d < 18: print(f"mano {m['n']}: afuera, dura {d:.0f} s"); continue
        J = jugadas(P, m)
        if J and J[0][1] == "mano" and not a.todas: print(f"mano {m['n']}: afuera, sin una jugada con gracia (con --todas entra igual)"); continue
        if J: cand.append((m["n"], de, h, d, ss, J))
    out = []
    for n, de, h, d, ss, J in sorted(cand, key=lambda c: -c[5][0][0])[:a.max]:
        pt, tipo, q, i, tx = max(J, key=lambda j: j[0] - 40 * usados[j[1]]); usados[tipo] += 1          # que no se repita siempre la misma gracia
        s = next((s for s in ss if s["ev"] == i and s["quien"] == q and not s["piensa"]), None) or next((s for s in ss if s["quien"] == q and s["tipo"] == "linea"), ss[1]); por = tx.pop("portada")
        out.append(dict(id=f"{a.partido.upper()}-M{n}", nombre=tx["titulo"], de=round(de, 2), a=round(h, 2), gancho=tx["gancho"], cierre=tx["cierre"], portada=dict(t=round(s["v0"] + 0.4 * (s["dv"] or 1), 2), quien=q, lineas=por),
                        titulo="TRUCO! " + tx["titulo"], texto=tx["texto"], pregunta=tx["pregunta"], tags=tx["tags"]))
        print(f"{out[-1]['id']:14s} {d:4.0f} s  {pt:3d} pts  {tipo:11s} {out[-1]['titulo']}{'   (larga: pensar un recorte)' if d > 80 else ''}")
    guardar(f, out); print(f"{len(out)} shorts en {os.path.relpath(f, REPO)}. Leer los textos antes de lanzar el render.")


# ---------------------------------------------------------------- GitHub
def lanzar(a):
    rama = corre("git", "branch", "--show-current", cwd=REPO).strip()
    if not rama.startswith(("claude/", "truco-1v1-")): sys.exit("truco: el render se lanza desde una rama claude/...")
    G = lineas(a.partido); lugar = a.lugar or getattr(G, "LUGAR", None) or "campo"
    if not os.path.exists(f"{REPO}/demo/truco/{a.partido}/voces/tiempos.json"): sys.exit("truco: faltan las voces")
    if reglas(a) and not a.igual: sys.exit("truco: no lanzo con fallas graves (--igual para lanzarlo de todos modos)")
    if a.que == "shorts" and not os.path.exists(f"{DUO}/shorts_{a.partido}.json"): sys.exit(f"truco: falta truco.py shorts {a.partido}")
    f = f"{DUO}/{'partido' if a.que == 'largo' else 'shorts'}.txt"
    with open(f, "w") as o: o.write(f"PARTIDO={a.partido}\nLUGAR={lugar}\n# {dt.datetime.now(AR):%d/%m %H:%M}\n")
    corre("git", "add", "truco3d", f"demo/truco/{a.partido}", cwd=REPO); corre("git", "commit", "-qm", f"Render {a.que} de {a.partido}", cwd=REPO); corre("git", "push", "-q", "-u", "origin", rama, cwd=REPO)
    print(f"lanzado: {a.que} de {a.partido} en {lugar}, rama {rama}. Ver con truco.py corridas")


def corridas(a):
    r = json.loads(corre("gh", "api", f"repos/{GH}/actions/runs?per_page=60"))["workflow_runs"]; n = 0
    for x in r:
        if "truco" not in x["path"] or "truco_diario" in x["path"]: continue
        J = json.loads(corre("gh", "api", f"repos/{GH}/actions/runs/{x['id']}/jobs?per_page=100"))["jobs"] if x["status"] != "completed" else []; c = collections.Counter(j["conclusion"] or j["status"] for j in J)
        print(x["id"], x["created_at"][:16], x["status"], x["conclusion"] or "", os.path.basename(x["path"]), x["head_branch"], dict(c) or ""); n += 1
        if n >= 8: break


def traer_largo(a):
    """El partido entero que dejó el render en demo/truco/<partido>/video de esta rama: lo junta, lo controla, le hace la miniatura y lo pasa al canal."""
    corre("git", "pull", "-q", "--no-rebase", cwd=REPO); pt = sorted(glob.glob(f"{REPO}/demo/truco/{a.partido}/video/{a.partido}.mp4*")) or sys.exit(f"truco: no hay video en demo/truco/{a.partido}/video")
    ent = f"{tempfile.gettempdir()}/{a.partido}.mp4"
    with open(ent, "wb") as o:
        for x in pt: o.write(open(x, "rb").read())
    for x in pt: open(f"{CANAL}/videos/{os.path.basename(x).replace(a.partido, a.partido.upper(), 1)}", "wb").write(open(x, "rb").read())
    miniatura(argparse.Namespace(partido=a.partido, largo=ent, t="4.05", cartas=None, salida=None)); print("entero en", ent); return control(argparse.Namespace(videos=[ent], hoja="problemas.jpg"))


def traer(a):
    if a.largo: return traer_largo(a)
    rama = f"render-1v1-shorts-{a.partido}"; corre("git", "fetch", "-q", "--depth", "1", "origin", rama, cwd=REPO); n = 0
    for x in corre("git", "ls-tree", "-r", "--name-only", "FETCH_HEAD", cwd=REPO).split():
        d = {".mp4": "videos", ".jpg": "miniaturas"}.get(os.path.splitext(x)[1])
        if x == "control.txt": print(corre("git", "show", f"FETCH_HEAD:{x}", cwd=REPO))
        if not d or x.startswith("problemas"): continue
        with open(f"{CANAL}/{d}/{x}", "wb") as o: sp.run(["git", "show", f"FETCH_HEAD:{x}"], cwd=REPO, stdout=o, check=True)
        n += 1
    print(n, "archivos en truco3d/canal")


# ---------------------------------------------------------------- video
def dato(f):
    j = json.loads(corre("ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,avg_frame_rate:format=duration", "-of", "json", f)); v = next((s for s in j["streams"] if s["codec_type"] == "video"), {})
    return float(j["format"]["duration"]), v.get("width"), v.get("height"), v.get("avg_frame_rate"), any(s["codec_type"] == "audio" for s in j["streams"])


def sonido(a):
    T = {c["id"]: c for c in leer(f"{DUO}/shorts_{a.partido}.json") or sys.exit("truco: falta shorts_<partido>.json")}; os.makedirs(a.salida, exist_ok=True)
    for f in sorted(glob.glob(f"{a.carpeta}/*.mp4")):
        c = T.get(os.path.basename(f)[:-4])
        if not c: print("salteado", f); continue
        total = dato(f)[0]; d = c["a"] - c["de"]; s = f"{a.salida}/{c['id']}.mp4"
        if abs(total - d - D_FIN) > 0.15: sys.exit(f"truco: {c['id']} dura {total:.2f} s y el tramo da {d + D_FIN:.2f}: no coincide con shorts_{a.partido}.json")
        corre("ffmpeg", "-y", "-loglevel", "error", "-i", f, "-ss", f"{c['de']:.4f}", "-t", f"{d:.4f}", "-i", a.largo, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"afade=t=in:d=0.08,afade=t=out:st={d - 0.25:.3f}:d=0.25,apad=whole_dur={total:.3f}", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{total:.3f}", "-movflags", "+faststart", s); print("OK", s)


def mirar(f):
    """(avisos, [segundos para mirar]) de un mp4. Lo largo se mide en 4 partes a la vez."""
    dur, w, h, fps, audio = dato(f); vert = bool(h and w and h > w); av, ts = [], []
    if (w, h) not in ((1920, 1080), (1080, 1920)): av.append(f"mide {w}x{h}")
    if not audio: av.append("NO TIENE SONIDO")
    n = 4 if dur > 90 else 1; paso = dur / n; fin = dur - (D_FIN + 0.4 if vert else 0)
    def parte(i):
        i0 = max(0, i * paso - 2); e = sp.run(["ffmpeg", "-hide_banner", "-nostats", "-threads", "2", "-ss", f"{i0:.2f}", "-t", f"{paso + 2:.2f}", "-i", f, "-an", "-vf", "scale=480:-2,fps=10,blackdetect=d=0.2:pix_th=0.06,freezedetect=n=0.0008:d=2", "-f", "null", "-"], capture_output=True, text=True).stderr
        q = [("negro", float(a) + i0, float(b)) for a, b in re.findall(r"black_start:([\d.]+).*?black_duration:([\d.]+)", e)]
        fz = re.findall(r"freeze_start: ([\d.]+)", e); du = re.findall(r"freeze_duration: ([\d.]+)", e)
        return q + [("imagen quieta", float(a) + i0, float(du[j]) if j < len(du) else min(dur, i0 + paso + 2) - float(a) - i0) for j, a in enumerate(fz)]
    def oir(_):
        return sp.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-vn", "-af", "ebur128=peak=true:framelog=quiet,silencedetect=n=-45dB:d=1.2", "-f", "null", "-"], capture_output=True, text=True).stderr if audio else ""
    with ThreadPoolExecutor(5) as ex: o = ex.submit(oir, 0); V = [x for p in ex.map(parte, range(n)) for x in p]; o = o.result()
    vistos = []
    for que, t, d in V:
        if t >= fin or any(que == q2 and abs(t - t2) < 2.5 for q2, t2 in vistos): continue
        if que == "imagen quieta" and not vert and t > dur - 9: continue          # la placa del final del largo es quieta a propósito
        vistos.append((que, t)); av.append(f"{que} {d:.1f} s en {int(t // 60)}:{t % 60:04.1f}"); ts.append(t + min(d, 2) / 2)
    if audio:
        lu = float(re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", o)[-1].replace("-inf", "-99")); pk = float(re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", o)[-1].replace("-inf", "-99"))
        if not -18 <= lu <= -12: av.append(f"volumen {lu:.1f} LUFS (tiene que andar por -15)")
        if pk > -0.5: av.append(f"satura: pico {pk:.1f} dB")
        for t in map(float, re.findall(r"silence_start: (-?[\d.]+)", o)):
            if t < fin - 0.5: av.append(f"silencio en {int(t // 60)}:{t % 60:04.1f}"); ts.append(t + 0.5)
    if vert and not 15 <= dur <= 90: av.append(f"dura {dur:.0f} s")
    return av, ts, dur


def control(a):
    from PIL import Image, ImageDraw
    mal, cu = 0, []
    for f in a.videos:
        av, ts, dur = mirar(f); mal += bool(av); print(f"{'MIRAR' if av else 'OK   '} {os.path.basename(f)} {dur:.0f} s" + "".join(f"\n        {x}" for x in av)); cu += [(f, t) for t in ts]
    if cu:
        with tempfile.TemporaryDirectory() as d:
            ims = []
            for i, (f, t) in enumerate(cu[:24]):
                corre("ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", f, "-frames:v", "1", "-vf", "scale=-2:270", f"{d}/{i}.png"); im = Image.open(f"{d}/{i}.png").convert("RGB"); ImageDraw.Draw(im).text((6, 6), f"{os.path.basename(f)[:22]} {t:.1f}s", fill=(255, 60, 60)); ims.append(im)
            W, H = max(i.width for i in ims) + 6, 276; c = min(4, len(ims)); hoja = Image.new("RGB", (W * c, H * -(-len(ims) // c)), (20, 20, 24)); [hoja.paste(im, (W * (j % c), H * (j // c))) for j, im in enumerate(ims)]; hoja.save(a.hoja, quality=88); print("cuadros para mirar:", a.hoja)
    return 1 if mal else 0


def miniatura(a):
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
    P = partido(a.partido); W, H = 1280, 720; tir = sorted({e["carta"] for m in P["manos"] for e in m["eventos"] if e["tipo"] == "tirar"}, key=fuerza)[::-1]
    fu = f"{CANAL}/miniaturas/cartas.json"; US = leer(fu) if os.path.exists(fu) else {}; ya = {c for k, v in list(US.items())[-4:] if k != a.partido.upper() for c in v}          # 30/12 Valentín: "siempre tiene las mismas cartas"
    cs = a.cartas or [c for c in tir if c not in ya][:3]; sal = a.salida or f"{CANAL}/miniaturas/{a.partido.upper()}.jpg"
    with tempfile.TemporaryDirectory() as d: corre("ffmpeg", "-y", "-loglevel", "error", "-ss", a.t, "-i", a.largo, "-frames:v", "1", f"{d}/m.png"); im = Image.open(f"{d}/m.png").convert("RGB")
    h = 930; w = h * 16 // 9; x = (1920 - w) // 2 - 5          # sin la franja de los subtítulos
    bg = im.crop((x, 0, x + w, h)).resize((W * 2, H * 2), Image.LANCZOS); bg = ImageEnhance.Brightness(ImageEnhance.Color(bg).enhance(1.12)).enhance(1.12).convert("RGBA")
    for n, ang, cx, cy, alto in (((cs[0], 7, 520, 505, 400), (cs[1], -7, 762, 505, 400)) if len(cs) == 2 else ((cs[0], 13, 478, 540, 365), (cs[2], -13, 802, 540, 365), (cs[1], 0, 640, 500, 400))):
        c = Image.open(f"{AQUI}/cartas/{n}.png").convert("RGBA"); A = alto * 2; b = c.width * A // c.height; c = c.resize((b, A), Image.LANCZOS); m = Image.new("L", (b, A), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, b - 1, A - 1), 36, fill=255)
        f = Image.new("RGBA", (b, A), (252, 252, 250, 255)); f.alpha_composite(c); f.putalpha(m); f = f.rotate(ang, Image.BICUBIC, expand=True); q = (cx * 2 - f.width // 2, cy * 2 - f.height // 2)
        s = Image.new("L", bg.size, 0); s.paste(f.getchannel("A"), (q[0] + 10, q[1] + 18)); s = s.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * .6)); bg.paste((0, 0, 0, 255), (0, 0), s); bg.alpha_composite(f, q)
    bg.convert("RGB").resize((W, H), Image.LANCZOS).save(sal, quality=93); US.pop(a.partido.upper(), None); US[a.partido.upper()] = cs; guardar(fu, US); print("miniatura:", sal, "cartas", *cs)


# ---------------------------------------------------------------- cola
def z(t): return t.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def programados(Q, S):
    return {x.get("publish_at") for x in list(Q) + list(S.values()) if x.get("publish_at")}


def hay_video(x):
    f = f"{REPO}/{x['archivo']}"; return os.path.exists(f) or bool(glob.glob(f + ".part*"))


def textos_largo(p, P, G):
    a, b = P["nombres"]["claude"], P["nombres"]["gpt"]; ap = getattr(G, "APODO", {}); q = lambda k, n: f"{n}, {ap[k].title()}" if k in ap else n; tg = re.sub(r"\W|\d", "", b.lower()); mod = P.get("modelos", {})
    return dict(id=p.upper(), archivo=f"truco3d/canal/videos/{p.upper()}.mp4", titulo=f"TRUCO! {a} vs {b}",
                descripcion=f"¿Te animás a ganarle a la IA? Jugá al truco gratis, sin registrarte 🃏 https://proyectotruco.vercel.app/\n\nPartido REAL de truco a {P['a']} entre dos inteligencias artificiales: {q('claude', a)}, contra {q('gpt', b)} 🃏🔥\nNadie guionó las jugadas: las cartas salieron al azar y cada una decidió solo con sus cartas y lo que había en la mesa.\n\n¿Quién juega mejor? Votá en los comentarios 👇\n\n"
                + (f"Modelos que jugaron: {mod['claude']} y {mod['gpt']}. Lo que dicen y piensan es de ellos, acortado para el video.\n" if mod else "") + f"Cartas: Basquetteur, Wikimedia Commons (CC BY-SA 3.0).\n\n#truco #trucoargentino #ia #claude #{tg} #inteligenciaartificial",
                tags=["IA jugando truco", "claude " + a.split()[0].lower(), a.lower(), b.lower(), f"{a.lower()} vs {b.lower()}", "envido", "retruco", "partido de truco", "partido completo", f"truco a {P['a']}", "truco mano a mano", "humor argentino", "animación 3D"], largo=True, playlist="Partidos completos",
                comentario=f"Las jugadas son reales: cada una jugó solo con sus cartas y lo que había en la mesa 🃏 ¿Quién juega mejor, {ap.get('claude', a).title()} o {ap.get('gpt', b).title()}? ¿Contra quién querés el próximo? 👇")


def texto_short(p, P, c):
    a, b = P["nombres"]["claude"], P["nombres"]["gpt"]; H = f"#truco #trucoargentino #ia #claude #{a.split()[0].lower()} #{re.sub(r'[^a-zñ]', '', b.lower())} #inteligenciaartificial"; x = f"{c['texto']} {c['pregunta']} Comentá 👇"; pg = c["pregunta"]
    return dict(id=c["id"], archivo=f"truco3d/canal/videos/{c['id']}.mp4", titulo=c["titulo"],
                descripcion=f"{x}\nPartido real entre dos IAs: nadie guionó las jugadas.\n🃏 Partido completo: {{link:{p.upper()}}}\n🎮 Jugá gratis contra El Nuevo y El Veterano: el link está en el perfil del canal.\n\n{H} #shorts",
                instagram=f"{x}\nPartido real entre dos IAs. Completo en YouTube: Proyecto Truco (link en la bio).\n🎮 Jugá gratis contra El Nuevo y El Veterano: link en la bio.\n\n{H}",
                tags=["truco", "truco argentino", "IA jugando truco", "inteligencia artificial", "claude " + a.split()[0].lower(), a.lower(), b.lower(), "envido", "retruco", "partido de truco", "humor argentino", "animación 3D"] + c.get("tags", []), largo=False, playlist="Manos picantes", partido=p.upper(),
                comentario=f"🃏 El partido completo, mano por mano: {{link:partido}}\n{pg} 👇", instagram_comentario=f"{pg} 🃏👇 El partido completo está en YouTube: Proyecto Truco (link en la bio).", tiktok=f"{x}\n🎮 Jugá gratis: proyectotruco.vercel.app\n{H}")


def cola(a):
    P = partido(a.partido); fq = f"{CANAL}/cola.json"; Q, S, C = leer(fq), leer(f"{CANAL}/subidos.json"), leer(f"{CANAL}/config.json"); ids = {x["id"] for x in Q}; ahora = dt.datetime.now(AR); oc = programados(Q, S)
    if a.largo: E, hs = [textos_largo(a.partido, P, lineas(a.partido))], ["13:00"]
    else: E, hs = [texto_short(a.partido, P, c) for c in leer(f"{DUO}/shorts_{a.partido}.json") or sys.exit("truco: falta shorts_<partido>.json") if c["id"] not in ids], C["horarios_ar"]
    E = [e for e in E if e["id"] not in ids] or sys.exit("truco: ya están todos en la cola"); padre = next((x for x in Q if x["id"] == a.partido.upper()), None); mal = []
    if not a.largo and not padre: mal.append(f"el partido {a.partido.upper()} no está en la cola: el link del short no andaría")
    d0 = max([ahora + dt.timedelta(hours=12)] + ([dt.datetime.fromisoformat(a.desde).replace(tzinfo=AR)] if a.desde else []) + ([dt.datetime.fromisoformat(padre["publish_at"].replace("Z", "+00:00")) + dt.timedelta(hours=1)] if padre and padre.get("publish_at") and not a.largo else []))
    libres = (t for d in range(120) for h in hs for t in [dt.datetime.combine(d0.astimezone(AR).date() + dt.timedelta(days=d), dt.time(*map(int, h.split(":"))), AR)] if t > d0 and z(t) not in oc)
    for e in E:
        t = next(libres); e["desde"] = ahora.date().isoformat(); e["publish_at"] = z(t)
        if len(e["titulo"]) > 60: mal.append(f"{e['id']}: título de {len(e['titulo'])} letras (hasta 60)")
        if not e["titulo"].startswith("TRUCO! "): mal.append(f"{e['id']}: el título no arranca con TRUCO!")
        if not hay_video(e): mal.append(f"{e['id']}: falta {e['archivo']}")
        if not os.path.exists(f"{CANAL}/miniaturas/{e['id']}.jpg"): mal.append(f"{e['id']}: falta la miniatura")
        print(f"{t:%d/%m %H:%M}  {e['id']:14s} {e['titulo']}")
    for m in mal: print("FALTA", m)
    if not a.escribir: print("(solo una vista previa: con --escribir va a la cola)"); return
    if mal: sys.exit("truco: no escribo la cola hasta que esté todo")
    guardar(fq, E + Q if a.largo else Q + E); print(len(E), "en la cola. Salen cuando esto llegue a main.")


def estado(a):
    Q, S = leer(f"{CANAL}/cola.json"), leer(f"{CANAL}/subidos.json"); hoy = z(dt.datetime.now(AR)); fila = []
    for x in Q:
        s = S.get(x["id"]); t = (s or x).get("publish_at") or ""
        if s and t <= hoy: continue
        fila.append((t or "9", x["id"], "en YouTube, programado" if s else "en la cola" if hay_video(x) else "FALTA EL VIDEO", x["titulo"]))
    for t, i, e, ti in sorted(fila): print(f"{dt.datetime.fromisoformat(t.replace('Z', '+00:00')).astimezone(AR):%d/%m %H:%M}" if t != "9" else "sin fecha  ", f"{i:13s} {e:24s} {ti}")
    ids = [x["id"] for x in Q]; print("Partidos sin shorts en la cola:", ", ".join(x["id"] for x in Q if x.get("largo") and not any(i.startswith(x["id"] + "-") for i in ids)) or "ninguno")
    if fila and (u := max([t for t, *_ in fila if t != "9"], default="")): print("Último programado:", f"{dt.datetime.fromisoformat(u.replace('Z', '+00:00')).astimezone(AR):%d/%m %H:%M}")


def main():
    if len(sys.argv) < 2: print(__doc__); return
    ap = argparse.ArgumentParser(prog="truco.py"); s = ap.add_subparsers(dest="c", required=True); o = {}
    for c, p in (("estado", 0), ("corridas", 0), ("reglas", 1), ("voces", 1), ("shorts", 1), ("lanzar", 1), ("traer", 1), ("sonido", 1), ("control", 0), ("miniatura", 1), ("cola", 1)):
        o[c] = s.add_parser(c)
        if p: o[c].add_argument("partido")
    o["voces"].add_argument("--lanzar", action="store_true"); o["shorts"].add_argument("--max", type=int, default=6); o["shorts"].add_argument("--forzar", action="store_true"); o["shorts"].add_argument("--todas", action="store_true")
    o["lanzar"].add_argument("que", choices=("largo", "shorts")); o["lanzar"].add_argument("--lugar", choices=("campo", "parque", "bodegon")); o["lanzar"].add_argument("--igual", action="store_true")
    for x in ("largo", "carpeta", "salida"): o["sonido"].add_argument(x)
    o["control"].add_argument("videos", nargs="+"); o["control"].add_argument("--hoja", default="problemas.jpg")
    o["traer"].add_argument("--largo", action="store_true"); m = o["miniatura"]; m.add_argument("largo"); m.add_argument("--t", default="4.05"); m.add_argument("--cartas", nargs="+"); m.add_argument("--salida")
    q = o["cola"]; q.add_argument("--largo", action="store_true"); q.add_argument("--desde"); q.add_argument("--escribir", action="store_true")
    a = ap.parse_args(); sys.exit(globals()[a.c](a) or 0)


if __name__ == "__main__": main()
