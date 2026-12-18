"""Videos largos PRIVADOS del estudio de jazz de Priscilla (versión 2, 14 dic 2026): partitura + tablatura.

- Unidad 1 (swing): tresillos, batería Jazz Kit, bajo caminando y piano en blues de Fa.
- Unidad 2 (Nueva Orleans): corcheas con swing suave, shimmy beat con redoble presionado, bajo "en 2" y piano
  en los tiempos 2 y 4 sobre un blues tradicional en Si bemol.
Pantalla: batería iluminada a la izquierda; a la derecha la PARTITURA de los 2 compases (figuras rítmicas,
la nota que suena en dorado) y debajo la tablatura de los mismos 2 compases.

Uso: python3 jazz_video.py 1|2 salida.mp4 [--muestras dir]
"""
import sys, os, json, re, subprocess, tempfile, wave, hashlib
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import drumlib as D, kit2 as KIT
import jazz_patrones as J1, jazz_u2 as J2, jazz_u3 as J3, jazz_notacion as N, jazz_unidades as JU, jazz_rudimentos as JR

W, H, FPS = 1920, 1080, 30
F = lambda s: ImageFont.truetype(D.BOLD, s)
FR = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s)
T = D.TEMAS["azul"]
ORO = (255, 196, 61); ORO2 = (255, 214, 120); CLARO = (236, 240, 248); MUT = (150, 162, 186); PAN = (20, 25, 37)
GRID = (44, 52, 70); OSC = (16, 18, 24)
SF2 = "/home/claude/mrbumpy409/generaluser-gs/GeneralUser-GS.sf2"
TARJETA_PASO, TARJETA_INTRO, TARJETA_FIN = 7.0, 16.0, 8.0

UNIDADES = {
    1: dict(G=3, lab=J1.LAB12, voces=J1.VOCES, nombre=J1.NOMBRE, pasos=J1.U1_PASOS, bloques=J1.bloques_u1,
            tag="ESTUDIO DE JAZZ  ·  UNIDAD 1: SWING", titulo="Swing: la base de todo el jazz",
            bajada="Ride, pies, comping y rudimentos dentro del ritmo, subiendo el tempo de a poco.",
            musica="Video privado de estudio  ·  bajo y piano: blues en Fa", swing=None, estilo="swing",
            leyenda="Dorado = golpe fuerte  ·  punto chico = suave  ·  1 · y = las 3 notas del tresillo",
            fin=["Repite el paso donde más te equivocaste, no el video completo.",
                 "Meta de la unidad: el paso 4 completo a 120 BPM sin errores.",
                 "Anota en tu guía hasta qué tempo te salió limpio."]),
    2: dict(G=2, lab=J2.LAB, voces=J2.VOCES, nombre=J2.NOMBRE, pasos=J2.PASOS, bloques=J2.bloques,
            tag=J2.TAG, titulo="Nueva Orleans: el shimmy beat",
            bajada="El pulso, el redoble presionado de Baby Dodds, el bombo de brass band y sus rudimentos.",
            musica="Video privado de estudio  ·  bajo y piano: blues tradicional en Si bemol", swing=J2.SWING, estilo="nola",
            leyenda="Dorado = golpe fuerte  ·  z en la plica = redoble presionado  ·  2 barras = golpes dobles",
            fin=["Repite el paso donde más te equivocaste, no el video completo.",
                 "Meta de la unidad: el shimmy beat y los 3 rellenos a 120 BPM sin errores.",
                 "Anota en tu guía hasta qué tempo te salió limpio."]),
    3: dict(G=3, lab=J3.LAB, voces=J3.VOCES, nombre=J3.NOMBRE, pasos=J3.PASOS, bloques=J3.bloques,
            tag=J3.TAG, titulo="Cool jazz: tocar suave y con espacio",
            bajada="Swing liviano, el hi-hat que respira, el ritmo en 2 y rudimentos suaves. Con baquetas, sin apuro.",
            musica="Video privado de estudio  ·  bajo y piano: blues menor en Do", swing=None, estilo="cool",
            leyenda="Dorado = golpe fuerte  ·  punto chico o nota entre paréntesis = fantasma  ·  o = hi-hat abierto",
            fin=["Repite el paso donde más te equivocaste, no el video completo.",
                 "Meta de la unidad: tocar todo suave, parejo y sin apurarte, hasta 110 BPM.",
                 "Cuando tengas escobillas, pide la versión con escobillas."]),
}
for _n, _u in list(JU.UNIDADES.items()) + list(JR.UNIDADES.items()):
    UNIDADES[_n] = dict(G=_u.G, lab=_u.LAB, voces=_u.VOCES, nombre=_u.NOMBRE, pasos=_u.PASOS, bloques=_u.bloques,
                        swing=_u.SWING, compas=_u.COMPAS, **_u.INFO)
    if hasattr(_u, "EXTRA"):
        UNIDADES[_n].update(_u.EXTRA)
U = None
UNUM = None


def norm(e):
    return (e[0], e[1], e[2], e[3], e[4] if len(e) > 4 else {})


# ======================================================================= tiempo
def off(step):
    """Tiempos desde el comienzo del compás hasta el paso."""
    G = U["G"]; b, k = divmod(step, G)
    if G == 3:
        return b + k / 3
    if G == 4:
        return b + k / 4
    return b + ((U["swing"] or 0.5) if k else 0.0)


def linea_tiempo():
    segs = []; t = 0.0; bl = U["bloques"]()
    ti = U.get("intro_dur", TARJETA_INTRO)
    segs.append(dict(tipo="intro", t0=t, dur=ti)); t += ti
    prev = None
    for i, b in enumerate(bl):
        if b["paso"]["n"] != prev:
            tp = b["paso"].get("card", TARJETA_PASO)
            segs.append(dict(tipo="paso", t0=t, dur=tp, paso=b["paso"])); t += tp
            for k, ex in enumerate(b["paso"].get("explica", [])):      # pantallas que explican antes de practicar
                segs.append(dict(tipo="explica", t0=t, dur=ex["dur"], paso=b["paso"], k=k)); t += ex["dur"]
            prev = b["paso"]["n"]
        beat = 60.0 / b["bpm"]
        segs.append(dict(tipo="conteo", t0=t, dur=4 * beat, bloque=i)); t += 4 * beat
        segs.append(dict(tipo="bloque", t0=t, dur=b["bars"] * 4 * beat, bloque=i)); t += b["bars"] * 4 * beat
    if not U.get("sin_fin"):
        segs.append(dict(tipo="fin", t0=t, dur=TARJETA_FIN)); t += TARJETA_FIN
    return segs, bl, t


