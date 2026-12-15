"""Partitura de batería (figuras rítmicas) para el estudio de jazz, dibujada con Verovio.

Posiciones estándar en el pentagrama (loc: 0 = primera línea de abajo):
crash 10 (línea adicional), ride 8 (5.ª línea), tom 1 7, caja 5, tom de piso 3, bombo 1, pedal de hi-hat -1.
Platillos y pedal de hi-hat con cabeza en x. Manos con plica arriba (capa 1), pies con plica abajo (capa 2).
Unidad 1: tresillos (3 por tiempo). Unidad 2: corcheas (2 por tiempo).
"""
import io, re, hashlib
import numpy as np
import verovio, cairosvg
from PIL import Image

LOC = {"crash": 10, "hh": 9, "ride": 8, "bell": 8, "aro": 5, "t1": 7, "snare": 5, "t3": 3, "kick": 1, "hhp": -1}
XHEAD = {"crash", "ride", "hh", "hhp", "aro", "bell"}
HEAD = {"bell": "diamond"}
PIES = {"kick", "hhp"}


def norm(e):
    return (e[0], e[1], e[2], e[3], e[4] if len(e) > 4 else {})


# figuras por tiempo según qué subdivisiones suenan: lista de (duración, desplazamiento|None=silencio), tipo
FIG3 = {
    (1, 0, 0): ("solo", [("4", 0)]), (0, 0, 0): ("solo", [("r4", None)]),
    (1, 0, 1): ("tup", [("4", 0), ("8", 2)]), (1, 1, 1): ("tupbeam", [("8", 0), ("8", 1), ("8", 2)]),
    (1, 1, 0): ("tupbeam", [("8", 0), ("8", 1), ("r8", None)]), (0, 1, 1): ("tup", [("r8", None), ("8", 1), ("8", 2)]),
    (0, 0, 1): ("tup", [("r4", None), ("8", 2)]), (0, 1, 0): ("tup", [("r8", None), ("8", 1), ("r8", None)]),
}
FIG2 = {(1, 0): ("solo", [("4", 0)]), (0, 0): ("solo", [("r4", None)]),
        (1, 1): ("beam", [("8", 0), ("8", 1)]), (0, 1): ("solo", [("r8", None), ("8", 1)])}


def _d(dur):
    return f'dur="{dur[:-1]}" dots="1"' if dur.endswith(".") else f'dur="{dur}"'


FIG4 = {
    (0, 0, 0, 0): ("solo", [("r4", None)]), (1, 0, 0, 0): ("solo", [("4", 0)]),
    (1, 0, 1, 0): ("beam", [("8", 0), ("8", 2)]), (1, 1, 1, 1): ("beam", [("16", 0), ("16", 1), ("16", 2), ("16", 3)]),
    (1, 1, 1, 0): ("beam", [("16", 0), ("16", 1), ("8", 2)]), (1, 0, 1, 1): ("beam", [("8", 0), ("16", 2), ("16", 3)]),
    (1, 1, 0, 1): ("beam", [("16", 0), ("8", 1), ("16", 3)]), (1, 0, 0, 1): ("beam", [("8.", 0), ("16", 3)]),
    (1, 1, 0, 0): ("beam", [("16", 0), ("16", 1), ("r8", None)]), (0, 1, 0, 0): ("solo", [("r16", None), ("16", 1), ("r8", None)]),
    (0, 0, 1, 0): ("solo", [("r8", None), ("8", 2)]), (0, 0, 0, 1): ("solo", [("r8.", None), ("16", 3)]),
    (0, 1, 1, 0): ("beam", [("r16", None), ("16", 1), ("8", 2)]), (0, 1, 0, 1): ("beam", [("r16", None), ("16", 1), ("r16", None), ("16", 3)]),
    (0, 0, 1, 1): ("beam", [("r8", None), ("16", 2), ("16", 3)]), (0, 1, 1, 1): ("beam", [("r16", None), ("16", 1), ("16", 2), ("16", 3)]),
}
FIG12 = {
    (1, 0, 0): ("solo", [("4.", 0)]), (0, 0, 0): ("solo", [("r4.", None)]),
    (1, 0, 1): ("solo", [("4", 0), ("8", 2)]), (1, 1, 1): ("beam", [("8", 0), ("8", 1), ("8", 2)]),
    (1, 1, 0): ("beam", [("8", 0), ("8", 1), ("r8", None)]), (0, 1, 1): ("beam", [("r8", None), ("8", 1), ("8", 2)]),
    (0, 0, 1): ("solo", [("r4", None), ("8", 2)]), (0, 1, 0): ("solo", [("r8", None), ("8", 1), ("r8", None)]),
}


