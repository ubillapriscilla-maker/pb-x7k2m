"""Video largo PRIVADO de estudio de jazz (14 dic 2026), unidad 1: Swing.

- Batería: Jazz Kit del SoundFont GeneralUser GS. Bajo acústico caminando y piano (voicings sin fundamental)
  sobre un blues de Fa de 12 compases: cada bloque es uno o dos coros.
- Pantalla con el mismo diseño de los largos (fondo oscuro, dorado = fuerte): batería iluminada a la izquierda,
  tablatura de 2 compases en tresillos a la derecha ("1 · y"), escalera de tempos, barra de compases y conteo.
- Los cuadros se dibujan una vez por estado (cada nota del tresillo) y ffmpeg los une con su duración exacta.

Uso: python3 jazz_video.py salida.mp4 [--muestras dir]
"""
import sys, os, bisect, json, random, subprocess, tempfile, wave
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import drumlib as D, kit2 as KIT, kit as KIT0
import jazz_patrones as J

W, H, FPS = 1920, 1080, 30
F = lambda s: ImageFont.truetype(D.BOLD, s)
FR = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s)
T = D.TEMAS["azul"]
ORO = (255, 196, 61); ORO2 = (255, 214, 120); CLARO = (236, 240, 248); MUT = (150, 162, 186); PAN = (20, 25, 37)
GRID = (44, 52, 70); OSC = (16, 18, 24)
SF2 = "/home/claude/mrbumpy409/generaluser-gs/GeneralUser-GS.sf2"
UNIDAD = "ESTUDIO DE JAZZ  ·  UNIDAD 1: SWING"
TARJETA_PASO, TARJETA_INTRO, TARJETA_FIN = 7.0, 16.0, 8.0

# ======================================================================= línea de tiempo
def linea_tiempo():
    """Segmentos en orden: dict(tipo, t0, dur, ...)."""
    segs = []; t = 0.0
    bl = J.bloques_u1()
    segs.append(dict(tipo="intro", t0=t, dur=TARJETA_INTRO)); t += TARJETA_INTRO
    paso_prev = None
    for i, b in enumerate(bl):
        if b["paso"]["n"] != paso_prev:
            segs.append(dict(tipo="paso", t0=t, dur=TARJETA_PASO, paso=b["paso"])); t += TARJETA_PASO
            paso_prev = b["paso"]["n"]
        beat = 60.0 / b["bpm"]
        segs.append(dict(tipo="conteo", t0=t, dur=4 * beat, bloque=i)); t += 4 * beat
        segs.append(dict(tipo="bloque", t0=t, dur=b["bars"] * 4 * beat, bloque=i)); t += b["bars"] * 4 * beat
    segs.append(dict(tipo="fin", t0=t, dur=TARJETA_FIN)); t += TARJETA_FIN
    return segs, bl, t


def escalera(bl, i):
    """Tempos del mismo paso y misma figura/rudimento (para la escalera de arriba)."""
    b = bl[i]
    return [x["bpm"] for x in bl if x["paso"]["n"] == b["paso"]["n"] and x["clave"] == b["clave"]]


# ======================================================================= audio
GM = {"ride": 51, "crash": 49, "snare": 38, "kick": 36, "hhp": 44, "t1": 48, "t3": 43, "aro": 37}
BLUES = [[(5, "7", 4)], [(10, "7", 4)], [(5, "7", 4)], [(0, "m7", 2), (5, "7", 2)], [(10, "7", 4)], [(11, "o7", 4)],
         [(5, "7", 4)], [(2, "7", 4)], [(7, "m7", 4)], [(0, "7", 4)], [(5, "7", 2), (2, "7", 2)], [(7, "m7", 2), (0, "7", 2)]]
TONOS = {"7": [0, 4, 7, 10], "m7": [0, 3, 7, 10], "o7": [0, 3, 6, 9]}


def _cerca(pc, ref, lo=28, hi=50):
    c = [n for n in range(lo, hi + 1) if n % 12 == pc]
    return min(c, key=lambda n: abs(n - ref))


