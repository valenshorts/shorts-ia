"""Música del sitio con ACORDEÓN DE VERDAD: instrumentos sampleados (MuseScore General, licencia MIT).

Escribe las tres piezas en MIDI (mismas melodías de musica.py) y las toca con fluidsynth:
  - lobby.mp3: vals criollo/chamamé en 3/4, acordeón a dúo en terceras + guitarra criolla + contrabajo.
  - mesa.mp3:  milonga campera suave: acordeón solo, guitarra punteada, bajo. Para jugar sin que moleste.
  - final.mp3: tango marcato: bandoneón + acordeón, piano y pizzicato de cuerdas.

Requisitos: apt install fluidsynth musescore-general-soundfont ; pip install mido
Uso: python3 sitio_truco/herramientas/musica_midi.py sitio_truco/audio/musica
"""
import random, subprocess, sys, tempfile
from pathlib import Path
import mido
sys.path.insert(0, str(Path(__file__).parent))
from musica import ACORDES, PROG, MEL, PROG_V, MEL_V, tercera_abajo  # noqa: E402

SF = '/usr/share/sounds/sf3/MuseScore_General_Full.sf3'
TPB = 480
rnd = random.Random(11)
NOMBRES = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def midi(nota):
    n = NOMBRES[nota[0]]; i = 1
    if nota[i] == '#': n += 1; i += 1
    elif nota[i] == 'b': n -= 1; i += 1
    return n + 12 * (int(nota[i:]) + 1)


class Pista:
    def __init__(self):
        self.ev = []  # (tick, orden, msg)

    def prog(self, ch, programa, vol=100, pan=64, rev=50):
        for m in (mido.Message('program_change', channel=ch, program=programa),
                  mido.Message('control_change', channel=ch, control=7, value=vol),
                  mido.Message('control_change', channel=ch, control=10, value=pan),
                  mido.Message('control_change', channel=ch, control=91, value=rev)):
            self.ev.append((0, 0, m))

    def nota(self, ch, n, t0, dur, vel, humano=8):
        a = max(0, int(t0 + rnd.randint(-humano, humano)))
        b = max(a + 10, int(t0 + dur))
        v = max(1, min(127, vel + rnd.randint(-6, 6)))
        self.ev.append((a, 1, mido.Message('note_on', channel=ch, note=n, velocity=v)))
        self.ev.append((b, 0, mido.Message('note_off', channel=ch, note=n, velocity=0)))

    def fuelle(self, ch, t0, dur, base=85, pico=118, pasos=8):
        """Expresión (CC11) que crece y baja: el fuelle del acordeón 'respira' en cada frase."""
        for k in range(pasos + 1):
            x = k / pasos
            val = int(base + (pico - base) * (1 - abs(2 * x - 1)))
            self.ev.append((int(t0 + dur * x), 0, mido.Message('control_change', channel=ch, control=11, value=val)))

    def guardar(self, ruta, bpm):
        mf = mido.MidiFile(ticks_per_beat=TPB); tr = mido.MidiTrack(); mf.tracks.append(tr)
        tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm), time=0))
        t = 0
        for tick, _, m in sorted(self.ev, key=lambda e: (e[0], e[1])):
            tr.append(m.copy(time=tick - t)); t = tick
        tr.append(mido.MetaMessage('end_of_track', time=TPB * 2))
        mf.save(ruta)


def vals():
    P = Pista(); C = TPB // 2  # corchea
    P.prog(0, 21, 110, 60, 60)   # acordeón (melodía)
    P.prog(1, 21, 72, 70, 50)    # acordeón (segunda voz)
    P.prog(2, 24, 88, 40, 40)    # guitarra criolla
    P.prog(3, 32, 100, 64, 30)   # bajo acústico
    P.prog(4, 21, 60, 84, 40)    # mano izquierda del acordeón
    for v in range(2):
        for k, ac in enumerate(PROG_V):
            t0 = (v * len(PROG_V) + k) * 6 * C
            notas = ACORDES[ac]
            P.nota(3, midi(notas[0] if k % 2 == 0 else notas[1]) - 12 * (midi(notas[0]) > 50), t0, 2 * C, 92)
            for p in (2, 4):
                for nt in notas[2:5]:
                    P.nota(4, midi(nt), t0 + p * C, C * 0.9, 58, 4)
                for m_, nt in enumerate(notas[1:]):
                    P.nota(2, midi(nt), t0 + p * C + m_ * 18, C * 1.6, 54, 3)
            if k % 2 == 0: P.fuelle(0, t0, 12 * C)
            tt = t0
            for nota, d in MEL_V[k]:
                if nota != '-':
                    P.nota(0, midi(nota), tt, d * C * 0.95, 92 if d >= 2 else 80)
                    if v == 1 or k >= 16:
                        P.nota(1, midi(tercera_abajo(nota)), tt, d * C * 0.95, 76)
                tt += d * C
    return P, 138


