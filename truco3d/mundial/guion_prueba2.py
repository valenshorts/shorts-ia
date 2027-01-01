"""La prueba corta del episodio 2, antes del render largo: el final de una mano, la cámara que viaja a otra mesa y el arranque de la que sigue. Todo sale de guion_ep2, sin cambiar una coma."""
from guion_ep2 import CLIPS as _C, FECHA, LUGAR, SEDE, TIT_PLANO, VOZ_RELATO, MUSICA, TIRA
TITULO = "Episodio 2: la segunda fecha, prueba corta"; PRUEBA = "guion_ep2"
CLIPS = {k: _C[k] for k in ("D2_2", "A2_3")}
ORDEN = [("mano", "D2_2", dict(tramo=(28.48, 38.5))), ("mano", "A2_3", dict(tramo=(0.0, 18.6)))]
