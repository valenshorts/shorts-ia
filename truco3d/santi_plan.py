"""Plan de tomas del estilo Santi (15/12): lo comparten trabajos_santi.py (qué renderizar) y montaje_santi.py (cómo
se arma). Sin bpy.

Idea (copiada de los videos de Santi Fiorino y de la prueba de 12 s):
- Casi todo en PRIMERA PERSONA y con cámara quieta: cuando habla uno, se ve con los ojos del otro (el que habla de
  frente, las cartas del que mira en la mano, abajo). Los pensamientos, con los ojos del que piensa.
- Al tirar: la carta vuela desde la mano del que tira a la mesa, vista por el rival.
- Título de mano y reparto en plano general; presentación del relator con primeros planos y apodos.
- Como la cámara no se mueve, cada imagen se renderiza UNA vez (boca cerrada / abierta); el movimiento lo pone el
  montaje (acercamiento lento, golpe de zoom en los cantos). Las cartas en vuelo sí van cuadro por cuadro.
"""
OTRO = {"claude": "gpt", "gpt": "claude"}
N_VUELO, N_VUELO_LENTA = 10, 20


def pose_key(p):
    return "_".join(f"{k}{v}" for k, v in sorted(p.items())) or "n"


def dur_estimada(texto):
    return 0.35 + 0.3 * len(texto.split()) + 0.15 * texto.count(",")


def imagen(clave, est_jug, **kw):
    """Especificación de render para escena.py."""
    d = {"clave": clave, "jugadas": list(est_jug), "repartido": kw.pop("repartido", True)}
    d.update(kw)
    return d


def pov(dueno, jug, rival_pose, boca, mostradas=()):
    r = OTRO[dueno]
    clave = f"s_{dueno}_J{len(jug)}_{pose_key(rival_pose)}_b{boca}" + (f"_M{''.join(mostradas)}" if mostradas else "")
    return imagen(clave, jug, cam=f"POVS_{dueno}", boca={r: boca}, pose={r: rival_pose}, mostradas=list(mostradas))


