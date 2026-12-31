"""Tiempos de cada palabra cuando el conector no los devuelve (pasó con relato0 del episodio 3): reparte el texto entre los silencios del audio.
  python3 alinear.py <carpeta> <tanda> <guion_epN> [probar]     probar: compara contra los tiempos del conector, si están"""
import json, os, re, subprocess as sp, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))


def alinear(mp3, texto):
    x = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", mp3, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32); h = 80; n = len(x) // h
    e = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)); s = e > e.max() * 0.03; T = lambda i: i * h / 16000; S = []; c = None          # silencios (desde, hasta)
    for i in range(n + 1):
        if i < n and not s[i]: c = i if c is None else c
        elif c is not None:
            if i - c >= 12: S.append((T(c), T(i)))
            c = None
    ini = S[0][1] if S and S[0][0] == 0 else 0.0; S = [z for z in S if z[0] > ini]; fin = S[-1][0] if S and S[-1][1] >= T(n) - 0.02 else T(n); S = [z for z in S if z[1] < fin]
    F = []          # frases hasta cada signo, y si después viene [pause]
    for l in re.sub(r"^\[[a-z]+\] ", "", texto).split("\n[pause]\n"):
        p = re.findall(r"[^,.:!?]+[,.:!?]+\s*|[^,.:!?]+$", l); F += [(q.strip(), j == len(p) - 1) for j, q in enumerate(p)]
    largo = np.array([len(re.sub(r"\W", "", f)) + 1.5 for f, _ in F]); mudo = sum(b - a for a, b in S); v = (fin - ini - mudo) / largo.sum(); m = len(F); K = len(S)
    D = [z[0] for z in S] + [fin]; H = [ini] + [z[1] for z in S]; ac = np.concatenate([[0], np.cumsum([D[i] - H[i] for i in range(K + 1)])]); INF = 1e9; C = np.full((m + 1, K + 2), INF); B = {}; C[0, 0] = 0
    for i in range(m):
        for a in range(K + 1):
            if C[i, a] >= INF: continue
            for u in range(1, 4):          # hasta tres frases seguidas dichas sin silencio en el medio (una coma que no se oye)
                if i + u > m or any(F[q][1] for q in range(i, i + u - 1)): break
                w = largo[i:i + u].sum() * v
                for b in range(a + 1, min(K + 2, a + 7)):
                    k = (ac[b] - ac[a] - w) ** 2 / (0.02 + 0.02 * w) + 0.5 * (u - 1)
                    if b <= K: g = S[b - 1][1] - S[b - 1][0]; k += (max(0, 0.42 - g) * 6 if F[i + u - 1][1] else max(0, 0.14 - g) * 3)
                    elif i + u < m: continue
                    k += sum(max(0, S[q - 1][1] - S[q - 1][0] - 0.22) * 6 for q in range(a + 1, b))          # un silencio largo en medio de una frase no va
                    if C[i, a] + k < C[i + u, b]: C[i + u, b] = C[i, a] + k; B[i + u, b] = (a, u)
    b = K + 1; W = []
    i = m
    while i:
        a, u_ = B[i, b]; i -= u_; P = " ".join(f for f, _ in F[i:i + u_]).split(); L = np.array([len(re.sub(r"\W", "", p)) + 0.8 for p in P]); q = np.concatenate([[0], np.cumsum(L / L.sum())]) * (ac[b] - ac[a])
        def en(u, cierre):          # tiempo hablado -> tiempo real, salteando silencios
            for r in range(a, b):
                z = D[r] - H[r]
                if u < z - 1e-6 or (cierre and u <= z + 1e-6) or r == b - 1: return H[r] + min(u, z)
                u -= z
        W = [dict(text=p, type="word", start=round(en(q[j], False), 3), end=round(en(q[j + 1], True), 3)) for j, p in enumerate(P)] + W; b = a
    return W, C[m, K + 1]


if __name__ == "__main__":
    E, k, EP = sys.argv[1:4]; T = json.load(open(f"{AQUI}/voces_{EP}.json"))[k]; W, c = alinear(f"{E}/{k}.mp3", T["texto"])
    if sys.argv[4:] == ["probar"]:
        R = []; dentro = False
        for q in json.load(open(f"{E}/{k}.json"))["words"]:
            if q["text"].startswith("["): dentro = True
            if not dentro: R.append(q)
            if q["text"].endswith("]"): dentro = False
        assert [q["text"] for q in R] == [q["text"] for q in W], "otras palabras"; d = np.abs([a["start"] - b["start"] for a, b in zip(R, W)]); print(k, f"costo {c:.1f}  diferencia: media {d.mean():.2f} s, 95% {np.percentile(d, 95):.2f}, máxima {d.max():.2f}")
    else: V = json.load(open(f"{AQUI}/voz_de_cada_uno.json")); json.dump(dict(words=W, voz=dict(voice_id=V[T["voz"]]), alineado=True), open(f"{E}/{k}.json", "w"), ensure_ascii=False); print(k, len(W), "palabras, costo", round(c, 1))
