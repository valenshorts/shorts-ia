"""Prueba corta (25/12) para que Valentín vea el lugar nuevo, los personajes y las cabezas. Es el final de la mano 5 de
opus1.json (jugada de verdad en su momento por Opus 5.6 y Opus 5.5) con las voces que ya estaban grabadas: no gasta créditos."""
import os
from animar import Actor
from escena1v1 import Tirada
V = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voces_prueba1")
DUR = 36.0
MANO = {"claude": ["1b"], "gpt": ["7e"]}
EN_MESA = [("claude", 0, "11e"), ("gpt", 0, "2b"), ("gpt", 1, "10b"), ("claude", 1, "3c")]
VOZ = [(2.0, "claude", "66", "¡Truco! La última la jugamos en serio."), (7.0, "gpt", "68", "Quiero retruco. Vení, que te espero."), (12.3, "claude", "70", "Quiero vale cuatro. Ya que estás, quedate a comer."),
       (17.6, "gpt", "72", "Quiero. Poné la carta arriba de la mesa."), (22.5, "claude", "74", "Ahí está. Mostrá lo tuyo."), (25.7, "gpt", "75", "La puta madre. Son tuyos.")]
TOMAS = [(0.0, "general", "dorada"), (1.75, "claude", "dorada"), (5.05, "gpt", "dorada"), (9.85, "hombro_claude", "dorada"), (12.15, "claude", "dorada"), (15.75, "gpt", "dorada"),
         (20.75, "alta", "dorada"), (24.55, "gpt", "dorada"), (28.45, "mesa", "dorada"), (30.4, "general", "ocaso"), (33.2, "general", "noche")]
TIRADAS = [Tirada("claude", 20.95, "1b", 2), Tirada("gpt", 28.35, "7e", 2)]
GOLPES = [("claude", 2.12), ("gpt", 7.55)]
C, G = Actor("claude", 3, DUR, "cartas"), Actor("gpt", 8, DUR, "rival")
C.gesto(0.0, frunce=0.35, entrecierra=0.3)
C.mirar(1.25, "rival").gesto(1.45, frunce=0, ceja=0.7, entrecierra=0.05, sonrisa=0.45, incl=6).gesto(4.6, ceja=0.2, sonrisa=0.35, incl=4)
G.gesto(2.4, sorpresa=0.4, ceja=0.5).gesto(3.4, sorpresa=0, ceja=0.1)
G.mirar(5.35, "cartas").gesto(5.5, frunce=0.5, entrecierra=0.35, sonrisa=0.05).mirar(6.35, "rival").gesto(6.6, frunce=0.15, ceja_izq=0.9, sonrisa=0.55, lado=0.7, incl=5)
C.mirar(8.9, "rival").gesto(8.0, sonrisa=0.1, ceja=0.4) if False else C.gesto(8.0, sonrisa=0.1, ceja=0.4)
G.gesto(9.7, ceja_izq=0.4, incl=3)
C.mirar(10.15, "cartas").gesto(10.3, frunce=0.4, ceja=0.0).mirar(11.45, "rival").gesto(11.7, frunce=0, sonrisa=0.65, ceja=0.9, incl=7).gesto(15.5, ceja=0.4, incl=4)
G.gesto(13.2, sorpresa=0.9, ceja=0.9, ceja_izq=0, sonrisa=-0.1, lado=0, incl=0)
G.mirar(16.1, "cartas").gesto(16.2, sorpresa=0, ceja=0.1, frunce=0.6, entrecierra=0.3).mirar(17.15, "rival").gesto(17.4, frunce=0.45, sonrisa=0.15, incl=5)
C.mirar(20.85, "cartas").mirar(21.6, "mesa").mirar(22.55, "rival").gesto(22.4, sonrisa=0.6, ceja=0.5)
G.mirar(21.5, "manos_rival").gesto(21.7, frunce=0, ceja=0.3)
G.gesto(24.75, sorpresa=0.7, ceja=0.8, sonrisa=-0.5).mirar(25.35, "rival").gesto(25.6, sorpresa=0, frunce=0.7, ceja=0.0, sonrisa=-0.45, incl=0)
C.mirar(28.6, "manos_rival").mirar(30.2, "rival").gesto(29.6, sonrisa=0.75, ceja=0.4)
G.mirar(28.2, "cartas").mirar(29.0, "mesa").mirar(30.9, "rival").gesto(31.2, frunce=0.1, sonrisa=0.1)
C.mirar(33.6, "vaso").mirar(35.0, "rival")
ACTORES = {"claude": C, "gpt": G}
for t, k, v, _ in VOZ: ACTORES[k].decir(t, f"{V}/{v}.wav")