def milonga(final=False):
    P = Pista(); S = TPB // 4  # semicorchea
    if final:
        P.prog(0, 23, 112, 58, 55)   # bandoneón (tango accordion)
        P.prog(1, 21, 80, 72, 55)    # acordeón en terceras
        P.prog(2, 0, 84, 44, 40)     # piano marcato
        P.prog(3, 43, 104, 64, 30)   # contrabajo
        P.prog(4, 45, 78, 90, 45)    # pizzicato cuerdas
    else:
        P.prog(0, 21, 96, 62, 70)    # acordeón solo, suave
        P.prog(2, 24, 92, 42, 45)    # guitarra
        P.prog(3, 32, 96, 64, 30)
    for v in range(2):
        for k, ac in enumerate(PROG):
            t0 = (v * len(PROG) + k) * 8 * S
            notas = ACORDES[ac]
            P.nota(3, midi(notas[0]), t0, 3 * S, 96 if final else 84)
            P.nota(3, midi(notas[1 if len(notas) > 4 else 0]), t0 + 6 * S, 2 * S, 80 if final else 70)
            for s_, (pos, ac_) in enumerate([(0, 1.0), (3, .78), (6, .88)]):
                arriba = notas[1:] if s_ else notas[2:]
                for m_, nt in enumerate(arriba):
                    P.nota(2, midi(nt), t0 + pos * S + m_ * (6 if final else 14), 2.4 * S, int((78 if final else 60) * ac_), 3)
                if final:
                    for nt in notas[2:4]: P.nota(4, midi(nt) + 12, t0 + pos * S, S, int(70 * ac_), 2)
            if final and k % 4 == 3:  # arrastre del bandoneón al final de cada frase
                for q in range(4): P.nota(0, midi(notas[0]) + 12 + q, t0 + (4 + q) * S, S * 0.9, 70 + q * 8, 2)
            if not final and v == 0:
                continue
            if k % 2 == 0: P.fuelle(0, t0, 16 * S, 80 if not final else 90, 112 if not final else 127)
            tt = t0
            for nota, d in MEL[k]:
                if nota != '-':
                    P.nota(0, midi(nota) - (12 if not final else 0), tt, d * S * (0.92 if final else 0.97), (98 if final else 78))
                    if final: P.nota(1, midi(tercera_abajo(nota)), tt, d * S * 0.92, 80)
                tt += d * S
    return P, (112 if final else 92)


def render(P, bpm, ruta, ganancia):
    import numpy as np
    from scipy.io import wavfile
    with tempfile.TemporaryDirectory() as tmp:
        mid = Path(tmp) / 'a.mid'; wav = Path(tmp) / 'a.wav'; lp = Path(tmp) / 'b.wav'
        P.guardar(mid, bpm)
        largo = mido.MidiFile(mid).length - 2 * 60 / bpm          # sin la cola de end_of_track
        subprocess.run(['fluidsynth', '-ni', '-g', str(ganancia), '-r', '44100',
                        '-o', 'synth.reverb.room-size=0.55', '-o', 'synth.reverb.level=0.6', '-F', str(wav), SF, str(mid)],
                       check=True, capture_output=True)
        sr, x = wavfile.read(wav); x = x.astype(np.float32)
        n = int(largo * sr)
        # loop sin costura: la cola del reverb que pasa del final se suma al principio
        cola = x[n:n + 2 * sr]; y = x[:n].copy(); y[: len(cola)] += cola
        wavfile.write(lp, sr, (y / (np.abs(y).max() + 1e-9) * 0.9).astype(np.float32))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(lp), '-af', 'loudnorm=I=-20:TP=-2',
                        '-ac', '2', '-ar', '44100', '-b:a', '128k', str(ruta)], check=True)


if __name__ == '__main__':
    out = Path(sys.argv[1] if len(sys.argv) > 1 else 'sitio_truco/audio/musica'); out.mkdir(parents=True, exist_ok=True)
    render(*vals(), out / 'lobby.mp3', 0.6); print('ok lobby')
    render(*milonga(False), out / 'mesa.mp3', 0.6); print('ok mesa')
    render(*milonga(True), out / 'final.mp3', 0.5); print('ok final')