def escalera(bl, i):
    b = bl[i]
    return [x["bpm"] for x in bl if x["paso"]["n"] == b["paso"]["n"] and x["clave"] == b["clave"]]


# ======================================================================= música
GM = {"ride": 51, "crash": 49, "snare": 38, "kick": 36, "hhp": 44, "t1": 48, "t3": 43, "hh": 42, "bell": 53, "aro": 37}
TONOS = {"7": [0, 4, 7, 10], "m7": [0, 3, 7, 10], "o7": [0, 3, 6, 9]}
BLUES_F = [[(5, "7", 4)], [(10, "7", 4)], [(5, "7", 4)], [(0, "m7", 2), (5, "7", 2)], [(10, "7", 4)], [(11, "o7", 4)],
           [(5, "7", 4)], [(2, "7", 4)], [(7, "m7", 4)], [(0, "7", 4)], [(5, "7", 2), (2, "7", 2)], [(7, "m7", 2), (0, "7", 2)]]
BLUES_BB = [10, 3, 10, 10, 3, 3, 10, 10, 5, 3, 10, 5]       # Bb7 Eb7 Bb7 Bb7 | Eb7 Eb7 Bb7 Bb7 | F7 Eb7 Bb7 F7
BLUES_CM = [[(0, "m7", 4)], [(5, "m7", 4)], [(0, "m7", 4)], [(0, "m7", 4)], [(5, "m7", 4)], [(5, "m7", 4)],
            [(0, "m7", 4)], [(0, "m7", 4)], [(8, "7", 4)], [(7, "7", 4)], [(0, "m7", 4)], [(7, "7", 4)]]   # blues menor en Do


def _cerca(pc, ref, lo=28, hi=50):
    c = [n for n in range(lo, hi + 1) if n % 12 == pc]
    return min(c, key=lambda n: abs(n - ref))


def bajo_caminando(nbars, rng, prog=None):
    prog = prog or BLUES_F
    segs = []
    for k in range(nbars):
        segs += prog[k % 12]
    notas = []; prev = 41
    for j, (r, q, n) in enumerate(segs):
        rn = _cerca(r, prev); sig = segs[(j + 1) % len(segs)][0]; linea = [rn]
        if n == 4:
            arriba = rn < 38 if rng.random() < 0.8 else rn >= 38
            tt = TONOS[q]
            ops = [[tt[1], tt[2]], [2, tt[1]], [tt[1], tt[2]]] if arriba else [[tt[3] - 12, tt[2] - 12], [-2, tt[2] - 12], [tt[3] - 12, tt[2] - 12]]
            op = ops[int(rng.integers(len(ops)))]
            linea += [rn + op[0], rn + op[1]]; ref = linea[-1]
        else:
            ref = rn
        obj = _cerca(sig, ref)
        if obj == ref:
            obj = _cerca(sig, ref + 6)
        linea.append(obj + (1 if ref > obj else -1))
        linea = [x if 28 <= x <= 50 else (x + 12 if x < 28 else x - 12) for x in linea]
        notas += linea; prev = linea[-1]
    return [(j, n, 1.0) for j, n in enumerate(notas)]


def _voicing(r, q, prev):
    formas = {"7": [[4, 9, 10, 14], [10, 14, 16, 21]], "m7": [[3, 7, 10, 14], [10, 14, 15, 19]],
              "o7": [[0, 3, 6, 9], [3, 6, 9, 12]], "maj7": [[4, 7, 11, 14], [11, 14, 16, 19]],
              "qm": [[2, 7, 12, 17, 21], [7, 12, 17, 21, 26]]}[q]
    cand = [[r + o + x for x in f] for f in formas for o in range(36, 72, 12) if 50 <= r + o + f[0] <= 62]
    if not prev:
        return min(cand, key=lambda v: abs(v[0] - 55))
    return min(cand, key=lambda v: sum(abs(a - b) for a, b in zip(v, prev)))


def piano_comping(nbars, rng, prog=None, vel=(46, 60)):
    """[(inicio en tiempos, duración en tiempos, notas, vel)] con ritmos de comping en tresillos."""
    prog = prog or BLUES_F
    out = []; prev = None; salta = set()
    for k in range(nbars):
        acs = prog[k % 12]
        if len(acs) == 2:
            op2 = [[(0, 4, 0), (6, 4, 1)], [(2, 3, 0), (8, 3, 1)], [(0, 3, 0), (8, 3, 1)]]
            pat = op2[int(rng.integers(len(op2)))]
        else:
            op = [[(0, 2), (5, 5)], [(5, 6)], [(3, 2), (9, 2)], [(0, 8)], [], [(2, 3), (9, 2)]]
            if k < nbars - 1 and len(prog[(k + 1) % 12]) == 1:
                op.append("anticipa")
            el = op[int(rng.integers(len(op)))]
            pat = [(5, 4, 0), (11, 6, "sig")] if el == "anticipa" else [(a, d, 0) for a, d in el]
        for (p, d, cual) in pat:
            r, q, _ = prog[(k + 1) % 12][0] if cual == "sig" else acs[cual]
            v = _voicing(r, q, prev); prev = v
            if cual == "sig":
                salta.add(k + 1)
            out.append(((k * 12 + p) / 3, d / 3, v, int(rng.integers(vel[0], vel[1]))))
    res = []
    for x in out:      # el compás ya anticipado no repite el acorde en el 1
        t = x[0]
        if abs(t - round(t)) < 1e-6 and int(round(t)) % 4 == 0 and int(round(t)) // 4 in salta:
            continue
        res.append(x)
    return res


def bajo_en_2(nbars, rng, raices=None):
    """Nueva Orleans: fundamental en el 1 y quinta en el 3; antes de un cambio de acorde, quinta y aproximación."""
    raices = raices or BLUES_BB
    out = []; prev = 34
    for k in range(nbars):
        r = raices[k % 12]; sig = raices[(k + 1) % 12]
        rn = _cerca(r, prev, 28, 46); q = rn + 7 if rn + 7 <= 46 else rn - 5
        if sig != r:
            obj = _cerca(sig, q, 28, 46)
            ap = obj + (1 if q > obj else -1)
            out += [(k * 4, rn, 2.0), (k * 4 + 2, q, 1.0), (k * 4 + 3, ap, 1.0)]; prev = ap
        else:
            out += [(k * 4, rn, 2.0), (k * 4 + 2, q, 2.0)]; prev = q
    return out


