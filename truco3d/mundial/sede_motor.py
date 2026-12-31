"""Conecta una sede (sedes.py) con el motor de los partidos (duo/partido.py), sin tocar sedes ni personajes.

  LUGAR=salon SEDE=club MUNDIAL=<episodio>_A1 python3 duo/partido.py ...      (lo de siempre, más SEDE)

La sede entera se corre para que la mesa del partido quede en el origen, que es donde el motor arma a los dos que juegan.
Las otras mesas siguen fijas en su lugar. Mesa, sillas, agua, número y luz son los de la sede.
Capa del fondo: la sede sin los dos que juegan. Capa de los jugadores: las mismas luces y paredes, invisibles para la cámara.
"""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import bpy
from mathutils import Vector
import mesa as T, salon as S0, sedes as S

SEDE = os.environ["SEDE"]; EXPO = S.EXPO[SEDE]
REBOTE = {"club": (0.30, 0.17, 0.08), "plaza": (0.17, 0.16, 0.15), "teatro": (0.16, 0.09, 0.05), "estadio": (0.02, 0.02, 0.03), "cancha": (0.45, 0.46, 0.48)}[SEDE]
_orig = {k: getattr(T, k) for k in ("mesa", "bebidas", "silla")}


def cual():
    """Qué mesa de la sede es la de este partido (0 a 7) y su número."""
    q = (os.environ.get("MUNDIAL") or "").split("_")[-1]; n = {"club": 2, "plaza": 3}.get(SEDE)
    if not n: return int(os.environ.get("MESA", 1)) - 1
    ids = [p["id"].split("_")[-1] for g in "ABCD" for p in S.GR["partidos"] if p["fecha"] == n and p["id"].split("_")[1][0] == g]
    if q not in ids: raise SystemExit(f"MUNDIAL={q!r}: no es un partido de la fecha {n} ({', '.join(ids)})")
    return ids.index(q)


def construir():
    for k, f in _orig.items(): setattr(T, k, f)
    S.AUSENTE = cual(); S.MIRONES.clear(); S.SEDES[SEDE](); S.momento(SEDE, float(os.environ.get("MOMENTO", 6.0))); v = Vector((*S.AUSENTE_XY, 0))
    for o in bpy.data.objects:
        if o.parent is None: o.location -= v
    bpy.context.view_layer.update(); M = S.MODELOS

    def pieza(m, sin=()):
        g = S.clonar(m); g.location = (0, 0, 0); q = [h for h in g.children_recursive if h.name.split(".")[0] in sin]
        for h in q: bpy.data.objects.remove(h)
        return g

    def bebidas(): g = pieza(M["agua"], ("mazo", "carta_dorso")); return [g] + ([S.numero(S.AUSENTE + 1, (0, 0))] if M["numeros"] else [M["cartelito"]((0, 0))] if M["cartelito"] else [])
    T.mesa = lambda: [pieza(M["mesa"])]; T.bebidas = bebidas; T.silla = lambda k: pieza(M["sillas"][k])


def salon(hora=None, detalle=1.0, mesas=True): construir()


def luces(hora=None):
    """Para la capa de los jugadores: la luz de la sede con sus paredes, sin nada a la vista ni gente que calcular."""
    construir(); suyos = {o for P, *_ in S0.GENTE for o in (P.raiz, *P.raiz.children_recursive)}
    for o in bpy.data.objects:
        if o.type == "LIGHT": continue
        o.visible_camera = False
        if o in suyos or o.parent or max(o.dimensions) < 2.5 or o.name.startswith("piso") or any(m.type == "NODES" for m in o.modifiers): o.hide_render = True


def posar_gente(t, abre=36): S.posar(t, (0.0, -3.4, 1.5))


def conectar(LUGARES):
    S0.salon, S0.luces, S0.posar_gente = salon, luces, posar_gente; LUGARES["salon"] = (salon, luces, REBOTE)