def _nota(ev, dur, pref, paso, extra_tie=None, sd="up"):
    """XML de una nota o acorde (todas las voces que suenan en ese paso de esa capa)."""
    graces = []
    notas = []
    for (s, v, g, m, x) in ev:
        at = f'loc="{LOC[v]}"' + (f' head.shape="{HEAD.get(v, "x")}"' if v in XHEAD else "")
        art = ""
        if g >= 0.95:
            art = f'<artic artic="acc" place="{"above" if sd == "up" else "below"}"/>'
        elif x.get("abierto"):
            art = '<artic artic="open" place="above"/>'
        if v == "snare" and g <= 0.4:
            at += ' head.mod="paren"'
        if x.get("z"):
            at += ' stem.mod="z"' + ('' if x.get("largo") else ' tie="i"')
        if x.get("r"):
            at += ' stem.mod="2slash"' + ('' if x.get("suelta") else ' tie="i"')
        if x.get("lig"):
            at += ' tie="t"'
        notas.append((at, art))
        if x.get("flam"):
            graces.append(f'<note grace="unacc" dur="8" loc="{LOC[v]}"/>')
        if x.get("drag"):
            graces.append(f'<beam><note grace="acc" dur="16" loc="{LOC[v]}"/><note grace="acc" dur="16" loc="{LOC[v]}"/></beam>')
    mano = next((m for (s, v, g, m, x) in ev if m), None)
    verse = f'<verse><syl>{mano}</syl></verse>' if mano else ""
    nid = f'{pref}{paso}'
    if len(notas) == 1:
        a, art = notas[0]
        return "".join(graces) + f'<note xml:id="{nid}" {_d(dur)} stem.dir="{sd}" {a}>{art}{verse}</note>'
    partes = [f'<note {a}>{art}</note>' if art else f'<note {a}/>' for a, art in notas]
    if verse:
        u = partes[-1]
        partes[-1] = (u[:-7] + verse + '</note>') if u.endswith('</note>') else (u[:-2] + f'>{verse}</note>')
    inner = "".join(partes)
    return "".join(graces) + f'<chord xml:id="{nid}" {_d(dur)} stem.dir="{sd}">{inner}</chord>'


def _capa(evs, G, pref, pies, compas="4/4"):
    slots = {}
    for e in evs:
        e = norm(e)
        if (e[1] in PIES) == pies:
            slots.setdefault(e[0], []).append(e)
    out = []
    compuesto = compas in ("12/8", "6/8")
    tabla = FIG12 if compuesto else {3: FIG3, 2: FIG2, 4: FIG4}[G]
    for beat in range({"6/8": 2, "3/4": 3}.get(compas, 4)):
        occ = tuple(1 if slots.get(beat * G + k) else 0 for k in range(G))
        tipo, figs = tabla[occ]
        hay_adorno = any(e[4].get("flam") or e[4].get("drag") for k in range(G) for e in slots.get(beat * G + k, []))
        piezas = []
        for dur, off in figs:
            if off is None:
                d = dur[1:]
                piezas.append(f'<space {_d(d)}/>' if pies else f'<rest {_d(d)}/>')
            else:
                piezas.append(_nota(slots[beat * G + off], dur, pref + ("p" if pies else "m"), beat * G + off,
                                    sd="down" if pies else "up"))
        cuerpo = "".join(piezas)
        if tipo in ("beam", "tupbeam") and not hay_adorno:
            cuerpo = f"<beam>{cuerpo}</beam>"
        if tipo.startswith("tup") and not compuesto:
            bv = "false" if (tipo == "tupbeam" and not hay_adorno) else "true"
            cuerpo = f'<tuplet num="3" numbase="2" num.visible="true" bracket.visible="{bv}">{cuerpo}</tuplet>'
        out.append(cuerpo)
    return "".join(out)


def _ligaduras(capa):
    """Ligaduras de redoble siempre por arriba: pasa @tie de las notas simples a elementos <tie curvedir="above">."""
    pares, abierta = [], None
    for m in re.finditer(r'<note xml:id="([^"]+)"[^>]*?tie="([it])"', capa):
        if m.group(2) == "i":
            abierta = m.group(1)
        elif abierta:
            pares.append((abierta, m.group(1))); abierta = None
    for a, b in pares:
        for nid, t in ((a, "i"), (b, "t")):
            capa = re.sub(rf'(<note xml:id="{nid}"[^>]*?) tie="{t}"', r"\1", capa, count=1)
    return capa, "".join(f'<tie startid="#{a}" endid="#{b}" curvedir="above"/>' for a, b in pares)


