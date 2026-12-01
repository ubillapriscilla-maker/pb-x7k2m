"""Batería "digital" más realista, dibujada con código (sombreado de cascos, aros cromados, platillos de latón torneado,
atriles cromados y sombras en el piso). Misma geometría y mismos nombres que kit.py, así que la estructura de los videos
no cambia. Todo se pinta una sola vez (x2 y se reduce, queda suave) y por cuadro solo se pegan los golpes iluminados.

Uso: dibujar(img, y0, tema, col, brillo, hat_abierto, bombo_abajo, fuente)  (igual que kit.dibujar)
     hero(img, x, y, escala)  -> la batería quieta, para la portada."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kit import PIEZAS, ETIQ

S = 2                       # sobremuestreo
W0, H0 = 1080, 600          # lienzo de la batería (1x)
GRAFITO = ((22, 24, 28), (92, 98, 108))
CROMO = (168, 174, 182)
CROMO_L = (232, 236, 241)
CROMO_D = (84, 89, 97)
LATON = ((150, 108, 44), (246, 222, 156))


def _lerp(c1, c2, t):
    t = np.clip(t, 0, 1)[..., None]
    return np.array(c1, float) * (1 - t) + np.array(c2, float) * t


def _paste_arr(layer, arr, mask, x, y):
    layer.paste(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB"), (int(x), int(y)), mask)


def _tubo(d, p0, p1, w=6):
    """Tubo/atril cromado: cuerpo oscuro, brillo claro al costado."""
    (x0, y0), (x1, y1) = p0, p1
    d.line([x0 * S, y0 * S, x1 * S, y1 * S], fill=CROMO_D, width=int(w * S))
    d.line([(x0 - w * .12) * S, y0 * S, (x1 - w * .12) * S, y1 * S], fill=CROMO, width=int(w * .7 * S))
    d.line([(x0 - w * .25) * S, y0 * S, (x1 - w * .25) * S, y1 * S], fill=CROMO_L, width=max(2, int(w * .25 * S)))


def _tripode(d, x, yu, yp, abre):
    """Trípode doble refuerzo: patas, tirantes al tubo, abrazadera con tornillo y pies de goma."""
    for dx, ex in ((-abre, 0), (abre, 0), (abre * .25, 8)):
        _tubo(d, (x, yu), (x + dx, yp + ex), 5)
        _tubo(d, (x, yu + (yp - yu) * .45), (x + dx * .55, yp + ex - 4), 3)
        d.rounded_rectangle([(x + dx - 10) * S, (yp + ex - 4) * S, (x + dx + 10) * S, (yp + ex + 6) * S], radius=4 * S, fill=(26, 27, 30))
    d.rounded_rectangle([(x - 9) * S, (yu - 8) * S, (x + 9) * S, (yu + 8) * S], radius=3 * S, fill=CROMO, outline=CROMO_D, width=S)
    d.ellipse([(x + 8) * S, (yu - 4) * S, (x + 16) * S, (yu + 4) * S], fill=CROMO_L, outline=CROMO_D, width=S)


def _rotula(d, x, y):
    """Articulación cromada con tornillo mariposa (soportes de platillos y toms)."""
    d.ellipse([(x - 8) * S, (y - 8) * S, (x + 8) * S, (y + 8) * S], fill=CROMO, outline=CROMO_D, width=S)
    d.ellipse([(x - 4) * S, (y - 5) * S, (x + 1) * S, (y)] if False else [(x - 4) * S, (y - 5) * S, (x + 1) * S, (y - 1) * S], fill=CROMO_L)
    d.polygon([((x + 7) * S, (y - 2) * S), ((x + 17) * S, (y - 8) * S), ((x + 17) * S, (y + 4) * S)], fill=CROMO_L, outline=CROMO_D)


def _casco(layer, cx, cy, rx, ry, alto):
    """Casco negro con chispa metálica, aro inferior cromado, orejas largas y tirantes de afinación arriba y abajo."""
    x0, x1 = int((cx - rx) * S), int((cx + rx) * S)
    yt, yb = int(cy * S), int((cy + alto + ry) * S)
    w, h = x1 - x0, yb - yt
    m = Image.new("L", (w, h), 0); md = ImageDraw.Draw(m)
    md.rectangle([0, 0, w, alto * S], fill=255)
    md.ellipse([0, (alto - ry) * S, w, (alto + ry) * S], fill=255)
    t = np.linspace(0, 1, w)[None, :].repeat(h, 0)
    f = 0.30 + 0.95 * np.exp(-((t - .27) / .06) ** 2) + 0.40 * np.exp(-((t - .70) / .10) ** 2) - 0.55 * np.abs(2 * t - 1) ** 3
    yy = np.linspace(0, 1, h)[:, None].repeat(w, 1)
    f = f * (1 - 0.35 * np.clip((yy - 0.7) / 0.3, 0, 1))
    rng = np.random.default_rng(int(cx * 7 + cy))
    chispa = (rng.random((h, w)) > 0.985) * rng.random((h, w)) * 0.55
    arr = _lerp(GRAFITO[0], GRAFITO[1], f + chispa)
    _paste_arr(layer, arr, m, x0, yt)
    d = ImageDraw.Draw(layer)
    # aro inferior cromado (sigue la curva de abajo)
    for k, (c, wd) in enumerate(((CROMO_D, 9), (CROMO, 6), (CROMO_L, 2))):
        d.arc([(cx - rx - 2) * S, (cy + alto - ry - 4 + k) * S, (cx + rx + 2) * S, (cy + alto + ry - 4 + k) * S], 0, 180, fill=c, width=wd * S)
    n = 6 if rx > 90 else 5
    yb_aro = cy + alto - 2
    for i in range(n):
        ang = math.pi * (i + 0.5) / n
        lx = cx - rx * math.cos(ang); prof = math.sin(ang)
        yo = ry * 0.85 * prof                               # las orejas siguen la curva frontal del casco
        ya, yb2 = cy + yo + 4, yb_aro + yo
        lw = max(3, 6 * (0.55 + 0.45 * prof))
        # tirantes (varillas finas) del aro a la oreja
        for y1, y2 in ((ya - 2, ya + alto * .22), (yb2 - alto * .22, yb2 + 2)):
            d.line([lx * S, y1 * S, lx * S, y2 * S], fill=CROMO_L, width=2 * S)
        # oreja tipo tubo
        d.rounded_rectangle([(lx - lw) * S, (ya + alto * .22) * S, (lx + lw) * S, (yb2 - alto * .22) * S], radius=int(lw * S),
                            fill=CROMO, outline=CROMO_D, width=S)
        d.line([(lx - lw * .35) * S, (ya + alto * .26) * S, (lx - lw * .35) * S, (yb2 - alto * .26) * S], fill=CROMO_L, width=max(1, int(lw * .45 * S)))
        # cabeza del tornillo en el aro de abajo
        d.rectangle([(lx - 3) * S, (yb2 + 1) * S, (lx + 3) * S, (yb2 + 5) * S], fill=CROMO_D)


def _parche(layer, cx, cy, rx, ry, base=(246, 245, 240)):
    d = ImageDraw.Draw(layer)
    # aro cromado con bisel
    d.ellipse([(cx - rx - 9) * S, (cy - ry - 5) * S, (cx + rx + 9) * S, (cy + ry + 5) * S], fill=CROMO_D)
    d.ellipse([(cx - rx - 8) * S, (cy - ry - 6) * S, (cx + rx + 8) * S, (cy + ry + 3) * S], fill=CROMO)
    d.ellipse([(cx - rx - 4) * S, (cy - ry - 3) * S, (cx + rx + 4) * S, (cy + ry + 1) * S], fill=CROMO_L)
    d.ellipse([(cx - rx - 1) * S, (cy - ry - 1) * S, (cx + rx + 1) * S, (cy + ry) * S], fill=CROMO_D)
    # parche con degradé suave y anillo de tensión
    n = 14
    for k in range(n):
        a = 1 - k / n
        c = tuple(int(base[i] - 26 * (1 - a) ** 1.6 - (6 if i == 2 else 0) * (1 - a)) for i in range(3))
        d.ellipse([(cx - rx * a) * S, (cy - ry * a) * S, (cx + rx * a) * S, (cy + ry * a) * S], fill=c)
    d.ellipse([(cx - rx * .78) * S, (cy - ry * .78) * S, (cx + rx * .78) * S, (cy + ry * .78) * S], outline=(206, 205, 199), width=2 * S)
    d.ellipse([(cx - rx * .30) * S, (cy - ry * .34) * S, (cx + rx * .30) * S, (cy + ry * .26) * S], outline=(214, 213, 208), width=S)
    n = 10 if rx > 90 else 8                                   # tornillos de afinación alrededor del aro
    for i in range(n):
        a = 2 * math.pi * (i + .5) / n
        bx, by = cx + (rx + 6) * math.cos(a), cy + (ry + 3) * math.sin(a)
        if math.sin(a) < -0.2:
            d.ellipse([(bx - 3) * S, (by - 2) * S, (bx + 3) * S, (by + 2) * S], fill=CROMO_D)
        else:
            d.rectangle([(bx - 4) * S, (by - 3) * S, (bx + 4) * S, (by + 4) * S], fill=CROMO_L, outline=CROMO_D, width=S)


def _platillo(layer, cx, cy, rx, ry, tono=1.0):
    """Platillo de bronce pulido: degradé suave con reflejo ancho, torneado muy fino, campana, fieltro y mariposa."""
    pad = 8
    x0, y0 = int((cx - rx - pad) * S), int((cy - ry - pad) * S)
    w, h = int((2 * rx + 2 * pad) * S), int((2 * ry + 2 * pad) * S + 10 * S)
    yy, xx = np.mgrid[0:h, 0:w]
    ex, ey = (xx - w / 2) / (rx * S), (yy - (h - 10 * S) / 2) / (ry * S)
    r = np.sqrt(ex ** 2 + ey ** 2); th = np.arctan2(ey, ex)
    b = 0.50 + 0.30 * np.cos(th + 2.2) * np.clip(r * 1.3, 0, 1)            # reflejo ancho que da la vuelta
    b += 0.22 * np.exp(-((th + 2.2) / 0.35) ** 2) * np.clip(r, 0, 1)       # brillo de la luz
    b += 0.035 * np.sin(r * 260)                                             # torneado fino
    b -= 0.30 * np.clip((r - 0.92) / 0.08, 0, 1)
    camp = r < 0.24
    b = np.where(camp, 0.62 + 0.45 * np.cos(th + 2.2) * (1 - r / 0.24) + 0.25 * (1 - r / 0.24), b)
    oro = (np.array((128, 88, 26)) * tono, (250, 214, 110))
    arr = _lerp(oro[0], oro[1], b)
    m = Image.new("L", (w, h), 0); md = ImageDraw.Draw(m)
    md.ellipse([w / 2 - rx * S, (h - 10 * S) / 2 - ry * S, w / 2 + rx * S, (h - 10 * S) / 2 + ry * S], fill=255)
    sh = Image.new("L", (w, h), 0); sd = ImageDraw.Draw(sh)
    sd.ellipse([w / 2 - rx * S, (h - 10 * S) / 2 - ry * S + 5 * S, w / 2 + rx * S, (h - 10 * S) / 2 + ry * S + 5 * S], fill=255)
    layer.paste(Image.new("RGB", (w, h), (104, 72, 20)), (x0, y0), sh)
    _paste_arr(layer, arr, m, x0, y0)
    d = ImageDraw.Draw(layer)
    cxs, cys = cx * S, cy * S
    d.ellipse([cxs - rx * .24 * S, cys - ry * .24 * S, cxs + rx * .24 * S, cys + ry * .24 * S], outline=(150, 108, 40), width=S)
    # fieltro negro, arandela y mariposa cromada
    d.ellipse([cxs - 8 * S, cys - 9 * S, cxs + 8 * S, cys - 1 * S], fill=(24, 24, 26))
    d.rectangle([cxs - 2 * S, cys - 16 * S, cxs + 2 * S, cys - 4 * S], fill=CROMO)
    d.polygon([(cxs - 2 * S, cys - 13 * S), (cxs - 10 * S, cys - 19 * S), (cxs - 9 * S, cys - 12 * S)], fill=CROMO_L)
    d.polygon([(cxs + 2 * S, cys - 13 * S), (cxs + 10 * S, cys - 19 * S), (cxs + 9 * S, cys - 12 * S)], fill=CROMO_L)


def _sombra(layer, cx, cy, rx, ry, alfa=95):
    sh = Image.new("L", layer.size, 0); d = ImageDraw.Draw(sh)
    d.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], fill=alfa)
    sh = sh.filter(ImageFilter.GaussianBlur(14 * S))
    layer.paste(Image.new("RGB", layer.size, (38, 32, 24)), (0, 0), sh)


def _a_1x(layer_rgb, mask):
    """layer_rgb/mask a escala S -> sprite RGBA a 1x."""
    rgb = layer_rgb.resize((W0, H0), Image.LANCZOS)
    a = mask.resize((W0, H0), Image.LANCZOS)
    out = rgb.convert("RGBA"); out.putalpha(a)
    return out


class _Capa:
    """Lienzo transparente a escala S sobre el que se dibuja con ImageDraw; se entrega como RGBA 1x."""
    def __init__(self):
        self.rgb = Image.new("RGB", (W0 * S, H0 * S), (0, 0, 0))
        self.mask = Image.new("L", (W0 * S, H0 * S), 0)

    def pintar(self, fn):
        tmp = Image.new("RGB", self.rgb.size, (0, 0, 0)); tm = Image.new("L", self.rgb.size, 0)
        tmp_alpha = Image.new("RGBA", self.rgb.size, (0, 0, 0, 0))
        fn(tmp_alpha)
        self.rgb.paste(tmp_alpha, (0, 0), tmp_alpha)
        self.mask = Image.composite(Image.new("L", self.rgb.size, 255), self.mask, tmp_alpha.getchannel("A"))
        return self

    def sprite(self):
        return _a_1x(self.rgb, self.mask)


def _rgba_layer():
    return Image.new("RGBA", (W0 * S, H0 * S), (0, 0, 0, 0))


# ---------------------------------------------------------------- piezas (se pintan sobre capas RGBA a escala S)
def _con_rgba(fn):
    """Ejecuta fn(layer_rgb) sobre un lienzo RGB temporal y devuelve RGBA con alfa donde se pintó."""
    base = Image.new("RGB", (W0 * S, H0 * S), (255, 0, 255))
    fn(base)
    arr = np.array(base)
    alfa = ~((arr[..., 0] == 255) & (arr[..., 1] == 0) & (arr[..., 2] == 255))
    # los bordes antialias contra el magenta se limpian oscureciendo hacia el color vecino: se evita pintando todo con ImageDraw sin AA
    out = Image.fromarray(arr, "RGB").convert("RGBA")
    out.putalpha(Image.fromarray((alfa * 255).astype(np.uint8)))
    return out


_cache = {}


def _construir():
    if "base" in _cache:
        return _cache
    P = lambda v: PIEZAS[v]
    kx, ky, krx, kry, _ = P("kick")
    # ---------- sombras
    sombras = Image.new("RGB", (W0 * S, H0 * S), (255, 255, 255)); sm = Image.new("L", sombras.size, 0)
    sd = ImageDraw.Draw(sm)
    for cx, cy, rx, ry, a in ((kx, 514, 215, 20, 70), (P("t3")[0], 526, 150, 15, 60), (P("snare")[0], 514, 100, 11, 55),
                              (P("hat")[0], 514, 80, 10, 50), (235, 510, 70, 9, 45), (810, 510, 80, 10, 45)):
        sd.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], fill=a)
    sm = sm.filter(ImageFilter.GaussianBlur(9 * S))

    def dibujo(layer_draw_fn):
        im = Image.new("RGB", (W0 * S, H0 * S), (255, 0, 255))
        layer_draw_fn(im)
        return im

    def todo(im):
        d = ImageDraw.Draw(im)
        # soportes de platillos y toms
        for v in ("crash", "ride"):
            cx, cy = P(v)[0], P(v)[1]
            bx = cx + (40 if v == "crash" else -60)
            jy = cy + 70
            _tubo(d, (bx, jy), (bx, 445), 7)
            _tubo(d, (bx, jy), (cx, cy + 6), 5)
            _rotula(d, bx, jy)
            _tripode(d, bx, 445, 505, 34 if v == "crash" else 42)
        # bombo (de frente): aro y parche oscuro con puerto
        n = 22
        for k in range(n):
            a = 2 * math.pi * k / n
            lx, ly = kx + (krx + 6) * math.cos(a), ky + (kry + 6) * math.sin(a)
            d.rounded_rectangle([(lx - 7) * S, (ly - 7) * S, (lx + 7) * S, (ly + 7) * S], radius=3 * S, fill=CROMO, outline=CROMO_D, width=S)
        d.ellipse([(kx - krx - 10) * S, (ky - kry - 10) * S, (kx + krx + 10) * S, (ky + kry + 10) * S], fill=CROMO_D)
        d.ellipse([(kx - krx - 8) * S, (ky - kry - 9) * S, (kx + krx + 8) * S, (ky + kry + 6) * S], fill=CROMO)
        d.ellipse([(kx - krx - 3) * S, (ky - kry - 4) * S, (kx + krx + 3) * S, (ky + kry + 2) * S], fill=CROMO_L)
        for k in range(18):
            a = 1 - k / 18
            c = tuple(int(GRAFITO[0][i] + (GRAFITO[1][i] - GRAFITO[0][i]) * (1 - a) ** 2.2 * 0.55) for i in range(3))
            c = tuple(int(x * 0.78 + 14) for x in c)
            d.ellipse([(kx - krx * a) * S, (ky - kry * a) * S, (kx + krx * a) * S, (ky + kry * a) * S], fill=c)
        d.ellipse([(kx - krx * .86) * S, (ky - kry * .86) * S, (kx + krx * .86) * S, (ky + kry * .86) * S], outline=(120, 126, 136), width=2 * S)
        for v in ("t1", "t2"):
            cx, cy, rx, ry, al = P(v)
            _tubo(d, (cx, cy + al), (kx, ky - kry + 24), 7)
            _rotula(d, (cx + kx) / 2, (cy + al + ky - kry + 24) / 2)
        # toms montados
        for v in ("t1", "t2"):
            cx, cy, rx, ry, al = P(v)
            _casco(im, cx, cy, rx, ry, al); _parche(im, cx, cy, rx, ry)
        # tom de piso con patas
        cx, cy, rx, ry, al = P("t3")
        for dx in (-rx + 15, rx - 15):
            _tubo(d, (cx + dx, cy + al), (cx + dx * 1.12, 522), 7)
        _casco(im, cx, cy, rx, ry, al); _parche(im, cx, cy, rx, ry)
        # caja con atril
        cx, cy, rx, ry, al = P("snare")
        _tubo(d, (cx, cy + al), (cx, 460), 6)
        _tripode(d, cx, 460, 510, 34)
        _casco(im, cx, cy, rx, ry, al); _parche(im, cx, cy, rx, ry)
        # bordón (cordones de la caja): líneas finas bajo el parche
        # platillos crash/ride (por delante de sus atriles)
        for v in ("crash", "ride"):
            cx, cy, rx, ry, _ = P(v)
            _platillo(im, cx, cy, rx, ry)
        # atril del hi-hat
        hx, hy = P("hat")[0], P("hat")[1]
        _tubo(d, (hx, hy), (hx, 455), 7)
        _tubo(d, (hx, hy - 30), (hx, 300), 3)
        _rotula(d, hx, 330)
        _tripode(d, hx, 455, 505, 48)

    im = dibujo(todo)
    arr = np.array(im)
    alfa = (~((arr[..., 0] == 255) & (arr[..., 1] == 0) & (arr[..., 2] == 255))).astype(np.uint8) * 255
    alfa_img = Image.fromarray(alfa)
    # sombra primero, luego la batería encima (todo a escala S) y se baja a 1x
    comp = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh_rgba = Image.new("RGBA", im.size, (96, 84, 66, 0)); sh_rgba.putalpha(sm)
    comp.alpha_composite(sh_rgba)
    obj = im.convert("RGBA"); obj.putalpha(alfa_img)
    comp.alpha_composite(obj)
    _cache["base"] = comp.resize((W0, H0), Image.LANCZOS)

    # ---------- piezas dinámicas
    def hat(abierto):
        hx, hy, hrx, hry, _ = P("hat")
        sep = 20 if abierto else 4
        im2 = Image.new("RGB", (W0 * S, H0 * S), (255, 0, 255))
        _platillo(im2, hx, hy + sep, hrx, hry, tono=0.92)
        _platillo(im2, hx, hy - (2 if not abierto else 0) - sep / 2, hrx, hry)
        return _extraer(im2)

    def pedal(x, abajo, tono):
        im2 = Image.new("RGB", (W0 * S, H0 * S), (255, 0, 255)); d = ImageDraw.Draw(im2)
        y = 528
        d.rounded_rectangle([(x - 40) * S, (y + 17) * S, (x + 40) * S, (y + 31) * S], radius=6 * S, fill=(30, 32, 36), outline=CROMO_D, width=S)
        alto = 2 if abajo else 20
        d.polygon([((x - 31) * S, (y + 20) * S), ((x + 31) * S, (y + 20) * S), ((x + 25) * S, (y - 14 - alto) * S), ((x - 25) * S, (y - 14 - alto) * S)], fill=(150, 156, 164), outline=CROMO_D, width=2 * S)
        d.polygon([((x - 22) * S, (y + 16) * S), ((x - 12) * S, (y + 16) * S), ((x - 9) * S, (y - 10 - alto) * S), ((x - 19) * S, (y - 10 - alto) * S)], fill=CROMO_L)
        return _extraer(im2)

    def mazo(abajo):
        im2 = Image.new("RGB", (W0 * S, H0 * S), (255, 0, 255)); d = ImageDraw.Draw(im2)
        ang = 0.15 if abajo else 0.55
        bx, by = kx, 500
        ex, ey = bx, by - 120 * math.cos(ang)
        _tubo(d, (bx, by), (ex, ey), 6)
        d.ellipse([(ex - 15) * S, (ey - 15) * S, (ex + 15) * S, (ey + 15) * S], fill=(236, 236, 232), outline=CROMO_D, width=2 * S)
        d.ellipse([(ex - 8) * S, (ey - 11) * S, (ex - 1) * S, (ey - 4) * S], fill=(255, 255, 255))
        return _extraer(im2)

    _cache["hat"] = {False: hat(False), True: hat(True)}
    hx = P("hat")[0]
    _cache["pedal_hat"] = {a: pedal(hx, a, 1) for a in (False, True)}
    _cache["pedal_kick"] = {a: pedal(kx, a, 1) for a in (False, True)}
    _cache["mazo"] = {a: mazo(a) for a in (False, True)}

    # ---------- máscaras de iluminación (por pieza)
    def mask_el(cx, cy, rx, ry, aro=True):
        m = Image.new("L", (W0 * S, H0 * S), 0); md = ImageDraw.Draw(m)
        md.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], fill=150)
        halo = Image.new("L", m.size, 0); hd = ImageDraw.Draw(halo)
        hd.ellipse([(cx - rx - 12) * S, (cy - ry - 9) * S, (cx + rx + 12) * S, (cy + ry + 9) * S], outline=210, width=7 * S)
        halo = halo.filter(ImageFilter.GaussianBlur(5 * S))
        m = Image.composite(m, m, m)
        m.paste(255, (0, 0), halo) if False else None
        m = Image.fromarray(np.maximum(np.array(m), np.array(halo)))
        return m.resize((W0, H0), Image.LANCZOS)

    luz = {}
    for v in ("crash", "ride", "t1", "t2", "t3", "snare", "kick"):
        cx, cy, rx, ry, _ = P(v)
        if v == "kick":
            luz[v] = mask_el(cx, cy, rx * .94, ry * .94)
        else:
            luz[v] = mask_el(cx, cy, rx, ry)
    hx, hy, hrx, hry, _ = P("hat")
    luz["hat"] = mask_el(hx, hy, hrx, hry)
    _cache["luz"] = luz
    return _cache


def _extraer(im2):
    arr = np.array(im2)
    alfa = (~((arr[..., 0] == 255) & (arr[..., 1] == 0) & (arr[..., 2] == 255))).astype(np.uint8) * 255
    obj = im2.convert("RGBA"); obj.putalpha(Image.fromarray(alfa))
    return obj.resize((W0, H0), Image.LANCZOS)


def _pegar(img, spr, x, y):
    img.paste(spr, (x, y), spr)


def _ilumina(img, y0, v, color, glow):
    mk = _cache["luz"][v]
    a = max(0.0, min(1.0, glow))
    m = mk.point(lambda p: int(p * a * 0.82))
    img.paste(Image.new("RGB", (W0, H0), color), (0, y0), m)


ESTUDIO = False
VIVO_E = dict(crash=(255, 196, 61), ride=(255, 166, 77), hat=(255, 214, 10), snare=(122, 162, 255), t1=(86, 204, 242), t2=(52, 224, 161),
              t3=(176, 140, 255), kick=(255, 92, 135))


def dibujar(img, y0, tema, col, brillo, hat_abierto, bombo_abajo, fuente):
    c = _construir()
    d = ImageDraw.Draw(img)
    b = lambda v: brillo.get(v, 0.0)
    if ESTUDIO:
        import studio
        esc = studio.escena(); img.paste(esc, (0, y0 - 30), esc)
    _pegar(img, c["base"], 0, y0)
    _pegar(img, c["mazo"][bool(bombo_abajo)], 0, y0)
    _pegar(img, c["pedal_hat"][not hat_abierto], 0, y0)
    _pegar(img, c["pedal_kick"][bool(bombo_abajo)], 0, y0)
    _pegar(img, c["hat"][bool(hat_abierto)], 0, y0)
    for v in ("crash", "ride", "t1", "t2", "t3", "kick"):
        if b(v) > 0.04:
            _ilumina(img, y0, v, col.get(v, (200, 60, 40)), b(v) * (0.75 if v == "kick" else 1.0))
    gs = max(b("snare"), b("aro"))
    if gs > 0.04:
        _ilumina(img, y0, "snare", col.get("snare" if b("snare") >= b("aro") else "aro", (30, 90, 160)), gs)
    gh = max(b("hat"), b("ohat"))
    if gh > 0.04:
        _ilumina(img, y0, "hat", col.get("ohat" if b("ohat") > b("hat") else "hat", (200, 140, 30)), gh)
    d = ImageDraw.Draw(img)
    pos = {"crash": (235, 30), "ride": (850, 60), "hat": (60, 205), "snare": (292, 268), "t1": (395, 125), "t2": (595, 125),
           "t3": (770, 250), "kick": (490, 325)}
    for v, (x, y) in pos.items():
        on = b(v) > 0.3 or (v == "hat" and b("ohat") > 0.3) or (v == "snare" and b("aro") > 0.3)
        apagado = (206, 212, 220) if (v == "kick" or ESTUDIO) else tema["mut"]
        vivo = VIVO_E.get(v, (255, 255, 255)) if ESTUDIO else col.get(v, tema["txt"])
        d.text((x, y + y0), ETIQ[v], font=fuente, fill=(255, 255, 255) if (on and v == "kick") else (vivo if on else apagado))
    mu = (196, 204, 216) if ESTUDIO else tema["mut"]
    d.text((P_HAT_X + 44, y0 + 532), "Pedal hi-hat", font=fuente, fill=mu)
    d.text((PIEZAS["kick"][0] + 44, y0 + 532), "Pedal bombo", font=fuente, fill=mu)


P_HAT_X = PIEZAS["hat"][0]


def hero(img, x, y, escala=1.0):
    """Batería quieta (hi-hat cerrado, pedales arriba) para usar como imagen principal de la portada."""
    c = _construir()
    comp = Image.new("RGBA", (W0, H0), (0, 0, 0, 0))
    for spr in (c["base"], c["mazo"][False], c["pedal_hat"][True], c["pedal_kick"][False], c["hat"][False]):
        comp.alpha_composite(spr)
    if escala != 1.0:
        comp = comp.resize((int(W0 * escala), int(H0 * escala)), Image.LANCZOS)
    img.paste(comp, (int(x), int(y)), comp)
