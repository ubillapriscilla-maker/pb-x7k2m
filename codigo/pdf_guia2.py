"""Guia gratis v2: 20 ritmos + redobles con rudimentos + ejercicios de acentos en los toms + plan de practica.
Uso: python3 pdf_guia2.py salida.pdf"""
import sys, os
sys.argv = sys.argv[:2] if len(sys.argv) > 1 else sys.argv[:1]
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pdf_tablaturas as P
import drumlib as D
import serie_c as C
import serie_d as S

W, H, M, F = P.W, P.H, P.M, P.F
PAN, GRID, MUTD, TXTD = (24, 28, 38), (48, 54, 68), (122, 134, 160), (240, 244, 251)
VIVO = dict(zip(D.ORDER, [(255, 196, 61), (255, 166, 77), (255, 214, 10), (176, 232, 84), (86, 204, 242),
                          (52, 224, 161), (176, 140, 255), (122, 162, 255), (255, 92, 135), (122, 162, 255)]))
AZUL = (52, 84, 200)
P.ACC = AZUL


def tab_n(d, x0, y0, w, hits, n=16, etiq=None, manos=None, gains=None, rh=56):
    """Tablatura oscura de n pasos. manos: letras R/L, una por nota en orden de aparicion (se dibujan bajo la nota). gains: por nota."""
    etiq = etiq or P.LAB[:n]
    voces = [v for v in D.ORDER if v in hits and 'x' in hits[v]]
    lw = 190; gx0, gx1 = x0 + lw, x0 + w; cell = (gx1 - gx0) / n
    alto = rh * len(voces) + 74
    d.rounded_rectangle([x0 - 14, y0, gx1 + 14, y0 + alto], 18, fill=PAN)
    ty = y0 + 56
    for s in range(n):
        cx = gx0 + cell * s + cell / 2; big = s % 4 == 0
        f = F(26 if big else 21)
        tw = d.textlength(etiq[s], font=f)
        d.text((cx - tw / 2, y0 + 12 + (0 if big else 4)), etiq[s], font=f, fill=TXTD if big else MUTD)
    for b in range(0, n + 1, 4):
        xb = gx0 + cell * b; d.line([xb, ty - 4, xb, ty + rh * len(voces)], fill=(96, 108, 134) if b else GRID, width=3)
    for r, v in enumerate(voces):
        yy = ty + r * rh + rh / 2
        d.text((x0 + 8, yy - 15), P.NOM[v], font=F(26), fill=VIVO[v])
        d.line([gx0, yy, gx1, yy], fill=GRID, width=2)
    orden = sorted([(s, v) for v in voces for s in range(n) if hits[v][s] == 'x'])
    k = 0
    for s, v in orden:
        yy = ty + voces.index(v) * rh + rh / 2; cx = gx0 + cell * s + cell / 2
        rad = 13 if v in ('hat', 'ride', 'ohat') else 18
        g = gains[k] if gains else 1.0
        if g < 0.45: rad = int(rad * 0.62)
        d.ellipse([cx - rad, yy - rad, cx + rad, yy + rad], fill=VIVO[v])
        if manos:
            m = manos[k]; tw = d.textlength(m, font=F(23))
            d.text((cx - tw / 2, ty + rh * len(voces) - 2 + 0), m, font=F(23), fill=TXTD) if False else None
        k += 1
    if manos:
        # fila de manos debajo de la tablatura, alineada con cada nota
        yb = ty + rh * len(voces) + 6
        d.rounded_rectangle([x0 - 14, y0 + alto - 4, gx1 + 14, y0 + alto + 44], 14, fill=PAN)
        d.text((x0 + 8, yb + 2), "Manos", font=F(24), fill=MUTD)
        for k, (s, v) in enumerate(orden):
            cx = gx0 + cell * s + cell / 2; m = manos[k]; tw = d.textlength(m, font=F(30))
            d.text((cx - tw / 2, yb - 2), m, font=F(30), fill=(255, 255, 255) if m == "R" else (255, 196, 61))
        alto += 48
    return y0 + alto + 14


def tab_dark(d, x0, y0, w, hits):
    return tab_n(d, x0, y0, w, hits, 16)


P.tab = tab_dark


def fondo(): return P.fondo()


