import json, sys, os
# uso: python3 trabajos.py guion.json carpeta_renders salida_dir
G = json.load(open(sys.argv[1]))
O = os.path.abspath(sys.argv[2])
SAL = sys.argv[3]
orden = [e["carta"] for e in G["eventos"] if e.get("accion") == "tirar"]
def jug(k): return orden[:k]
T, vistos = [], set()
def add(d):
    if d["out"] not in vistos:
        vistos.add(d["out"]); T.append(d)
def pose_key(p): return "_".join(f"{k}{v}" for k, v in sorted(p.items())) or "n"
# partido completo: los primeros planos (y los planos generales sin cartas jugadas) se renderizan UNA vez en
# CU_DIR y se comparten entre todas las manos (en los primeros planos no se ven las cartas de la mesa).
CU_DIR = os.environ.get("CU_DIR")
if G.get("set") == "patio":
    CU_DIR = None     # en el patio los primeros planos muestran la mesa (y el mazo cambia de lado): van por mano y por jugada
def cu(q, est, pose, boca):
    if CU_DIR:
        out = f"{CU_DIR}/cu_{q}_J0_{pose_key(pose)}_{boca}.png"
        add({"out": out, "cam": f"CU_{q}", "jugadas": [], "repartido": True, "boca": {q: boca}, "pose": {q: pose}})
        return out
    out = f"{O}/cu_{q}_J{est}_{pose_key(pose)}_{boca}.png"
    add({"out": out, "cam": f"CU_{q}", "jugadas": jug(est), "repartido": True, "boca": {q: boca}, "pose": {q: pose}})
    return out
GEN = CU_DIR or O
est = 0
plan = []
for i, e in enumerate(G["eventos"]):
    if e.get("quien") == "narrador":
        if e.get("rotulo"):
            for bb in (0, 1):
                cu(e["rotulo"]["q"], 0, {"sonrisa": 1}, bb)
        continue
    if "texto" not in e:
        continue
    q, p = e["quien"], e.get("pose", {})
    for b in (0, 1):
        cu(q, est, p, b)
    if e.get("pensamiento_antes") or e.get("pensamiento"):
        cu(q, est, dict(p, mirada=1), 0)
        if G.get("formato") == "h":      # punto de vista del que piensa: el rival enfrente y sus cartas en primer plano
            for jj in sorted({est, est + (1 if e.get("accion") == "tirar" else 0)}):
                add({"out": f"{O}/pov_{q}_J{jj}.png", "cam": f"POV_{q}", "jugadas": jug(jj), "repartido": True})
    if e.get("sena"):
        cu(q, est + 1, {"ceja": -1, "sonrisa": 1}, 0)
    if e.get("tension"):              # reacción del otro: transpira
        otro = "gpt" if q == "claude" else "claude"
        cu(otro, est, {"sudor": 1, "mirada": 1}, 0)
    if e.get("accion") == "tirar":
        c = e["carta"]
        n = 24 if e.get("lenta") else 9
        cam = "MESA_BAJA" if e.get("lenta") else "MESA"
        for f in range(n):
            add({"out": f"{O}/vuelo_{c}_{f}.png", "cam": cam, "jugadas": jug(est), "repartido": True,
                 "vuelo": {"carta": c, "t": f / (n - 1)}, "lowres": not e.get("lenta")})
        est += 1
        add({"out": f"{O}/mesa_J{est}.png", "cam": "MESA", "jugadas": jug(est), "repartido": True})
        if e.get("lenta"):
            add({"out": f"{O}/baja_J{est}.png", "cam": "MESA_BAJA", "jugadas": jug(est), "repartido": True})
# el tanto se muestra EN LA MESA (Valentín, 09/12: "que sea como una partida normal")
if G.get("mesa_mostrar"):
    cartas_m = G["mesa_mostrar"].get("claude", []) + G["mesa_mostrar"].get("gpt", [])
    add({"out": f"{O}/mostrar.png", "cam": "MESA", "jugadas": cartas_m, "repartido": True})
# planos generales y reparto
add({"out": f"{GEN}/wide_pre.png", "cam": "WIDE", "jugadas": [], "repartido": False})
add({"out": f"{GEN}/wide_D0.png", "cam": "WIDE", "jugadas": [], "repartido": True})
add({"out": f"{GEN}/mesa_J0.png", "cam": "MESA", "jugadas": [], "repartido": True})
if any(e.get("tipo") == "cierre" for e in G["eventos"]):
    GAN = G.get("ganador", "claude")
    PER = "gpt" if GAN == "claude" else "claude"
    add({"out": f"{O}/wide_final.png", "cam": "WIDE", "jugadas": orden, "repartido": True, "boca": {GAN: 1},
         "pose": {GAN: {"salto": 1, "sonrisa": 1}, PER: {"sudor": 1, "mirada": 1}}})
    add({"out": f"{O}/wide_final2.png", "cam": "WIDE", "jugadas": orden, "repartido": True, "boca": {GAN: 0},
         "pose": {GAN: {"salto": 0, "sonrisa": 1}, PER: {"sudor": 1, "mirada": 1}}})
# portada (montaje v3): los dos discos en el momento del canto del cold open
if G.get("cold_open") is not None:
    co = G["eventos"][G["cold_open"]]
    k_co = len([e for e in G["eventos"][:G["cold_open"]] if e.get("accion") == "tirar"])
    otro_co = "gpt" if co["quien"] == "claude" else "claude"
    add({"out": f"{O}/wide_cold.png", "cam": "WIDE", "jugadas": jug(k_co), "repartido": True, "boca": {co["quien"]: 1},
         "pose": {co["quien"]: co.get("pose", {}), otro_co: {"sudor": 1, "mirada": 1}}})
for f in range(14):
    add({"out": f"{GEN}/reparto_{f}.png", "cam": "WIDE", "jugadas": [], "repartido": False, "reparto_t": f / 13, "lowres": True})
alta = [t for t in T if not t.get("lowres")]
baja = [t for t in T if t.get("lowres")]
json.dump(alta, open(os.path.join(SAL, "trab_alta.json"), "w"))
json.dump(baja, open(os.path.join(SAL, "trab_baja.json"), "w"))
print(len(alta), len(baja))
