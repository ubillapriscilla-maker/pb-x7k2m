"""Unidad 10 del estudio de jazz: FREE JAZZ, versión 2 (18 dic 2026). Video privado.

La versión 1 era casi entera de semicorcheas parejas a tempo fijo sobre una sola nota pedal: sonaba a ejercicio,
no a free jazz. Esta versión usa la grilla de tresillos (swing) y cada compás cambia; la banda (saxo alto,
contrabajo y piano) también cambia y conversa con la batería.

Referencias reales de cada paso:
- Olas: Sunny Murray (con Albert Ayler): el platillo como un "lavado" continuo, sin marcar compás; el bombo como color.
- Swing libre: el cuarteto de Ornette Coleman (1959, sin piano): swing rápido pero sin acordes fijos; Billy Higgins
  y Ed Blackwell conversan con el saxo.
- Imitar: Ed Blackwell, la melodía en los toms (raíces de Nueva Orleans).
- Dos tiempos a la vez: "Lonely Woman" (Ornette Coleman, 1959): la batería va rápida y el saxo flota lento.
- Energía: Rashied Ali ("Interstellar Space", con Coltrane, 1967) y los racimos de notas (clusters) de Cecil Taylor.
Los motivos y melodías del saxo son originales (generados), no citas de grabaciones.
"""
import math, random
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