def bajo_caminando(nbars, rng):
    """Una nota por tiempo: fundamental en el 1 de cada acorde, notas del acorde en el medio y
    aproximación cromática a la siguiente fundamental en el último tiempo."""
    segs = []
    for k in range(nbars):
        segs += BLUES[k % 12]
    notas = []; prev = 41
    for j, (r, q, n) in enumerate(segs):
        rn = _cerca(r, prev)
        sig = segs[(j + 1) % len(segs)][0]
        linea = [rn]
        if n == 4:
            arriba = rn < 38 if rng.random() < 0.8 else rn >= 38
            tt = TONOS[q]
            if arriba:
                op = rng.choice([[tt[1], tt[2]], [2, tt[1]], [tt[1], tt[2]]])
                linea += [rn + op[0], rn + op[1]]
            else:
                op = rng.choice([[tt[3] - 12, tt[2] - 12], [-2, tt[2] - 12], [tt[3] - 12, tt[2] - 12]])
                linea += [rn + op[0], rn + op[1]]
            ref = linea[-1]
        else:
            ref = rn
        objetivo = _cerca(sig, ref)
        if objetivo == ref:
            objetivo = _cerca(sig, ref + 6)
        linea.append(objetivo + (1 if ref > objetivo else -1))
        linea = [x if 28 <= x <= 50 else (x + 12 if x < 28 else x - 12) for x in linea]
        notas += linea; prev = linea[-1]
    return notas      # len = nbars * 4


def _voicing(r, q, prev):
    if q == "7":
        formas = [[4, 9, 10, 14], [10, 14, 16, 21]]
    elif q == "m7":
        formas = [[3, 7, 10, 14], [10, 14, 15, 19]]
    else:
        formas = [[0, 3, 6, 9], [3, 6, 9, 12]]
    cand = []
    for f in formas:
        for o in range(36, 72, 12):
            v = [r + o + x for x in f]
            if 50 <= v[0] <= 62:
                cand.append(v)
    if not prev:
        return min(cand, key=lambda v: abs(v[0] - 55))
    return min(cand, key=lambda v: sum(abs(a - b) for a, b in zip(v, prev)))


def piano_comping(nbars, rng):
    """[(paso_global(en tresillos), duración_pasos, notas, vel)] con ritmos típicos de comping."""
    out = []; prev = None
    for k in range(nbars):
        acs = BLUES[k % 12]
        if len(acs) == 2:
            op2 = [[(0, 4, 0), (6, 4, 1)], [(2, 3, 0), (8, 3, 1)], [(0, 3, 0), (8, 3, 1)]]; pat = op2[int(rng.integers(len(op2)))]
        else:
            op = [[(0, 2), (5, 5)], [(5, 6)], [(3, 2), (9, 2)], [(0, 8)], [], [(2, 3), (9, 2)]]
            if k < nbars - 1 and len(BLUES[(k + 1) % 12]) == 1:
                op.append("anticipa")
            el = op[int(rng.integers(len(op)))]
            if el == "anticipa":
                pat = [(5, 4, 0), (11, 6, "sig")]
            else:
                pat = [(a, d, 0) for a, d in el]
        for (paso, dur, cual) in pat:
            if cual == "sig":
                r, q, _ = BLUES[(k + 1) % 12][0]
            else:
                r, q, _ = acs[cual]
            v = _voicing(r, q, prev); prev = v
            out.append((k * 12 + paso, dur, v, int(rng.integers(46, 60))))
        if out and pat and pat[-1][2] == "sig":
            out.append(("salta", k + 1))
    # quitar el golpe del 1 del compás que ya fue anticipado
    salta = {x[1] for x in out if x[0] == "salta"}
    return [x for x in out if x[0] != "salta" and not (x[0] % 12 == 0 and x[0] // 12 in salta)]


def eventos_midi(segs, bl, seed=7):
    """[(t_seg, canal, nota, vel, dur_seg)]"""
    rng = np.random.default_rng(seed); ev = []
    hum = lambda: float(rng.normal(0, 0.004))
    for s in segs:
        if s["tipo"] == "conteo":
            b = bl[s["bloque"]]; beat = 60.0 / b["bpm"]
            for k in range(4):
                ev.append((s["t0"] + k * beat, 9, 37, 92 if k == 0 else 74, 0.1))
        if s["tipo"] != "bloque":
            continue
        b = bl[s["bloque"]]; beat = 60.0 / b["bpm"]; paso = beat / 3; t0 = s["t0"]
        if not b["mudo"]:
            for i in range(b["bars"]):
                for (st, voz, g, mano) in b["fn"](i):
                    v = int(min(127, 8 + g * 112 + rng.normal(0, 3)))
                    ev.append((t0 + (i * 12 + st) * paso + hum(), 9, GM[voz], v, 0.2))
        bajo = bajo_caminando(b["bars"], rng)
        for j, n in enumerate(bajo):
            ev.append((t0 + j * beat + hum(), 0, n, int(rng.integers(84, 96)) if j % 2 == 0 else int(rng.integers(78, 90)), beat * 0.86))
        for (pg, dur, notas, vel) in piano_comping(b["bars"], rng):
            for n in notas:
                ev.append((t0 + pg * paso + hum() + 0.004, 1, n, vel, dur * paso * 0.92))
    return ev


def audio(segs, bl, total, salida):
    import mido
    TPB = 960
    mid = mido.MidiFile(ticks_per_beat=TPB); tr = mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=1_000_000, time=0))      # 1 tiempo MIDI = 1 segundo
    msgs = []
    for ch, prog, vol, rev in ((9, 32, 112, 34), (0, 32, 104, 18), (1, 0, 74, 46)):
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
    td = tempfile.mkdtemp()
    mp = os.path.join(td, "u1.mid"); raw = os.path.join(td, "raw.wav")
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


