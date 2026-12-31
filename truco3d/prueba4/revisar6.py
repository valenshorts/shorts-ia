"""Revisor de jugadas con todo a la vista, como lo ve el espectador (23/12, Valentín: "no saben jugar muy bien").

Mira un partido ya jugado y marca cada jugada que en el video se vería mal, aunque a ciegas fuera razonable. Para el
video se usa un partido con CERO marcas.   python3 revisar6.py partido.json [...]
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import partido6 as P6
rank, EQ, R2 = P6.rank, P6.EQ, P6.R2
OTRO = P6.OTRO_EQ

def fuerza(cs):
    r = sorted((rank(c) for c in cs), reverse=True) + [0, 0]
    return r

def revisar(P):
    fl, a = [], P["a"]
    ini_ = 0
    pts = dict(P.get("inicio") or {"A": 0, "B": 0})
    for m in P["manos"]:
        ev, n = m["eventos"], m["n"]
        quedan = {p: list(m["cartas"][p]) for p in m["act"]}
        socios = {q: [p for p in m["act"] if EQ[p] == EQ[q] and p != q] for q in m["act"]}
        fin = next((e["quien"] for e in ev if e["tipo"] == "puntos" and e.get("por") != "envido"), None)
        sena = {}                      # (quien ve, de quien) -> cartas señadas
        nariz = set()
        trick, bz, nt = [], [], 1
        val, quiere, ult = 1, None, None
        dicho = {}
        env_puntos = next(((e["quien"], e["suma"]) for e in ev if e["tipo"] == "puntos" and e["por"] == "envido"), None)
        env_hecho = False
        # 24/12 (Valentín): el que fue a la pesca, cuando el rival canta el envido, se lo sube. "Quiero" y nada más, no
        for i, e in enumerate(ev):
            if e.get("pesca"):
                r = [x for x in ev[i:] if x["tipo"] in ("canto", "quiero", "no_quiero", "respuesta_doble")]
                pico = next((j for j, x in enumerate(r) if x["tipo"] == "canto" and "ENVIDO" in x["canto"] and EQ[x["quien"]] != EQ[e["quien"]]), None)
                alcanza = pico is not None and pts[EQ[e["quien"]]] + {"ENVIDO": 2, "REAL ENVIDO": 3}.get(r[pico]["canto"], 0) >= a
                if pico is not None and r[pico]["canto"] != "FALTA ENVIDO" and not alcanza:
                    s = r[pico + 1] if pico + 1 < len(r) else {}
                    if not (s.get("tipo") == "canto" and "ENVIDO" in s["canto"] and EQ[s["quien"]] == EQ[e["quien"]]):
                        fl.append((n, "fue a la pesca, el rival picó y no le subió el envido", s.get("quien", e["quien"]), 3))
        # 24/12 (Valentín): la cadena de envidos, con sus mínimos para querer y para subir, y lo que vale
        cad, dic = [], {}
        val_ = lambda: P6.falta_de(pts, a, m["duelo"]) if "falta envido" in cad else sum({"envido": 2, "envido envido": 2, "real envido": 3}[c] for c in cad)
        for i, e in enumerate(ev):
            t, q = e["tipo"], e["quien"]
            if t == "responde_tantos":
                dic[q] = {"anio_nuevo": 30, "algo": 26, "navidad": 24}.get(e["codigo"], 0)
                if e.get("pesca"): dic[q] = 30
            if t == "canto" and e["canto"].lower() in ("envido", "envido envido", "real envido", "falta envido") or (t in ("quiero", "no_quiero") and cad and not any(x["tipo"] in ("quiero", "no_quiero") for x in ev[:i] if ev.index(x) > ini_)):
                eq = EQ[q]; mano = int(EQ[m["mano"]] == eq)
                tiene = max([m["envido"][q]] + [dic.get(p, 0) for p in socios[q]] + [m["envido"][p] for p in socios[q] if dic.get(p, 0) >= 26])
                if t == "canto":
                    c = e["canto"].lower()
                    if not cad: ini_ = i
                    cad.append(c)
                    if c != "envido" and not e.get("farol") and e.get("marca") not in ("le_falta_uno", "pesca") and pts[OTRO[eq]] < a - 1 and tiene < P6.minimo_sube(c, val_(), mano, m["duelo"]):
                        fl.append((n, f"subió a {c} con {tiene}" + (" siendo mano" if mano else " sin ser mano"), q, 3))
                else:
                    no = max(1, sum({"envido": 2, "envido envido": 2, "real envido": 3, "falta envido": 0}[c] for c in cad[:-1]))
                    regala = pts[OTRO[eq]] + no >= a
                    mi = P6.minimo_quiere(cad, val_(), mano)
                    if t == "quiero" and tiene < mi and not regala and pts[OTRO[eq]] < a - 1:
                        fl.append((n, f"quiso {' + '.join(cad)} con {tiene}", q, 3))
                    if t == "no_quiero" and m["envido"][q] >= max(mi, 28):
                        fl.append((n, f"no quiso {' + '.join(cad)} con {m['envido'][q]}", q, 3))
                    if t == "no_quiero" and regala: fl.append((n, "dijo que no al envido y con eso perdía el partido", q, 3))
        for x in ev:
            if x["tipo"] == "puntos" and x["por"] == "envido":
                cad = x["cadena"]
                bien = val_() if x["querido"] else max(1, sum({"envido": 2, "envido envido": 2, "real envido": 3, "falta envido": 0}[c] for c in cad[:-1]))
                if x["suma"] != bien: fl.append((n, f"PUNTOS: {' + '.join(cad)} {'querido' if x['querido'] else 'no querido'} suma {x['suma']} y tenía que sumar {bien}", x["quien"], 9))
        # 25/12 (Valentín, 9:45 del a6e): "tengo algo" y nadie cantó ni preguntó "¿lo canto entonces?"
        for i, e in enumerate(ev):
            if e["tipo"] == "responde_tantos" and e["codigo"] in ("algo", "anio_nuevo") and not e.get("pesca"):
                if not any((x["tipo"] == "canto" and "ENVIDO" in x["canto"]) or x["tipo"] == "pregunta_canto" for x in ev):
                    fl.append((n, "dijo que tenía algo y nadie cantó ni le preguntó", e["quien"], 3))
        i33 = next((i for i, x in enumerate(ev) if x["tipo"] in ("tanto", "son_mejores") and x["tanto"] == 33), None)
        if i33 is not None and any(x["tipo"] == "paso" for x in ev[i33:]): fl.append((n, "alguien dijo paso después de 33", None, 9))
        for i, e in enumerate(ev):
            t, q = e["tipo"], e["quien"]
            def F(txt, peso=1):
                fl.append((n, txt, q, peso))
            b = dict(pts)
            if env_hecho and env_puntos:
                b[env_puntos[0]] += env_puntos[1]
            if t == "sena" and not e.get("mentira"):
                for p in e["a"]:
                    if e["carta"]: sena.setdefault((p, q), []).append(e["carta"])
                    else: nariz.add((p, q))
            elif t == "responde_tantos":
                dicho[q] = {"anio_nuevo": 30, "algo": 26, "navidad": 24}.get(e["codigo"], 0)
            elif t == "tirar":
                c, eq = e["carta"], EQ[q]
                otras = [x for x in quedan[q] if x != c]
                resto = []
                for e2 in ev[i + 1:]:
                    if e2["tipo"] == "tirar" and e2["baza"] == e["baza"]: resto.append((e2["quien"], e2["carta"]))
                    if e2["tipo"] in ("baza", "al_mazo", "puntos"): break
                gb = next((e2["gana"] for e2 in ev[i + 1:] if e2["tipo"] == "baza" and e2["n"] == e["baza"]), None)
                if gb is None and any(e2["tipo"] == "al_mazo" and EQ[e2["quien"]] == eq for e2 in ev[i + 1:]):
                    gb = OTRO[eq]
                todo = trick + resto
                riv = max([rank(cc) for p, cc in todo if EQ[p] != eq] or [0])
                mia = max([rank(cc) for p, cc in todo if EQ[p] == eq] or [0])
                antes_r = max([rank(cc) for p, cc in trick if EQ[p] != eq] or [0])
                antes_m = max([rank(cc) for p, cc in trick if EQ[p] == eq] or [0])
                ultimo = len(trick) == len(m["act"]) - 1
                # 1. perder esta baza era perder la mano, y tenía una que la ganaba (La Calladita, mano 16 del a6b)
                pre = [x if x != "parda" else None for x in bz]
                necesita = P6.resolver(pre + [OTRO[eq]], EQ[m["mano"]]) == OTRO[eq]
                if gb == "parda" and P6.resolver(pre + [None], EQ[m["mano"]]) == OTRO[eq] and any(rank(x) > riv for x in otras):
                    F(f"carta: tiró {c}, empardó y con {[x for x in otras if rank(x) > riv][0]} seguía viva la mano", 3)
                if gb == OTRO[eq] and any(rank(x) > riv for x in otras):
                    cual = [x for x in otras if rank(x) > riv][0]
                    if necesita:
                        F(f"carta: tiró {c} y tenía {cual}, que ganaba la baza y salvaba la mano", 3)
                    elif trick and fin == OTRO[eq] and rank(cual) <= 10 and rank(c) <= 7 and e["baza"] == 1 and ultimo:
                        F(f"carta: último de la baza, tiró {c} y con {cual} la ganaba", 2)
                # 1b. 25/12 (minuto 10 del a6e): pardar la primera sin el ancho de espada, teniendo con qué ganarla
                if e["baza"] == 1 and trick and antes_r > antes_m and rank(c) == antes_r and any(rank(x) > antes_r for x in otras):
                    if "1e" not in m["cartas"][q] and not any("1e" in v_ for (a_, b_), v_ in sena.items() if a_ == q and b_ in socios[q]):
                        F(f"pardó la primera con {c} sin el ancho de espada y tenía {[x for x in otras if rank(x) > antes_r][0]}", 3)
                # 2. desperdicio: último, y con una más chica ganaba igual / ya la tenía ganada el compañero
                if ultimo and rank(c) > antes_r and antes_m < rank(c):
                    if antes_m > antes_r and any(rank(x) < rank(c) for x in otras):
                        F(f"desperdicio: su equipo ya ganaba la baza y tiró {c}", 2)
                    elif any(antes_r < rank(x) < rank(c) for x in otras):
                        F(f"desperdicio: tiró {c} y le alcanzaba con otra", 2)
                # 3. gastó una brava arriba de una de su equipo que ya ganaba
                if rank(c) >= 11 and antes_m > max(antes_r, 8) and riv < antes_m and any(rank(x) < rank(c) for x in otras):
                    F(f"desperdicio: tiró {c} y la baza ya era de su equipo", 2)
                # 3b. una brava en la primera cuando alcanzaba con otra (el ancho de espada contra un 5)
                if e["baza"] == 1 and trick and rank(c) >= 11 and antes_r < 9 and any(max(antes_r, antes_m) < rank(x) < rank(c) for x in otras):
                    F(f"desperdicio: tiró {c} contra poco", 2)
                # 4. en una baza que ya no podía ganar, no tiró la más chica
                if ultimo and rank(c) < antes_r and any(rank(x) < rank(c) for x in otras):
                    F(f"desperdicio: no ganaba y tiró {c}", 2)
                # 5. abre la primera con una brava teniendo otras
                if not trick and e["baza"] == 1 and rank(c) >= 11 and min(rank(x) for x in otras) <= 9:
                    F(f"abrió con {c}", 1)
                quedan[q].remove(c)
                trick.append((q, c))
            elif t == "baza":
                bz.append(e["gana"]); trick = []
            elif t == "gana_tanto":
                env_hecho = True
            elif t == "canto":
                eq = EQ[q]
                if "ENVIDO" in e["canto"]:
                    ult = e
                    sabe = max([m["envido"][q]] + [27 for p in socios[q] if (q, p) in nariz] + [dicho.get(p, 0) for p in socios[q]])
                    if not e.get("farol") and e.get("marca") != "le_falta_uno":
                        real = max([m["envido"][q]] + [m["envido"][p] for p in socios[q]])
                        if real < 25: F(f"cantó {e['canto']} con {real}", 2)
                    if e["canto"] == "FALTA ENVIDO" and e.get("marca") != "le_falta_uno" and not e.get("farol") and max(m["envido"][x] for x in [q] + socios[q]) < 28:
                        F("falta envido con poco", 2)
                if "TRUCO" in e["canto"] or "CUATRO" in e["canto"]:
                    if P6.CB.al_ultimo_4(len(bz), [dict(trick).get(p) for p in m["act"] if EQ[p] != eq]):
                        F(f"{e['canto']} al último 4", 9)
                    if "ENVIDO" not in e["canto"]: ult = e
                    aprieta = b[OTRO[eq]] + (val if e["canto"] != "TRUCO" else 1) >= a      # si pierde la mano pierde el partido: se canta con lo que sea
                    if e["canto"] != "ENVIDO Y TRUCO" and e.get("marca") not in ("apretar", "sin_nada", "asusta") and not e.get("farol") and not aprieta:
                        sen = [c for p in socios[q] for c in sena.get((q, p), []) if c in quedan[p]]
                        cs = quedan[q] + sen
                        r = fuerza(cs)
                        mesa = max([rank(c) for p, c in trick if EQ[p] == eq] or [0]) if trick else 0
                        gan = bz.count(eq)
                        if not (r[0] >= 11 or (r[0] >= 9 and r[1] >= 9) or (r[0] >= 9 and (gan or mesa >= 9)) or e.get("chance", 0) >= 0.9):
                            F(f"{e['canto']} con poco: {quedan[q]} {sen}", 3)
                        # con todo a la vista: ¿el equipo realmente tenía con qué?
                        top_r = max([rank(c) for p in m["act"] if EQ[p] != eq for c in quedan[p]] or [0])
                        top_m = max([rank(c) for p in m["act"] if EQ[p] == eq for c in quedan[p]] + [mesa])
                        if top_m < top_r - 3 and not gan and e["canto"] != "TRUCO":
                            F(f"{e['canto']} con todo en contra", 2)
                    # subir o mentir cuando, si se la quieren y pierde, se termina el partido (y no estaba perdido igual)
                    vq = {"TRUCO": 2, "QUIERO RETRUCO": 3, "QUIERO VALE CUATRO": 4}.get(e["canto"], 2)
                    if fin == OTRO[eq] and b[OTRO[eq]] + vq >= a > b[OTRO[eq]] + (val if e["canto"] != "TRUCO" else 1) and e.get("chance", 1) < 0.7:
                        F(f"{e['canto']} que podía regalar el partido", 3)
            elif t in ("quiero", "no_quiero") and ult:
                eq = EQ[q]
                desesp = b[OTRO[eq]] + val >= a
                if "ENVIDO" in ult["canto"] and ult["canto"] != "ENVIDO Y TRUCO":
                    sabe = max([m["envido"][q]] + [27 for p in socios[q] if (q, p) in nariz] + [dicho.get(p, 0) for p in socios[q]])
                    if t == "no_quiero" and m["envido"][q] >= 29 and b[eq] < a - 1 and ult["canto"] == "ENVIDO": F(f"no quiso {ult['canto']} con {m['envido'][q]}", 2)
                    if t == "no_quiero" and m["envido"][q] >= 27 and ult["canto"] == "ENVIDO": F(f"no quiso el envido con {m['envido'][q]}", 2)
                    real = max(m["envido"][x] for x in [q] + socios[q])
                    if t == "quiero" and sabe < 26 and not desesp and b[OTRO[eq]] < a - 1: F(f"quiso {ult['canto']} con {sabe}", 2)
                else:
                    sen = [c for p in socios[q] for c in sena.get((q, p), []) if c in quedan[p]]
                    r = fuerza(quedan[q] + sen)
                    if t == "no_quiero":
                        if r[0] >= 13 and len(bz) < 2 and OTRO[eq] not in bz: F(f"no quiso con {quedan[q]} {sen}", 3)
                        elif r[0] >= 12 and r[1] >= 9 and OTRO[eq] not in bz: F(f"no quiso con {quedan[q]} {sen}", 3)
                        if desesp: F("dijo que no y perdía el partido", 3)
                    else:
                        val = {"TRUCO": 2, "QUIERO RETRUCO": 3, "QUIERO VALE CUATRO": 4}.get(ult["canto"], val)
                        # 25/12 (10:40 del a6e): con una brava y dos muertas no se quiere
                        if not desesp and e.get("chance", 1) < 0.75 and P6.una_brava_sola(quedan[q], sen, eq in bz or "parda" in bz or (trick and EQ[max(trick, key=lambda x: rank(x[1]))[0]] == eq and max(rank(x[1]) for x in trick) >= 10)):
                            F(f"quiso con una sola buena {quedan[q]} {sen}", 3)
                        if r[0] < 9 and not desesp and quedan[q] and e.get("chance", 1) < 0.75: F(f"quiso sin cartas {quedan[q]} {sen}", 3)
        pts = dict(m["marcador"])
    return fl

def peso(fl): return sum(x[3] for x in fl)

if __name__ == "__main__":
    for f in sys.argv[1:]:
        r = revisar(json.load(open(f)))
        print(f, len(r), "marcas")
        for x in r: print("   mano %d · %s · %s" % (x[0], x[2], x[1]))