def titulo(d, t, sub=None, y=120):
    d.text((M, y), t, font=F(56), fill=P.TXT)
    if sub: d.text((M, y + 82), sub, font=F(28, False), fill=P.MUT)


def envolver(d, t, f, ancho):
    out, cur = [], ""
    for w in t.split():
        c = (cur + " " + w).strip()
        if d.textlength(c, font=f) <= ancho: cur = c
        else: out.append(cur); cur = w
    return out + [cur]


def texto(d, x, y, t, tam=26, fill=None, ancho=None, paso=None):
    ft = F(tam, False); ancho = ancho or (W - M - x)
    for l in envolver(d, t, ft, ancho):
        d.text((x, y), l, font=ft, fill=fill or P.TXT); y += paso or int(tam * 1.5)
    return y


def parrafo(d, y, lineas, f=28, paso=46, x=M, bullet=True):
    for t in lineas:
        y = texto(d, x, y, ("- " if bullet else "") + t, f, P.TXT, W - M - x, paso)
    return y


def portada(n):
    im, d = fondo()
    d.text((M, 240), "BATERÍA DESDE CERO", font=F(44), fill=AZUL)
    d.text((M, 310), "Ritmos, redobles", font=F(92), fill=P.TXT)
    d.text((M, 415), "y acentos", font=F(92), fill=P.TXT)
    d.text((M, 570), "20 ritmos con tablatura, redobles con rudimentos y ejercicios", font=F(30, False), fill=P.MUT)
    d.text((M, 612), "de acentos en los toms, con las manos (R y L) marcadas.", font=F(30, False), fill=P.MUT)
    d.rounded_rectangle([M, 700, W - M, 1010], 24, fill=PAN)
    y = 735
    for t, b in [("Cómo usar esta guía", True), ("1. Lee la página Cómo leer la tablatura.", False),
                 ("2. Toca cada ritmo lento, con metrónomo, hasta que salga limpio.", False),
                 ("3. Sube 5 BPM y repite.", False), ("4. Cuando domines los ritmos, suma los redobles y los acentos.", False),
                 ("5. Practica con los videos del canal: tienen la misma tablatura.", False)]:
        d.text((M + 36, y), t, font=F(30, b), fill=TXTD if not b else (255, 214, 10)); y += 54
    d.text((M, 1300), "Priscilla Ubilla Drummer", font=F(40), fill=P.TXT)
    d.text((M, 1360), P.CANAL, font=F(32, False), fill=AZUL)
    d.text((M, 1440), "Guía gratuita. Puedes compartirla, pero no venderla.", font=F(24, False), fill=P.MUT)
    P.pie(d, n); return im


def mezcla(estilo, clave):
    """Compas de 16 pasos: ritmo base hasta el inicio del redoble + notas del redoble. Devuelve hits, manos, gains."""
    base = D.ESTILOS[estilo]['hits']; rl = D.RELLENOS[clave]; ini = rl['inicio']
    hits = {v: (p[:ini] + '-' * (16 - ini)) for v, p in base.items() if 'x' in p[:ini]}
    for v, p in rl['hits'].items():
        h = hits.get(v, '-' * 16)
        h = h[:ini] + p + '-' * (16 - ini - len(p)) if v not in hits else ''.join('x' if (i >= ini and i < ini + len(p) and p[i - ini] == 'x') or h[i] == 'x' else '-' for i in range(16))
        hits[v] = h
    # los pasos del redoble reemplazan al ritmo desde 'inicio': quitar el groove en esa zona
    for v, p in base.items():
        if v in hits and v not in rl['hits']:
            hits[v] = hits[v][:ini] + '-' * (16 - ini)
    orden = sorted([(s, v) for v in hits for s in range(16) if hits[v][s] == 'x'])
    notas_fill = [(s, v) for s, v in orden if s >= ini]
    manos_f = list(rl['stick'])
    manos = []
    for s, v in orden:
        manos.append(manos_f[[x for x in notas_fill].index((s, v))] if (s, v) in notas_fill and notas_fill.index((s, v)) < len(manos_f) else "")
    gains = [(rl['gains'][notas_fill.index((s, v))] if (s >= ini and rl.get('gains')) else 1.0) for s, v in orden]
    return hits, manos, gains