# ------------------------------------------------------------------ paso 1 · olas (Sunny Murray)
def ola(i, bpm=60):
    r = rnd("ola", bpm, i // 4); c = i % 4
    amp = lambda s: 0.22 + 0.7 * max(0.0, math.sin(math.pi * (c + s / 12) / 3.2)) ** 1.3
    e = []
    if c < 2:
        e += [(s, "ride", round(amp(s), 2), "RL"[s % 2]) for s in range(12)]
    elif c == 2:
        e += [(0, r.choice(["crash", "crash", "bell"]), 0.95, "R")]
        e += [(s, "ride", round(amp(s), 2), "RL"[s % 2]) for s in range(1, 6)]
        e += [(6, "snare", 0.55, "R", {"z": True, "largo": 3, "cresc": True}), (9, "snare", 0.8, "L", {"z": True, "largo": 3, "cresc": True})]
    else:
        e += [(s, "ride", round(max(0.2, 0.7 - s * 0.06), 2), "RL"[s % 2]) for s in range(9)]
    for s in r.sample(range(12), 2 if c != 3 else 1):
        if c == 2 and s >= 6:
            continue
        e.append((s, "kick", round(r.uniform(0.3, 0.5) + (0.3 if c == 2 else 0), 2), None))
    return e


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


# ------------------------------------------------------------------ paso 4 · rudimentos como colores
def r_ola_z(i):
    gs = (0.3, 0.45, 0.62, 0.8) if i % 2 == 0 else (0.9, 0.7, 0.5, 0.32)
    return [(b * 3, "snare", gs[b], "RL"[b % 2], {"z": True, "largo": 3}) for b in range(4)]


def r_flam_acc(i):
    vs = ("snare", "t1", "t3", "snare") if i % 2 == 0 else ("snare", "t3", "t1", "snare")
    e = []
    for b in range(4):
        v = vs[b]; der = b % 2 == 0
        e.append((b * 3, v, 0.9, "lR" if der else "rL", {"flam": "l" if der else "r"}))
        for k, m in ((1, "L" if der else "R"), (2, "R" if der else "L")):
            vv = v if not (v == "t3" and m == "L") else "snare"
            e.append((b * 3 + k, vv, 0.42, m))
    return e


MELO = [[("snare", "R"), ("snare", "L"), ("t1", "R")], [("t1", "L"), ("snare", "R"), ("snare", "L")],
        [("t3", "R"), ("snare", "L"), ("t3", "R")], [("snare", "L"), ("t3", "R"), ("snare", "L")]]


def r_melodico(i):
    cel = MELO if i % 2 == 0 else [MELO[2], MELO[3], MELO[0], MELO[1]]
    return [(b * 3 + k, v, 0.88 if k == 0 else 0.5, m) for b in range(4) for k, (v, m) in enumerate(cel[b])]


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


GUIA_LIBRE = [("Calma", "Solo platillos, muy suave. Escucha el contrabajo."),
              ("Toms y silencios", "Pocas notas en los toms. Deja espacio al saxo."),
              ("Crece", "Más notas y más volumen, de a poco."),
              ("Máximo", "Toda la batería: tresillos, platillos y bombo."),
              ("El corte", "Un golpe fuerte en el 1 y silencio total."),
              ("Pulso", "Vuelve el swing suave en el ride, con el pie en 2 y 4."),
              ("Conversa", "El saxo pregunta un compás y tú respondes el siguiente."),
              ("Final", "Un redoble presionado que crece y un golpe final.")]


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
    if n == 1:                                          # olas: arco y saxo que suben con la ola
        for k in range(nb):
            c = k % 4; ped = 38 if (k // 4) % 2 == 0 else 33
            out.append((k * 4, ARCO, ped, (50, 70, 100, 58)[c], 4.0))
            if c == 1:
                out.append((k * 4 + 1, SAX, 69, 62, 3.0))
            if c == 2:
                out += [(k * 4, SAX, 76, 104, 1.6), (k * 4 + 1.67, SAX, 74, 96, 2.2)]
                _cluster(out, k * 4, r, 5, 36, 48, (62, 76), 3.5)
            if c == 3:
                out.append((k * 4, SAX, 62, 56, 2.5))
    elif n == 2:                                        # swing libre: sin piano, como el cuarteto de Ornette
        _caminando(out, nb, r, [38, 38, 41, 41, 39, 39, 43, 36])
        for k in range(0, nb, 4):
            _sax_motivo(out, motivo(("sw", bpm, k), "alta", barras=2), k)
    elif n == 3:
        for k in range(nb):
            out += [(k * 4, BAJO, 38, 84, 1.8), (k * 4 + 2, BAJO, 45 if k % 2 == 0 else 33, 80, 1.8)]
            if k % 2 == 0:
                _sax_motivo(out, motivo(("im", bpm, k // 2)), k)
    elif n == 4:                                        # rudimentos: fondo tranquilo para que se oiga el rudimento
        for k in range(nb):
            if k % 2 == 0:
                out.append((k * 4, ARCO, 38 if (k // 2) % 2 == 0 else 41, 62, 8.0))
            if k % 4 == 1:
                out.append((k * 4 + 2, SAX, r.choice([69, 72, 74]), 58, 5.0))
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
    elif n == 9:                                        # toca libre: la banda sigue el mapa de 8 partes
        for k in range(nb):
            sec, c = divmod(k, 4)
            if sec == 0:
                out.append((k * 4, ARCO, 38, 52 + 4 * c, 4.0))
            elif sec == 1:
                out.append((k * 4, ARCO, 33, 58, 4.0))
                if c % 2 == 0:
                    _sax_motivo(out, motivo(("li", k), "media"), k, vel_mas=-14)
            elif sec == 2:
                out.append((k * 4, ARCO, 38, 70 + 6 * c, 4.0))
                for _ in range(c + 1):
                    _cluster(out, k * 4 + r.choice([0, 1, 2, 3]), r, 4, 40, 80, (56, 76), 0.4)
                _sax_motivo(out, motivo(("li", k), "media"), k)
            elif sec == 3:
                for q in range(12):
                    out.append((k * 4 + q / 3, BAJO, r.randint(31, 47), r.randint(86, 104), 0.3))
                for _ in range(6):
                    _cluster(out, k * 4 + r.choice([0, 1, 2, 3]) + r.choice([0, 1 / 3, 2 / 3]), r, 5, 30, 90, (88, 112), 0.3)
                _sax_motivo(out, motivo(("li", k), "alta"), k, vel_mas=14, transp=5)
            elif sec == 4:
                if c == 0:
                    _cluster(out, k * 4, r, 8, 30, 90, (108, 120), 1.0)
                    out += [(k * 4, BAJO, 26, 118, 1.0), (k * 4, SAX, 79, 112, 0.7)]
                if c == 3:
                    out.append((k * 4 + 2, ARCO, 38, 46, 2.0))
            elif sec == 5:
                _caminando(out, 1, r, [38, 41, 39, 36][c:c + 1] or [38], vel=(70, 82), desde=k)
            elif sec == 6:
                _caminando(out, 1, r, [38], vel=(70, 82), desde=k)
                if c % 2 == 0:
                    _sax_motivo(out, motivo(("li", k), "media"), k)
            else:
                out.append((k * 4, ARCO, 38, 60 + 14 * c, 4.0))
                if c == 3:
                    _cluster(out, k * 4, r, 6, 40, 76, (96, 112), 3.0)
                    out += [(k * 4, SAX, 74, 100, 3.0), (k * 4, BAJO, 26, 110, 3.0)]
    return out


# ------------------------------------------------------------------ armado de la unidad
def unidad():
    P = JU.P
    rud = {
        "ola_z": dict(nombre="Redoble presionado en olas", mano="R L R L  (crece un compás, baja el otro)", fn=r_ola_z),
        "flam_acc": dict(nombre="Flam acentuado en tresillos", mano="lR L R  ·  rL R L  (por caja, tom 1, tom de piso)", fn=r_flam_acc),
        "melodico": dict(nombre="Tresillos melódicos por los toms", mano="R L alternadas  (la izquierda no cruza al tom de piso)", fn=r_melodico),
        "contraste": dict(nombre="Respuesta: contrastar", mano="si el saxo llena, tú dejas espacio; si deja espacio, tú llenas",
                          fn=fab_contraste(100), fab=fab_contraste),
        "desarrollo": dict(nombre="Respuesta: desarrollar", mano="imita el motivo y después muévelo un tresillo y cambia los toms",
                           fn=fab_desarrollo(100), fab=fab_desarrollo),
    }
    pasos = [
        P(1, "Olas: el pulso sin compás", "Platillo continuo que sube y baja, como Sunny Murray",
          ["El ride suena todo el rato, con las dos manos, y sube y baja como una ola.",
           "En la cresta: crash y un redoble presionado que crece. Después, silencio.",
           "El tempo es solo una guía: piensa en olas de 4 compases, no en tiempos."],
          [(60, 8), (70, 8), (80, 8)], ola, fab=lambda bpm: (lambda i: ola(i, bpm))),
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
        P(4, "Rudimentos como colores", "Tres rudimentos en tresillos, con la banda de fondo",
          ["Aquí el rudimento no es relleno: es el sonido de la música.",
           "Cuida el volumen: que se note cuando crece y cuando baja.",
           "Cada rudimento a 60, 80 y 100 BPM."],
          [(b, 8, k) for k in ("ola_z", "flam_acc", "melodico") for b in (60, 80, 100)]),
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
           "Usa lo de la unidad: imitar, contrastar, desarrollar, olas y silencio."],
          [(90, 12), (110, 12)], fab_tu(90), fab=fab_tu, mudo=True, llamada=True),
        P(9, "Toca libre", "8 partes de 4 compases: la banda cambia y tú la sigues",
          ["No hay ritmo escrito: en pantalla ves en qué parte vas y qué probar.",
           "Calma, toms, crece, máximo, corte, pulso, conversa y final.",
           "Escucha primero y toca después."],
          [(60, 32)], lambda i: [], mudo=True, libre=True, guia_libre=GUIA_LIBRE),
    ]

    def bloques():
        out = JU.bloques_de(pasos, rud)
        for b in out:
            fab = (rud.get(b["clave"]) or {}).get("fab") or b["paso"].get("fab")
            if fab:
                b["fn"] = fab(b["bpm"])
        return out

    info = dict(tag="ESTUDIO DE JAZZ  ·  UNIDAD 10: FREE JAZZ", titulo="Free jazz: escuchar, responder y crear",
                bajada="Olas de platillo, el swing libre de Ornette Coleman, la melodía en los toms, dos tiempos a la vez y la energía que crece.",
                musica="Video privado de estudio  ·  saxo alto, contrabajo y piano libres (sin acordes fijos)", estilo="free2",
                leyenda="Dorado = golpe fuerte  ·  punto chico = suave  ·  z = redoble presionado  ·  1 · y = las 3 notas del tresillo",
                fin=["En el free no hay errores de tempo, pero sí de escucha.",
                     "Meta de la unidad: responder al saxo de 3 formas distintas (imitar, contrastar, desarrollar).",
                     "Vuelve a tocar el paso 9 cada semana: cada vez vas a escuchar más."])
    guia = dict(
        titulo="Unidad 10 · Free jazz", sub="Desde 1959: sin acordes fijos y a veces sin tempo; la batería escucha, responde y crea.",
        intro="En el free jazz la batería deja de ser solo el reloj: crea <b>olas, colores, silencios y energía</b> y conversa "
              "con los demás. El video parte con el platillo continuo de Sunny Murray y el swing libre del cuarteto de Ornette "
              "Coleman, sigue con tres formas de responder (imitar, contrastar y desarrollar), la independencia de “Lonely Woman” "
              "y la energía de Rashied Ali y Cecil Taylor, y termina con un tramo libre guiado.",
        patrones=[("Paso 1 · Olas: platillo continuo (compás 1) y la cresta (compás 3)", [ola(0), ola(2)], ["Comp. 1", "Comp. 3"], None),
                  ("Paso 2 · Swing libre: un compás con el saxo y el compás del relleno", [fab_swing(110)(1), fab_swing(110)(3)],
                   ["Comp. 2", "Comp. 4"], None),
                  ("Paso 3 · Imitar: tiempo suave y la respuesta en los toms", [fab_imitar(90)(0), fab_imitar(90)(1)],
                   ["Saxo", "Batería"], "Nota aguda del saxo = tom 1, media = caja, grave = tom de piso.")],
        rud=[("ola_z", None), ("flam_acc", None), ("melodico", None)], rud_compas=True,
        toms=None, sin_titulo="Pasos 8 y 9 · Respondes tú y tocas libre",
        sin="En el paso 8 el saxo pregunta y tú respondes (la batería no suena). El paso 9 es libre, con un mapa de 8 partes: "
            "calma, toms y silencios, crece, máximo, el corte, pulso, conversa y final.",
        semana="día 1, pasos 1 y 2 · día 2, paso 3 · día 3, los 3 rudimentos · día 4, paso 5 · día 5, pasos 6 y 7 · "
               "día 6, pasos 8 y 9 · día 7, escuchar “Lonely Woman” y “Free Jazz” de Ornette Coleman.",
        registro=["Paso 1 · olas", "Paso 2 · swing libre", "Paso 3 · imitar", "Paso 4 · redoble en olas", "Paso 4 · flam acentuado",
                  "Paso 4 · tresillos melódicos", "Paso 5 · contrastar y desarrollar", "Paso 6 · dos tiempos",
                  "Paso 7 · energía", "Paso 8 · respondo yo", "Paso 9 · toqué libre"])
    extra = dict(banda_fn=banda, canales_extra=[(SAX, 65, 96, 40), (ARCO, 43, 92, 44)])
    return NS(n=10, G=G, LAB=LAB, COMPAS="4/4", SWING=None, VOCES=JU.ORDEN, NOMBRE=JU.NOM, PASOS=pasos, RUD=rud,
              bloques=bloques, INFO=info, GUIA=guia, EXTRA=extra, BPMS=(60, 80, 100, 120, 140, 160))