def mei(compases, G, metro=True, pref="b", compas="4/4"):
    medidas = []
    for i, evs in enumerate(compases):
        right = "end" if i == len(compases) - 1 else "single"
        manos, ties = _ligaduras(_capa(evs, G, f"{pref}{i}", False, compas))
        medidas.append(f'<measure n="{i + 1}" right="{right}"><staff n="1">'
                       f'<layer n="1">{manos}</layer>'
                       f'<layer n="2">{_capa(evs, G, f"{pref}{i}", True, compas)}</layer></staff>{ties}</measure>')
    mv = "true" if metro else "false"
    mc, mu = compas.split("/")
    return ('<?xml version="1.0" encoding="UTF-8"?><mei xmlns="http://www.music-encoding.org/ns/mei" meiversion="5.0">'
            '<meiHead><fileDesc><titleStmt><title/></titleStmt><pubStmt/></fileDesc></meiHead><music><body><mdiv><score>'
            f'<scoreDef><staffGrp><staffDef n="1" lines="5" clef.shape="perc" meter.count="{mc}" meter.unit="{mu}" meter.visible="{mv}"/>'
            f'</staffGrp></scoreDef><section>{"".join(medidas)}</section></score></mdiv></body></music></mei>')


_TK = {}
def svg(compases, G, metro=True, escala=40, ancho_pag=2600, compas="4/4"):
    k = (escala, ancho_pag)
    if k not in _TK:
        tk = verovio.toolkit()
        tk.setOptions({"scale": escala, "pageWidth": ancho_pag, "adjustPageWidth": True, "adjustPageHeight": True,
                       "breaks": "none", "header": "none", "footer": "none", "pageMarginLeft": 20, "pageMarginRight": 20,
                       "pageMarginTop": 10, "pageMarginBottom": 10, "lyricSize": 3.4, "spacingLinear": 0.3,
                       "spacingNonLinear": 0.55})
        _TK[k] = tk
    tk = _TK[k]
    tk.loadData(mei(compases, G, metro, compas=compas))
    return tk.renderToSVG(1)


def png(svgtxt, ancho, resaltar=(), color=(0, 0, 0), color_res=(255, 196, 61), fondo=None):
    """Rasteriza; las notas con id en `resaltar` van en color_res. Devuelve imagen RGBA (o RGB sobre fondo)."""
    if resaltar:
        css = ", ".join(f"#{i}, #{i} *" for i in resaltar)
        svgtxt = svgtxt.replace("</svg>", f"<style>{css} {{ fill: #ff0000 !important; stroke: #ff0000 !important; }}</style></svg>", 1)
    raw = cairosvg.svg2png(bytestring=svgtxt.encode(), output_width=int(ancho))
    im = Image.open(io.BytesIO(raw)).convert("RGBA")
    a = np.array(im)
    rojo = (a[..., 0].astype(int) - a[..., 2].astype(int)) > 80
    out = np.zeros_like(a)
    out[..., 3] = a[..., 3]
    out[..., :3] = np.array(color, np.uint8)
    out[rojo, :3] = np.array(color_res, np.uint8)
    im = Image.fromarray(out, "RGBA")
    if fondo is not None:
        bg = Image.new("RGBA", im.size, fondo + (255,))
        im = Image.alpha_composite(bg, im).convert("RGB")
    return im


def ids_paso(bar_idx, paso, pref="b"):
    return [f"{pref}{bar_idx}m{paso}", f"{pref}{bar_idx}p{paso}"]


def svg_mei(mei_txt, escala=40):
    """Dibuja un MEI ya armado (por ejemplo, la leyenda de la guía)."""
    svg([[]], 2, escala=escala)          # asegura el toolkit con las mismas opciones
    tk = _TK[(escala, 2600)]
    tk.loadData(mei_txt)
    return tk.renderToSVG(1)


def mei_leyenda():
    def n(v, nombre, dur="4"):
        cab = ' head.shape="x"' if v in XHEAD else ""
        return f'<note dur="{dur}" loc="{LOC[v]}"{cab}><verse><syl>{nombre}</syl></verse></note>'
    m1 = n("crash", "Crash") + n("hh", "Hi-hat") + n("ride", "Ride") + n("t1", "Tom 1")
    m2 = n("snare", "Caja") + n("t3", "Tom piso") + '<rest dur="2"/>'
    p2 = '<space dur="2"/>' + n("kick", "Bombo") + n("hhp", "Pie hi-hat")
    return ('<?xml version="1.0" encoding="UTF-8"?><mei xmlns="http://www.music-encoding.org/ns/mei" meiversion="5.0">'
            '<meiHead><fileDesc><titleStmt><title/></titleStmt><pubStmt/></fileDesc></meiHead><music><body><mdiv><score>'
            '<scoreDef><staffGrp><staffDef n="1" lines="5" clef.shape="perc" meter.count="4" meter.unit="4"/></staffGrp></scoreDef>'
            f'<section><measure n="1"><staff n="1"><layer n="1">{m1}</layer><layer n="2"><space dur="1"/></layer></staff></measure>'
            f'<measure n="2" right="end"><staff n="1"><layer n="1">{m2}</layer><layer n="2">{p2}</layer></staff></measure>'
            '</section></score></mdiv></body></music></mei>')
