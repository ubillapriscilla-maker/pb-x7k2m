"""Páginas de jazz (unidades PÚBLICAS 1 a 5) para la guía gratis en PDF del canal (15 dic 2026).

Mismo estilo de pdf_guia3 (fondo oscuro, dorado solo para lo fuerte). Cada unidad: cómo suena, qué escuchar, el link
de su video largo con los minutos de cada paso, y los patrones en partitura + tablatura. Solo lo que está público.
Uso: python3 pdf_guia_jazz.py salida.pdf   (arma la guía completa: guía v3 + jazz, con links que se pueden tocar)
"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import pdf_guia3 as G3
import jazz_video as V, jazz_notacion as N, jazz_pdf as JP

W, H, F = G3.W, G3.H, G3.F
ACC, BLA, GRI, GRI2, PAN = G3.ACC, G3.BLA, G3.GRI, G3.GRI2, G3.PAN
TRAB = "/home/claude/work"
VIDEOS = {1: ("PS-R44saub4", f"{TRAB}/cap.json"), 2: ("zFIZ2qch7dM", f"{TRAB}/jazz_u2_nueva_orleans_capitulos.json"),
          3: ("QGlmKAmX-Mg", f"{TRAB}/jazz_u3_cool_capitulos.json"), 4: ("jOIYu_TgYoc", f"{TRAB}/jazz_u4_bossa_capitulos.json"),
          5: ("76FRQCn-8uQ", f"{TRAB}/jazz_u5_hardbop_capitulos.json")}
EN = {1: "Swing: the foundation of jazz", 2: "New Orleans: the shimmy beat", 3: "Cool jazz: soft and spacious",
      4: "Bossa nova: straight eighths and the bossa clave", 5: "Hard bop: swing with weight"}
LISTA = "PLLp0OTa71kR4"                                   # lista pública: unidades 1 a 5
URL_LISTA = f"https://www.youtube.com/playlist?list={LISTA}"
LINKS = []          # (página, x0, y0, x1, y1, url) en pixeles de la página


def link(pag, d, x, y, texto, url, fnt, col=ACC):
    d.text((x, y), texto, font=fnt, fill=col)
    w = d.textlength(texto, font=fnt); bb = fnt.getbbox(texto)
    LINKS.append((pag, x - 4, y + bb[1] - 6, x + w + 4, y + bb[3] + 6, url))


# ------------------------------------------------------------------ partitura y tablatura
def partitura(compases, U, ancho_max=1420, alto_max=330):
    s = N.svg(compases, U["G"], metro=False, compas=U.get("compas", "4/4"))
    m = re.search(r'width="([\d.]+)px" height="([\d.]+)px"', s)
    w0, h0 = float(m.group(1)), float(m.group(2))
    z = min(3.0, ancho_max / w0, alto_max / h0)
    return N.png(s, w0 * z, color=BLA)


def tablatura(compases, U, ancho=1420):
    G = U["G"]; S = 4 * G; lab = U["lab"]
    evs = [V.norm(e) for c in compases for e in c]
    usadas = [v for v in U["voces"] if v in {e[1] for e in evs}]
    manos = any(e[3] for e in evs)
    nr = len(usadas) + (1 if manos else 0); bh = 42; x0 = 190; tc = (ancho - x0 - 10) / (len(compases) * S)
    img = Image.new("RGBA", (ancho, int(60 + bh * nr + 10)), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    y0 = 52
    for k in range(len(compases)):
        for s in range(S):
            cx = x0 + (k * S + s + 0.5) * tc; big = s % G == 0
            d.text((cx, 26), lab[s], font=F(24 if big else 18, big), fill=BLA if big else GRI2, anchor="mm")
    for r, v in enumerate(usadas):
        y = y0 + r * bh + bh / 2
        d.text((0, y), U["nombre"][v], font=F(22, False), fill=GRI, anchor="lm")
        d.line([x0, y, x0 + len(compases) * S * tc, y], fill=(52, 60, 80), width=2)
    for s in range(len(compases) * S + 1):
        x = x0 + s * tc
        col = (150, 160, 184) if s % S == 0 else ((96, 108, 134) if s % G == 0 else (52, 60, 80))
        d.line([x, y0, x, y0 + len(usadas) * bh], fill=col, width=4 if s % S == 0 else (2 if s % G == 0 else 1))
    if manos:
        d.text((0, y0 + len(usadas) * bh + bh / 2), "Manos", font=F(24, False), fill=GRI, anchor="lm")
    for k, c in enumerate(compases):
        for (st, v, g, mano, x) in (V.norm(e) for e in c):
            cx = x0 + (k * S + st + 0.5) * tc; y = y0 + usadas.index(v) * bh + bh / 2
            col = ACC if g >= 0.95 else BLA; rad = 13 if g > 0.4 else 7
            if x.get("z"):
                largo = x.get("largo", x.get("hasta", 1))
                d.line([(cx + q, y + (5 if (q // 6) % 2 else -5)) for q in range(0, int(tc * largo), 6)], fill=col, width=3)
            if x.get("flam") or x.get("drag"):
                for j in range(1 if x.get("flam") else 2):
                    gx = cx - rad - 8 - j * 10; d.ellipse([gx - 4, y - 4, gx + 4, y + 4], fill=col)
            d.ellipse([cx - rad, y - rad, cx + rad, y + rad], fill=col)
            if x.get("r"):
                for j in (-4, 4):
                    d.line([cx - 8 + j, y + 10, cx + 8 + j, y - 10], fill=(16, 18, 24), width=3)
            if x.get("abierto"):
                d.text((cx + rad + 8, y - rad), "o", font=F(18), fill=col, anchor="mm")
            if mano:
                d.text((cx, y0 + len(usadas) * bh + bh / 2), mano, font=F(22 if len(mano) <= 2 else 16), fill=BLA, anchor="mm")
    return img


def bloque_img(titulo, compases, U, nota=None):
    """Imagen de un patrón: título, partitura y tablatura (lado a lado si es un compás; una debajo de otra si son 2)."""
    uno = len(compases) == 1
    p = partitura(compases, U, ancho_max=640 if uno else 1400, alto_max=300 if uno else 320)
    t = tablatura(compases, U, ancho=760 if uno else 1420)
    if uno:
        alto_cuerpo = max(p.height + 30, t.height); ancho = 1434
    else:
        alto_cuerpo = p.height + 30 + 30 + t.height; ancho = 1434
    hn = 0
    if nota:
        tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        hn = G3.parrafo(tmp, 0, 0, nota, 26, GRI) + 6
    img = Image.new("RGBA", (ancho, 58 + alto_cuerpo + 12 + hn), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    tz = 34
    while tz > 22 and d.textlength(titulo, font=F(tz)) > ancho:
        tz -= 2
    d.text((0, 0), titulo, font=F(tz), fill=BLA)
    if uno:
        d.rounded_rectangle([0, 58, 660, 58 + p.height + 30], 20, fill=PAN)
        img.paste(p, (int((660 - p.width) / 2), 58 + 15), p)
        img.paste(t, (ancho - t.width, 58 + max(0, (p.height + 30 - t.height) // 2)), t)
    else:
        d.rounded_rectangle([0, 58, ancho, 58 + p.height + 30], 20, fill=PAN)
        img.paste(p, (int((ancho - p.width) / 2), 58 + 15), p)
        img.paste(t, (int((ancho - t.width) / 2), 58 + p.height + 60), t)
    if nota:
        G3.parrafo(d, 0, 58 + alto_cuerpo + 12, nota, 26, GRI)
    return img


def muestras(U):
    """Por paso con batería: los compases que lo muestran. Paso 4: un relleno por rudimento (el compás 4).
    Pasos con varias figuras (comping, compás A y B): sus primeros compases, de a 2 por fila."""
    por_paso = {}; vistos = set()
    for b in U["bloques"]():
        p = b["paso"]
        if b["mudo"] or (p["n"], b["clave"]) in vistos:
            continue
        vistos.add((p["n"], b["clave"]))
        por_paso.setdefault(p["n"], (p, []))[1].append(b)
    out = []
    for n, (p, bls) in sorted(por_paso.items()):
        if n in (4, 5) and any(b["clave"] for b in bls):
            for b in bls:
                out.append((f"Paso {n} · {b['etiqueta']}", [b["fn"](3)], "Compás 4: el relleno va en el 3 y el 4; al volver, el 1 va con crash y bombo."))
            continue
        comps = []; nota = None
        for b in bls:
            if len(bls) > 1:
                comps.append(b["fn"](0)); continue
            r = [repr(b["fn"](i)) for i in range(b["bars"])]
            k = next((i for i in range(1, len(r)) if r[i] != r[0]), None)
            if k is None:
                comps.append(b["fn"](0))
            elif k + 1 < len(r) and r[k + 1] != r[k] and r[k + 1] != r[0]:
                comps += [b["fn"](k), b["fn"](k + 1)]
                nota = f"Compás {k + 1} y el siguiente: así cambia el ritmo cada {k + 1} compases." if k == 3 else None
            else:
                comps += [b["fn"](0), b["fn"](k)]
                nota = f"Compás 1 y compás {k + 1} del video." if k > 1 else None
        for k in range(0, len(comps), 2):
            out.append((f"Paso {n} · {p['titulo']}", comps[k:k + 2], nota))
    return out


# ------------------------------------------------------------------ páginas
def p_intro(n):
    img, d = G3.pagina(n, "Estudio de jazz en batería", "Jazz drumming study: units 1 to 5")
    y = G3.parrafo(d, 110, 290, "Ahora sí, en la batería. Cinco estilos de jazz, del más simple al más exigente, cada uno con su video largo "
                   "en el canal. Cada video tiene 6 pasos: el ritmo armado de a poco, los rudimentos dentro del ritmo (subiendo el "
                   "tempo), el relleno por la batería y un tramo sin batería para que toques tú con la banda.", 34, BLA, 1430) + 30
    d.rounded_rectangle([110, y, W - 110, y + 150], 24, fill=PAN)
    d.text((150, y + 26), "Los 5 videos en una lista de YouTube", font=F(34), fill=BLA)
    link(n, d, 150, y + 82, f"youtube.com/playlist?list={LISTA}", URL_LISTA, F(32))
    y += 190
    d.text((110, y), "Cómo leer la partitura de batería", font=F(44), fill=BLA); y += 76
    s = N.svg_mei(N.mei_leyenda()); m = re.search(r'width="([\d.]+)px" height="([\d.]+)px"', s)
    w0, h0 = float(m.group(1)), float(m.group(2)); z = min(1430 / w0, 300 / h0)
    ley = N.png(s, w0 * z, color=BLA)
    d.rounded_rectangle([110, y, W - 110, y + ley.height + 30], 20, fill=PAN)
    img.paste(ley, (int((W - ley.width) / 2), y + 15), ley); y += ley.height + 60
    for t in ["Cada pieza de la batería tiene su línea: platillos arriba (con x), caja al medio, bombo abajo. Las notas con la plica "
              "hacia abajo son los pies.",
              "> encima = acento (golpe fuerte). Nota entre paréntesis = fantasma (casi no suena).",
              "Un 3 sobre un grupo = tresillo: 3 golpes parejos en un tiempo. Se cuenta 1 · y, 2 · y. El swing está hecho de tresillos.",
              "z en la plica = redoble presionado (la baqueta se aprieta y rebota: bzzz). 2 barras en la plica = golpes dobles R R L L.",
              "Nota chica antes de otra = adorno con la otra mano: una es flam (lR), dos son drag (llR).",
              "Debajo de cada partitura va la tablatura: una fila por pieza, un punto por golpe, dorado = acento. Abajo, las manos."]:
        d.text((110, y + 2), "·", font=F(44), fill=ACC); y = G3.parrafo(d, 150, y, t, 30, BLA, 1400) + 14
    y += 16
    y = G3.parrafo(d, 110, y, "Los minutos de cada paso están en la página de cada unidad: toca el link y el video parte justo en ese paso.", 30, GRI) + 6
    G3.parrafo(d, 110, y, "Read the drum staff top to bottom: cymbals, snare, bass drum. Links jump to each step of the video.", 26, GRI2)
    return img


def p_unidad(n, unum):
    U = V.UNIDADES[unum]; info = JP.UNIDADES[unum - 1]; vid, capf = VIDEOS[unum]
    nombre = info["nombre"].split(" (")[0]
    img, d = G3.pagina(n, f"Jazz {unum} · {nombre}", EN[unum])
    y = 280
    d.text((110, y), info["epoca"].capitalize(), font=F(30), fill=ACC); y += 56
    y = G3.parrafo(d, 110, y, info["suena"], 31, BLA, 1430) + 16
    y = G3.parrafo(d, 110, y, "Para escuchar: " + info["escucha"], 28, GRI, 1430) + 20
    y = G3.parrafo(d, 110, y, "Rudimentos: " + info["rud"], 28, GRI, 1430) + 30
    caps = json.load(open(capf))["capitulos"]
    alto = 206 + 54 * len(caps)
    d.rounded_rectangle([110, y, W - 110, y + alto], 24, fill=PAN)
    d.text((150, y + 30), "Video largo de esta unidad", font=F(34), fill=BLA)
    url = f"https://www.youtube.com/watch?v={vid}&list={LISTA}"
    link(n, d, 150, y + 84, f"youtube.com/watch?v={vid}", url, F(32))
    d.text((150, y + 140), "Lista con las 5 unidades:", font=F(26, False), fill=GRI)
    link(n, d, 150 + d.textlength("Lista con las 5 unidades: ", font=F(26, False)), y + 140,
         f"youtube.com/playlist?list={LISTA}", URL_LISTA, F(26))
    yy = y + 202
    for (t0, nom) in caps:
        m_, s_ = divmod(int(t0), 60)
        link(n, d, 150, yy, f"{m_:02d}:{s_:02d}", f"{url}&t={int(t0)}s", F(28))
        d.text((270, yy), nom, font=F(28, False), fill=BLA); yy += 54
    y += alto + 34
    return img, d, y, U


def paginas_unidad(n0, unum):
    img, d, y, U = p_unidad(n0, unum)
    pags = [img]; n = n0
    for (titulo, comps, nota) in muestras(U):
        b = bloque_img(titulo, comps, U, nota)
        if y + b.height > H - 160:
            n += 1; img, d = G3.pagina(n, f"Jazz {unum} · patrones", EN[unum]); pags.append(img); y = 280
        img.paste(b, (110, y), b); y += b.height + 40
    return pags, n


def construir(out):
    global LINKS
    LINKS = []
    tmp = []                                   # la guía v3 tal cual (10 páginas), capturando sus imágenes
    orig_save = Image.Image.save
    def capturar(self, *a, **k):
        tmp.append(self); tmp.extend(k.get("append_images", []))
    Image.Image.save = capturar
    try:
        G3.construir("/dev/null")
    finally:
        Image.Image.save = orig_save
    paginas = tmp
    portada_jazz(paginas[0])
    n = len(paginas) + 1
    paginas.append(p_intro(n))
    for u in range(1, 6):
        n += 1
        pags, n = paginas_unidad(n, u)
        paginas += pags
    paginas[0].save(out, save_all=True, append_images=paginas[1:], resolution=200, quality=80)   # < 7,5 MB para subirla
    agregar_links(out)
    return out, len(paginas)


def portada_jazz(img):
    d = ImageDraw.Draw(img)
    tag = "NUEVO: ESTUDIO DE JAZZ EN BATERÍA, UNIDADES 1 A 5"; w = d.textlength(tag, font=F(32))
    d.rounded_rectangle([110, 1990, 110 + w + 50, 2050], 30, fill=ACC); d.text((135, 2001), tag, font=F(32), fill=(16, 18, 24))


def agregar_links(ruta):
    from pypdf import PdfReader, PdfWriter
    from pypdf.annotations import Link
    r = PdfReader(ruta); w = PdfWriter(clone_from=r)
    for (pag, x0, y0, x1, y1, url) in LINKS:
        page = w.pages[pag - 1]; pw, ph = float(page.mediabox.width), float(page.mediabox.height)
        sx, sy = pw / W, ph / H
        w.add_annotation(page_number=pag - 1, annotation=Link(rect=(x0 * sx, ph - y1 * sy, x1 * sx, ph - y0 * sy), url=url))
    w.write(ruta)


if __name__ == "__main__":
    print(construir(sys.argv[1] if len(sys.argv) > 1 else "/tmp/guia_jazz.pdf"))