def ajusta(d, texto, tam, ancho, minimo=30):
    while tam > minimo and d.textlength(texto, font=F(tam)) > ancho:
        tam -= 2
    return F(tam)


def cabecera(d, titulo, sub, bpm, bpms):
    w = d.textlength(UNIDAD, font=F(28))
    d.rounded_rectangle([60, 40, 60 + w + 44, 90], 25, fill=(247, 242, 232)); d.text((82, 48), UNIDAD, font=F(28), fill=OSC)
    d.text((60, 110), titulo, font=ajusta(d, titulo, 66, 1150), fill=CLARO)
    d.rounded_rectangle([60, 200, 200, 210], 5, fill=ORO)
    d.text((60, 226), sub, font=ajusta(d, sub, 34, 1150, 24), fill=MUT)
    if bpm:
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
        br = {v: g for v, g in luz.items() if v != "hhp"}
        if "hhp" in luz:
            br["hat"] = max(br.get("hat", 0), 0.28)
        KIT.dibujar(img, 20, T, {v: CLARO for v in D.ORDER}, br, False, luz.get("kick", 0) > 0.3, F(24))
        if "hhp" in luz:
            dd = ImageDraw.Draw(img)
            dd.text((KIT.P_HAT_X + 44, 20 + 532), "Pedal hi-hat", font=F(24), fill=ORO)
        _KITS[k] = img.resize((760, 436), Image.LANCZOS)
    return _KITS[k]


