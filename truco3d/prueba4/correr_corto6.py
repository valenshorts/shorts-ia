"""Arma un short vertical del partido de a 6: python3 correr_corto6.py <id> <largo.mp4> <carpeta de salida>"""
import os, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
cid, largo, sal = sys.argv[1:4]
os.environ.update(VERT="1", MONTAJE="montaje6")
sys.argv = [sys.argv[0], os.environ["VOCES"], "/tmp/x.mp4"]; sys.path.insert(0, AQUI)
import montaje6 as M, cortos_a6e as C
_, a, b, co = next(x for x in C.exactos(M) if x[0] == cid)
os.makedirs(sal, exist_ok=True)
sys.exit(subprocess.run([sys.executable, os.path.join(AQUI, "montaje_vertical.py"), os.environ["VOCES"], largo, repr(a), repr(b),
                         f"{sal}/{cid}.mp4", ",".join(f"{x!r}-{y!r}" for x, y in co)]).returncode)