def pag_redobles_intro(n):
    im, d = fondo(); titulo(d, "Redobles con rudimentos", "Un redoble es un pequeño puente que une dos compases.")
    y = parrafo(d, 300, ["Un rudimento es un patrón de manos (como el paradiddle o el golpe doble). Con él armas redobles.",
                         "En los videos el redoble entra al final de cada 2 compases: en los tiempos 3 y 4.",
                         "Después del redoble vuelve el ritmo, siempre con un crash en el tiempo 1.",
                         "R es mano derecha y L es mano izquierda. Respeta las manos: es la parte que da fluidez.",
                         "Primero toca solo el redoble, luego el compás completo, y al final dos compases seguidos."])
    d.text((M, y + 30), "Cómo se ve un compás con redoble", font=F(36), fill=AZUL)
    h, m_, g = mezcla("rock_basico", "doble_2")
    y = tab_n(d, M, y + 90, W - 2 * M, h, 16, manos=m_, gains=g)
    y = texto(d, M, y + 20, "Rock básico a 70 BPM: el ritmo llega hasta el tiempo 2 y los tiempos 3 y 4 son el redoble.", 26, P.MUT)
    d.text((M, y + 40), "Cómo practicarlo", font=F(36), fill=AZUL)
    parrafo(d, y + 100, ["Semana 1: solo el redoble, 60 BPM, con metrónomo.", "Semana 2: redoble + ritmo, un compás cada vez.",
                         "Semana 3: dos compases seguidos y el crash. Sube 5 BPM cuando salga limpio.",
                         "Cuenta en voz alta: 1 e y a 2 e y a 3 e y a 4 e y a."])
    P.pie(d, n); return im


FILLS = [
    ("doble_2", "rock_basico", 70, "Golpe doble (RRLL)", "Dos golpes con cada mano. Deja rebotar la baqueta, sin apretar.", "Nivel básico"),
    ("paradiddle", "pop_4_al_piso", 90, "Paradiddle (RLRR LRLL)", "El rudimento más usado. El acento natural cae en la primera nota de cada grupo.", "Nivel intermedio"),
    ("paradiddle_inv", "hat_negras", 70, "Paradiddle invertido (RLLR LRRL)", "Mismo paradiddle, pero con el doble al medio. Te obliga a cambiar de mano a tiempo.", "Nivel intermedio"),
    ("doble_toms", "disco", 110, "Golpe doble bajando por los toms", "Cuatro notas en el tom 1 y cuatro en el tom 2. La derecha nunca cruza sobre la izquierda.", "Nivel avanzado"),
    ("doble_1", "ride_rock", 70, "Golpe doble corto (un tiempo)", "Solo el tiempo 4. Ideal para empezar con redobles cortos y limpios.", "Nivel básico"),
]


def pag_fills(i0, n):
    im, d = fondo(); y = 100
    for clave, estilo, bpm, nombre, consejo, niv in FILLS[i0:i0 + 3]:
        d.text((M, y), nombre, font=F(40), fill=P.TXT)
        d.text((M, y + 56), f"{niv}  ·  sobre {D.ESTILOS[estilo]['nombre'].lower()}  ·  empieza a {bpm} BPM", font=F(26, False), fill=P.MUT)
        h, m_, g = mezcla(estilo, clave)
        y = tab_n(d, M, y + 104, W - 2 * M, h, 16, manos=m_, gains=g, rh=44)
        y = texto(d, M, y, consejo, 26, P.TXT) + 50
    P.pie(d, n); return im


def mini(d, x, y, letra, mask, w=250):
    d.rounded_rectangle([x, y, x + w, y + 112], 16, fill=PAN)
    d.text((x + 16, y + 10), letra, font=F(36), fill=(255, 214, 10))
    for i, c in enumerate(mask):
        cx = x + 96 + i * 38; cy = y + 60
        if c == "1": d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=(86, 204, 242))
        else: d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(96, 108, 134))


