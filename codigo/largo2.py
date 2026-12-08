"""Videos largos, diseño nuevo (7 dic 2026): fondo casi negro, dorado como único color de acento,
escalera de tempos, barra de compases, aviso de cuánto falta para subir y conteo antes de cada tempo."""
import sys, os, bisect
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drumlib as D, kit as KIT
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1920, 1080, 30
F = lambda s: ImageFont.truetype(D.BOLD, s)
T = D.TEMAS["azul"]
ORO = (255, 196, 61); CLARO = (236, 240, 248); MUT = (150, 162, 186); PAN = (20, 25, 37); GRID = (44, 52, 70)
LAB = ["1", "e", "y", "a", "2", "e", "y", "a", "3", "e", "y", "a", "4", "e", "y", "a"]


def cabecera(d, titulo, nivel, bpm, bpms, sub):
    tag = f"BATERÍA  ·  NIVEL {nivel}"
    w = d.textlength(tag, font=F(30))
    d.rounded_rectangle([60, 40, 60 + w + 44, 92], 26, fill=(247, 242, 232)); d.text((82, 48), tag, font=F(30), fill=(16, 18, 24))
    d.text((60, 110), titulo, font=F(74), fill=CLARO)
    d.rounded_rectangle([60, 205, 200, 215], 5, fill=ORO)
    d.text((60, 232), sub, font=F(34), fill=MUT)
    bt = f"{bpm} BPM"; bw = d.textlength(bt, font=F(118))
    d.text((W - 60 - bw, 28), bt, font=F(118), fill=ORO)
    # escalera de tempos
    x = W - 60; i0 = bpms.index(bpm)
    for j in reversed(range(len(bpms))):
        s = str(bpms[j]); w = d.textlength(s, font=F(30)) + 36; x -= w
        if j == i0: d.rounded_rectangle([x, 180, x + w, 228], 24, fill=ORO); c = (16, 18, 24)
        elif j < i0: d.rounded_rectangle([x, 180, x + w, 228], 24, outline=(90, 100, 122), width=2); c = (110, 120, 142)
        else: d.rounded_rectangle([x, 180, x + w, 228], 24, outline=ORO, width=2); c = (255, 214, 120)
        d.text((x + 18, 186), s, font=F(30), fill=c); x -= 12


_CACHE = {}
def _ev(estilo, bpm, relleno, bars):
    k = (estilo, bpm, relleno, bars)
    if k not in _CACHE: _CACHE[k] = D.build_events(estilo, bpm, relleno, bars)
    return _CACHE[k]


_FONDO = None
def _fondo():
    global _FONDO
    if _FONDO is None: _FONDO = D.fondo(T).resize((W, H))
    return _FONDO


