"""Cortes verticales (Shorts) del partido 2: la misma mano, con el mismo set del patio y las mismas voces.

Uso: python3 truco3d/guiones/partido2/cortes.py  → escribe v03.json, v08.json, v09.json (formato vertical, montaje v3).
Después: copiar las voces de la mano horizontal y correr hacer.py <v>.json render / final con CU_DIR=…/partido2v_cu.
"""
import json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
CORTES = {
    3: {"cold": "VALE CUATRO", "sub": "VALE CUATRO EN EL PATIO", "etiqueta": "MANO 3"},
    8: {"cold": "RETRUCO", "sub": "LA REMONTADA", "etiqueta": "MANO 8"},
    9: {"cold": "ENVIDO", "sub": "LA ÚLTIMA MANO", "etiqueta": "13 A 12"},
}
for n, c in CORTES.items():
    g = json.load(open(os.path.join(AQUI, f"m{n:02d}.json")))
    g.pop("formato", None)
    g["base"] = f"partido2_v{n:02d}"
    g["subtitulo"] = c["sub"]
    g["dur_titulo"] = 1.2
    idx = next(i for i, e in enumerate(g["eventos"]) if e.get("canto") == c["cold"])
    g["cold_open"] = idx
    g["etiqueta_cold"] = c["etiqueta"]
    g["voces_de"] = f"partido2_m{n:02d}"
    if n != 9:
        g["eventos"] = [e for e in g["eventos"] if e.get("tipo") != "cierre"]
    json.dump(g, open(os.path.join(AQUI, f"v{n:02d}.json"), "w"), ensure_ascii=False, indent=1)
    print(f"v{n:02d}: cold open en el evento {idx} ({c['cold']})")
