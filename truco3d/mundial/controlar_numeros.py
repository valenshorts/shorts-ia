"""Los números dichos con palabras (lo usa controlar_puntajes.py; mismo código que controlar.py)."""
import re
UN = "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete veintiocho veintinueve treinta".split() + ["treinta y uno", "treinta y dos", "treinta y tres"]
def numeros(tx):
    """Los números dichos en una frase, de mayor a menor largo para no partir 'treinta y tres'."""
    out, t = [], tx.lower()
    for w in sorted(UN, key=len, reverse=True):
        for _ in re.finditer(rf"\b{w}\b", t): out.append(UN.index(w))
        t = re.sub(rf"\b{w}\b", " ", t)
    return out
