"""Trabajos de render del estilo Santi (mismo uso que trabajos.py, lo llama hacer.py si el guion tiene
"estilo_video": "santi"): python3 trabajos_santi.py guion.json carpeta_renders salida_dir"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import santi_plan

G = json.load(open(sys.argv[1]))
O = os.path.abspath(sys.argv[2])
SAL = sys.argv[3]
_, imgs, total = santi_plan.armar(G)
alta, baja = [], []
for clave, spec in sorted(imgs.items()):
    tr = {k: v for k, v in spec.items() if k != "clave"}
    tr["out"] = f"{O}/{clave}.png"
    (baja if tr.pop("lowres", False) else alta).append(tr)
json.dump(alta, open(os.path.join(SAL, "trab_alta.json"), "w"))
json.dump(baja, open(os.path.join(SAL, "trab_baja.json"), "w"))
print(len(alta), len(baja), f"(~{total:.0f} s de video)")
