"""Dónde empieza y cuánto dura cada mano dentro del largo de un partido estilo Santi (sin renderizar nada).
Uso: python3 truco3d/canal/tiempos_manos.py <partido>  → [[mNN, desde_s, dura_s], ...]"""
import json, glob, os, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import santi_plan
P = sys.argv[1]
G = sorted(glob.glob(f"{R}/truco3d/guiones/{P}/m*.json"))
t = json.load(open(f"{R}/demo/truco/{P}/voces/tiempos.json"))
acc = 0; out = []
for gi, g in enumerate(G, 1):
    mio = {str(int(k) % 1000): v for k, v in t.items() if int(k) // 1000 == gi}
    _, _, T = santi_plan.armar(json.load(open(g)), mio)
    T = int((T + 0.3) * 24) / 24
    out.append((g[-8:-5], round(acc, 3), round(T, 3))); acc += T
print(json.dumps(out)); print("total", acc)
