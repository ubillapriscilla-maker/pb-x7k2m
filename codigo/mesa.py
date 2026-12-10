"""Serie MESA: ejercicios de manos para tocar en las rodillas o en la mesa (sin batería).
Formato corto (4 compases, 12-14 s) que hace loop exacto: la portada tapa el compás 1 mientras ya suena.
Visual: dos pads (rodilla izquierda / rodilla derecha) que se iluminan + línea de 16 notas con R/L y acentos.
Uso: python3 mesa.py salida.mp4"""
import sys, os, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import pretty_midi

W, H, FPS = 1080, 1920, 30
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SF2 = "/home/claude/mrbumpy409/generaluser-gs/GeneralUser-GS.sf2"
F = lambda s, b=True: ImageFont.truetype(BOLD if b else REG, s)
CREMA_T, CREMA_B = (247, 242, 232), (233, 225, 210)
OSC, PAN, GRID = (30, 32, 36), (24, 28, 38), (48, 54, 68)
COL = {"R": (232, 236, 246), "L": (150, 168, 204)}   # 5 dic 2026: tonos sobrios
ACC = (255, 196, 61)   # dorado: golpe fuerte (acento), en la tablatura y en el pad
AZUL = (52, 84, 200)
TEMA = "crema"
TXT, SUB, SOMBRA = OSC, (96, 88, 78), (120, 108, 92)
NAVY_T, NAVY_B = (8, 12, 28), (18, 30, 62)
# 5 dic 2026: fondos casi negros y neutros (pedido de Priscilla). Los nombres se mantienen:
# azul = azul noche, verde = acero, violeta = grafito.
PALETAS = {"azul": ((6, 8, 14), (14, 19, 32), (22, 27, 40)),
           "verde": ((6, 9, 10), (15, 21, 24), (22, 29, 32)),
           "violeta": ((8, 8, 10), (20, 20, 24), (28, 28, 33))}


def set_tema(t):
    """crema (original) o azul (fondo azul oscuro, texto claro)."""
    global TEMA, TXT, SUB, SOMBRA, PAN
    TEMA = t
    global NAVY_T, NAVY_B
    if t in PALETAS:
        NAVY_T, NAVY_B, PAN = PALETAS[t]
        TXT, SUB, SOMBRA = (236, 240, 248), (168, 180, 204), (0, 0, 0)
        TEMA = "azul"
    else:
        TXT, SUB, SOMBRA, PAN = OSC, (96, 88, 78), (120, 108, 92), (24, 28, 38)


def _fondo():
    t = np.linspace(0, 1, H)[:, None, None]
    top, bot = (NAVY_T, NAVY_B) if TEMA == "azul" else (CREMA_T, CREMA_B)
    a = np.array(top) * (1 - t) + np.array(bot) * t
    return Image.fromarray(a.repeat(W, 1).astype(np.uint8), "RGB")


FONDO = None


def _pad(img, cx, cy, r, mano, brillo, acento=False, halo=True):
    """Pad de práctica visto desde arriba: goma oscura, aro gris, brillo de color al golpear."""
    d = ImageDraw.Draw(img)
    sh = Image.new("L", img.size, 0); ImageDraw.Draw(sh).ellipse([cx - r, cy - r + 18, cx + r, cy + r + 30], fill=120)
    img.paste(SOMBRA, (0, 0), sh.filter(ImageFilter.GaussianBlur(18)))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(70, 74, 82))
    d.ellipse([cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10], fill=(42, 44, 50))
    ri = int(r * 0.62)
    cc = ACC if acento else COL[mano]
    base = np.array((28, 29, 33)); c = np.array(cc)
    fill = tuple(int(x) for x in base * (1 - brillo) + c * brillo)
    d.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=fill)
    d.ellipse([cx - ri * .55, cy - ri * .75, cx - ri * .05, cy - ri * .35], fill=tuple(min(255, v + 18) for v in fill))
    if brillo > 0.05 and halo:   # en la portada, sin halo: no se sale de la zona segura de abajo
        g = Image.new("L", img.size, 0); ImageDraw.Draw(g).ellipse([cx - r - 30, cy - r - 30, cx + r + 30, cy + r + 30], fill=int(140 * brillo))
        img.paste(cc, (0, 0), g.filter(ImageFilter.GaussianBlur(30)))
        d = ImageDraw.Draw(img)
        d.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=fill)
    d.text((cx, cy), mano, font=F(120), fill=(255, 255, 255) if brillo > .3 else (110, 114, 124), anchor="mm")


