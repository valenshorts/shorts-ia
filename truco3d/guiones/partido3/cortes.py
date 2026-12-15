"""Shorts verticales del partido 3 (el largo de 6:37, gana ChatGPT 15-8): manos 7, 8 y 9, mismo patio, mismas voces.

Uso (desde la raíz del repo): python3 truco3d/guiones/partido3/cortes.py
  → truco3d/guiones/partido3v/mNN.json (vertical, render nativo 1080x1920, estilo minimal como el largo)
  → demo/truco/partido3v/voces (las voces del largo renumeradas: no se gasta ElevenLabs)
Después: workflow "Truco partido en 1080 (render repartido)" con partido=partido3v y sueltos=si.
"""
import json, os, shutil

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
AQUI = os.path.dirname(os.path.abspath(__file__))
DST = os.path.join(REPO, "truco3d", "guiones", "partido3v")
VOZ_ORIG = os.path.join(REPO, "demo", "truco", "partido3", "voces")
VOZ_DST = os.path.join(REPO, "demo", "truco", "partido3v", "voces")

# cold open: el canto que abre el Short; sin_pensar: pensamientos que se sacan y sacar: eventos enteros que se sacan
# (índices del guion del largo), para que el Short quede en ~50 s
CORTES = {
    7: {"cold": "VALE CUATRO", "sub": "VALE CUATRO CONTRA LAS BRAVAS", "etiqueta": "MANO 7", "sin_pensar": [2, 3, 6, 8], "sacar": [1]},
    8: {"cold": "FALTA ENVIDO", "sub": "EL ENVIDO ESTÁ PRIMERO", "etiqueta": "12 A 7", "sin_pensar": [], "sacar": []},
    9: {"cold": "FALTA ENVIDO", "sub": "LA ÚLTIMA MANO", "etiqueta": "13 A 8", "sin_pensar": [], "sacar": []},
}

os.makedirs(DST, exist_ok=True)
shutil.rmtree(VOZ_DST, ignore_errors=True)
os.makedirs(VOZ_DST)
t_orig = json.load(open(os.path.join(VOZ_ORIG, "tiempos.json")))
t_nuevo = {}
for gi, (n, c) in enumerate(sorted(CORTES.items()), 1):
    g = json.load(open(os.path.join(AQUI, f"m{n:02d}.json")))
    g.pop("formato", None)
    g.pop("intro", None)
    g["render"] = {"alta": [1080, 1920, 32], "baja": [1080, 1920, 12]}
    g["base"] = f"partido3_v{n:02d}"
    g["subtitulo"] = c["sub"]
    g["dur_titulo"] = 1.2
    for i in c["sin_pensar"]:
        g["eventos"][i].pop("pensamiento_antes", None)
    for e in g["eventos"]:                       # sin saltos: en vertical la cara sube y queda debajo del anotador
        if e.get("pose", {}).pop("salto", None) is not None and not e["pose"]:
            e.pop("pose")
    nuevo = {}                                   # índice del largo → índice en el Short
    for i in range(len(g["eventos"])):
        if i not in c["sacar"]:
            nuevo[i] = len(nuevo)
    g["eventos"] = [e for i, e in enumerate(g["eventos"]) if i in nuevo]
    g["probabilidad"] = [[min(v for k, v in nuevo.items() if k >= i0), pr] for i0, pr in g["probabilidad"]]
    idx = next(i for i, e in enumerate(g["eventos"]) if e.get("canto") == c["cold"])
    g["cold_open"] = idx
    g["etiqueta_cold"] = c["etiqueta"]
    json.dump(g, open(os.path.join(DST, f"m{n:02d}.json"), "w"), ensure_ascii=False, indent=1)
    # voces: en el largo la mano n es la guion n+1 (m00 es la intro); acá es la gi
    for k, v in t_orig.items():
        if int(k) // 1000 == n + 1:
            i = int(k) % 1000
            off, ev = (i // 300) * 300, i % 300
            if ev not in nuevo or (off == 300 and ev in c["sin_pensar"]):
                continue
            nk = gi * 1000 + off + nuevo[ev]
            shutil.copy(os.path.join(VOZ_ORIG, f"{int(k):02d}.wav"), os.path.join(VOZ_DST, f"{nk:02d}.wav"))
            t_nuevo[str(nk)] = v
    print(f"m{n:02d}: cold open en el evento {idx} ({c['cold']})")
json.dump(t_nuevo, open(os.path.join(VOZ_DST, "tiempos.json"), "w"), ensure_ascii=False)
print(len(t_nuevo), "voces copiadas")