def piano_2y4(nbars, rng):
    """Acordes cortos en el 2 y el 4, como el 'oom-pah' de las bandas de Nueva Orleans."""
    out = []
    for k in range(nbars):
        r = BLUES_BB[k % 12]
        v = [r + x for x in (4, 7, 10, 12)]
        while v[0] < 55:
            v = [x + 12 for x in v]
        while v[0] > 66:
            v = [x - 12 for x in v]
        for b in (1, 3):
            out.append((k * 4 + b, 0.42, v, int(rng.integers(52, 64))))
    return out


TONOS.update({"maj7": [0, 4, 7, 11], "qm": [0, 3, 7, 10]})
tp = lambda prog, k: [[((r + k) % 12, q, n) for (r, q, n) in bar] for bar in prog]
MODAL = [[(2, "qm", 4)]] * 8 + [[(3, "qm", 4)]] * 4
BOSSA = [[(0, "maj7", 4)], [(0, "maj7", 4)], [(2, "m7", 4)], [(7, "7", 4)], [(4, "m7", 4)], [(9, "7", 4)],
         [(2, "m7", 4)], [(7, "7", 4)], [(0, "maj7", 4)], [(9, "7", 4)], [(2, "m7", 4)], [(7, "7", 4)]]
AFRO = [(0, "m7"), (0, "m7"), (5, "m7"), (7, "7")]
FUSION = [(10, "m7"), (10, "m7"), (3, "7"), (3, "7")]
PROGRAMAS = {"fusion": (33, 4)}


