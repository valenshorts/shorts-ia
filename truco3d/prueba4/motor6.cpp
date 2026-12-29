// Motor de cartas para truco de a 2, 4 y 6 (23/12). Lo llama partido6.py por ctypes (motor.py lo compila solo).
// - mundos(): sortea manos posibles de los demás que cuadran con lo que UN jugador sabe (señas vistas, tantos dichos,
//   lo jugado y si el rival cantó truco). Nunca recibe las cartas reales de los demás.
// - evaluar(): para cada carta que puede tirar, chance de ganar la mano jugando cada mundo de dos maneras:
//   (a) mejor jugada posible de todos (minimax) y (b) "oficio": cada uno juega como un jugador real, sin ver las ajenas.
#include <cstdint>
#include <cstring>
#include <algorithm>
typedef int8_t i8;
static uint64_t S[2] = {1, 2};
static inline uint64_t rnd() { uint64_t a = S[0], b = S[1]; S[0] = b; a ^= a << 23; S[1] = a ^ b ^ (a >> 17) ^ (b >> 26); return S[1] + b; }
static inline int rn(int n) { return (int)((rnd() >> 11) % (uint64_t)n); }
static inline double rf() { return (rnd() >> 11) * (1.0 / 9007199254740992.0); }
static int RK[40], VAL[40], PAL[40];                 // carta = indice de numero*4 + palo (o c e b)
static const int NUMS[10] = {1, 2, 3, 4, 5, 6, 7, 10, 11, 12};
extern "C" void iniciar(uint64_t seed) {
    S[0] = seed * 0x9E3779B97F4A7C15ULL + 1; S[1] = seed ^ 0xD1B54A32D192ED03ULL; for (int i = 0; i < 20; i++) rnd();
    for (int i = 0; i < 40; i++) {
        int x = NUMS[i / 4], p = i % 4; PAL[i] = p; VAL[i] = x >= 10 ? 0 : x;
        int r = x == 3 ? 10 : x == 2 ? 9 : x == 1 ? 8 : x == 12 ? 7 : x == 11 ? 6 : x == 10 ? 5 : x == 7 ? 4 : x == 6 ? 3 : x == 5 ? 2 : 1;
        if (x == 1 && p == 2) r = 14; if (x == 1 && p == 3) r = 13; if (x == 7 && p == 2) r = 12; if (x == 7 && p == 0) r = 11;
        RK[i] = r;
    }
}
static int envido(const int *c, int n) {
    int b = 0;
    for (int i = 0; i < n; i++) { b = std::max(b, VAL[c[i]]); for (int j = i + 1; j < n; j++) if (PAL[c[i]] == PAL[c[j]]) b = std::max(b, 20 + VAL[c[i]] + VAL[c[j]]); }
    return b;
}
// par: por jugador [activo, quedan, nconoc, c0,c1,c2, njug, j0,j1,j2, cota(-1 nada), envlo, envhi]
// sen: mascara de cartas que dijo por seña (no cuentan para la cota)
// fuerte: equipo (0/1) que cantó o quiso el truco, o -1; pf: chance de que mienta; ganadas: bazas que ya ganó ese equipo
extern "C" int mundos(int q, int n, const int *par, const uint64_t *sen, const int *resto, int nr, int fuerte, double pf, int ganadas, i8 *out) {
    int hechos = 0; long inten = 0, tope = (long)n * 60;
    int pool[40];
    while (hechos < n && inten < tope) {
        inten++;
        memcpy(pool, resto, nr * sizeof(int)); int np = nr; bool ok = true; i8 w[6][3]; memset(w, -1, sizeof w);
        int ord[6] = {0, 1, 2, 3, 4, 5};
        for (int i = 5; i > 0; i--) std::swap(ord[i], ord[rn(i + 1)]);
        // primero los que tienen más condiciones (nariz, tanto dicho)
        std::stable_sort(ord, ord + 6, [&](int a, int b) { return (par[a * 13 + 12] - par[a * 13 + 11]) < (par[b * 13 + 12] - par[b * 13 + 11]); });
        for (int oi = 0; oi < 6 && ok; oi++) {
            int p = ord[oi]; const int *z = par + p * 13;
            if (!z[0] || p == q) continue;
            int k = z[1] - z[2]; bool h = false;
            for (int t = 0; t < 400 && !h; t++) {
                int full[6], nf = 0; int sel[3];
                for (int i = 0; i < k; i++) { int j = i + rn(np - i); std::swap(pool[i], pool[j]); sel[i] = pool[i]; }
                bool bien = true;
                if (z[10] >= 0) for (int i = 0; i < k; i++) if (RK[sel[i]] > z[10] && !((sen[p] >> sel[i]) & 1)) bien = false;
                if (!bien) continue;
                for (int i = 0; i < z[6]; i++) full[nf++] = z[7 + i];
                for (int i = 0; i < z[2]; i++) full[nf++] = z[3 + i];
                for (int i = 0; i < k; i++) full[nf++] = sel[i];
                int e = envido(full, nf);
                if (e < z[11] || e > z[12]) continue;
                h = true;
            }
            if (!h) { ok = false; break; }
            int c = 0; for (int i = 0; i < z[2]; i++) w[p][c++] = z[3 + i];
            for (int i = 0; i < k; i++) w[p][c++] = pool[i];
            for (int i = 0; i < k; i++) pool[i] = pool[np - 1 - i];
            np -= k;
        }
        if (!ok) continue;
        if (fuerte >= 0) {
            int a = 0, b = 0;
            for (int p = 0; p < 6; p++) if (par[p * 13] && p != q && (p & 1) == fuerte)
                for (int i = 0; i < 3; i++) if (w[p][i] >= 0) { int r = RK[(int)w[p][i]]; if (r > a) { b = a; a = r; } else if (r > b) b = r; }
            if (!(a >= 11 || a + b >= 19 || (ganadas && a >= 9)) && rf() >= pf) continue;
        }
        memcpy(out + hechos * 18, w, 18); hechos++;
    }
    return hechos;
}
struct Est { int nc, cic[6], mano_eq, nb, bz[3], nt, tp[6], tc[6], no, ord[6]; };   // bz: 0/1 equipo, -1 parda
static int resolver(const int *b, int n, int mano) {     // 0/1 o -2 si sigue
    int c0 = 0, c1 = 0; for (int i = 0; i < n; i++) { c0 += b[i] == 0; c1 += b[i] == 1; }
    if (c0 >= 2) return 0; if (c1 >= 2) return 1;
    if (n >= 2) { if (b[0] < 0 && b[1] >= 0) return b[1]; if (b[0] >= 0 && b[1] < 0) return b[0]; }
    if (n == 3) { if (b[0] < 0 && b[1] < 0) return b[2] >= 0 ? b[2] : mano; return b[2] >= 0 ? b[2] : b[0]; }
    return -2;
}
struct Pos { Est e; i8 h[6][3]; };
static bool cerrar(Pos &s, int &gana) {                   // la baza está completa: la cierra; true si terminó la mano
    int top = 0, pr = -1; bool a = false, b = false;
    for (int i = 0; i < s.e.nt; i++) { int r = RK[s.e.tc[i]]; if (r > top) { top = r; pr = s.e.tp[i]; a = b = false; } if (r == top) { if (s.e.tp[i] & 1) b = true; else a = true; } }
    s.e.bz[s.e.nb++] = (a && b) ? -1 : (b ? 1 : 0);
    int g = resolver(s.e.bz, s.e.nb, s.e.mano_eq);
    if (g >= 0) { gana = g; return true; }
    if (s.e.nb >= 3) { gana = s.e.mano_eq; return true; }
    int k = 0; while (s.e.cic[k] != pr) k++;
    s.e.nt = 0; s.e.no = s.e.nc; for (int i = 0; i < s.e.nc; i++) s.e.ord[i] = s.e.cic[(k + i) % s.e.nc];
    return false;
}
static void tirar(Pos &s, int i) {                         // tira la carta i del que le toca
    int p = s.e.ord[0]; s.e.tp[s.e.nt] = p; s.e.tc[s.e.nt++] = s.h[p][i]; s.h[p][i] = -1;
    for (int k = 1; k < s.e.no; k++) s.e.ord[k - 1] = s.e.ord[k]; s.e.no--;
}
static long NODOS;
static int dd(const Pos &s) {                              // equipo que gana con la mejor jugada de todos
    if (++NODOS > 60000) { return -9; }
    int p = s.e.ord[0], eq = p & 1, vist = 0;
    int idx[3], n = 0; for (int i = 0; i < 3; i++) if (s.h[p][i] >= 0) { int r = RK[(int)s.h[p][i]]; if (vist >> r & 1) continue; vist |= 1 << r; idx[n++] = i; }
    int top = 0; for (int i = 0; i < s.e.nt; i++) top = std::max(top, RK[s.e.tc[i]]);
    // orden: la más chica que gana, después las que no ganan, después las más altas
    std::sort(idx, idx + n, [&](int a, int b) { int ra = RK[(int)s.h[p][a]], rb = RK[(int)s.h[p][b]]; bool ga = ra > top, gb = rb > top; if (ga != gb) return ga; return ra < rb; });
    for (int i = 0; i < n; i++) {
        Pos t = s; tirar(t, idx[i]); int g = -2;
        if (t.e.no == 0) { if (!cerrar(t, g)) g = dd(t); } else g = dd(t);
        if (g == -9) return -9;
        if (g == eq) return eq;
    }
    return eq ^ 1;
}
static int oficio(const Pos &s) {                          // qué tira un jugador con oficio (sin ver las cartas ajenas)
    int p = s.e.ord[0], eq = p & 1, id[3], n = 0;
    for (int i = 0; i < 3; i++) if (s.h[p][i] >= 0) id[n++] = i;
    auto R = [&](int i) { return RK[(int)s.h[p][i]]; };
    std::sort(id, id + n, [&](int a, int b) { return R(a) < R(b); });
    if (n == 1) return id[0];
    int b2[3]; memcpy(b2, s.e.bz, sizeof b2); b2[s.e.nb] = eq ^ 1;
    bool necesita = resolver(b2, s.e.nb + 1, s.e.mano_eq) == (eq ^ 1);
    b2[s.e.nb] = eq; bool cierra = resolver(b2, s.e.nb + 1, s.e.mano_eq) == eq;
    int socio = 0; bool riv = false;                        // mejor carta señada de un compañero que juega después
    for (int k = 1; k < s.e.no; k++) { int x = s.e.ord[k]; if ((x & 1) != eq) riv = true; else for (int i = 0; i < 3; i++) if (s.h[x][i] >= 0 && RK[(int)s.h[x][i]] >= 9) socio = std::max(socio, RK[(int)s.h[x][i]]); }
    if (s.e.nt == 0) {
        if (s.e.nb && s.e.bz[s.e.nb - 1] < 0) return id[n - 1];   // parda la anterior: la mejor
        if (cierra || necesita) return socio > R(id[n - 1]) ? id[0] : id[n - 1];
        if (socio >= 11) return id[0];
        return n == 3 ? id[1] : id[0];
    }
    int top = 0, tp = -1; bool par = false; for (int i = 0; i < s.e.nt; i++) { int r = RK[s.e.tc[i]]; if (r > top) { top = r; tp = s.e.tp[i]; par = false; } else if (r == top && (s.e.tp[i] & 1) != (tp & 1)) par = true; }
    bool mia = !par && (tp & 1) == eq;
    if (mia && (!riv || top >= 11 || (!necesita && !cierra && top >= 9))) return id[0];
    int g = -1; for (int i = 0; i < n; i++) if (R(id[i]) > top) { g = i; break; }
    if (g < 0) { if (!mia && s.e.nb == 0 && !riv && R(id[n - 1]) >= 11) for (int i = 0; i < n - 1; i++) if (R(id[i]) == top) return id[i]; return id[0]; }
    if (!riv) return id[g];
    if (socio > top && socio > R(id[n - 1])) return id[0];
    if (necesita || cierra) return id[n - 1];
    for (int i = n - 1; i > g; i--) if (R(id[i]) <= 10) return id[i];
    return id[g];
}
static int jugar_oficio(Pos s) {
    int g = -2;
    for (;;) {
        while (s.e.no) tirar(s, oficio(s));
        if (cerrar(s, g)) return g;
    }
}
static void armar(Pos &s, const Est &e, const i8 *w, int q, const int *mias, int nm) {
    s.e = e; memcpy(s.h, w, 18); for (int i = 0; i < 3; i++) s.h[q][i] = i < nm ? mias[i] : -1;
}
static Est leer(const int *z) { Est e; memset(&e, 0, sizeof e); e.nc = z[0]; for (int i = 0; i < 6; i++) e.cic[i] = z[1 + i]; e.mano_eq = z[7]; e.nb = z[8]; for (int i = 0; i < 3; i++) e.bz[i] = z[9 + i]; e.nt = z[12]; for (int i = 0; i < 6; i++) { e.tp[i] = z[13 + i]; e.tc[i] = z[19 + i]; } e.no = z[25]; for (int i = 0; i < 6; i++) e.ord[i] = z[26 + i]; return e; }
// chance del equipo de q de ganar la mano desde acá. res[i] por mundo (0..2: minimax + oficio)
extern "C" double p_mano(const int *est, int q, const int *mias, int nm, const i8 *w, int n, int *res) {
    Est e = leer(est); int eq = q & 1, tot = 0;
    for (int k = 0; k < n; k++) {
        Pos s; armar(s, e, w + k * 18, q, mias, nm); int g = -2, v = 0;
        if (s.e.no == 0) { if (cerrar(s, g)) { v = 2 * (g == eq); res[k] = v; tot += v; continue; } }
        NODOS = 0; int a = dd(s); int b = jugar_oficio(s); if (a == -9) a = b;
        v = (a == eq) + (b == eq); res[k] = v; tot += v;
    }
    return n ? tot / (2.0 * n) : 0.5;
}
// por carta: out[i*3] = chance (minimax), +1 = chance (oficio), +2 = chance de que su equipo gane esta baza
extern "C" void evaluar(const int *est, int q, const int *mias, int nm, const i8 *w, int n, double *out) {
    Est e = leer(est); int eq = q & 1;
    for (int c = 0; c < nm; c++) {
        int A = 0, B = 0, C = 0;
        for (int k = 0; k < n; k++) {
            Pos s; armar(s, e, w + k * 18, q, mias, nm); tirar(s, c); int g = -2;
            Pos t = s; while (t.e.no) tirar(t, oficio(t));
            int nb = t.e.nb; int gg; cerrar(t, gg); C += t.e.bz[nb] == eq;
            if (s.e.no == 0 && cerrar(s, g)) { A += g == eq; B += g == eq; continue; }
            NODOS = 0; int b = jugar_oficio(s), a = dd(s); if (a == -9) a = b;
            A += a == eq; B += b == eq;
        }
        out[c * 3] = (double)A / n; out[c * 3 + 1] = (double)B / n; out[c * 3 + 2] = (double)C / n;
    }
}
extern "C" void tantos(const int *par, int q, const i8 *w, int n, int *out) {    // tanto de cada uno en cada mundo
    for (int k = 0; k < n; k++) for (int p = 0; p < 6; p++) {
        const int *z = par + p * 13; int f[6], c = 0; if (!z[0] || p == q) { out[k * 6 + p] = -1; continue; }
        for (int i = 0; i < z[6]; i++) f[c++] = z[7 + i];
        for (int i = 0; i < 3; i++) if (w[k * 18 + p * 3 + i] >= 0) f[c++] = w[k * 18 + p * 3 + i];
        out[k * 6 + p] = envido(f, c);
    }
}
