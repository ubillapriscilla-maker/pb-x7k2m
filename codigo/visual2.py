"""Portada moderna de los primeros segundos: tarjeta limpia con tipografía grande, chips y la batería realista como imagen principal.
Mantiene el crema del curso y evita rojo/naranja (pedido de Priscilla). Se pinta una vez y se reutiliza en todos los cuadros."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
_cache = {}


def _fondo(tema):
    top, bot = np.array(tema["top"], float), np.array(tema["bot"], float)
    t = np.linspace(0, 1, H)[:, None, None]
    arr = (top * (1 - t) + bot * t).repeat(W, 1)
    img = Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")
    # manchas de luz suaves
    luz = 1.0 if tema["txt"][0] < 128 else 0.2      # en fondos oscuros, apenas un brillo
    for cx, cy, r, a in ((880, 260, 460, int(90 * luz)), (120, 1180, 520, int(60 * luz))):
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([cx - r, cy - r, cx + r, cy + r], fill=a)
        m = m.filter(ImageFilter.GaussianBlur(120))
        img.paste(Image.new("RGBA", (W, H), (255, 255, 255, 255)), (0, 0), m)
    # trama de puntos (detalle digital)
    pts = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pd = ImageDraw.Draw(pts)
    for gx in range(70, W - 120, 46):
        for gy in range(120, 820, 46):
            pd.ellipse([gx - 2, gy - 2, gx + 2, gy + 2], fill=(60, 54, 46, 26))
    img.alpha_composite(pts)
    return img


def _pill(d, x, y, texto, font, relleno=None, borde=None, color=(247, 242, 232), pad=(28, 14)):
    w = d.textlength(texto, font=font); h = font.size
    box = [x, y, x + w + 2 * pad[0], y + h + 2 * pad[1] + 4]
    d.rounded_rectangle(box, radius=(box[3] - box[1]) // 2, fill=relleno, outline=borde, width=3 if borde else 0)
    d.text((x + pad[0], y + pad[1] - 2), texto, font=font, fill=color)
    return box[2], box[3]


def _imagen(cfg, tema, bpm):
    import drumlib as D, kit2
    a, b = cfg.get("hook") or D.HOOKS[cfg["nivel"]]
    b = b.replace("{n}", D.ESTILOS_TODOS[cfg["estilo"]]["nombre"])
    clave = (a, b, bpm, cfg["nivel"])
    if clave in _cache:
        return _cache[clave]
    img = _fondo(tema)
    d = ImageDraw.Draw(img)
    claro_fondo = tema["txt"][0] < 128          # fondo crema = texto oscuro
    oscuro = (30, 32, 36) if claro_fondo else (247, 242, 232)
    gris = (96, 88, 78) if claro_fondo else (168, 180, 204)
    x0, x1 = 70, W - 170
    f_chip = ImageFont.truetype(D.BOLD, 34)
    f1, l1 = D._envuelve(d, a, 118, x1 - x0, 3)
    f2, l2 = D._envuelve(d, b, 56, x1 - x0, 3, 38)
    # etiqueta superior
    _pill(d, x0, 190, "CURSO DE BATERÍA", f_chip, relleno=oscuro) if claro_fondo else _pill(d, x0, 190, "CURSO DE BATERÍA", f_chip, relleno=oscuro, color=(30, 32, 36))
    y = 320
    h1 = int(f1.size * 1.1)
    for l in l1:
        if claro_fondo: d.text((x0 + 3, y + 4), l, font=f1, fill=(255, 255, 255))     # leve relieve
        d.text((x0, y), l, font=f1, fill=oscuro); y += h1
    y += 18
    d.rounded_rectangle([x0, y, x0 + 190, y + 12], radius=6, fill=oscuro if claro_fondo else (255, 196, 61)); y += 44
    h2 = int(f2.size * 1.25)
    for l in l2:
        d.text((x0, y), l, font=f2, fill=gris); y += h2
    y += 36
    x = x0
    x, _ = _pill(d, x, y, f"{bpm} BPM", f_chip, relleno=oscuro, **({} if claro_fondo else {"color": (30, 32, 36)})); x += 18
    _pill(d, x, y, "Toca conmigo", f_chip, borde=oscuro, color=oscuro)
    y_fin = y + 90
    if cfg.get("conceptos"):          # ficha: qué se aprende (5 dic 2026)
        f_c = ImageFont.truetype(D.BOLD, 40); x = x0; yc = y_fin + 8
        for k in cfg["conceptos"]:
            w = d.textlength(k, font=f_c) + 44
            if x + w > W - 60: x = x0; yc += 80
            d.rounded_rectangle([x, yc, x + w, yc + 64], 16, fill=(255, 196, 61) if k == cfg["conceptos"][0] else None,
                                outline=(255, 196, 61), width=2)
            d.text((x + 22, yc + 10), k, font=f_c, fill=(20, 22, 28) if k == cfg["conceptos"][0] else (255, 214, 120))
            x += w + 14
        y_fin = yc + 96
    # batería realista como imagen principal (por encima de la zona que tapa YouTube)
    ky = y_fin + 10
    esc = min(0.8, (1470 - ky) / 560)
    kit2.hero(img, 36, ky, esc)
    out = img.convert("RGB")
    _cache[clave] = out
    return out


def portada(d, fr, cfg, tema, titulo, bpm, t, f_big, f_sm, f_xs, compacto=False, hook_t=2.2, fade=0.12):
    ov = _imagen(cfg, tema, bpm)
    alfa = 1.0 if t < hook_t - fade else max(0.0, (hook_t - t) / fade)
    fr.paste(Image.blend(fr, ov, alfa) if alfa < 1.0 else ov)