def cuadro(estilo, bpm, relleno, nivel, bars, t, bpms, sub="Toca junto con el video", falta=None, conteo=None):
    ev, step = _ev(estilo, bpm, relleno, bars)
    usadas = [v for v in D.ORDER_VIS if any(e[1] == v for e in ev)]
    gs = int(t / step); b = gs // 16; fase = (t % step) / step
    fr = _fondo().copy(); d = ImageDraw.Draw(fr)
    cabecera(d, D.ESTILOS_TODOS[estilo]["nombre"], nivel, bpm, bpms, sub)
    # batería
    tv = {}
    for e in sorted(ev): tv.setdefault(e[1], []).append(e[0])
    br = {}
    for v, ts in tv.items():
        j = bisect.bisect_right(ts, t + .01) - 1
        if j >= 0: br[v] = max(0.0, 1 - (t - ts[j]) / .22)
    d.rounded_rectangle([40, 300, 820, 880], 26, fill=PAN)
    k = Image.new("RGB", (1080, 620), PAN)
    KIT.dibujar(k, 20, T, {v: CLARO for v in D.ORDER}, br, False, br.get("kick", 0) > .45, F(24))
    fr.paste(k.resize((760, 436)), (50, 372)); d = ImageDraw.Draw(fr)
    # tablatura: 2 compases
    nr = len(usadas); bh = min(46, 200 / nr); tx0, tx1 = 1090, 1860; tc = (tx1 - tx0) / 16
    par = (b // 2) * 2
    for k2 in range(2):
        bb = par + k2; y0 = 380 + k2 * (bh * nr + 116); y1 = y0 + bh * nr
        act = bb == b
        d.rounded_rectangle([860, y0 - 72, W - 40, y1 + 18], 22, fill=PAN, outline=ORO if act else None, width=3 if act else 0)
        d.text((884, y0 - 58), f"Comp. {bb + 1}", font=F(28), fill=ORO if act else MUT)
        for s in range(17):
            x = tx0 + tc * s
            d.line([x, y0 - 6, x, y1], fill=(96, 108, 134) if s % 4 == 0 else GRID, width=3 if s % 4 == 0 else 1)
        for s in range(16):
            cx = tx0 + tc * s + tc / 2; big = s % 4 == 0
            d.text((cx, y0 - 40), LAB[s], font=F(36 if big else 24), fill=CLARO if big else (110, 122, 146), anchor="mm")
        for r, v in enumerate(usadas):
            y = y0 + r * bh + bh / 2
            D.etiqueta(d, 884, y - 15, v, F(26), MUT, simple="ohat" not in usadas)
            d.line([tx0, y, tx1, y], fill=GRID, width=2)
        for (te, v, g, i, b2, mano) in ev:
            if b2 != bb: continue
            y = y0 + usadas.index(v) * bh + bh / 2; cx = tx0 + tc * i + tc / 2
            rad = min(13 if v in ("hat", "ride") else 19, bh * .4); ab = bb * 16 + i
            c = ORO if (g or 0) >= .95 else CLARO
            if ab == gs:
                rr = rad + int(12 * (1 - fase)); d.ellipse([cx - rr, y - rr, cx + rr, y + rr], fill=ORO)
            elif ab < gs: d.ellipse([cx - rad, y - rad, cx + rad, y + rad], fill=c)
            else: d.ellipse([cx - rad, y - rad, cx + rad, y + rad], outline=c, width=3)
            if mano: d.text((cx, y + 26), mano, font=F(24), fill=CLARO, anchor="mm")
    # barra de compases y aviso de subida
    yb = 930
    d.text((60, yb), f"COMPÁS {b + 1} DE {bars}", font=F(34), fill=CLARO)
    x0 = 400; wseg = 60
    for i in range(bars):
        xx = x0 + i * (wseg + 10)
        d.rounded_rectangle([xx, yb + 10, xx + wseg, yb + 30], 8, fill=ORO if i < b else ((255, 214, 120) if i == b else (44, 52, 70)))
    if falta:
        tx = falta if isinstance(falta, str) else f"Sube a {falta[0]} BPM en {falta[1]}"; w = d.textlength(tx, font=F(34))
        d.rounded_rectangle([W - 60 - w - 48, yb - 8, W - 60, yb + 50], 29, outline=ORO, width=3)
        d.text((W - 60 - w - 24, yb + 1), tx[:-4] if tx == CAJA_FALTA.replace("000", tx.split()[2]) else tx, font=F(34), fill=(255, 214, 120))
    d.text((60, 1020), D.WATERMARK, font=F(28), fill=(110, 120, 142))
    D.leyenda_manos(d, W - 60, 1022, dict(T, lane=PAN), F(24))
    if conteo:
        ov = Image.new("RGBA", (W, H), (4, 6, 10, 215)); fr = Image.alpha_composite(fr.convert("RGBA"), ov).convert("RGB"); d = ImageDraw.Draw(fr)
        d.text((W / 2, 300), f"PREPÁRATE  ·  {bpm} BPM", font=F(64), fill=ORO, anchor="mm")
        for i in range(4):
            cx = W / 2 + (i - 1.5) * 220; on = i < conteo
            d.ellipse([cx - 85, 520 - 85, cx + 85, 520 + 85], fill=ORO if on else None, outline=ORO, width=5)
            d.text((cx, 520), str(i + 1), font=F(110), fill=(16, 18, 24) if on else (255, 214, 120), anchor="mm")
        d.text((W / 2, 720), "Entra en el próximo 1", font=F(44), fill=CLARO, anchor="mm")
    return fr



import subprocess, wave
CAJA_FALTA = "Sube a 000 BPM en 0:00"     # ancho fijo de la cápsula; el tiempo lo escribe ffmpeg encima


def _video(frames_fn, n, total, salida):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", "-r", str(FPS), "-g", "30", "-t", f"{total:.3f}", "-an", salida],
                         stdin=subprocess.PIPE)
    for k in range(n): p.stdin.write(frames_fn(k / FPS).tobytes())
    p.stdin.close(); p.wait()


def seg(estilo, bpm, relleno, nivel, bars, salida, bpms, siguiente=None, musica=False, tono=0, drums_gain=0.85, pd=None, sub="Toca junto con el video"):
    """Tramo de un tempo con el diseño nuevo. Devuelve (duración, wav)."""
    ev, step = _ev(estilo, bpm, relleno, bars); total = bars * 4 * 60.0 / bpm
    wav = salida + ".wav"; D.audio(ev, total, wav)
    if musica:
        import cancion
        cancion.agregar_musica(wav, ev, bpm, bars, D.RELLENOS[relleno]["inicio"] if relleno != "ninguno" else None, tono, drums_gain=drums_gain, pd=pd)
    falta = f"Sube a {siguiente} BPM en" if siguiente else "Último tempo: aguanta hasta el final"
    if siguiente: falta = CAJA_FALTA.replace("000", str(siguiente))
    _video(lambda t: cuadro(estilo, bpm, relleno, nivel, bars, t, bpms, sub, falta=falta), int(round(total * FPS)), total, salida)
    return total, wav


def conteo(estilo, bpm, relleno, nivel, bars, salida, bpms, sub="Toca junto con el video"):
    """Un compás de conteo (1, 2, 3, 4 con clic) al tempo que viene."""
    total = 4 * 60.0 / bpm; wav = salida + ".wav"
    D.audio([(i * 60.0 / bpm, "aro", 1.0 if i == 0 else 0.7) for i in range(4)], total, wav)
    _video(lambda t: cuadro(estilo, bpm, relleno, nivel, bars, 0.0, bpms, sub, conteo=min(4, int(t / (60.0 / bpm)) + 1)), int(round(total * FPS)), total, salida)
    return total, wav


def x_tiempo():
    """Posición x donde ffmpeg escribe el tiempo que falta dentro de la cápsula."""
    im = Image.new("RGB", (10, 10)); d = ImageDraw.Draw(im)
    w = d.textlength(CAJA_FALTA, font=F(34)); x0 = W - 60 - w - 24
    return x0 + d.textlength(CAJA_FALTA[:-4], font=F(34))


if __name__ == "__main__":
    out = "/home/claude/work/demo_largo"; os.makedirs(out, exist_ok=True)
    bp = [60, 65, 70, 75, 80]
    st = 60 / 65 / 4
    cuadro("hiphop_boom_bap", 65, "redoble_1", 2, 8, (2 * 16 + 5) * st, bp, falta=(70, "0:48")).save(f"{out}/a_normal.png")
    cuadro("hiphop_boom_bap", 70, "redoble_1", 2, 8, 0.1, bp, conteo=3).save(f"{out}/c_conteo.png")