def brillos(notas, tb, step):
    br = {"L": 0.0, "R": 0.0}; ac = {"L": False, "R": False}
    for i, (m, g) in enumerate(notas):
        if m == "-": continue
        dt = tb - i * step
        if 0 <= dt < 0.22:
            v = (1 - dt / 0.22) * (1.0 if g >= .6 else .55)
            if v >= br[m]: br[m] = v; ac[m] = g >= .95
    return br, ac


def ejercicio_frame(cfg, t, notas, step, bar_dur, bars):
    img = FONDO.copy(); d = ImageDraw.Draw(img)
    b = int(t // bar_dur) % bars; tb = t - b * bar_dur; cur = int(tb // step)
    import drumlib as DL
    L = cfg.get("limpio")   # 9 dic 2026: pantalla limpia como el ganador (menos texto chico)
    if L: DL.cinta(d, (cfg["nombre"].upper(), "M"), f"Solo manos  ·  {cfg['bpm']} BPM")
    else: DL.cinta(d, (cfg["nombre"].upper(), "M"), (f"Solo manos · Hands only  ·  {cfg['bpm']} BPM" if cfg.get("bil") else f"Solo manos  ·  {cfg['bpm']} BPM") + ("" if cfg.get("reto") else f"  ·  Compás {b + 1} de {bars}"))
    ult = b == bars - 1
    d.text((70, 340), "Sígueme: mañana otro ejercicio" if ult else cfg["sub"], font=F(38, True) if ult else F(36, False), fill=((255, 196, 61) if TEMA == "azul" else AZUL) if ult else SUB)
    if L and cfg.get("reto"):
        nv = bars - 1; v = max(1, b)
        d.text((70, 392), f"VUELTA {v} DE {nv}", font=F(46, True), fill=ACC)
        for i in range(nv):
            cx = 470 + i * 46
            if i < v: d.ellipse([cx - 14, 412 - 14, cx + 14, 412 + 14], fill=ACC)
            else: d.ellipse([cx - 14, 412 - 14, cx + 14, 412 + 14], outline=ACC, width=3)
    elif cfg.get("reto"):               # 7 dic 2026: contador de vueltas y meta, para que intenten de nuevo
        nv = bars - 1; v = max(1, b)
        d.text((70, 392), f"VUELTA {v} DE {nv}", font=F(46, True), fill=ACC)
        for i in range(nv):
            cx = 470 + i * 46
            if i < v: d.ellipse([cx - 14, 412 - 14, cx + 14, 412 + 14], fill=ACC)
            else: d.ellipse([cx - 14, 412 - 14, cx + 14, 412 + 14], outline=ACC, width=3)
        d.text((70, 450), f"Reto: {nv} vueltas seguidas sin equivocarte", font=F(32, False), fill=SUB)
        if cfg.get("bil"): d.text((470 + nv * 46 + 10, 398), f"Round {v} of {nv}", font=F(30, False), fill=(150, 162, 186))
    # pads: izquierda a la izquierda, como los ve quien toca
    br, ac = brillos(notas, tb, step)
    _pad(img, 245, 690, 180, "L", br["L"], ac["L"]); _pad(img, 685, 690, 180, "R", br["R"], ac["R"])
    d = ImageDraw.Draw(img)
    d.text((245, 900), "Rodilla izquierda", font=F(34), fill=TXT, anchor="mm")
    d.text((685, 900), "Rodilla derecha", font=F(34), fill=TXT, anchor="mm")
    if cfg.get("bil") and not L:
        d.text((245, 942), "Left knee", font=F(26, False), fill=(120, 132, 156), anchor="mm")
        d.text((685, 942), "Right knee", font=F(26, False), fill=(120, 132, 156), anchor="mm")
    # línea de 16 notas
    x0, x1, y0 = 40, 890, 975   # borde derecho libre: ahí van los botones de YouTube
    d.rounded_rectangle([x0, y0, x1, y0 + 415], 28, fill=PAN)
    cw = (x1 - x0 - 40) / 16; gx = x0 + 20
    lab = ["1", "e", "y", "a", "2", "e", "y", "a", "3", "e", "y", "a", "4", "e", "y", "a"]
    for s in range(16):
        cx = gx + cw * s + cw / 2
        d.text((cx, y0 + 50), lab[s], font=F(40 if s % 4 == 0 else 26), fill=(240, 244, 251) if s % 4 == 0 else (122, 134, 160), anchor="mm")
        if s % 4 == 0 and s: d.line([gx + cw * s, y0 + 90, gx + cw * s, y0 + 390], fill=(96, 108, 134), width=3)
    d.line([gx, y0 + 230, x1 - 20, y0 + 230], fill=GRID, width=3)
    V2 = cfg.get("acentos_v2")
    if V2:   # 9 dic 2026: franja dorada detrás de cada acento, para que se distingan de un vistazo
        for s, (m, g) in enumerate(notas):
            if m != "-" and g >= .95:
                bx = gx + cw * s
                d.rounded_rectangle([bx + 4, y0 + 96, bx + cw - 4, y0 + 388], 14, fill=(58, 48, 22))
    for s, (m, g) in enumerate(notas):
        if m == "-": continue
        cx = gx + cw * s + cw / 2; cy = y0 + 230
        pas, now = s < cur, s == cur
        if V2:
            fuerte = g >= .95
            rad = 25 if fuerte else 10
            cc = ACC if fuerte else (104, 116, 142)
            if fuerte: d.text((cx, cy - 78), ">", font=F(48), fill=ACC, anchor="mm")
            if pas or now or fuerte: d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=cc if (pas or now) else None, outline=cc, width=4)
            else: d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline=cc, width=3)
            if now: d.ellipse([cx - rad - 9, cy - rad - 9, cx + rad + 9, cy + rad + 9], outline=(255, 255, 255), width=4)
            if fuerte:
                d.rounded_rectangle([cx - 22, cy + 70, cx + 22, cy + 120], 10, fill=ACC)
                d.text((cx, cy + 95), m, font=F(38), fill=(16, 18, 24), anchor="mm")
            else:
                d.text((cx, cy + 95), m, font=F(32), fill=(200, 206, 220) if (pas or now) else (104, 116, 142), anchor="mm")
            continue
        rad = 22 if g >= .95 else (17 if g >= .6 else 11)
        cc = ACC if g >= .95 else COL[m]
        if g >= .95: d.text((cx, cy - 72), ">", font=F(40), fill=ACC, anchor="mm")
        if pas or now: d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=cc)
        else: d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline=cc, width=4)
        if now: d.ellipse([cx - rad - 9, cy - rad - 9, cx + rad + 9, cy + rad + 9], outline=(255, 255, 255), width=4)
        d.text((cx, cy + 95), m, font=F(40), fill=cc if (pas or now or g >= .95) else (110, 118, 140), anchor="mm")
    # nada de texto bajo y = 1400: esa franja la tapa la interfaz de YouTube
    if any(g >= .95 for _, g in notas):
        if cfg.get("bil") and not L:
            d.text((70, 1402), "Dorado = golpe fuerte (accent)", font=F(26, True), fill=ACC)
            d.text((560, 1402), "punto chico = suave (soft)", font=F(26, False), fill=SUB)
        else:
            d.text((70, 1402), "Dorado = golpe fuerte", font=F(28, True), fill=ACC)
            d.text((480, 1402), "punto chico = golpe suave", font=F(28, False), fill=SUB)
    return img