def tablatura(d, bl_i, bl, bar, paso_act, sin_sonido=False):
    """Dos compases quietos; lo que ya sonó relleno, lo que suena ahora en dorado grande, lo que viene en contorno."""
    b = bl[bl_i]
    par = (bar // 2) * 2
    evs = {bb: b["fn"](bb) for bb in (par, par + 1) if bb < b["bars"]}
    todas = {e[1] for i in range(min(8, b["bars"])) for e in b["fn"](i)}
    usadas = [v for v in J.VOCES if v in todas]
    manos = any(e[3] for i in range(min(8, b["bars"])) for e in b["fn"](i))
    nr = len(usadas) + (1 if manos else 0)
    bh = min(44, 228 / nr); tx0, tx1 = 1110, 1860; fz = min(25, int(bh * 0.82)); tc = (tx1 - tx0) / 12
    for k2, bb in enumerate((par, par + 1)):
        if bb >= b["bars"]:
            continue
        y0 = 356 + k2 * (bh * nr + 84); y1 = y0 + bh * nr
        act = bb == bar
        d.rounded_rectangle([860, y0 - 64, W - 40, y1 + 14], 22, fill=PAN, outline=ORO if act else None, width=3 if act else 0)
        d.text((884, y0 - 54), f"Comp. {bb + 1}", font=F(28), fill=ORO if act else MUT)
        for s in range(13):
            x = tx0 + tc * s
            d.line([x, y0 - 6, x, y1 - (bh if manos else 0)], fill=(96, 108, 134) if s % 3 == 0 else GRID, width=3 if s % 3 == 0 else 1)
        for s in range(12):
            cx = tx0 + tc * s + tc / 2; big = s % 3 == 0
            d.text((cx, y0 - 30), J.LAB12[s], font=F(34 if big else 26), fill=CLARO if big else (110, 122, 146), anchor="mm")
        for r, v in enumerate(usadas):
            y = y0 + r * bh + bh / 2
            d.text((884, y), J.NOMBRE[v], font=F(fz if v != "hhp" else fz - 2), fill=MUT, anchor="lm")
            d.line([tx0, y, tx1, y], fill=GRID, width=2)
        if manos:
            y = y0 + len(usadas) * bh + bh / 2
            d.text((884, y), "Manos", font=F(fz), fill=MUT, anchor="lm")
        mn = {}
        for (st, v, g, mano) in evs[bb]:
            y = y0 + usadas.index(v) * bh + bh / 2; cx = tx0 + tc * st + tc / 2
            rad = min(17, bh * .36) if g > 0.4 else min(10, bh * .22)
            if v == "ride" and g > 0.4:
                rad = min(14, bh * .3)
            c = ORO if g >= 0.95 else CLARO
            ab = (bb, st); ya = (bar, paso_act)
            if sin_sonido:
                if ab == ya:
                    d.ellipse([cx - rad - 6, y - rad - 6, cx + rad + 6, y + rad + 6], fill=ORO)
                else:
                    d.ellipse([cx - rad, y - rad, cx + rad, y + rad], outline=c, width=3)
            elif ab == ya:
                rr = rad + 7; d.ellipse([cx - rr, y - rr, cx + rr, y + rr], fill=ORO)
            elif ab < ya:
                d.ellipse([cx - rad, y - rad, cx + rad, y + rad], fill=c)
            else:
                d.ellipse([cx - rad, y - rad, cx + rad, y + rad], outline=c, width=3)
            if mano:
                mn[st] = mano
        if manos:
            y = y0 + len(usadas) * bh + bh / 2
            for st, m in mn.items():
                cx = tx0 + tc * st + tc / 2
                on = (bb, st) == (bar, paso_act)
                d.text((cx, y), m, font=F(min(30, int(bh))), fill=ORO if on else CLARO, anchor="mm")
        # cursor fino sobre la nota del tresillo que suena
        if act and paso_act >= 0:
            cx = tx0 + tc * paso_act
            d.rectangle([cx + 2, y0 - 6, cx + tc - 2, y0 - 2], fill=ORO)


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
    d.text((60, 1028), "Video privado de estudio  ·  bajo y piano: blues en Fa", font=FR(24), fill=(110, 120, 142))
    D.leyenda_manos(d, W - 60, 1024, dict(T, lane=PAN), F(24))


def aviso_de(bl, i):
    b = bl[i]
    if b["mudo"]:
        return "Tú tocas: ritmo, comping y relleno"
    sig = bl[i + 1] if i + 1 < len(bl) else None
    if sig and sig["paso"]["n"] == b["paso"]["n"] and sig["clave"] == b["clave"]:
        return f"Lo que viene: {sig['bpm']} BPM"
    return "Último tempo de esta parte"


def cuadro_bloque(i, bl, bar, st, conteo=None):
    b = bl[i]
    fr = fondo().copy(); d = ImageDraw.Draw(fr)
    p = b["paso"]
    cabecera(d, f"Paso {p['n']} · {p['titulo']}", b["etiqueta"], b["bpm"], escalera(bl, i))
    luz = {}
    if not b["mudo"] and st >= 0:
        for (s, v, g, m) in b["fn"](bar):
            if s == st:
                luz[v] = 1.0 if g > 0.4 else 0.55
    d.rounded_rectangle([40, 300, 820, 900], 26, fill=PAN)
    fr.paste(kit_img(luz), (50, 380)); d = ImageDraw.Draw(fr)
    d.text((70, 322), "Sin batería: toca tú" if b["mudo"] else "Lo que suena ahora se ilumina", font=F(26), fill=ORO2 if b["mudo"] else MUT)
    tablatura(d, i, bl, bar, st, sin_sonido=b["mudo"])
    pie(d, bar, b["bars"], aviso_de(bl, i))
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
        tag = f"PASO {paso['n']} DE {len(J.U1_PASOS)}"
        w = d.textlength(tag, font=F(34))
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
        d.rounded_rectangle([160, 120, 160 + d.textlength(UNIDAD, font=F(32)) + 52, 178], 29, fill=(247, 242, 232))
        d.text((186, 128), UNIDAD, font=F(32), fill=OSC)
        d.text((160, 210), "Swing: la base de todo el jazz", font=F(84), fill=CLARO)
        d.rounded_rectangle([160, 324, 340, 336], 6, fill=ORO)
        d.text((160, 360), "Ride, pies, comping y rudimentos dentro del ritmo, subiendo el tempo de a poco.", font=F(36), fill=MUT)
        y = 450
        for s in segs:
            if s["tipo"] == "paso":
                m, ss = divmod(int(s["t0"]), 60)
                d.text((160, y), f"{m:02d}:{ss:02d}", font=F(40), fill=ORO)
                d.text((330, y), f"Paso {s['paso']['n']} · {s['paso']['titulo']}", font=F(40), fill=CLARO)
                y += 70
        d.text((160, y + 30), "Dorado = golpe fuerte  ·  punto chico = suave  ·  1 · y = las 3 notas del tresillo",
               font=F(30), fill=MUT)
    else:
        d.text((160, 260), "Fin de la unidad 1", font=F(96), fill=CLARO)
        d.rounded_rectangle([160, 390, 340, 402], 6, fill=ORO)
        for k, linea in enumerate(["Repite el paso donde más te equivocaste, no el video completo.",
                                   "Meta de la unidad: el paso 4 completo a 120 BPM sin errores.",
                                   "Anota en tu guía hasta qué tempo te salió limpio."]):
            d.ellipse([168, 466 + k * 92, 188, 486 + k * 92], fill=ORO)
            d.text((216, 476 + k * 92), linea, font=F(42), fill=CLARO, anchor="lm")
    return fr


# ======================================================================= estados y render
def estados(segs, bl):
    """[(clave, t0, dur)] estados visuales en orden."""
    out = []
    for s in segs:
        if s["tipo"] in ("intro", "fin"):
            out.append(((s["tipo"],), s["t0"], s["dur"]))
        elif s["tipo"] == "paso":
            out.append((("paso", s["paso"]["n"]), s["t0"], s["dur"]))
        elif s["tipo"] == "conteo":
            beat = 60.0 / bl[s["bloque"]]["bpm"]
            for k in range(4):
                out.append((("conteo", s["bloque"], k + 1), s["t0"] + k * beat, beat))
        else:
            b = bl[s["bloque"]]; paso = 60.0 / b["bpm"] / 3
            for g in range(b["bars"] * 12):
                out.append((("bloque", s["bloque"], g // 12, g % 12), s["t0"] + g * paso, paso))
    return out


_CTX = {}
def _init(segs_bl):
    _CTX["segs"], _CTX["bl"] = segs_bl


def dibuja(clave):
    segs, bl = _CTX["segs"], _CTX["bl"]
    if clave[0] in ("intro", "fin"):
        return tarjeta(clave[0], segs)
    if clave[0] == "paso":
        return tarjeta("paso", paso=next(p for p in J.U1_PASOS if p["n"] == clave[1]))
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


def main(salida, muestras=None):
    segs, bl, total = linea_tiempo()
    print(f"duración {total/60:.1f} min, {len(bl)} bloques", flush=True)
    if muestras:
        os.makedirs(muestras, exist_ok=True); _init((segs, bl))
        for c in [("intro",), ("paso", 3), ("conteo", 0, 2), ("bloque", 0, 0, 5), ("bloque", 3, 1, 3),
                  ("bloque", 6, 0, 5), ("bloque", 13, 3, 7), ("bloque", 19, 3, 9), ("bloque", 26, 4, 0),
                  ("bloque", 30, 3, 10), ("bloque", 33, 3, 8), ("bloque", 35, 2, 3), ("fin",)]:
            if c[0] == "bloque" and c[1] >= len(bl):
                continue
            dibuja(c).save(os.path.join(muestras, nombre(c)), quality=90)
        print("muestras listas"); return
    work = os.path.splitext(salida)[0] + "_frames"; os.makedirs(work, exist_ok=True)
    wav = os.path.splitext(salida)[0] + ".wav"
    audio(segs, bl, total, wav); print("audio listo", flush=True)
    est = estados(segs, bl)
    unicos = list(dict.fromkeys(c for c, _, _ in est))
    print(f"{len(est)} estados, {len(unicos)} cuadros únicos", flush=True)
    with Pool(2, initializer=_init, initargs=((segs, bl),)) as pool:
        for k, _ in enumerate(pool.imap_unordered(_trabajo, [(c, os.path.join(work, nombre(c))) for c in unicos], chunksize=16)):
            if k % 500 == 0:
                print(f"  cuadros {k}/{len(unicos)}", flush=True)
    lista = os.path.join(work, "lista.txt")
    with open(lista, "w") as f:
        for c, t0, dur in est:
            f.write(f"file '{os.path.join(work, nombre(c))}'\nduration {dur:.6f}\n")
        f.write(f"file '{os.path.join(work, nombre(est[-1][0]))}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista, "-i", wav,
                    "-vf", f"fps={FPS}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-tune", "stillimage",
                    "-pix_fmt", "yuv420p", "-g", "60", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}",
                    "-movflags", "+faststart", salida], check=True)
    # capítulos para la descripción
    cap = [(s["t0"], f"Paso {s['paso']['n']} · {s['paso']['titulo']}") for s in segs if s["tipo"] == "paso"]
    json.dump(dict(total=total, capitulos=cap), open(os.path.splitext(salida)[0] + "_capitulos.json", "w"), ensure_ascii=False, indent=1)
    print("listo", salida, flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--muestras" in a:
        main(a[0], muestras=a[a.index("--muestras") + 1])
    else:
        main(a[0])
