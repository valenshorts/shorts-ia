"""Fotos de perfil v2: python3 perfil.py <guino|anchos> <salida.png> <lado> <muestras>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from piezas import *


def guino():
    """La seña del ancho de basto es guiñar un ojo: guiña y tiene el ancho en la mano."""
    fondo("1FA08A", "06302F", y=5, z=.1, radio=4.2, rayos=(12, .16))
    p = grupo("p", None, (-.14, 0, .06), (0, 0, 8))
    c = cabeza(NARANJA, p, ojo_i="abierto", ojo_d="guino", mira=(.35, -.15), cejas=((.10, -8), (-.09, 10)), boca="media", gorro="rancho", claro="FF8B45")
    c.rotation_euler = (0, R(-5), 0)
    cuerpo(NARANJA, p, panuelo="C81E2B")
    m = grupo("mano", None, (.72, -1.0, -.76), (0, 13, -6))
    carta("1b", m, (0, 0, .47), alto=1.5, curva=.03)
    g = guante()
    fundir([((0, .14, -.50), (.0, .14, -.30), .23, .20), ((-.14, .02, -.56), (-.17, -.10, -.42), .12, .10), ((-.17, -.10, -.42), (-.08, -.11, -.16), .10, .088)], g, m, voxel=.012, suav=5)
    for z, L in ((-.12, .30), (-.29, .31), (-.45, .28)):     # tres dedos que abrazan el borde
        tubo([(.30, .16, z), (.53, .12, z), (.56, -.08, z + .01), (.56 - L, -.10, z + .03)], .082, g, m)
    torno(redondo([(.001, -.86), (.17, -.86), (.2, -.74), (.18, -.66), (.001, -.66)], .04), g, m, loc=(0, .12, 0))
    brazo(NARANJA, (.55, -.2, -1.5), (1.35, -.6, -2.3), (.93, -.9, -1.62))
    luz((-3.5, -5, 4), (0, 0, 0), 560, 2.5, "FFF8EE"); luz((3.5, -4, .5), (0, 0, 0), 150, 3, "FFF0E0")
    luz((3.2, 2.6, 2.5), (0, 0, 0), 520, 1.6, "8FFFE0"); luz((-3.2, 2.6, 1.5), (0, 0, 0), 380, 1.6, "FFD27A")
    camara((0, -11, .15), (0, 0, .12), 112)


def anchos():
    """Los dos anchos cruzados sobre un oro."""
    fondo("C2331F", "2A0709", y=5, z=0, radio=4.2, rayos=(12, .16))
    moneda(None, 1.28, loc=(0, .5, 0))
    espada(None, loc=(.56, -.62, .62), rot=(0, 42, 0), esc=.80)
    basto(None, loc=(-.55, -.12, .60), rot=(0, -42, 0), esc=.80)
    luz((-3.5, -5, 4), (0, 0, 0), 620, 3.5, "FFFEFA"); luz((3.5, -4, .5), (0, 0, 0), 240, 4, "FFFAF0"); luz((0, -6, -3), (0, 0, 0), 80, 3, "FFE8C8")
    luz((3.2, 2.0, 2.5), (0, 0, 0), 420, 1.6, "FFD27A"); luz((-3.2, 2.0, 1.5), (0, 0, 0), 420, 1.6, "FFD27A")
    camara((0, -11, 0), (0, 0, 0), 105)


if __name__ == "__main__":
    modo, sal, lado, mu = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    nueva(lado, lado, mu, "F2F4FF", .5); globals()[modo](); sacar(sal)