PORTADA = None


def portada(cfg, br=None, ac=None):
    if cfg.get("limpio"): return portada_limpia(cfg, br, ac)
    img = FONDO.copy(); d = ImageDraw.Draw(img)
    tag = "SIN BATERÍA  ·  SOLO MANOS"
    w = d.textlength(tag, font=F(34))
    d.rounded_rectangle([70, 190, 70 + w + 56, 190 + 70], 35, fill=CREMA_T if TEMA == "azul" else OSC); d.text((98, 205), tag, font=F(34), fill=OSC if TEMA == "azul" else (247, 242, 232))
    if cfg.get("bil"): d.text((76, 272), "No drum kit · hands only", font=F(26, False), fill=SUB)   # bajo la etiqueta, lejos de la columna derecha
    y = 330
    tam = 108
    while tam > 60 and max(d.textlength(l, font=F(tam)) for l in cfg["hook"]) > W - 150: tam -= 4
    paso = 1.07 if cfg.get("hook_en") else 1.15   # con la línea en inglés, el gancho se aprieta para no bajar la portada
    for l in cfg["hook"]:
        if TEMA != "azul": d.text((73, y + 4), l, font=F(tam), fill=(255, 255, 255))
        d.text((70, y), l, font=F(tam), fill=TXT); y += int(tam * paso)
    d.rounded_rectangle([70, y + 20, 260, y + 32], 6, fill=(255, 196, 61) if TEMA == "azul" else OSC)
    ts = 52
    while ts > 32 and d.textlength(cfg["hook_sub"], font=F(ts)) > W - 150: ts -= 2
    d.text((70, y + 70), cfg["hook_sub"], font=F(ts), fill=SUB)
    yy = y + 170
    if cfg.get("hook_en"):
        d.text((70, y + 132), cfg["hook_en"], font=F(38, False), fill=(150, 162, 186)); yy = y + 200
    chip_f, chip_t = (CREMA_T, OSC) if TEMA == "azul" else (OSC, (247, 242, 232))
    for txt, fill in ((f"{cfg['bpm']} BPM", chip_f), ("En las rodillas", None)):
        w = d.textlength(txt, font=F(34))
        d.rounded_rectangle([70 if fill else 70 + 250, yy, (70 if fill else 320) + w + 56, yy + 70], 35, fill=fill, outline=TXT, width=0 if fill else 3)
        d.text(((98 if fill else 348), yy + 15), txt, font=F(34), fill=chip_t if fill else TXT)
    yc = yy + 96
    if cfg.get("conceptos"):          # ficha de conceptos, igual que en los redobles (5 dic 2026)
        x = 70; yc = yy + 96
        for k in cfg["conceptos"]:
            w = d.textlength(k, font=F(40)) + 44
            if x + w > W - 60: x = 70; yc += 80
            pri = k == cfg["conceptos"][0]
            d.rounded_rectangle([x, yc, x + w, yc + 64], 16, fill=(255, 196, 61) if pri else None, outline=(255, 196, 61), width=2)
            d.text((x + 22, yc + 10), k, font=F(40), fill=(20, 22, 28) if pri else (255, 214, 120))
            x += w + 14
    yr = 1095
    if cfg.get("reto"):
        rt = f"RETO: {cfg.get('bars', 4) - 1} vueltas seguidas sin equivocarte"
        yr = max(1095, yc + 64 + 22) if cfg.get("conceptos") else 1095
        w = d.textlength(rt, font=F(34, True))
        d.rounded_rectangle([70, yr, 70 + w + 50, yr + 66], 14, outline=(255, 196, 61), width=3)
        d.text((95, yr + 13), rt, font=F(34, True), fill=(255, 214, 120))
    img2 = img.copy()
    if cfg.get("acentos_v2"):   # 9 dic 2026: en la portada va el patrón con los acentos, no los pads
        d2 = ImageDraw.Draw(img2); notas = cfg["notas"][:16]
        ys = max(1220, yr + 66 + 40) if cfg.get("reto") else 1220
        x0, x1 = 60, 880; cw = (x1 - x0) / 16
        d2.rounded_rectangle([x0 - 16, ys - 20, x1 + 16, ys + 200], 22, fill=PAN)
        for s_, (m, g) in enumerate(notas):
            cx = x0 + cw * s_ + cw / 2; f_ = g >= .95
            if f_:
                d2.rounded_rectangle([cx - cw / 2 + 3, ys - 6, cx + cw / 2 - 3, ys + 186], 10, fill=(58, 48, 22))
                d2.text((cx, ys + 28), ">", font=F(40), fill=ACC, anchor="mm")
            r_ = 20 if f_ else 9
            d2.ellipse([cx - r_, ys + 90 - r_, cx + r_, ys + 90 + r_], fill=ACC if f_ else (104, 116, 142))
            d2.text((cx, ys + 150), m, font=F(34 if f_ else 28), fill=ACC if f_ else (150, 162, 186), anchor="mm")
            if s_ % 4 == 0 and s_: d2.line([x0 + cw * s_, ys + 10, x0 + cw * s_, ys + 176], fill=(96, 108, 134), width=3)
        return img2
    for m, cx in (("L", 245), ("R", 685)):
        _pad(img2, cx, (max(1320, yr + 66 + 150) if cfg.get("reto") else 1300) if cfg.get("conceptos") else 1270, (120 if cfg.get("reto") else 160) if cfg.get("conceptos") else 170, m,
             (br or {}).get(m, 0.0), (ac or {}).get(m, False), halo=False)
    return img2


