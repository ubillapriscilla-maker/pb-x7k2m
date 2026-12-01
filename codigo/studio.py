"""Sala de estudio de grabacion pintada con codigo: paneles acusticos, listones de madera con luz calida, microfonos de ambiente,
piso de madera y alfombra. Se pinta una vez (cache) y va detras de la bateria. Sin rojo/naranja fuerte: luz ambar suave."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 640
_cache = {}


def _lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def escena():
    if "img" in _cache:
        return _cache["img"]
    S = 2
    im = Image.new("RGB", (W * S, H * S), (30, 33, 41)); d = ImageDraw.Draw(im)
    hor = 392                                    # horizonte pared/piso
    # ---- pared: paneles acusticos tipo piramide
    t = 108
    for gy in range(0, hor + t, t):
        for gx in range(-t // 2, W + t, t):
            x0, y0, x1, y1 = gx, gy, gx + t, gy + t
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            for pts, col in (([(x0, y0), (x1, y0), (cx, cy)], (74, 80, 96)), ([(x1, y0), (x1, y1), (cx, cy)], (50, 54, 66)),
                             ([(x0, y1), (x1, y1), (cx, cy)], (33, 36, 45)), ([(x0, y0), (x0, y1), (cx, cy)], (60, 65, 79))):
                d.polygon([(p[0] * S, p[1] * S) for p in pts], fill=col)
            d.rectangle([x0 * S, y0 * S, x1 * S, y1 * S], outline=(24, 26, 33), width=2)
    # ---- panel central de listones de madera con retroiluminacion calida
    px0, px1, py0, py1 = 250, 830, 40, hor - 10
    glow = Image.new("RGB", im.size, (0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle([(px0 - 14) * S, (py0 - 14) * S, (px1 + 14) * S, (py1 + 14) * S], radius=24 * S, fill=(120, 78, 36))
    glow = glow.filter(ImageFilter.GaussianBlur(26 * S))
    arr = np.clip(np.array(im, int) + np.array(glow, int) * 0.9, 0, 255).astype(np.uint8); im = Image.fromarray(arr); d = ImageDraw.Draw(im)
    d.rounded_rectangle([px0 * S, py0 * S, px1 * S, py1 * S], radius=16 * S, fill=(26, 22, 20))
    n = 29; ancho = (px1 - px0 - 16) / n
    for i in range(n):
        x = px0 + 8 + i * ancho; k = (i * 37 % 11) / 11
        base = _lerp((132, 90, 54), (176, 124, 76), k)
        d.rectangle([x * S, (py0 + 8) * S, (x + ancho - 3) * S, (py1 - 8) * S], fill=base)
        d.rectangle([x * S, (py0 + 8) * S, (x + 3) * S, (py1 - 8) * S], fill=_lerp(base, (220, 170, 110), .35))
    # ---- tira LED ambar arriba de la pared
    d.rectangle([0, 0, W * S, 10 * S], fill=(26, 24, 26))
    led = Image.new("RGB", im.size, (0, 0, 0)); ld = ImageDraw.Draw(led)
    ld.rectangle([0, 0, W * S, 6 * S], fill=(255, 190, 110)); led = led.filter(ImageFilter.GaussianBlur(14 * S))
    arr = np.clip(np.array(im, int) + np.array(led, int) * 0.8, 0, 255).astype(np.uint8); im = Image.fromarray(arr); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W * S, 4 * S], fill=(255, 226, 170))
    # ---- zocalo y piso de madera
    d.rectangle([0, (hor - 10) * S, W * S, (hor + 6) * S], fill=(22, 22, 27))
    for y in range(hor + 6, H):
        k = (y - hor) / (H - hor)
        d.line([0, y * S, W * S, y * S], fill=_lerp((150, 108, 72), (88, 60, 40), k), width=S)
    y = hor + 6; paso = 12
    while y < H:
        d.line([0, y * S, W * S, y * S], fill=(70, 48, 32), width=S)
        k = (y - hor) / (H - hor); sep = int(70 + 130 * k)
        for j, x in enumerate(range(-(j0 := (int(y) * 7) % sep), W + sep, sep)):
            d.line([x * S, y * S, (x + (x - W / 2) * 0.05) * S, (y + paso) * S], fill=(74, 52, 34), width=S)
        y += paso; paso += 3
    # ---- alfombra bajo la bateria
    rug = Image.new("RGBA", im.size, (0, 0, 0, 0)); rd = ImageDraw.Draw(rug)
    cx, cy, rx, ry = 540, 540, 500, 74
    rd.ellipse([(cx - rx) * S, (cy - ry + 10) * S, (cx + rx) * S, (cy + ry + 14) * S], fill=(0, 0, 0, 90))
    rd.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], fill=(56, 52, 66, 255))
    for a, col in ((0.93, (88, 82, 104)), (0.86, (44, 41, 54)), (0.62, (70, 66, 84)), (0.54, (40, 38, 49))):
        rd.ellipse([(cx - rx * a) * S, (cy - ry * a) * S, (cx + rx * a) * S, (cy + ry * a) * S], outline=col, width=3 * S)
    im = im.convert("RGBA"); im.alpha_composite(rug); im = im.convert("RGB"); d = ImageDraw.Draw(im)
    # ---- microfonos de ambiente colgados
    for mx in (300, 790):
        d.line([mx * S, 0, mx * S, 78 * S], fill=(18, 18, 22), width=3 * S)
        d.rounded_rectangle([(mx - 11) * S, 78 * S, (mx + 11) * S, 128 * S], radius=9 * S, fill=(176, 182, 192), outline=(30, 32, 38), width=2 * S)
        for yy in range(86, 124, 6):
            d.line([(mx - 10) * S, yy * S, (mx + 10) * S, yy * S], fill=(110, 116, 128), width=S)
        d.rectangle([(mx - 11) * S, 122 * S, (mx + 11) * S, 134 * S], fill=(30, 32, 38))
    im = im.resize((W, H), Image.LANCZOS)
    # ---- foco suave detras de la bateria y vineta
    yy, xx = np.mgrid[0:H, 0:W]
    foco = np.exp(-(((xx - 540) / 520) ** 2 + ((yy - 300) / 330) ** 2))[..., None]
    vin = (1 - 0.55 * np.clip(((xx - 540) / 620) ** 2 + ((yy - 320) / 460) ** 2, 0, 1))[..., None]
    a = np.array(im, float) * (0.82 + 0.28 * foco) * vin
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, W - 1, H - 1], radius=26, fill=255)
    out = im.convert("RGBA"); out.putalpha(m)
    _cache["img"] = out
    return out
