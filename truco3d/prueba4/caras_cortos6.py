"""Caras limpias (sin anotador, paneles ni subtítulos) de los shorts del a 6, para las portadas: python3 caras_cortos6.py <carpeta>
Usa los renders verticales de R6. Segundos del partido en CARAS (la cara y el gesto de cada portada)."""
import os, sys
sal = sys.argv[1]
os.environ["VERT"] = "1"
sys.argv = ["x", os.environ["VOCES"], "/tmp/x.mp4"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import montaje6 as M

CARAS = {"A6-M2": (99.4, 100.1), "A6-M3": (565.9, 566.9), "A6-M4": (201.2, 204.2), "A6-M5": (258.4, 259.4),
         "A6-M6": (317.0, 332.9), "A6-M7": (344.9, 351.9), "A6-M9": (416.2, 400.2), "A6-M10": (471.9, 472.4),
         "A6-M11": (674.2, 670.1), "A6-M12": (698.7, 535.0), "A6-M19": (844.2, 844.8)}
M.hud = M.subt = lambda *a, **k: None
M.z_cara = lambda n: 1.0
os.makedirs(sal, exist_ok=True)
for k, ts in CARAS.items():
    for j, t in enumerate(ts):
        M.cuadro(int(t * M.FPS)).convert("RGB").save(f"{sal}/{k}_{j}.jpg", quality=95)
        print(k, t, M.seg_en(t).get("texto"))