def pag_letras(n):
    im, d = fondo(); titulo(d, "Ejercicios de acentos", "Cada letra es un grupo de 4 semicorcheas con acentos.")
    y = parrafo(d, 290, ["Un círculo grande es un acento (golpe fuerte). Un punto chico es una nota suave.",
                         "Cada grupo de 4 notas es un tiempo. Con dos letras armas dos tiempos: 8 notas."])
    k = 0
    for r in range(4):
        for c in range(4):
            l = "ABCDEFGHIJKLMNOP"[k]; mini(d, M + c * 265, y + 20 + r * 128, l, S.LETRAS[l]); k += 1
    y = y + 20 + 4 * 128 + 30
    d.text((M, y), "Las 4 digitaciones", font=F(36), fill=AZUL)
    parrafo(d, y + 60, ["Alternadas: RLRL RLRL. Siempre empiezas con la derecha.",
                        "Derecha guía: los acentos con R y las notas suaves con L.",
                        "Alternadas empezando con la izquierda: LRLR LRLR.",
                        "Izquierda guía: los acentos con L y las notas suaves con R."], f=27, paso=44)
    P.pie(d, n); return im


EJ = [("A", "I", "der", "bajando", 70), ("A", "C", "alt", "piso", 70), ("E", "J", "der", "subiendo", 75), ("B", "G", "alt", "tom1", 70),
      ("H", "D", "der", "bajando", 75), ("C", "F", "alt", "tom2", 70), ("I", "K", "der", "subiendo", 80), ("J", "E", "alt", "piso", 75)]


def pag_ej(i0, n):
    im, d = fondo(); y = 100
    titulo(d, "Acentos en los toms" if i0 == 0 else "Acentos en los toms (2)", None, y=90); y = 190
    for l1, l2, modo, orden, bpm in EJ[i0:i0 + 4]:
        r = S.armar(l1, l2, modo, orden)
        if r is None:
            continue
        d.text((M, y), f"Acentos {l1} + {l2}", font=F(34), fill=P.TXT)
        d.text((M + 330, y + 6), f"{S.NOM_MODO[modo]}", font=F(22, False), fill=P.MUT)
        d.text((M, y + 48), f"Los acentos {S.ORDEN_TXT[orden]}  ·  empieza a {bpm} BPM", font=F(24, False), fill=P.MUT)
        y = tab_n(d, M, y + 90, W - 2 * M, r['hits'], 8, etiq=["3", "e", "y", "a", "4", "e", "y", "a"], manos=list(r['mano']), gains=r['gains'], rh=42) + 20
    texto(d, M, H - 200, "Toca estos 2 tiempos como redoble del final de cada 2 compases, sobre cualquier ritmo de esta guía.", 24, P.MUT)
    P.pie(d, n); return im


def pag_plan(n):
    im, d = fondo(); titulo(d, "Plan de práctica de 4 semanas", "20 minutos al día. Siempre con metrónomo.")
    y = 300
    for t, ls in [("Semana 1: ritmos base", ["Rock básico, hi-hat en negras y bombo y caja, a 60 BPM.", "Cuenta en voz alta. Un compás limpio, 4 veces seguidas."]),
                  ("Semana 2: coordinación", ["Pop con bombo en negras, ride y rock con bombo extra.", "Sube 5 BPM solo cuando salgan 4 repeticiones sin error."]),
                  ("Semana 3: redobles", ["Golpe doble y paradiddle en la caja, primero solos.", "Luego como redoble al final de cada 2 compases."]),
                  ("Semana 4: acentos en los toms", ["Elige 3 ejercicios de acentos. Respeta R y L, sin cruzar las manos.", "Grábate con el celular y revisa que el pulso no se mueva."])]:
        d.text((M, y), t, font=F(36), fill=AZUL); y = parrafo(d, y + 56, ls, f=27, paso=44) + 36
    y = texto(d, M, y + 10, "Cada semana tiene videos nuevos en el canal con la misma tablatura de esta guía.", 26, P.TXT)
    d.text((M, y + 20), P.CANAL, font=F(30), fill=AZUL)
    P.pie(d, n); return im


def paginas():
    pags = P.paginas()           # portada y como_leer antiguas + 10 paginas de ritmos
    pags[0] = portada(1)
    pags.append(pag_redobles_intro(len(pags) + 1))
    pags.append(pag_fills(0, len(pags) + 1))
    pags.append(pag_fills(3, len(pags) + 1))
    pags.append(pag_letras(len(pags) + 1))
    pags.append(pag_ej(0, len(pags) + 1))
    pags.append(pag_ej(4, len(pags) + 1))
    pags.append(pag_plan(len(pags) + 1))
    return pags


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "guia2.pdf"
    p = paginas(); p[0].save(out, save_all=True, append_images=p[1:], resolution=150)
    print(out, len(p), "paginas")
