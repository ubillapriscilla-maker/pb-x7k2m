"""Unidad 10 del estudio de jazz: FREE JAZZ, versión 2 (18 dic 2026). Video privado.

La versión 1 era casi entera de semicorcheas parejas a tempo fijo sobre una sola nota pedal: sonaba a ejercicio,
no a free jazz. Esta versión usa la grilla de tresillos (swing) y cada compás cambia; la banda (saxo alto,
contrabajo y piano) también cambia y conversa con la batería.

Referencias reales de cada paso:
- Redoble presionado (press roll): golpe que se deja rebotar contra el parche; alternado y junto suena continuo
  (Baby Dodds en Nueva Orleans; en el free se usa como color y para crecer).
- Swing libre: el cuarteto de Ornette Coleman (1959, sin piano): swing rápido pero sin acordes fijos; Billy Higgins
  y Ed Blackwell conversan con el saxo.
- Imitar: Ed Blackwell, la melodía en los toms (raíces de Nueva Orleans).
- Dos tiempos a la vez: "Lonely Woman" (Ornette Coleman, 1959): la batería va rápida y el saxo flota lento.
- Energía: Rashied Ali ("Interstellar Space", con Coltrane, 1967) y los racimos de notas (clusters) de Cecil Taylor.
Los motivos y melodías del saxo son originales (generados), no citas de grabaciones.
"""
import math, random, re
from PIL import ImageDraw
from types import SimpleNamespace as NS
import jazz_patrones as J1
import jazz_unidades as JU

G = 3
LAB = J1.LAB12
SC = [57, 60, 62, 64, 65, 67, 69, 72, 74, 76, 77, 79]          # Re dórico / blues, registro de saxo alto
HHP = [(3, "hhp", 0.6, None), (9, "hhp", 0.6, None)]
SAX, BAJO, PIANO, ARCO = 2, 0, 1, 3


def rnd(*k):
    return random.Random("u10-" + "-".join(str(x) for x in k))


def ride_swing(g=0.6):
    return [(0, "ride", g, "R"), (3, "ride", g + 0.1, "R"), (5, "ride", g - 0.14, "R"),
            (6, "ride", g, "R"), (9, "ride", g + 0.1, "R"), (11, "ride", g - 0.14, "R")]


def tiempo_suave():
    return [(s, "ride", 0.42, "R") for s in (0, 3, 6, 9)] + HHP


def t_beats(s):
    return s // 3 + (s % 3) / 3


# ------------------------------------------------------------------ motivos del saxo (y su imitación)
def motivo(seed, dens="media", barras=1):
    """[(paso, duración en pasos, nota MIDI, velocidad)] dentro de `barras` compases de 12 pasos."""
    r = random.Random("mot-" + str(seed)); S = 12 * barras
    if dens == "baja":
        ons = sorted(r.sample(range(0, S, 3), 2 * barras)); ons[0] = 0
    else:
        p = {"media": (0.55, 0.12, 0.5), "alta": (0.85, 0.65, 0.8)}[dens]
        ons = [s for s in range(S) if r.random() < p[s % 3]]
        if not ons or ons[0] > 2:
            ons = [0] + ons
        while len(ons) < 3 * barras:
            ons = sorted(set(ons + [r.randrange(S)]))
    idx = r.randint(4, 8); out = []
    for j, s in enumerate(ons):
        if j:
            idx = max(0, min(len(SC) - 1, idx + r.choice([-2, -1, -1, 1, 1, 2, 3, -3])))
        d = (ons[j + 1] - s) if j + 1 < len(ons) else max(2, S - s)
        v = r.randint(78, 98) if s % 3 == 0 else r.randint(66, 86)
        out.append((s, d, SC[idx], v))
    return out


ROTA = {"t1": "t3", "t3": "snare", "snare": "t1"}


def imitar(m, desplaza=0, rota=False, cierre=False):
    """El ritmo del motivo en los toms: nota aguda = tom 1, media = caja, grave = tom de piso."""
    ps = [p for (_, _, p, _) in m]; lo, hi = min(ps), max(ps)
    out = []; mano = "L"
    for (s, d, p, v) in m:
        s2 = s + desplaza
        if s2 >= 12:
            continue
        rel = (p - lo) / (hi - lo) if hi > lo else 0.5
        voz = "t1" if rel > 0.66 else ("snare" if rel > 0.33 else "t3")
        if rota:
            voz = ROTA[voz]
        mano = "R" if mano == "L" else "L"
        if voz == "t3":
            mano = "R"
        out.append((s2, voz, round(min(0.95, 0.5 + 0.45 * (v - 66) / 32), 2), mano))
    if cierre:
        out = [e for e in out if e[0] != 11] + [(11, "crash", 0.95, "R"), (11, "kick", 0.85, None)]
    return out


def flujo(r, pasos, g, acentos=True, platillo=False):
    """Tresillos que recorren la batería, manos alternadas (la izquierda no cruza al tom de piso)."""
    out = []
    for j, s in enumerate(pasos):
        mano = "R" if j % 2 == 0 else "L"
        voz = r.choice(["snare", "t1", "t3", "t3"]) if mano == "R" else r.choice(["snare", "snare", "t1"])
        gg = g + (0.15 if (acentos and s % 3 == 0) else 0)
        if platillo and s % 6 == 0 and mano == "R":
            voz = "crash"
        out.append((s, voz, round(min(1.0, gg), 2), mano))
    return out


# ------------------------------------------------------------------ paso 1 · el redoble presionado, explicado
def zr(s, g, mano, cresc=False):
    x = {"z": True, "largo": 1}
    if cresc:
        x["cresc"] = True
    return (s, "snare", round(g, 2), mano, x)