def banda_unidad(b, t0, beat, rng, ev, hum):
    est = U["estilo"]; nb = b["bars"]; suena = b.get("banda", lambda i: True)
    if U.get("banda_fn"):                      # la unidad trae su propia banda (unidad 10 v2)
        for (tb, ch, n, v, d) in U["banda_fn"](b, rng):
            if suena(int(tb // 4)):
                ev.append((t0 + tb * beat + hum() + (0.004 if ch == 1 else 0), ch, int(n), int(v), d * beat))
        return
    if est == "metronomo":
        for k in range(nb * 4):
            ev.append((t0 + k * beat, 9, 76 if k % 4 == 0 else 77, 72 if k % 4 == 0 else 58, 0.08))
        return
    def nota(t_beats, ch, n, v, d):
        if suena(int(t_beats // 4)):
            ev.append((t0 + t_beats * beat + hum() + (0.004 if ch == 1 else 0), ch, n, v, d * beat))
    if est in ("swing", "hardbop", "bebop", "modal"):
        prog = {"swing": BLUES_F, "hardbop": tp(BLUES_CM, 5), "bebop": tp(BLUES_F, 5), "modal": MODAL}[est]
        vel = {"swing": (46, 60), "hardbop": (52, 66), "bebop": (44, 58), "modal": (44, 58)}[est]
        for (j, n, d) in bajo_caminando(nb, rng, prog):
            nota(j, 0, n, int(rng.integers(84, 96)) if j % 2 == 0 else int(rng.integers(78, 90)), 0.86 * d)
        for (pt, d, notas_, v) in piano_comping(nb, rng, prog, vel=vel):
            for n in notas_:
                nota(pt, 1, n, v, d * 0.92 * (1.4 if est == "modal" else 1))
    elif est == "nola":
        for (j, n, d) in bajo_en_2(nb, rng):
            nota(j, 0, n, int(rng.integers(86, 98)), d * 0.9)
        for (pt, d, notas_, v) in piano_2y4(nb, rng):
            for n in notas_:
                nota(pt, 1, n, v, d)
    elif est == "cool":
        feel = b.get("feel", lambda i: 4)
        for (j, n, d) in bajo_caminando(nb, rng, BLUES_CM):
            if feel(j // 4) == 4:
                nota(j, 0, n, int(rng.integers(78, 90)), 0.86 * d)
        for (j, n, d) in bajo_en_2(nb, rng, [x[0][0] for x in BLUES_CM]):
            if feel(int(j) // 4) == 2:
                nota(j, 0, n, int(rng.integers(80, 92)), d * 0.9)
        for (pt, d, notas_, v) in piano_comping(nb, rng, BLUES_CM, vel=(40, 52)):
            for n in notas_:
                nota(pt, 1, n, v, d * 1.1)
    elif est == "bossa":
        prev = None; rp = 36
        for k in range(nb):
            r, q, _ = BOSSA[k % 12][0]; rs, _, _ = BOSSA[(k + 1) % 12][0]
            rn = _cerca(r, rp, 31, 47); f5 = rn + 7 if rn + 7 <= 47 else rn - 5; sig = _cerca(rs, rn, 31, 47)
            for (t, n, d) in ((0, rn, 1.4), (1.5, f5, 0.45), (2, f5, 1.4), (3.5, sig, 0.45)):
                nota(k * 4 + t, 0, n, int(rng.integers(80, 92)), d)
            rp = rn
            v = _voicing(r, q, prev); prev = v
            golpes = ((0, 0.9), (1.5, 0.9), (3, 0.9)) if k % 2 == 0 else ((1, 0.9), (2.5, 1.3))
            for (t, d) in golpes:
                vv = int(rng.integers(46, 58))
                for n in v:
                    nota(k * 4 + t, 1, n, vv, d)
    elif est == "afro68":
        prev = None
        for k in range(nb):
            r, q = AFRO[k % 4]; rs = AFRO[(k + 1) % 4][0]
            rn = _cerca(r, 36, 31, 46); f5 = rn + 7 if rn + 7 <= 46 else rn - 5
            nota(k * 4, 0, rn, 90, 1.8); nota(k * 4 + 2, 0, f5, 84, 1.5)
            nota(k * 4 + 3 + 2 / 3, 0, _cerca(rs, rn, 31, 46), 86, 0.3)
            v = _voicing(r, q, prev); prev = v
            for t in (1, 5 / 3, 3):
                vv = int(rng.integers(48, 60))
                for n in v:
                    nota(k * 4 + t, 1, n, vv, 0.5)
    elif est == "fusion":
        prev = None
        for k in range(nb):
            r, q = FUSION[k % 4]; rn = _cerca(r, 36, 31, 43)
            for (st, iv, d) in ((0, 0, 0.7), (3, 0, 0.22), (6, 12, 0.22), (8, 0, 0.45), (10, 7, 0.22), (11, 10, 0.22), (14, 0, 0.22)):
                nota(k * 4 + st / 4, 0, rn + iv, int(rng.integers(86, 100)), d)
            v = _voicing(r, q, prev); prev = v
            for (st, d) in ((2, 0.4), (7, 0.25), (10, 0.4)):
                vv = int(rng.integers(52, 64))
                for n in v:
                    nota(k * 4 + st / 4, 1, n, vv, d)
    elif est == "free":
        PED = [38, 38, 38, 38, 33, 33, 33, 33, 38, 38, 39, 38]
        PENTA = [62, 65, 67, 69, 72, 74, 77]
        for k in range(0, nb, 2):
            nota(k * 4, 0, PED[(k // 2) % len(PED)], 72, 7.6)
        for k in range(nb):
            if b.get("llamada"):
                if k % 4 in (0, 1):
                    t = 0.0
                    while t < 4:
                        d = float(rng.choice([0.5, 0.5, 1.0, 1.5]))
                        if rng.random() < 0.8:
                            nota(k * 4 + t, 1, int(rng.choice(PENTA)), int(rng.integers(62, 76)), d * 0.9)
                        t += d
            elif k % 4 == 0:
                base = int(rng.choice([62, 64, 67]))
                for n in (base, base + 5, base + 10):
                    nota(k * 4 + float(rng.choice([0, 0.5, 1])), 1, n, int(rng.integers(36, 48)), 6)


def eventos_midi(segs, bl, seed=7):
    rng = np.random.default_rng(seed); ev = []
    hum = lambda: float(rng.normal(0, 0.004))
    S = 4 * U["G"]
    for s in segs:
        if s["tipo"] == "conteo":
            beat = 60.0 / bl[s["bloque"]]["bpm"]
            for k in range(4):
                ev.append((s["t0"] + k * beat, 9, 37, 92 if k == 0 else 74, 0.1))
        if s["tipo"] == "explica":
            for (tr, ch, n, v, d) in s["paso"]["explica"][s["k"]].get("audio", []):
                ev.append((s["t0"] + tr, ch, n, v, d))
        if s["tipo"] != "bloque":
            continue
        b = bl[s["bloque"]]; beat = 60.0 / b["bpm"]; t0 = s["t0"]
        tt = lambda bar, st: t0 + (bar * 4 + (off(st) if st < S else 4)) * beat
        if not b["mudo"]:
            for i in range(b["bars"]):
                for (st, voz, g, mano, x) in (norm(e) for e in b["fn"](i)):
                    t = tt(i, st) + hum(); v = int(min(127, 8 + g * 112 + rng.normal(0, 3)))
                    nota = 46 if (voz == "hh" and x.get("abierto")) else GM[voz]
                    ev.append((t, 9, nota, v, 0.2))
                    nxt = tt(i, st + 1)
                    if x.get("z"):                     # redoble presionado: rebotes rápidos y suaves
                        fin = tt(i, st + x.get("largo", x.get("hasta", 1))); k = t + 0.026; t_ini = k
                        while k < fin - 0.03:
                            if x.get("cresc"):
                                vz = int(26 + 62 * (k - t_ini) / max(0.05, fin - t_ini) + rng.normal(0, 3))
                            else:
                                vz = int(min(110, (30 + g * 40) + rng.integers(-6, 7)))
                            ev.append((k, 9, 38, max(12, vz), 0.05)); k += float(rng.uniform(0.022, 0.03))
                    if x.get("r"):                     # golpes dobles R R L L dentro de la corchea
                        nxt = tt(i, st + x.get("hasta", 1))
                        for j in (1, 2, 3):
                            ev.append((t + (nxt - t) * j / 4, 9, GM[voz], int(rng.integers(60, 72)), 0.05))
                    if x.get("flam"):
                        ev.append((t - 0.028, 9, GM[voz], int(rng.integers(36, 46)), 0.05))
                    if x.get("drag"):
                        ev.append((t - 0.064, 9, GM[voz], int(rng.integers(36, 46)), 0.05))
                        ev.append((t - 0.034, 9, GM[voz], int(rng.integers(38, 48)), 0.05))
        banda_unidad(b, t0, beat, rng, ev, hum)
    return ev


def audio(segs, bl, total, salida):
    import mido
    TPB = 960
    mid = mido.MidiFile(ticks_per_beat=TPB); tr = mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=1_000_000, time=0))
    msgs = []
    pb, pk = PROGRAMAS.get(U["estilo"], (32, 0))
    for ch, prog, vol, rev in ((9, 32, 112 if U["estilo"] != "cool" else 100, 34), (0, pb, 104, 18), (1, pk, 74, 46),
                               *U.get("canales_extra", [])):
        msgs += [(0, mido.Message("program_change", channel=ch, program=prog)),
                 (0, mido.Message("control_change", channel=ch, control=7, value=vol)),
                 (0, mido.Message("control_change", channel=ch, control=91, value=rev)),
                 (0, mido.Message("control_change", channel=ch, control=93, value=0))]
    for (t, ch, n, v, d) in eventos_midi(segs, bl):
        t = max(0.0, t)
        msgs.append((int(t * TPB), mido.Message("note_on", channel=ch, note=n, velocity=max(1, min(127, v)))))
        msgs.append((int((t + d) * TPB), mido.Message("note_off", channel=ch, note=n, velocity=0)))
    msgs.sort(key=lambda x: (x[0], 0 if x[1].type == "note_off" else 1))
    last = 0
    for tk, m in msgs:
        tr.append(m.copy(time=tk - last)); last = tk
    td = tempfile.mkdtemp(); mp = os.path.join(td, "u.mid"); raw = os.path.join(td, "raw.wav")
    mid.save(mp)
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.55", "-R", "1", "-C", "0", "-r", "44100",
                    "-o", "synth.reverb.room-size=0.42", "-o", "synth.reverb.damp=0.35", "-o", "synth.reverb.level=0.6",
                    "-o", "synth.reverb.width=0.9", "-F", raw, SF2, mp], check=True)
    w = wave.open(raw); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, 2).astype(np.float32); w.close()
    n = int(total * 44100)
    x = x[:n] if len(x) >= n else np.vstack([x, np.zeros((n - len(x), 2), np.float32)])
    x *= (0.89 * 32767) / max(1.0, np.abs(x).max())
    w = wave.open(salida, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(44100)
    w.writeframes(x.astype(np.int16).tobytes()); w.close()


# ======================================================================= dibujo
_FONDO = None
def fondo():
    global _FONDO
    if _FONDO is None:
        _FONDO = D.fondo(T).resize((W, H))
    return _FONDO


def ajusta(d, texto, tam, ancho, minimo=22):
    while tam > minimo and d.textlength(texto, font=F(tam)) > ancho:
        tam -= 2
    return F(tam)


def cabecera(d, titulo, sub, bpm, bpms):
    tag = U["tag"]; w = d.textlength(tag, font=F(28))
    d.rounded_rectangle([60, 40, 60 + w + 44, 90], 25, fill=(247, 242, 232)); d.text((82, 48), tag, font=F(28), fill=OSC)
    d.text((60, 110), titulo, font=ajusta(d, titulo, 66, 1150), fill=CLARO)
    d.rounded_rectangle([60, 200, 200, 210], 5, fill=ORO)
    d.text((60, 226), sub, font=ajusta(d, sub, 34, 1150, 24), fill=MUT)
    bt = f"{bpm} BPM"; bw = d.textlength(bt, font=F(118))
    d.text((W - 60 - bw, 24), bt, font=F(118), fill=ORO)
    x = W - 60; i0 = bpms.index(bpm)
    for j in reversed(range(len(bpms))):
        s = str(bpms[j]); ww = d.textlength(s, font=F(30)) + 36; x -= ww
        if j == i0:
            d.rounded_rectangle([x, 176, x + ww, 224], 24, fill=ORO); c = OSC
        elif j < i0:
            d.rounded_rectangle([x, 176, x + ww, 224], 24, outline=(90, 100, 122), width=2); c = (110, 120, 142)
        else:
            d.rounded_rectangle([x, 176, x + ww, 224], 24, outline=ORO, width=2); c = ORO2
        d.text((x + 18, 182), s, font=F(30), fill=c); x -= 12


_KITS = {}
def kit_img(luz):
    k = tuple(sorted(luz.items()))
    if k not in _KITS:
        img = Image.new("RGB", (1080, 620), PAN)
        br = {v: g for v, g in luz.items() if v not in ("hhp", "hh", "hho")}
        if "hhp" in luz:
            br["hat"] = max(br.get("hat", 0), 0.28)
        if "bell" in luz:
            br["ride"] = max(br.get("ride", 0), luz["bell"])
        for v in ("hh", "hho"):
            if v in luz:
                br["hat"] = max(br.get("hat", 0), luz[v])
        KIT.dibujar(img, 20, T, {v: CLARO for v in D.ORDER}, br, "hho" in luz, luz.get("kick", 0) > 0.3, F(24))
        if "hhp" in luz:
            ImageDraw.Draw(img).text((KIT.P_HAT_X + 44, 20 + 532), "Pedal hi-hat", font=F(24), fill=ORO)
        _KITS[k] = img.resize((458, 263), Image.LANCZOS)
    return _KITS[k]


# ---- partitura (caché por contenido del par de compases y por nota resaltada)
_SVG = {}; _PNG = {}
NOTA_BOX = (70, 312, 1850, 654)


def partitura(par_evs, rel_bar, step):
    key = repr(par_evs)
    if key not in _SVG:
        _SVG[key] = N.svg(par_evs, U["G"], metro=False, compas=U.get("compas", "4/4"))
    s = _SVG[key]
    k2 = (hashlib.md5(key.encode()).hexdigest(), rel_bar, step)
    if k2 not in _PNG:
        m = re.search(r'width="([\d.]+)px" height="([\d.]+)px"', s)
        w0, h0 = float(m.group(1)), float(m.group(2))
        z = min(4.2, (NOTA_BOX[2] - NOTA_BOX[0]) / w0, (NOTA_BOX[3] - NOTA_BOX[1]) / h0)
        res = N.ids_paso(rel_bar, step) if step >= 0 else ()
        _PNG[k2] = N.png(s, w0 * z, resaltar=res, color=CLARO, color_res=ORO)
    return _PNG[k2]


def tablatura(d, b, bar, paso_act, sin_sonido=False):
    """Los mismos 2 compases en una fila: lo que ya sonó relleno, lo actual dorado, lo que viene en contorno."""
    G = U["G"]; S = 4 * G; par = (bar // 2) * 2
    muestra = [norm(e) for i in range(min(24, b["bars"])) for e in b["fn"](i)]
    usadas = [v for v in U["voces"] if v in {e[1] for e in muestra}]
    manos = any(e[3] for e in muestra)
    nr = max(1, len(usadas) + (1 if manos else 0))
    y0 = 734; bh = min(34, 192 / nr); tx0, tx1 = 790, 1856; tc = (tx1 - tx0) / (2 * S); fz = min(24, int(bh * 0.8))
    y1 = y0 + bh * nr
    d.rounded_rectangle([580, 672, W - 40, 934], 22, fill=PAN)
    d.text((604, 682), "Tablatura", font=F(22), fill=MUT)
    for k2 in range(2):
        bb = par + k2
        if bb >= b["bars"]:
            continue
        x0 = tx0 + k2 * S * tc; act = bb == bar
        d.text((x0 + 6, 682), f"Comp. {bb + 1}", font=F(22), fill=ORO if act else MUT)
        for s in range(S):
            cx = x0 + tc * s + tc / 2; big = s % G == 0
            d.text((cx, y0 - 16), U["lab"][s], font=F(28 if big else 22), fill=CLARO if big else (110, 122, 146), anchor="mm")
        if act and paso_act >= 0:
            d.rectangle([x0 + tc * paso_act + 3, y0 - 2, x0 + tc * (paso_act + 1) - 3, y0 + 2], fill=ORO)
    for r, v in enumerate(usadas):
        y = y0 + r * bh + bh / 2
        d.text((604, y), U["nombre"][v], font=F(fz if v != "hhp" else fz - 2), fill=MUT, anchor="lm")
        d.line([tx0, y, tx1, y], fill=GRID, width=2)
    if manos:
        d.text((604, y0 + len(usadas) * bh + bh / 2), "Manos", font=F(fz), fill=MUT, anchor="lm")
    for s in range(2 * S + 1):
        x = tx0 + tc * s
        col = (150, 160, 184) if s % S == 0 else ((96, 108, 134) if s % G == 0 else GRID)
        d.line([x, y0 + 2, x, y0 + len(usadas) * bh], fill=col, width=4 if s % S == 0 else (2 if s % G == 0 else 1))
    ya = (bar, paso_act)
    for k2 in range(2):
        bb = par + k2
        if bb >= b["bars"]:
            continue
        x0 = tx0 + k2 * S * tc
        for (st, v, g, mano, x) in (norm(e) for e in b["fn"](bb)):
            y = y0 + usadas.index(v) * bh + bh / 2; cx = x0 + tc * st + tc / 2
            rad = min(15, bh * .36) if g > 0.4 else min(9, bh * .22)
            c = ORO if g >= 0.95 else CLARO
            ab = (bb, st); ahora = ab == ya
            if x.get("z"):                          # redoble presionado: línea ondulada hasta la y
                pts = [(cx + k, y + (5 if (k // 6) % 2 else -5)) for k in range(0, int(tc * x.get("largo", x.get("hasta", 1))), 6)]
                d.line(pts, fill=ORO if ahora else c, width=3)
            if x.get("flam") or x.get("drag"):
                for j in range(1 if x.get("flam") else 2):
                    gx = cx - rad - 9 - j * 11
                    d.ellipse([gx - 4, y - 4, gx + 4, y + 4], fill=ORO if ahora else c)
            if sin_sonido:
                if ahora:
                    d.ellipse([cx - rad - 5, y - rad - 5, cx + rad + 5, y + rad + 5], fill=ORO)
                else:
                    d.ellipse([cx - rad, y - rad, cx + rad, y + rad], outline=c, width=3)
            elif ahora:
                rr = rad + 6; d.ellipse([cx - rr, y - rr, cx + rr, y + rr], fill=ORO)
            elif ab < ya:
                d.ellipse([cx - rad, y - rad, cx + rad, y + rad], fill=c)
            else:
                d.ellipse([cx - rad, y - rad, cx + rad, y + rad], outline=c, width=3)
            if x.get("abierto"):                     # hi-hat abierto: una o encima
                d.text((cx + rad + 9, y - rad + 2), "o", font=F(18), fill=ORO if ahora else c, anchor="mm")
            if x.get("r"):                           # dos barras = golpes dobles
                for j in (-4, 4):
                    d.line([cx - 9 + j, y + 11, cx + 9 + j, y - 11], fill=OSC if (ahora or ab < ya) else c, width=3)
            if mano:
                fm = F(min(26, int(bh * 0.85)) if len(mano) <= 2 else max(14, min(20, int(tc / len(mano) * 1.6))))
                d.text((cx, y0 + len(usadas) * bh + bh / 2), mano, font=fm, fill=ORO if ahora else CLARO, anchor="mm")


def pie(d, bar, bars, aviso):
    yb = 950
    d.text((60, yb - 6), f"COMPÁS {bar + 1} DE {bars}", font=F(34), fill=CLARO)
    x0 = 420; wseg = min(56, (1150 - x0) / bars - 8)
    for i in range(bars):
        xx = x0 + i * (wseg + 8)
        d.rounded_rectangle([xx, yb + 6, xx + wseg, yb + 26], 8, fill=ORO if i < bar else (ORO2 if i == bar else (44, 52, 70)))
    if aviso:
        w = d.textlength(aviso, font=F(32))
        d.rounded_rectangle([W - 60 - w - 48, yb - 12, W - 60, yb + 42], 27, outline=ORO, width=3)
        d.text((W - 60 - w - 24, yb - 4), aviso, font=F(32), fill=ORO2)
    d.text((60, 1028), U["musica"], font=FR(24), fill=(110, 120, 142))
    D.leyenda_manos(d, W - 60, 1024, dict(T, lane=PAN), F(24))


def aviso_de(bl, i, bar=None):
    b = bl[i]
    partes = b["paso"].get("partes")
    if partes and bar is not None:
        p = (bar // 2) % len(partes)
        return f"Parte {p + 1} de {len(partes)}  ·  {partes[p]}"
    if b["mudo"]:
        return "Tú tocas: ritmo y rellenos"
    sig = bl[i + 1] if i + 1 < len(bl) else None
    if sig and sig["paso"]["n"] == b["paso"]["n"] and sig["clave"] == b["clave"]:
        return f"Lo que viene: {sig['bpm']} BPM"
    return "Último tempo de esta parte"


def cuadro_bloque(i, bl, bar, st, conteo=None):
    b = bl[i]; p = b["paso"]
    fr = fondo().copy(); d = ImageDraw.Draw(fr)
    cabecera(d, f"Paso {p['n']} · {p['titulo']}", b["etiqueta"], b["bpm"], escalera(bl, i))
    luz = {}
    if not b["mudo"] and st >= 0:
        for (s, v, g, m, x) in (norm(e) for e in b["fn"](bar)):
            if s == st:
                luz["hho" if (v == "hh" and x.get("abierto")) else v] = 1.0 if g > 0.4 else 0.55
    d.rounded_rectangle([40, 672, 560, 934], 22, fill=PAN)
    if not b.get("libre"):
        fr.paste(kit_img(luz), (70, 672))
    d = ImageDraw.Draw(fr)
    if b["mudo"]:
        d.text((300, 914), "Sin batería: toca tú", font=F(22), fill=ORO2, anchor="mm")
    if b.get("libre"):
        d.rounded_rectangle([40, 280, W - 40, 934], 22, fill=PAN)
        gl = p.get("guia_libre")
        if gl:                                   # mapa del tramo libre: en qué parte vas y qué probar
            sec = min(len(gl) - 1, max(0, bar) // 4)
            d.text((90, 312), "TOCA LIBRE  ·  PARTE " + f"{sec + 1} DE {len(gl)}", font=F(34), fill=MUT)
            d.text((90, 440), gl[sec][0], font=F(104), fill=ORO, anchor="lm")
            d.text((90, 560), gl[sec][1], font=ajusta(d, gl[sec][1], 46, 1000), fill=CLARO, anchor="lm")
            if sec + 1 < len(gl):
                d.text((90, 650), "Después: " + gl[sec + 1][0], font=F(34), fill=MUT, anchor="lm")
            for k, (tt, _) in enumerate(gl):
                y = 330 + k * 72; on = k == sec; hecho = k < sec
                d.rounded_rectangle([1240, y, 1840, y + 60], 16, fill=ORO if on else (34, 41, 58),
                                    outline=None if on else ((90, 100, 124) if hecho else GRID), width=2)
                d.text((1268, y + 30), f"{k + 1}  {tt}", font=F(30), fill=OSC if on else (MUT if hecho else CLARO), anchor="lm")
            d.text((90, 720), "Compases " + f"{sec * 4 + 1} a {sec * 4 + 4}", font=F(30), fill=MUT, anchor="lm")
        else:
            d.text((W / 2, 420), "TOCA LIBRE", font=F(110), fill=ORO, anchor="mm")
            for k, linea in enumerate(["Sin compás que seguir: escucha la nota del bajo.", "Texturas, silencios, matices y colores.",
                                       "Responde a lo que suena; no hay respuesta correcta."]):
                d.text((W / 2, 560 + k * 74), linea, font=F(44), fill=CLARO, anchor="mm")
        pie(d, bar, b["bars"], "Tramo libre")
        return fr
    par = (bar // 2) * 2
    evs = [b["fn"](bb) for bb in (par, par + 1) if bb < b["bars"]]
    d.rounded_rectangle([40, 280, W - 40, 662], 22, fill=PAN)
    d.text((64, 290), f"Partitura  ·  compases {par + 1} y {par + 2}" if len(evs) == 2 else f"Partitura  ·  compás {par + 1}",
           font=F(22), fill=MUT)
    img = partitura(evs, bar - par, st if st >= 0 else -1)
    x = NOTA_BOX[0] + (NOTA_BOX[2] - NOTA_BOX[0] - img.width) // 2
    y = NOTA_BOX[1] + (NOTA_BOX[3] - NOTA_BOX[1] - img.height) // 2
    fr.paste(img, (int(x), int(y)), img); d = ImageDraw.Draw(fr)
    tablatura(d, b, bar, st, sin_sonido=b["mudo"])
    pie(d, bar, b["bars"], aviso_de(bl, i, bar))
    if conteo:
        ov = Image.new("RGBA", (W, H), (4, 6, 10, 222)); fr = Image.alpha_composite(fr.convert("RGBA"), ov).convert("RGB"); d = ImageDraw.Draw(fr)
        d.text((W / 2, 230), f"PREPÁRATE  ·  {b['bpm']} BPM", font=F(66), fill=ORO, anchor="mm")
        et = b["etiqueta"]
        d.text((W / 2, 330), et, font=ajusta(d, et, 44, 1700), fill=CLARO, anchor="mm")
        for k in range(4):
            cx = W / 2 + (k - 1.5) * 220; on = k < conteo
            d.ellipse([cx - 85, 560 - 85, cx + 85, 560 + 85], fill=ORO if on else None, outline=ORO, width=5)
            d.text((cx, 560), str(k + 1), font=F(110), fill=OSC if on else ORO2, anchor="mm")
        d.text((W / 2, 760), "Sin batería: entra tú en el próximo 1" if b["mudo"] else "Entra en el próximo 1", font=F(44), fill=CLARO, anchor="mm")
    return fr


def tarjeta(tipo, segs=None, paso=None):
    fr = fondo().copy(); d = ImageDraw.Draw(fr)
    if tipo == "paso":
        tag = f"PASO {paso['n']} DE {U.get('pasos_total', len(U['pasos']))}"; w = d.textlength(tag, font=F(34))
        d.rounded_rectangle([160, 170, 160 + w + 52, 230], 30, fill=ORO); d.text((186, 178), tag, font=F(34), fill=OSC)
        d.text((160, 270), paso["titulo"], font=ajusta(d, paso["titulo"], 96, 1600), fill=CLARO)
        d.rounded_rectangle([160, 400, 340, 412], 6, fill=ORO)
        d.text((160, 440), paso["sub"], font=ajusta(d, paso["sub"], 44, 1600), fill=ORO2)
        for k, linea in enumerate(paso["texto"]):
            d.ellipse([168, 566 + k * 92, 188, 586 + k * 92], fill=ORO)
            d.text((216, 576 + k * 92), linea, font=ajusta(d, linea, 42, 1500), fill=CLARO, anchor="lm")
        bpms = sorted({b[0] for b in paso["bloques"]})
        d.text((160, 900), "Tempos: " + "  ·  ".join(str(x) for x in bpms) + " BPM", font=F(36), fill=MUT)
        D.leyenda_manos(d, W - 160, 905, dict(T, lane=PAN), F(26))
    elif tipo == "intro":
        tag = U["tag"]
        d.rounded_rectangle([160, 120, 160 + d.textlength(tag, font=F(32)) + 52, 178], 29, fill=(247, 242, 232))
        d.text((186, 128), tag, font=F(32), fill=OSC)
        d.text((160, 210), U["titulo"], font=ajusta(d, U["titulo"], 84, 1600), fill=CLARO)
        d.rounded_rectangle([160, 324, 340, 336], 6, fill=ORO)
        d.text((160, 360), U["bajada"], font=ajusta(d, U["bajada"], 36, 1600), fill=MUT)
        y = 450; lista = [s for s in segs if s["tipo"] == "paso"]
        dos = len(lista) > 7; fz, lh, colw = (30, 50, 820) if dos else (40, 70, 1600)
        porcol = (len(lista) + 1) // 2 if dos else len(lista)
        for j, s in enumerate(lista):
            x0 = 160 + (j // porcol) * colw if dos else 160; yy = y + (j % porcol) * lh
            m, ss = divmod(int(s["t0"] + U.get("t_offset", 0)), 60)
            d.text((x0, yy), f"{m:02d}:{ss:02d}", font=F(fz), fill=ORO)
            txt = f"Paso {s['paso']['n']} · {s['paso']['titulo']}"
            d.text((x0 + (125 if dos else 170), yy), txt, font=ajusta(d, txt, fz, colw - 150), fill=CLARO)
        y = y + porcol * lh
        d.text((160, y + 30), U["leyenda"], font=ajusta(d, U["leyenda"], 30, 1600), fill=MUT)
    else:
        d.text((160, 260), U.get("fin_titulo", f"Fin de la unidad {UNUM}"), font=F(96), fill=CLARO)
        d.rounded_rectangle([160, 390, 340, 402], 6, fill=ORO)
        for k, linea in enumerate(U["fin"]):
            d.ellipse([168, 466 + k * 92, 188, 486 + k * 92], fill=ORO)
            d.text((216, 476 + k * 92), linea, font=ajusta(d, linea, 42, 1550), fill=CLARO, anchor="lm")
    return fr


# ======================================================================= estados y render
def estados(segs, bl):
    out = []; S = 4 * U["G"]
    for s in segs:
        if s["tipo"] in ("intro", "fin"):
            out.append(((s["tipo"],), s["t0"], s["dur"]))
        elif s["tipo"] == "paso":
            out.append((("paso", s["paso"]["n"]), s["t0"], s["dur"]))
        elif s["tipo"] == "explica":
            ex = s["paso"]["explica"][s["k"]]
            for j, (tr, du) in enumerate(ex.get("fases", [(0.0, ex["dur"])])):
                out.append((("explica", s["paso"]["n"], s["k"], j), s["t0"] + tr, du))
        elif s["tipo"] == "conteo":
            beat = 60.0 / bl[s["bloque"]]["bpm"]
            for k in range(4):
                out.append((("conteo", s["bloque"], k + 1), s["t0"] + k * beat, beat))
        else:
            b = bl[s["bloque"]]; beat = 60.0 / b["bpm"]
            for bar in range(b["bars"]):
                for st in range(S):
                    t = s["t0"] + (bar * 4 + off(st)) * beat
                    tn = s["t0"] + (bar * 4 + (off(st + 1) if st + 1 < S else 4)) * beat
                    out.append((("bloque", s["bloque"], bar, st), t, tn - t))
    return out


_CTX = {}
def _init(unum):
    global U, UNUM
    if UNIDADES[unum].get("offset_de") and "t_offset" not in UNIDADES[unum]:
        U = UNIDADES[UNIDADES[unum]["offset_de"]]; _, _, tprev = linea_tiempo()
        UNIDADES[unum]["t_offset"] = tprev
    UNUM = unum; U = UNIDADES[unum]
    segs, bl, _ = linea_tiempo()
    _CTX["segs"], _CTX["bl"] = segs, bl


def dibuja(clave):
    segs, bl = _CTX["segs"], _CTX["bl"]
    if clave[0] in ("intro", "fin"):
        return tarjeta(clave[0], segs)
    if clave[0] == "paso":
        return tarjeta("paso", paso=next(p for p in U["pasos"] if p["n"] == clave[1]))
    if clave[0] == "explica":
        return next(p for p in U["pasos"] if p["n"] == clave[1])["explica"][clave[2]]["draw"](clave[3])
    if clave[0] == "conteo":
        return cuadro_bloque(clave[1], bl, 0, -1, conteo=clave[2])
    return cuadro_bloque(clave[1], bl, clave[2], clave[3])


def _trabajo(args):
    clave, ruta = args
    if not os.path.exists(ruta):
        dibuja(clave).save(ruta, quality=90)
    return ruta


def nombre(clave):
    return "_".join(str(x) for x in clave) + ".jpg"


def main(unum, salida, muestras=None):
    _init(unum)
    segs, bl = _CTX["segs"], _CTX["bl"]; total = segs[-1]["t0"] + segs[-1]["dur"]
    print(f"unidad {unum}: {total/60:.1f} min, {len(bl)} bloques", flush=True)
    cap = [(s["t0"] + U.get("t_offset", 0), f"Paso {s['paso']['n']} · {s['paso']['titulo']}") for s in segs if s["tipo"] == "paso"]
    json.dump(dict(total=total, capitulos=cap), open(os.path.splitext(salida)[0] + "_capitulos.json", "w"), ensure_ascii=False, indent=1)
    if muestras:
        os.makedirs(muestras, exist_ok=True)
        elegidos = [("intro",), ("paso", U["pasos"][min(1, len(U["pasos"]) - 1)]["n"]), ("conteo", 0, 2)]
        vistos = set()
        for i, b in enumerate(bl):
            k = (b["paso"]["n"], b["clave"])
            if k not in vistos:
                vistos.add(k); elegidos.append(("bloque", i, 3, 4 * U["G"] - 3))
        elegidos += [("bloque", 4, 4, 0), ("fin",)]
        for c in elegidos:
            if c[0] == "bloque" and (c[1] >= len(bl) or c[2] >= bl[c[1]]["bars"]):
                continue
            dibuja(c).save(os.path.join(muestras, nombre(c)), quality=88)
        print("muestras:", len(elegidos)); return
    work = os.path.splitext(salida)[0] + "_frames"; os.makedirs(work, exist_ok=True)
    wav = os.path.splitext(salida)[0] + ".wav"
    audio(segs, bl, total, wav); print("audio listo", flush=True)
    est = estados(segs, bl)
    unicos = list(dict.fromkeys(c for c, _, _ in est))
    print(f"{len(est)} estados, {len(unicos)} cuadros únicos", flush=True)
    with Pool(2, initializer=_init, initargs=(unum,)) as pool:
        for k, _ in enumerate(pool.imap_unordered(_trabajo, [(c, os.path.join(work, nombre(c))) for c in unicos], chunksize=16)):
            if k % 1000 == 0:
                print(f"  cuadros {k}/{len(unicos)}", flush=True)
    lista = os.path.join(work, "lista.txt")
    with open(lista, "w") as f:
        for c, t0, dur in est:
            f.write(f"file '{os.path.join(work, nombre(c))}'\nduration {dur:.6f}\n")
        f.write(f"file '{os.path.join(work, nombre(est[-1][0]))}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista, "-i", wav,
                    "-vf", f"fps={FPS}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "30", "-tune", "stillimage",
                    "-pix_fmt", "yuv420p", "-g", "120", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100",
                    "-c:a", "aac", "-b:a", "128k", "-t", f"{total:.3f}", "-movflags", "+faststart", salida], check=True)
    print("listo", salida, flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--muestras" in a:
        main(int(a[0]), a[1], muestras=a[a.index("--muestras") + 1])
    else:
        main(int(a[0]), a[1])