def portada_limpia(cfg, br=None, ac=None):
    """9 dic 2026: portada como la del ganador, con menos cosas: etiqueta, gancho grande, una línea, inglés, BPM y los pads."""
    img = FONDO.copy(); d = ImageDraw.Draw(img)
    tag = "SIN BATERÍA  ·  SOLO MANOS"
    w = d.textlength(tag, font=F(34))
    d.rounded_rectangle([70, 190, 70 + w + 56, 190 + 70], 35, fill=CREMA_T if TEMA == "azul" else OSC); d.text((98, 205), tag, font=F(34), fill=OSC if TEMA == "azul" else (247, 242, 232))
    y = 330; tam = 112
    while tam > 60 and max(d.textlength(l, font=F(tam)) for l in cfg["hook"]) > W - 150: tam -= 4
    for l in cfg["hook"]:
        if TEMA != "azul": d.text((73, y + 4), l, font=F(tam), fill=(255, 255, 255))
        d.text((70, y), l, font=F(tam), fill=TXT); y += int(tam * 1.12)
    d.rounded_rectangle([70, y + 20, 260, y + 32], 6, fill=(255, 196, 61) if TEMA == "azul" else OSC)
    ts = 46
    while ts > 32 and d.textlength(cfg["hook_sub"], font=F(ts)) > W - 150: ts -= 2
    d.text((70, y + 66), cfg["hook_sub"], font=F(ts), fill=SUB)
    yy = y + 140
    if cfg.get("hook_en"):
        d.text((70, y + 124), cfg["hook_en"], font=F(32, False), fill=(150, 162, 186)); yy = y + 190
    chip_f, chip_t = (CREMA_T, OSC) if TEMA == "azul" else (OSC, (247, 242, 232))
    w = d.textlength(f"{cfg['bpm']} BPM", font=F(34))
    d.rounded_rectangle([70, yy, 70 + w + 56, yy + 70], 35, fill=chip_f); d.text((98, yy + 15), f"{cfg['bpm']} BPM", font=F(34), fill=chip_t)
    x2 = 70 + w + 56 + 22; w2 = d.textlength("En las rodillas", font=F(34))
    d.rounded_rectangle([x2, yy, x2 + w2 + 56, yy + 70], 35, outline=TXT, width=3); d.text((x2 + 28, yy + 15), "En las rodillas", font=F(34), fill=TXT)
    cy = max(1250, yy + 70 + 60 + 170)
    for m, cx in (("L", 245), ("R", 685)):
        _pad(img, cx, cy, 170, m, (br or {}).get(m, 0.0), (ac or {}).get(m, False), halo=False)
    return img