def z1(i):
    return [zr(b * 3, 0.62, "R") for b in range(4)]


def z2(i):
    return [zr(b * 3, 0.62, "RL"[b % 2]) for b in range(4)]


def z3(i):
    return [zr(b * 3 + k, 0.62 if k == 0 else 0.5, "RL"[(b * 2 + (k > 0)) % 2]) for b in range(4) for k in (0, 2)]


def z4(i):
    return [zr(s, 0.6, "RL"[s % 2]) for s in range(12)]


def z5(i):
    c = i % 4
    if c == 3:
        return [zr(s, 0.6 - 0.035 * s, "RL"[s % 2]) for s in range(9)] + [(9, "crash", 0.95, "R"), (9, "kick", 0.9, None)]
    return [zr(s, (0.3, 0.62, 0.9)[c] + 0.025 * s * (1 if c < 2 else -1), "RL"[s % 2]) for s in range(12)]


def _V():
    import jazz_video as V
    return V


def _buzz(t, dur, g=0.7):
    """Un golpe presionado: el golpe y los rebotes rápidos que se apagan (como lo suena el motor del video)."""
    r = random.Random(f"bz-{t:.3f}")
    ev = [(t, 9, 38, int(8 + g * 112), 0.1)]; k = t + 0.026
    while k < t + dur - 0.02:
        ev.append((k, 9, 38, max(14, int(30 + g * 40 - 22 * (k - t) / dur + r.randint(-5, 5))), 0.05))
        k += r.uniform(0.022, 0.03)
    return ev


def _base(titulo, etiqueta):
    V = _V(); fr = V.fondo().copy(); d = ImageDraw.Draw(fr)
    w = d.textlength(etiqueta, font=V.F(30))
    d.rounded_rectangle([120, 70, 120 + w + 48, 124], 27, fill=V.ORO)
    d.text((144, 78), etiqueta, font=V.F(30), fill=V.OSC)
    d.text((120, 150), titulo, font=V.ajusta(d, titulo, 66, 1680), fill=V.CLARO)
    return V, fr, d


def ex_que_es(j):
    V, fr, d = _base("¿Qué es el redoble presionado?", "PASO 1  ·  PRIMERO ENTIÉNDELO")
    for k, x0 in enumerate((120, 990)):
        on = j == k or j == 2
        d.rounded_rectangle([x0, 270, x0 + 810, 900], 26, fill=V.PAN, outline=V.ORO if on else V.GRID, width=6 if on else 2)
        d.text((x0 + 40, 300), ("Golpe normal", "Golpe presionado")[k], font=V.F(54), fill=V.ORO if on else V.CLARO)
        if j == k:
            d.text((x0 + 770, 334), "Escucha", font=V.F(30), fill=V.ORO2, anchor="rm")
        yp = 600; col = V.ORO if on else V.CLARO
        d.line([x0 + 60, yp + 10, x0 + 760, yp + 10], fill=(120, 130, 150), width=6)
        d.text((x0 + 760, yp + 26), "parche", font=V.F(24), fill=V.MUT, anchor="ra")
        d.text((x0 + 60, 400), "la baqueta:", font=V.F(24), fill=V.MUT)
        if k == 0:
            pts = [(x0 + 90, 440), (x0 + 330, yp), (x0 + 570, 440)]
        else:
            pts = [(x0 + 90, 440), (x0 + 270, yp)]; x = x0 + 270; h = 70.0
            while h > 5:
                pts += [(x + 22, yp - h), (x + 44, yp)]; x += 44; h *= 0.74
            pts.append((x + 120, yp))
        d.line(pts, fill=col, width=7, joint="curve")
        ys = 700
        d.text((x0 + 60, ys - 30), "cómo suena:", font=V.F(24), fill=V.MUT)
        spikes = ([(x0 + 330 + q * 6, 50 * (0.55 ** q)) for q in range(8)] if k == 0
                  else [(x0 + 270 + q * 9, 46 * (0.93 ** q)) for q in range(34)])
        for (x, a) in spikes:
            d.line([x, ys + 45 - a, x, ys + 45 + a], fill=col, width=4)
        l1, l2 = (("La baqueta golpea y sube sola.", "Un solo sonido: “tac”."),
                  ("Aprietas un poquito la baqueta contra el parche", "y rebota sola muchas veces: “zzzz”."))[k]
        d.text((x0 + 40, 800), l1, font=V.ajusta(d, l1, 32, 740), fill=V.CLARO)
        d.text((x0 + 40, 845), l2, font=V.ajusta(d, l2, 32, 740), fill=V.CLARO)
    pie = "En la partitura, el golpe presionado lleva una z en la plica." if j == 2 else "Escucha la diferencia."
    d.text((V.W / 2, 970), pie, font=V.F(40), fill=V.ORO2 if j == 2 else V.MUT, anchor="mm")
    return fr


AUD_QUE_ES = [(t, 9, 38, 92, 0.1) for t in (1.2, 2.2, 3.2)] + [e for t in (5.6, 6.8, 8.0) for e in _buzz(t, 0.42)]

FILAS_Z = [("1 · Negras, manos alternadas", ("Los zzz quedan separados.",), z2),
           ("2 · Corcheas con swing", ("Los zzz casi se tocan.",), z3),
           ("3 · Tresillos", ("Se juntan y suena continuo:", "esto es el redoble presionado."), z4)]
_NOT = {}