def armar(G, tiempos=None, voces_ok=False):
    """Devuelve (segmentos, imagenes). Cada segmento: dict con tipo, t0, t1 y 'cuadros' = lista de
    (desde_t, clave_boca_cerrada, clave_boca_abierta); vuelo = lista de claves por cuadro."""
    tiempos = tiempos or {}
    def dur(i, texto):
        return tiempos[str(i)]["dur"] if str(i) in tiempos else dur_estimada(texto)
    EV = G["eventos"]
    orden = [e["carta"] for e in EV if e.get("accion") == "tirar"]
    segs, imgs = [], {}
    def usar(*specs):
        for s in specs:
            imgs[s["clave"]] = s
        return [s["clave"] for s in specs]
    t, est = 0.0, 0
    mos = []                          # cartas del tanto ya mostradas en la mesa
    puntos = dict(G.get("puntos_inicio", {"claude": 0, "gpt": 0}))
    repartido = not any(e.get("accion") == "repartir" for e in EV)
    wide_pre = imagen("s_wide_pre", [], cam="WIDE", repartido=False)
    wide_d = imagen("s_wide_D", [], cam="WIDE", repartido=True)

    def pensamiento(q, texto, clave_voz, jug):
        nonlocal t
        d = dur(clave_voz, texto)
        r = OTRO[q]
        k = usar(pov(q, jug, {"mirada": 1}, 0, mos))[0]
        segs.append(dict(tipo="pensamiento", quien=q, texto=texto, i=clave_voz, t0=t, voz0=t + 0.25,
                         t1=t + d + 0.55, cuadros=[(t, k, k)], puntos=dict(puntos), est=len(jug)))
        t += d + 0.55

    for i, e in enumerate(EV):
        i = e.get("idx", i)          # 16/12: clave de voz fija (insertar una línea nueva no corre las voces hechas)
        jug = orden[:est]
        if e.get("tipo") == "titulo":
            k = usar(wide_d if repartido else wide_pre)[0]
            d = G.get("dur_titulo", 1.4)
            segs.append(dict(tipo="titulo", t0=t, t1=t + d, cuadros=[(t, k, k)], puntos=dict(puntos), est=est))
            t += d
            continue
        if e.get("tipo") == "cierre":
            gan = G.get("ganador", "claude")
            per = OTRO[gan]
            a = usar(imagen("s_final_a", orden, cam="WIDE", boca={gan: 1}, pose={gan: {"salto": 1, "sonrisa": 1},
                                                                             per: {"sudor": 1, "mirada": 1}}))[0]
            b = usar(imagen("s_final_b", orden, cam="WIDE", boca={gan: 0}, pose={gan: {"salto": 0, "sonrisa": 1},
                                                                             per: {"sudor": 1, "mirada": 1}}))[0]
            segs.append(dict(tipo="cierre", t0=t, t1=t + 3.4, cuadros=[(t, a, b)], puntos=dict(puntos), est=est))
            t += 3.4
            continue
        q = e["quien"]
        if q == "narrador":
            d = dur(i, e["texto"])
            pl = e.get("plano", "wide_pre")
            if pl.startswith("cu_"):
                quien = pl[3:]
                k = usar(imagen(f"s_cu_{quien}", [], cam=f"CU_{quien}", repartido=False,
                                pose={quien: {"sonrisa": 1}}))[0]
            elif pl == "mesa":
                k = usar(imagen("s_mesa_vacia", [], cam="MESA", repartido=False))[0]
            else:
                k = usar(wide_pre)[0]
            segs.append(dict(tipo="narra", quien=q, texto=e["texto"], i=i, t0=t, voz0=t + 0.15, t1=t + d + 0.45,
                             cuadros=[(t, k, k)], rotulo=e.get("rotulo"), plano=pl, puntos=dict(puntos), est=0))
            t += d + 0.45
            continue
        if e.get("pensamiento_antes"):
            pensamiento(q, e["pensamiento_antes"], 300 + i, jug)
        r = OTRO[q]
        d = dur(i, e["texto"])
        pose_q = e.get("pose", {})
        seg = dict(tipo="linea", quien=q, texto=e["texto"], i=i, t0=t, voz0=t + 0.05, canto=e.get("canto"),
                   tension=e.get("tension", 0), puntos=dict(puntos), est=est, cuadros=[])
        largo = d + 0.22
        if e.get("accion") == "repartir" or not repartido:
            # todavía no hay cartas repartidas: plano general (las cartas en pantalla, recién después del reparto)
            k = usar(wide_pre)[0]
            seg["cuadros"] = [(t, k, k)]
            seg["sin_cartas"] = True
        elif e.get("accion") == "mostrar":
            # 16/12: tantos en mesa. El que ganó el envido baja las cartas que no jugó; recién ahí se anotan
            mo = e.get("cartas", [])
            b0, b1 = usar(pov(r, jug, pose_q, 0, mo), pov(r, jug, pose_q, 1, mo))
            seg["cuadros"] = [(t, b0, b1)]
            seg["mostrar"] = mo
            mos = list(mo)            # quedan boca arriba en la mesa hasta el final de la mano
            seg["tanto"] = e.get("tanto")
        else:
            b0, b1 = usar(pov(r, jug, pose_q, 0, mos), pov(r, jug, pose_q, 1, mos))
            seg["cuadros"] = [(t, b0, b1)]
        if e.get("accion") == "tirar":
            c = e["carta"]
            lenta = e.get("lenta", 0)
            nfr = N_VUELO_LENTA if lenta else N_VUELO
            t_tiro = t + max(0.45, d * (0.25 if lenta else 0.35))
            vuelo = 1.4 if lenta else 0.45
            claves = usar(*[imagen(f"s_vuelo_{r}_{c}_{f}", jug, cam=f"POVS_{r}", vuelo={"carta": c, "t": f / (nfr - 1)},
                                   pose={q: pose_q}) for f in range(nfr)])
            seg.update(tira=c, t_tiro=t_tiro, dur_vuelo=vuelo, vuelo=claves, lenta=lenta)
            est += 1
            jug2 = orden[:est]
            b0, b1 = usar(pov(r, jug2, pose_q, 0, mos), pov(r, jug2, pose_q, 1, mos))
            seg["cuadros"].append((t_tiro + vuelo, b0, b1))
            largo = max(largo, (t_tiro - t) + vuelo + (0.9 if lenta else 0.45))
        if e.get("canto"):
            largo = max(largo, 1.5)
        if e.get("tension"):
            # reacción: con los ojos del que cantó, el otro transpira
            k = usar(pov(q, orden[:est], {"sudor": 1, "mirada": 1}, 0, mos))[0]
            seg["reaccion"] = (t + largo, k)
            largo += 0.7
        seg["t1"] = t + largo
        segs.append(seg)
        t += largo
        if e.get("puntos"):
            for k_, v in e["puntos"].items():
                puntos[k_] += v          # 16/12: el truco suma entero aunque pase de 15
            seg["puntos_nuevos"] = dict(puntos)
        if e.get("pensamiento"):
            pensamiento(q, e["pensamiento"], 600 + i, orden[:est])
        if e.get("accion") == "repartir":
            claves = usar(*[imagen(f"s_reparto_{f}", [], cam="WIDE", repartido=False, reparto_t=f / 13, lowres=True)
                            for f in range(14)])
            segs.append(dict(tipo="reparto", t0=t, t1=t + 1.5, vuelo=claves, puntos=dict(puntos), est=0))
            t += 1.5
            repartido = True
    return segs, imgs, t
