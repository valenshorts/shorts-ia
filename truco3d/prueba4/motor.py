"""Puente a motor6.cpp (cálculo rápido de la mano). Se compila solo la primera vez (g++)."""
import ctypes, os, subprocess
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
_L = None
PALOS = "oceb"
NUMS = [1, 2, 3, 4, 5, 6, 7, 10, 11, 12]
IDX = {f"{x}{p}": i * 4 + j for i, x in enumerate(NUMS) for j, p in enumerate(PALOS)}
CARTA = {v: k for k, v in IDX.items()}

def lib():
    global _L
    if _L is None:
        so = os.path.join("/tmp", "motor6_%d.so" % int(os.path.getmtime(os.path.join(AQUI, "motor6.cpp"))))
        if not os.path.exists(so):
            subprocess.check_call(["g++", "-O3", "-march=native", "-shared", "-fPIC", "-o", so + f".{os.getpid()}", os.path.join(AQUI, "motor6.cpp")])
            os.replace(so + f".{os.getpid()}", so)
        _L = ctypes.CDLL(so)
        _L.p_mano.restype = ctypes.c_double
        _L.mundos.argtypes = [ctypes.c_int, ctypes.c_int] + [ctypes.c_void_p] * 3 + [ctypes.c_int, ctypes.c_int, ctypes.c_double, ctypes.c_int, ctypes.c_void_p]
        _L.p_mano.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p]
        _L.evaluar.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p]
        _L.tantos.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p]
        _L.iniciar.argtypes = [ctypes.c_uint64]
        _L.iniciar(1)
    return _L

def semilla(s): lib().iniciar(int(s) & (2 ** 63 - 1))
def _p(a): return a.ctypes.data

def mundos(q, n, par, sen, resto, fuerte=-1, pf=0.0, ganadas=0):
    par = np.asarray(par, np.int32); sen = np.asarray(sen, np.uint64); r = np.asarray(resto, np.int32)
    out = np.empty(n * 18, np.int8)
    k = lib().mundos(q, n, _p(par), _p(sen), _p(r), len(r), fuerte, pf, ganadas, _p(out))
    return out[:k * 18].copy(), k

def p_mano(est, q, mias, w, n):
    e = np.asarray(est, np.int32); m = np.asarray(list(mias) + [0] * 3, np.int32); res = np.zeros(max(1, n), np.int32)
    return lib().p_mano(_p(e), q, _p(m), len(mias), _p(w), n, _p(res)), res[:n]

def evaluar(est, q, mias, w, n):
    e = np.asarray(est, np.int32); m = np.asarray(list(mias) + [0] * 3, np.int32); out = np.zeros(9)
    lib().evaluar(_p(e), q, _p(m), len(mias), _p(w), n, _p(out))
    return out.reshape(3, 3)[:len(mias)]

def tantos(par, q, w, n):
    par = np.asarray(par, np.int32); out = np.zeros(max(1, n) * 6, np.int32)
    lib().tantos(_p(par), q, _p(w), n, _p(out))
    return out.reshape(-1, 6)[:n]