def audio(notas, step, bars, total, path):
    pm = pretty_midi.PrettyMIDI(); dr = pretty_midi.Instrument(0, is_drum=True)
    for b in range(bars):
        for s, (m, g) in enumerate(notas):
            t0 = b * 16 * step + s * step
            if s % 4 == 0:
                dr.notes.append(pretty_midi.Note(70 if s == 0 else 45, 34 if s == 0 else 33, t0, t0 + .05))
            if m != "-":
                dr.notes.append(pretty_midi.Note(int(120 if g >= .95 else (92 if g >= .6 else 52)), 37 if m == "R" else 37, t0, t0 + .1))
    pm.instruments.append(dr)
    td = tempfile.mkdtemp(); mid = os.path.join(td, "a.mid"); wav = os.path.join(td, "a.wav"); pm.write(mid)
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.9", "-R", "0", "-C", "0", "-r", "44100", "-F", wav, SF2, mid], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-t", f"{total:.3f}", "-af", "loudnorm=I=-16:TP=-1.5", path], check=True)


def render(cfg, out):
    global FONDO
    set_tema(cfg.get("tema", "azul"))
    FONDO = _fondo()
    notas = cfg["notas"]; bars = cfg.get("bars", 4)
    step = 60 / cfg["bpm"] / 4; bar_dur = 16 * step; total = bar_dur * bars
    td = tempfile.mkdtemp(); wav = os.path.join(td, "a.wav"); audio(notas, step, bars, total, wav)
    por = portada(cfg); cache = {}
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                          "-shortest", out], stdin=subprocess.PIPE)
    for k in range(int(round(total * FPS))):
        t = k / FPS
        fr = ejercicio_frame(cfg, t, notas, step, bar_dur, bars)
        if t < bar_dur:
            # 9 dic 2026: inicio con movimiento: en la portada los pads ya se encienden con cada golpe desde el primer cuadro
            br, ac = brillos(notas, t, step)
            key = tuple(round(br[m] * 8) for m in "LR") + tuple(ac[m] for m in "LR")
            if key not in cache:
                cache[key] = portada(cfg, {m: round(br[m] * 8) / 8 for m in "LR"}, ac) if any(br.values()) else por
            pa = cache[key]
            a = 1.0 if t < bar_dur - .12 else max(0, (bar_dur - t) / .12)
            fr = Image.blend(fr, pa, a)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    return dict(duracion=round(total, 1), compases=bars)


def mk(stick, acc):
    """stick: 'RLRRLRLL...' (16); acc: '1000100010001000' (1 = fuerte)."""
    return [(m, {"1": 1.0, "0": 0.75, "g": 0.4}[a]) for m, a in zip(stick, acc)]


if __name__ == "__main__":
    cfg = dict(bpm=70, nombre="Paradiddle con acentos", sub="El golpe fuerte va en la primera nota de cada grupo",
               hook=["¿PUEDES TOCAR", "ESTO EN TUS", "RODILLAS?"], hook_sub="Solo manos, sin batería",
               notas=mk("RLRRLRLLRLRRLRLL", "1ggg1ggg1ggg1ggg"))
    print(render(cfg, sys.argv[1] if len(sys.argv) > 1 else "/home/claude/work/demo_m/m001.mp4"))