def _nota_img(fn, ancho, alto):
    V = _V()
    if fn not in _NOT:
        svg = V.N.svg([fn(0)], 3, metro=False)
        m = re.search(r'width="([\d.]+)px" height="([\d.]+)px"', svg); w0, h0 = float(m.group(1)), float(m.group(2))
        _NOT[fn] = V.N.png(svg, w0 * min(ancho / w0, alto / h0), color=V.CLARO)
    return _NOT[fn]


def ex_se_junta(j):
    V, fr, d = _base("Cuando los zzz se juntan: el redoble", "PASO 1  ·  CÓMO SE JUNTA")
    for q, (tit, sub, fn) in enumerate(FILAS_Z):
        y = 255 + q * 228; on = j == q or j == 3; act = j == q
        d.rounded_rectangle([120, y, 1800, y + 210], 24, fill=V.PAN, outline=V.ORO if act else V.GRID, width=5 if act else 2)
        d.text((150, y + 22), tit, font=V.F(36), fill=V.ORO if on else V.CLARO)
        for w_, linea in enumerate(sub):
            d.text((150, y + 78 + w_ * 36), linea, font=V.ajusta(d, linea, 28, 540), fill=V.ORO2 if on else V.MUT)
        img = _nota_img(fn, 480, 185)
        fr.paste(img, (780, y + (210 - img.height) // 2), img); d = ImageDraw.Draw(fr)
        x0, x1, yc = 1300, 1760, y + 120
        d.text((x0, y + 22), "el zumbido en el tiempo:", font=V.F(22), fill=V.MUT)
        for b in range(5):
            xb = x0 + (x1 - x0) * b / 4
            d.line([xb, yc - 34, xb, yc + 34], fill=V.GRID, width=2)
            if b < 4:
                d.text((xb + 6, yc + 40), str(b + 1), font=V.F(22), fill=V.MUT)
        for (s, _, g, mano, x) in fn(0):
            xa = x0 + (x1 - x0) * (s / 3) / 4; xz = x0 + (x1 - x0) * ((s + 1) / 3) / 4
            d.rounded_rectangle([xa + 1, yc - 20, xz - 1, yc + 20], 6, fill=V.ORO if on else (88, 98, 122))
    pie = "Mientras más juntos los golpes, más continuo el sonido." if j == 3 else "Escucha cómo se van juntando."
    d.text((V.W / 2, 985), pie, font=V.F(38), fill=V.ORO2 if j == 3 else V.MUT, anchor="mm")
    return fr


AUD_SE_JUNTA = [e for q, (_, _, fn) in enumerate(FILAS_Z) for (s, _, g, _, _) in fn(0) for e in _buzz(1.0 + 4 * q + s / 3, 0.32, g)]

TIPS = ["Aprieta poco: si aprietas mucho, la baqueta se ahoga y no rebota.",
        "La presión sale de los dedos, no del brazo. El brazo va suelto.",
        "Las dos manos tienen que sonar igual de largas: R = L.",
        "Empieza lento, con golpes separados, y júntalos de a poco.",
        "Ahora lo practicas en 5 niveles, a 60 y a 76 BPM."]


def ex_tips(j):
    V, fr, d = _base("Cómo tocarlo bien", "PASO 1  ·  ANTES DE TOCAR")
    for k, t in enumerate(TIPS):
        y = 300 + k * 115
        d.ellipse([130, y + 6, 158, y + 34], fill=V.ORO)
        d.text((186, y + 20), t, font=V.ajusta(d, t, 42, 1580), fill=V.CLARO, anchor="lm")
    return fr




# ------------------------------------------------------------------ paso 2 · swing libre (Ornette)
RELLENOS = [[("snare", "R"), ("snare", "L"), ("t1", "R"), ("t1", "L"), ("t3", "R"), ("kick", None)],
            [("t1", "R"), ("snare", "L"), ("t3", "R"), ("snare", "L"), ("t3", "R"), ("t3", "R")],
            [("snare", "R"), ("t1", "L"), ("snare", "R"), ("snare", "L"), ("t3", "R"), ("kick", None)]]


def fab_swing(bpm):
    def f(i):
        r = rnd("sw", bpm, i); c = i % 4
        e = ride_swing() + HHP
        for s in r.sample([2, 5, 8, 11, 4, 7, 10], 1 if c < 2 else 3):
            if r.random() < 0.7:
                e.append((s, "snare", r.choice([0.35, 0.5, 0.72]), "L"))
            else:
                e.append((s, "kick", r.choice([0.45, 0.62]), None))
        if c == 3:
            e = [x for x in e if x[0] < 6 or x[1] == "hhp"]
            e += [(6 + j, v, round(0.6 + 0.06 * j, 2), m) for j, (v, m) in enumerate(r.choice(RELLENOS))]
        if c == 0 and i > 0:
            e = [x for x in e if not (x[0] == 0 and x[1] == "ride")] + [(0, "crash", 0.95, "R"), (0, "kick", 0.85, None)]
        return e
    return f


# ------------------------------------------------------------------ paso 3 · imitar (Ed Blackwell)
def fab_imitar(bpm):
    def f(i):
        if i % 2 == 0:
            return tiempo_suave()
        return imitar(motivo(("im", bpm, i // 2))) + HHP
    return f


# ------------------------------------------------------------------ paso 4 · rudimentos como respuesta
MELO = [[("snare", "R"), ("snare", "L"), ("t1", "R")], [("t1", "L"), ("snare", "R"), ("snare", "L")],
        [("t3", "R"), ("snare", "L"), ("t3", "R")], [("snare", "L"), ("t3", "R"), ("snare", "L")]]
ORQ = [("snare", "t1", "t3", "snare"), ("t1", "snare", "t3", "t3"), ("snare", "snare", "t1", "t3"), ("t3", "snare", "t1", "snare")]
CRASH6 = [(6, "crash", 1.0, "R"), (6, "kick", 0.95, None)]


def resp_z(cyc, c):
    if cyc % 2 == 0:                                   # crece y aterriza en el crash
        if c == 2:
            return [zr(s, 0.3 + 0.05 * s, "RL"[s % 2]) for s in range(12)]
        return [zr(s, 0.88, "RL"[s % 2]) for s in range(6)] + CRASH6
    if c == 2:                                         # parte fuerte y se apaga
        return [(0, "crash", 0.95, "R"), (0, "kick", 0.9, None)] + [zr(s, 0.85 - 0.045 * s, "RL"[(s + 1) % 2]) for s in range(1, 12)]
    return [zr(s, 0.3, "RL"[s % 2]) for s in range(6)] + [(9, "t1", 0.7, "R"), (11, "t3", 0.8, "R")]


def flam_beats(vs, beats):
    e = []
    for b in beats:
        v = vs[b]; der = b % 2 == 0
        if not der and v == "t3":
            v = "t1"
        e.append((b * 3, v, 0.9, "lR" if der else "rL", {"flam": "l" if der else "r"}))
        for k, m in ((1, "L" if der else "R"), (2, "R" if der else "L")):
            e.append((b * 3 + k, v if not (v == "t3" and m == "L") else "snare", 0.42, m))
    return e


def resp_flam(cyc, c):
    vs = ORQ[cyc % len(ORQ)]
    return flam_beats(vs, range(4)) if c == 2 else flam_beats(vs[::-1], range(2)) + CRASH6


def resp_mel(cyc, c):
    cel = [MELO[k] for k in [(0, 1, 2, 3), (2, 3, 0, 1), (1, 0, 3, 2), (3, 2, 1, 0)][cyc % 4]]
    nb = 4 if c == 2 else 2
    e = [(b * 3 + k, v, 0.88 if k == 0 else 0.5, m) for b in range(nb) for k, (v, m) in enumerate(cel[b])]
    return e if c == 2 else e + CRASH6


def fab_resp(tipo):
    f_resp = {"z": resp_z, "flam": resp_flam, "mel": resp_mel}[tipo]
    def fab(bpm):
        def f(i):
            cyc, c = divmod(i, 4)
            return ride_swing(0.45) + HHP if c < 2 else f_resp(cyc, c) + HHP
        return f
    return fab




# ------------------------------------------------------------------ paso 5 · contrastar y desarrollar
def fab_contraste(bpm):
    def f(i):
        cyc, c = divmod(i, 4); r = rnd("ct", bpm, i)
        if c < 2:
            return tiempo_suave()
        if cyc % 2 == 0:                    # el saxo habló mucho: la batería deja espacio
            return [(0, "crash", 0.9, "R"), (0, "kick", 0.8, None)] if c == 2 else [(6, "bell", 0.4, "R"), (11, "snare", 0.3, "L")]
        pasos = list(range(12)) if c == 2 else list(range(9))
        e = flujo(r, pasos, 0.5 if c == 2 else 0.65)
        return e + ([(9, "crash", 1.0, "R"), (9, "kick", 0.9, None)] if c == 3 else [])
    return f


def fab_desarrollo(bpm):
    def f(i):
        cyc, c = divmod(i, 4)
        if c < 2:
            return tiempo_suave()
        m = motivo(("de", bpm, cyc))
        return imitar(m) if c == 2 else imitar(m, desplaza=1, rota=True, cierre=True)
    return f


# ------------------------------------------------------------------ paso 6 · dos tiempos a la vez (Lonely Woman)
def fab_dos(bpm):
    def f(i):
        r = rnd("dos", bpm, i)
        e = ride_swing(0.55) + HHP
        s = r.choice([2, 5, 8, 11]); e.append((s, "snare", 0.4, "L"))
        if i % 4 == 3:
            e.append((11, "kick", 0.6, None))
        return e
    return f


# ------------------------------------------------------------------ paso 7 · energía (Rashied Ali / Cecil Taylor)
DENS = [3, 6, 9, 12, 12, 12, 12, 1]
GBASE = [0.35, 0.42, 0.5, 0.58, 0.66, 0.74, 0.85, 1.0]


def fab_energia(bpm):
    def f(i):
        c = i % 8; r = rnd("en", bpm, i)
        if c == 7:
            return [(0, "crash", 1.0, "R"), (0, "kick", 1.0, None)]
        if c == 0:
            return [(s, "ride", 0.4, "R") for s in (0, 3, 6, 9)] + flujo(r, sorted(r.sample([2, 5, 8, 11], 2)), 0.35, acentos=False)
        if c == 5:
            e = [(0, "snare", 0.55, "R", {"z": True, "largo": 3, "cresc": True}), (3, "snare", 0.75, "L", {"z": True, "largo": 3, "cresc": True})] + flujo(r, range(6, 12), GBASE[c])
        else:
            n = DENS[c]
            pasos = sorted(set(range(0, 12, 3)) | set(r.sample([s for s in range(12) if s % 3], max(0, n - 4)))) if n < 12 else range(12)
            e = flujo(r, pasos, GBASE[c], platillo=c >= 4)
        if c >= 4:
            e += [(0, "kick", 0.75, None), (6, "kick", 0.75, None)]
        return e
    return f


# ------------------------------------------------------------------ pasos 8 y 9
CALLS = ("media", "alta", "baja")


def fab_tu(bpm):
    def f(i):
        cyc, c = divmod(i, 4)
        if c < 2:
            return []
        m = motivo(("tu", bpm, cyc, c - 2), CALLS[cyc % 3])
        return imitar(m) if CALLS[cyc % 3] != "alta" else [(0, "crash", 0.9, "R"), (0, "kick", 0.8, None)] if c == 2 else []
    return f


PARTES = ["Calma", "Toms y silencios", "Crece", "Máximo", "El corte", "Pulso", "Conversa", "Final"]


def fab_libre(bpm):
    """Tramo libre guiado: 8 partes de 2 compases. En la vuelta 'modelo' suena; en las de 'tu' es solo una idea."""
    def f(i):
        p, c = divmod(i % 16, 2); r = rnd("lib", bpm, i)
        if p == 0:
            return ([(0, "ride", 0.3, "R"), (5, "ride", 0.25, "R"), (9, "ride", 0.3, "R")] if c == 0 else
                    [(3, "bell", 0.3, "R"), (8, "ride", 0.25, "R"), (4, "kick", 0.3, None)])
        if p == 1:
            return ([(0, "t1", 0.55, "R"), (5, "t3", 0.5, "R")] if c == 0 else
                    [(2, "snare", 0.4, "L"), (9, "t3", 0.6, "R"), (11, "t1", 0.45, "L")])
        if p == 2:
            pasos = sorted(set(range(0, 12, 3)) | set(r.sample([s for s in range(12) if s % 3], 2 if c == 0 else 5)))
            return flujo(r, pasos, 0.45 if c == 0 else 0.6)
        if p == 3:
            return flujo(r, range(12), 0.85, platillo=True) + [(0, "kick", 0.8, None), (6, "kick", 0.8, None)]
        if p == 4:
            return [(0, "crash", 1.0, "R"), (0, "kick", 1.0, None)] if c == 0 else []
        if p == 5:
            return ride_swing(0.5) + HHP
        if p == 6:
            return tiempo_suave() if c == 0 else imitar(motivo(("lib", bpm, i // 2))) + HHP
        if c == 0:
            return [zr(s, 0.3 + 0.045 * s, "RL"[s % 2]) for s in range(12)]
        return [zr(s, 0.85 + 0.02 * s, "RL"[s % 2]) for s in range(6)] + CRASH6
    return f




# ------------------------------------------------------------------ banda (saxo alto, contrabajo, piano)
def _sax_motivo(out, m, bar, vel_mas=0, transp=0):
    for (s, d, p, v) in m:
        out.append((bar * 4 + t_beats(s), SAX, p + transp, min(120, v + vel_mas), max(0.25, d / 3 * 0.92)))


def _caminando(out, bars, r, centros, vel=(80, 92), desde=0):
    prev = 38
    for k in range(bars):
        raiz = centros[k % len(centros)]
        for q in range(4):
            if q == 0:
                n = min((raiz + o for o in (-12, 0, 12)), key=lambda x: abs(x - prev))
            elif q == 3:
                sig = centros[(k + 1) % len(centros)]
                n = min((sig + o for o in (-13, -11, -1, 1, 11, 13)), key=lambda x: abs(x - prev))
            else:
                n = prev + r.choice([-2, -1, 1, 2, 3, -3, 4])
            n = max(28, min(50, n)); prev = n
            out.append(((desde + k) * 4 + q, BAJO, n, r.randint(*vel), 0.9))


def _cluster(out, t, r, n=5, lo=36, hi=84, vel=(70, 96), d=0.5):
    base = r.randint(lo, hi - 8)
    for j in range(n):
        out.append((t, PIANO, base + j * r.choice([1, 1, 2]), r.randint(*vel), d))


def banda(b, rng):
    n = b["paso"]["n"]; bpm = b["bpm"]; nb = b["bars"]; clave = b.get("clave")
    r = rnd("banda", n, clave, bpm); out = []
    if n == 1:                                          # redoble presionado: fondo muy suave para oír el zumbido
        for k in range(nb):
            if k % 2 == 0:
                out.append((k * 4, ARCO, 38 if (k // 2) % 2 == 0 else 33, 46, 7.8))
            if clave == "z5" and k % 4 == 1:
                out.append((k * 4, SAX, 69, 58, 6.0))
    elif n == 2:                                        # swing libre: sin piano, como el cuarteto de Ornette
        _caminando(out, nb, r, [38, 38, 41, 41, 39, 39, 43, 36])
        for k in range(0, nb, 4):
            _sax_motivo(out, motivo(("sw", bpm, k), "alta", barras=2), k)
    elif n == 3:
        for k in range(nb):
            out += [(k * 4, BAJO, 38, 84, 1.8), (k * 4 + 2, BAJO, 45 if k % 2 == 0 else 33, 80, 1.8)]
            if k % 2 == 0:
                _sax_motivo(out, motivo(("im", bpm, k // 2)), k)
    elif n == 4:                                        # rudimentos como respuesta: el saxo pregunta 2 compases
        _caminando(out, nb, r, [38, 38, 41, 41], vel=(70, 82))
        for k in range(0, nb, 4):
            _sax_motivo(out, motivo(("rr", clave, bpm, k), "media", barras=2), k)
    elif n == 5:
        for k in range(nb):
            cyc, c = divmod(k, 4)
            out += [(k * 4, BAJO, 38, 82, 1.8), (k * 4 + 2, BAJO, 33, 78, 1.8)]
            if c == 0:
                if clave == "contraste":
                    _sax_motivo(out, motivo(("ct", bpm, cyc), "alta" if cyc % 2 == 0 else "baja", barras=2), k)
                else:
                    m = motivo(("de", bpm, cyc))
                    _sax_motivo(out, m, k); _sax_motivo(out, m, k + 1, transp=2)
    elif n == 6:                                        # dos tiempos: melodía lenta sobre la batería rápida
        MEL = [(0, 3, 69), (3, 1, 67), (4, 4, 65), (8, 2, 64), (10, 2, 62), (12, 6, 69), (18, 2, 72), (20, 4, 70),
               (24, 3, 69), (27, 1, 67), (28, 6, 65), (34, 2, 64), (36, 8, 62)]
        lenta = 1.0
        for (t, d, p) in MEL:
            if t * lenta < nb * 4:
                out.append((t * lenta + r.uniform(0, 0.25), SAX, p, r.randint(74, 90), d * lenta * 0.95))
        for k in range(0, nb, 2):
            out.append((k * 4, ARCO, (38, 34, 33, 38, 36, 33)[(k // 2) % 6], 72, 7.8))
    elif n == 7:                                        # energía: clusters de Cecil Taylor, saxo que grita
        for k in range(nb):
            c = k % 8
            if c == 7:
                _cluster(out, k * 4, r, 8, 30, 90, (108, 120), 1.2)
                out += [(k * 4, BAJO, 26, 120, 1.0), (k * 4, SAX, 80, 118, 0.8)]
                continue
            for j in range((1, 2, 3, 4, 6, 8, 10)[c]):
                _cluster(out, k * 4 + r.choice([0, 1, 2, 3]) + r.choice([0, 1 / 3, 2 / 3]), r, r.randint(3, 6),
                         vel=(60 + 7 * c, 80 + 6 * c), d=0.3)
            pasos_bajo = (1, 1, 2, 2, 3, 3, 3)[c]
            for q in range(4 * pasos_bajo):
                out.append((k * 4 + q / pasos_bajo, BAJO, r.randint(31, 47), r.randint(80, 100), 0.9 / pasos_bajo))
            if c >= 2:
                for _ in range(c - 1):
                    out.append((k * 4 + r.choice([0, 1, 2, 3, 2 / 3, 5 / 3]), SAX, r.randint(72, 82), min(124, 86 + 5 * c), r.choice([0.4, 0.7, 1.2])))
    elif n == 8:                                        # respondes tú: el saxo pregunta 2 compases
        for k in range(nb):
            cyc, c = divmod(k, 4)
            out.append((k * 4, BAJO, 38 if c < 2 else 33, 72, 3.6))
            if c < 2:
                _sax_motivo(out, motivo(("tu", bpm, cyc, c), CALLS[cyc % 3]), k)
    elif n == 9:                                        # libre guiado: 8 partes de 2 compases
        for k in range(nb):
            p, c = divmod(k % 16, 2)
            if p == 0:
                out.append((k * 4, ARCO, 38, 50 + 6 * c, 4.0))
            elif p == 1:
                out.append((k * 4, ARCO, 33, 56, 4.0))
                if c == 0:
                    _sax_motivo(out, motivo(("li", bpm, k), "baja"), k, vel_mas=-10)
            elif p == 2:
                out.append((k * 4, ARCO, 38, 68 + 10 * c, 4.0))
                for _ in range(1 + 2 * c):
                    _cluster(out, k * 4 + r.choice([0, 1, 2, 3]), r, 4, 40, 80, (58, 78), 0.4)
                _sax_motivo(out, motivo(("li", bpm, k), "media"), k)
            elif p == 3:
                for q in range(12):
                    out.append((k * 4 + q / 3, BAJO, r.randint(31, 47), r.randint(88, 104), 0.3))
                for _ in range(6):
                    _cluster(out, k * 4 + r.choice([0, 1, 2, 3]) + r.choice([0, 1 / 3, 2 / 3]), r, 5, 30, 90, (90, 112), 0.3)
                _sax_motivo(out, motivo(("li", bpm, k), "alta"), k, vel_mas=14, transp=5)
            elif p == 4:
                if c == 0:
                    _cluster(out, k * 4, r, 8, 30, 90, (108, 120), 1.0)
                    out += [(k * 4, BAJO, 26, 118, 1.0), (k * 4, SAX, 79, 112, 0.7)]
            elif p == 5:
                _caminando(out, 1, r, [38], vel=(72, 84), desde=k)
            elif p == 6:
                _caminando(out, 1, r, [41], vel=(68, 80), desde=k)
                if c == 0:
                    _sax_motivo(out, motivo(("lib", bpm, k // 2)), k)
            elif c == 0:
                out += [(k * 4, ARCO, 38, 78, 4.0), (k * 4, SAX, 72, 80, 3.8)]
            else:
                _cluster(out, k * 4 + 2, r, 6, 40, 76, (100, 116), 2.0)
                out += [(k * 4 + 2, SAX, 74, 104, 2.0), (k * 4 + 2, BAJO, 26, 112, 2.0)]
    return out


# ------------------------------------------------------------------ armado de la unidad
def unidad():
    P = JU.P
    rud = {
        "z1": dict(nombre="Nivel 1 · Un golpe presionado por tiempo", mano="solo la derecha: R R R R", fn=z1),
        "z2": dict(nombre="Nivel 2 · Negras con manos alternadas", mano="R L R L  (los zzz quedan separados)", fn=z2),
        "z3": dict(nombre="Nivel 3 · Corcheas con swing", mano="R L R L  (los zzz casi se tocan)", fn=z3),
        "z4": dict(nombre="Nivel 4 · Tresillos: el redoble presionado", mano="R L R L...  (suena continuo)", fn=z4),
        "z5": dict(nombre="Nivel 5 · El redoble que crece y baja", mano="suave, fuerte, suave y un golpe de crash", fn=z5),
        "r_z": dict(nombre="Responde con el redoble presionado", mano="R L en tresillos: crece hasta el crash o parte fuerte y se apaga",
                    fn=fab_resp("z")(70), fab=fab_resp("z")),
        "r_flam": dict(nombre="Responde con el flam acentuado", mano="lR L R  ·  rL R L  (cada vez por otros tambores)",
                       fn=fab_resp("flam")(70), fab=fab_resp("flam")),
        "r_mel": dict(nombre="Responde con tresillos melódicos", mano="R L alternadas por caja y toms (la izquierda no cruza)",
                      fn=fab_resp("mel")(70), fab=fab_resp("mel")),
        "contraste": dict(nombre="Respuesta: contrastar", mano="si el saxo llena, tú dejas espacio; si deja espacio, tú llenas",
                          fn=fab_contraste(100), fab=fab_contraste),
        "desarrollo": dict(nombre="Respuesta: desarrollar", mano="imita el motivo y después muévelo un tresillo y cambia los toms",
                           fn=fab_desarrollo(100), fab=fab_desarrollo),
        "modelo": dict(nombre="Primero escucha el ejemplo", mano="la batería toca cada parte", fn=fab_libre(80), fab=fab_libre),
        "tu": dict(nombre="Ahora tú", mano="la batería no suena: la partitura es solo una idea", fn=fab_libre(80), fab=fab_libre, mudo=True),
    }
    explica = [dict(dur=14.5, fases=[(0.0, 5.0), (5.0, 4.5), (9.5, 5.0)], draw=ex_que_es, audio=AUD_QUE_ES),
               dict(dur=17.0, fases=[(0.0, 5.0), (5.0, 4.0), (9.0, 4.0), (13.0, 4.0)], draw=ex_se_junta, audio=AUD_SE_JUNTA),
               dict(dur=12.0, draw=ex_tips)]
    pasos = [
        P(1, "El redoble presionado, paso a paso", "Qué es, cómo suena y cómo se junta hasta sonar continuo",
          ["Primero lo ves y lo escuchas explicado.",
           "Después lo practicas en 5 niveles: de golpes sueltos al redoble continuo.",
           "Se usa en todo el jazz: de Nueva Orleans (Baby Dodds) al free."],
          [(b, 4, k) for k in ("z1", "z2", "z3", "z4", "z5") for b in (60, 76)], explica=explica),
        P(2, "Swing libre: el tiempo de Ornette", "Swing rápido sin acordes fijos: saxo, contrabajo y batería",
          ["Así sonaba el cuarteto de Ornette Coleman (1959): sin piano y sin acordes fijos.",
           "Mientras el saxo toca, acompañas poco. Cuando calla, conversas más.",
           "Cada compás cambia: lee la partitura, no repitas el anterior."],
          [(110, 8), (130, 8), (150, 8)], fab_swing(110), fab=fab_swing),
        P(3, "Imitar: la melodía en los toms", "El saxo toca un motivo y la batería lo repite en los toms",
          ["Compás 1: el saxo toca un motivo y tú solo llevas el tiempo suave.",
           "Compás 2: repites su ritmo en los toms. Nota aguda = tom 1, media = caja, grave = tom de piso.",
           "Así tocaba Ed Blackwell: la batería también canta."],
          [(90, 8), (110, 8), (130, 8)], fab_imitar(90), fab=fab_imitar),
        P(4, "Rudimentos como respuesta", "El saxo pregunta 2 compases y tú respondes con el rudimento",
          ["Mientras el saxo pregunta, llevas el swing suave en el ride.",
           "Respondes 2 compases con el rudimento, cada vez por otros tambores, y caes en el crash.",
           "Redoble presionado, flam acentuado y tresillos melódicos, a 70 y a 100 BPM."],
          [(b, 8, k) for k in ("r_z", "r_flam", "r_mel") for b in (70, 100)]),
        P(5, "Contrastar y desarrollar", "Dos formas más de responder al saxo",
          ["Contrastar: si el saxo llena todo, tú dejas espacio; si deja espacio, tú llenas.",
           "Desarrollar: imitas su motivo y después lo cambias de lugar y de tambor.",
           "El saxo pregunta 2 compases y la batería responde 2."],
          [(100, 8, "contraste"), (100, 8, "desarrollo"), (120, 8, "contraste"), (120, 8, "desarrollo")]),
        P(6, "Dos tiempos a la vez", "La batería va rápida y el saxo flota lento",
          ["Como en “Lonely Woman” de Ornette Coleman: el saxo toca lento y libre.",
           "Tú no lo sigues: mantienes el swing rápido, parejo y liviano.",
           "Es el ejercicio de independencia más importante del free."],
          [(130, 12), (150, 12), (170, 12)], fab_dos(130), fab=fab_dos),
        P(7, "Energía: crecer juntos", "De casi nada a todo en 8 compases, y un corte",
          ["Cada compás tiene más notas y más volumen, como Rashied Ali con Coltrane.",
           "El piano toca racimos de notas (clusters), como Cecil Taylor.",
           "Compás 8: un golpe con toda la banda y silencio. El corte es parte de la música."],
          [(90, 8), (110, 8), (130, 8)], fab_energia(90), fab=fab_energia),
        P(8, "Respondes tú", "El saxo pregunta 2 compases y tú respondes 2",
          ["La batería no suena: la respuesta es tuya.",
           "La partitura muestra una respuesta posible, solo como idea.",
           "Usa lo de la unidad: imitar, contrastar, desarrollar, redoble y silencio."],
          [(90, 12), (110, 12)], fab_tu(90), fab=fab_tu, mudo=True, llamada=True),
        P(9, "Libre guiado: escucha y después toca", "8 partes de 2 compases: primero toca la batería y después tú",
          ["Primero escuchas un ejemplo: la batería toca las 8 partes con la banda.",
           "Después la batería calla y tocas tú; la partitura queda como idea.",
           "Calma, toms y silencios, crece, máximo, el corte, pulso, conversa y final."],
          [(80, 16, "modelo"), (80, 16, "tu"), (100, 16, "tu")], partes=PARTES),
    ]

    def bloques():
        out = JU.bloques_de(pasos, rud)
        for b in out:
            ru = rud.get(b["clave"]) or {}
            fab = ru.get("fab") or b["paso"].get("fab")
            if fab:
                b["fn"] = fab(b["bpm"])
            if ru.get("mudo"):
                b["mudo"] = True
        return out

    info = dict(tag="ESTUDIO DE JAZZ  ·  UNIDAD 10: FREE JAZZ", titulo="Free jazz: escuchar, responder y crear",
                bajada="El redoble presionado explicado, el swing libre de Ornette Coleman, la melodía en los toms, "
                       "dos tiempos a la vez, la energía que crece y un tramo libre guiado.",
                musica="Video privado de estudio  ·  saxo alto, contrabajo y piano libres (sin acordes fijos)", estilo="free2",
                leyenda="Dorado = golpe fuerte  ·  punto chico = suave  ·  z = golpe presionado  ·  1 · y = las 3 notas del tresillo",
                fin=["En el free no hay errores de tempo, pero sí de escucha.",
                     "Meta de la unidad: responder al saxo de 3 formas distintas (imitar, contrastar, desarrollar).",
                     "Vuelve a tocar el paso 9 cada semana: cada vez vas a escuchar más."])
    guia = dict(
        titulo="Unidad 10 · Free jazz", sub="Desde 1959: sin acordes fijos y a veces sin tempo; la batería escucha, responde y crea.",
        intro="En el free jazz la batería deja de ser solo el reloj: crea <b>colores, silencios y energía</b> y conversa con los "
              "demás. El video parte explicando el <b>redoble presionado</b> (aprietas un poco la baqueta contra el parche y "
              "rebota sola: “zzz”; si alternas las manos rápido, los zumbidos se juntan y suena continuo). Sigue con el swing "
              "libre del cuarteto de Ornette Coleman, tres formas de responder al saxo (imitar, contrastar y desarrollar), los "
              "rudimentos como respuesta, la independencia de “Lonely Woman”, la energía de Rashied Ali y Cecil Taylor, y "
              "termina con un tramo libre guiado: primero lo toca la batería y después tú.",
        patrones=[("Paso 1 · Redoble presionado: negras separadas (nivel 2) y tresillos continuos (nivel 4)", [z2(0), z4(0)],
                   ["Nivel 2", "Nivel 4"], "La z en la plica = golpe presionado. Aprieta poco y deja que la baqueta rebote."),
                  ("Paso 2 · Swing libre: un compás con el saxo y el compás del relleno", [fab_swing(110)(1), fab_swing(110)(3)],
                   ["Comp. 2", "Comp. 4"], None),
                  ("Paso 3 · Imitar: tiempo suave y la respuesta en los toms", [fab_imitar(90)(0), fab_imitar(90)(1)],
                   ["Saxo", "Batería"], "Nota aguda del saxo = tom 1, media = caja, grave = tom de piso.")],
        rud=[("r_z", None), ("r_flam", None), ("r_mel", None)], rud_compas=True,
        toms=None, sin_titulo="Pasos 8 y 9 · Respondes tú y tocas libre",
        sin="En el paso 8 el saxo pregunta y tú respondes (la batería no suena). En el paso 9 primero la batería toca un "
            "ejemplo de 8 partes (calma, toms y silencios, crece, máximo, el corte, pulso, conversa y final) y después las "
            "tocas tú, a 80 y a 100 BPM.",
        semana="día 1, paso 1 (redoble presionado) · día 2, pasos 2 y 3 · día 3, paso 4 · día 4, paso 5 · día 5, pasos 6 y 7 · "
               "día 6, pasos 8 y 9 · día 7, escuchar “Lonely Woman” y “Free Jazz” de Ornette Coleman.",
        registro=["Paso 1 · redoble presionado (nivel 4)", "Paso 1 · redoble que crece y baja", "Paso 2 · swing libre",
                  "Paso 3 · imitar", "Paso 4 · responder con rudimentos", "Paso 5 · contrastar y desarrollar",
                  "Paso 6 · dos tiempos", "Paso 7 · energía", "Paso 8 · respondo yo", "Paso 9 · libre guiado"])
    extra = dict(banda_fn=banda, canales_extra=[(SAX, 65, 96, 40), (ARCO, 43, 92, 44)])
    return NS(n=10, G=G, LAB=LAB, COMPAS="4/4", SWING=None, VOCES=JU.ORDEN, NOMBRE=JU.NOM, PASOS=pasos, RUD=rud,
              bloques=bloques, INFO=info, GUIA=guia, EXTRA=extra, BPMS=(60, 80, 100, 120, 140, 160))
