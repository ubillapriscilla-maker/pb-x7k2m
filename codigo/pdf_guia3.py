"""Guía gratis en PDF, versión 3 (9 dic 2026): batería sin batería — manos, acentos y figuras.
Mismo estilo del canal (fondo oscuro, dorado solo para lo fuerte). Sin niveles, sin nombres de libros,
"semicorcheas" (no 16avos). Texto principal en español (México) y una línea corta en inglés en cada sección.
Uso: python3 pdf_guia3.py salida.pdf"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import mesa as M, figuras as G

W, H = 1654, 2339            # A4 a 200 ppp
F = M.F
ACC = (255, 196, 61)
BLA = (238, 242, 250)
GRI = (150, 162, 186)
GRI2 = (104, 116, 140)
PAN = (24, 29, 42)
CANAL = "youtube.com/@priscillaubillasoriano"
LISTAS = [("Ejercicios de manos sin batería", "youtube.com/playlist?list=PLT19iIAfvwvU"),
          ("Acentos en semicorcheas", "youtube.com/playlist?list=PLGGQABQ5Jiqw"),
          ("Redobles", "youtube.com/playlist?list=PLOQehglBNe00")]
LAB = [x for n in "1234" for x in (n, "e", "y", "a")]


def fondo():
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    a, b = (14, 18, 30), (8, 10, 16)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3)))
    return img


def pagina(n, titulo, en):
    img = fondo(); d = ImageDraw.Draw(img)
    d.rounded_rectangle([90, 110, 102, 200], 6, fill=ACC)
    d.text((130, 104), titulo, font=F(66), fill=BLA)
    d.text((132, 186), en, font=F(30, False), fill=GRI2)
    d.line([90, H - 130, W - 90, H - 130], fill=(40, 46, 62), width=2)
    d.text((90, H - 100), f"Priscilla Ubilla Drummer  ·  {CANAL}", font=F(26, False), fill=GRI2)
    d.text((W - 90, H - 100), str(n), font=F(28), fill=GRI, anchor="ra")
    return img, d


def parrafo(d, x, y, texto, tam=32, col=BLA, ancho=1460, neg=False, inter=1.42):
    fnt = F(tam, neg); pal = texto.split(" "); lin = ""
    for p in pal:
        prueba = (lin + " " + p).strip()
        if d.textlength(prueba, font=fnt) > ancho and lin:
            d.text((x, y), lin, font=fnt, fill=col); y += int(tam * inter); lin = p
        else: lin = prueba
    if lin: d.text((x, y), lin, font=fnt, fill=col); y += int(tam * inter)
    return y


def pad(d, cx, cy, r, mano, on=False, fuerte=False):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(66, 70, 80))
    d.ellipse([cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8], fill=(40, 42, 50))
    ri = int(r * .62); c = ACC if fuerte else ((210, 216, 230) if on else (30, 31, 36))
    d.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=c)
    d.text((cx, cy), mano, font=F(int(r * .8)), fill=(20, 22, 28) if (on or fuerte) else (120, 124, 134), anchor="mm")


def linea(d, x0, y, stick, acc, ancho=1400, escritura=True, n=None):
    """Línea de semicorcheas como en los videos: conteo, círculos (dorado = fuerte), manos y la escritura de cada tiempo."""
    n = n or len(stick); cw = ancho / n
    alto = 300 if escritura else 190
    d.rounded_rectangle([x0 - 24, y - 20, x0 + ancho + 24, y + alto], 22, fill=PAN)
    for i in range(n):
        cx = x0 + cw * i + cw / 2; lab = LAB[i % 16]
        d.text((cx, y + 18), lab, font=F(34 if lab.isdigit() else 24, lab.isdigit()), fill=BLA if lab.isdigit() else GRI2, anchor="mm")
        m, a = stick[i], acc[i]
        if i % 4 == 0 and i: d.line([x0 + cw * i, y + 2, x0 + cw * i, y + 150], fill=(56, 64, 84), width=3)
        if m == "-": d.ellipse([cx - 7, y + 76, cx + 7, y + 90], outline=GRI2, width=2)
        elif a == "1":
            d.text((cx, y + 46), ">", font=F(30), fill=ACC, anchor="mm")
            d.ellipse([cx - 20, y + 63, cx + 20, y + 103], fill=ACC)
        else: d.ellipse([cx - 11, y + 72, cx + 11, y + 94], fill=(196, 204, 222))
        if m != "-": d.text((cx, y + 136), m, font=F(36), fill=ACC if a == "1" else BLA, anchor="mm")
    if escritura:
        for bt in range(n // 4):
            s = "".join("X" if stick[bt * 4 + k] != "-" else "-" for k in range(4))
            xa = x0 + cw * bt * 4
            G.notacion(d, xa + .18 * cw, xa + 4.05 * cw, y + 262, s, escala=.36)
    return y + alto + 34


def portada():
    img = fondo(); d = ImageDraw.Draw(img)
    tag = "GUÍA GRATIS  ·  SIN BATERÍA"; w = d.textlength(tag, font=F(34))
    d.rounded_rectangle([110, 170, 110 + w + 50, 236], 33, fill=(247, 242, 232)); d.text((135, 183), tag, font=F(34), fill=(16, 18, 24))
    d.text((112, 252), "Free guide  ·  no drum kit needed", font=F(30, False), fill=GRI)
    y = 360
    for l in ("MANOS,", "ACENTOS", "Y FIGURAS"):
        d.text((105, y), l, font=F(150), fill=BLA); y += 170
    d.rounded_rectangle([110, y + 20, 330, y + 36], 8, fill=ACC)
    y = parrafo(d, 110, y + 80, "Ejercicios para practicar en tus rodillas, en la mesa o en un pad, con la escritura en semicorcheas para que aprendas a leer mientras tocas.", 40, GRI, 1400)
    d.text((110, y + 10), "Hands, accents and rhythmic figures: practice on your knees, a table or a pad.", font=F(30, False), fill=GRI2)
    pad(d, 520, 1620, 190, "L", on=True); pad(d, 1130, 1620, 190, "R", fuerte=True)
    d.text((520, 1850), "Rodilla izquierda", font=F(36), fill=BLA, anchor="mm"); d.text((520, 1898), "Left knee", font=F(28, False), fill=GRI2, anchor="mm")
    d.text((1130, 1850), "Rodilla derecha", font=F(36), fill=BLA, anchor="mm"); d.text((1130, 1898), "Right knee", font=F(28, False), fill=GRI2, anchor="mm")
    d.text((110, 2120), "Priscilla Ubilla Drummer", font=F(40), fill=BLA)
    d.text((110, 2176), CANAL, font=F(32, False), fill=ACC)
    return img


def p_como_leer(n):
    img, d = pagina(n, "Cómo leer los ejercicios", "How to read the exercises")
    y = 290
    for t in ["R = mano derecha (rodilla derecha). L = mano izquierda (rodilla izquierda).",
              "Cada tiempo se divide en 4 semicorcheas y se cuenta: 1 e y a, 2 e y a, 3 e y a, 4 e y a. Un compás tiene 16 casillas.",
              "Círculo grande dorado con el signo > = golpe fuerte (acento). Punto chico = golpe suave. Círculo vacío = silencio, no se toca.",
              "Debajo de cada tiempo está la escritura en notas: así vas aprendiendo a leer partitura sin darte cuenta."]:
        d.text((110, y + 4), "·", font=F(44), fill=ACC); y = parrafo(d, 150, y, t, 34, BLA, 1400) + 18
    y = parrafo(d, 110, y + 6, "R = right hand, L = left hand. Count 1 e & a. Gold = accent, small dot = soft.", 28, GRI2) + 30
    d.text((110, y), "Ejemplo: golpe simple con acento en el 1", font=F(38), fill=BLA); y += 76
    y = linea(d, 140, y, "RLRL" * 4, "1000" * 4)
    d.text((110, y + 10), "4 semicorcheas = 1 tiempo", font=F(40), fill=ACC)
    d.text((110, y + 66), "4 sixteenth notes = 1 beat", font=F(28, False), fill=GRI2)
    y += 150
    d.text((110, y), "Cómo practicar", font=F(44), fill=BLA); y += 74
    for i, t in enumerate(["Practica con los videos del canal: el clic ya viene en el tempo justo, no necesitas metrónomo.",
                           "Cuenta en voz alta: 1 e y a, 2 e y a...",
                           "Meta: 3 vueltas seguidas sin equivocarte. Después sigue con la rutina guiada del canal, que sube el tempo de a poco por ti.",
                           "Toca suave lo suave y fuerte lo fuerte: la diferencia es lo que entrena tus manos.",
                           "Si te equivocas, no te apures: vuelve a la parte lenta del video. Lento y limpio siempre gana a rápido y sucio."], 1):
        d.text((110, y), f"{i}.", font=F(34), fill=ACC); y = parrafo(d, 165, y, t, 34, BLA, 1380) + 14
    return img


def p_rudimentos(n):
    img, d = pagina(n, "Lo básico: golpes y paradiddles", "The basics: single strokes, double strokes and paradiddles")
    y = 280
    for nom, en, st, ac, tip in [
        ("Golpe simple", "Single strokes", "RLRL" * 4, "0" * 16, "Una mano y otra, todos los golpes iguales. Escucha que suenen parejos."),
        ("Golpe doble", "Double strokes", "RRLL" * 4, "0" * 16, "Dos golpes con cada mano. El segundo golpe debe sonar igual de fuerte que el primero."),
        ("Paradiddle", "Paradiddle", "RLRRLRLL" * 2, "10001000" * 2, "Un golpe simple y uno doble. El fuerte va en la primera nota de cada grupo."),
        ("Paradiddle invertido", "Inverted paradiddle", "RLLRLRRL" * 2, "10001000" * 2, "El doble queda al medio: te obliga a cambiar de mano a tiempo.")]:
        d.text((110, y), nom, font=F(44), fill=BLA); d.text((110 + d.textlength(nom, font=F(44)) + 24, y + 14), en, font=F(28, False), fill=GRI2)
        y = parrafo(d, 110, y + 62, tip, 30, GRI) + 36
        y = linea(d, 140, y, st, ac) + 16
    return img


def _acc(pos):
    return "".join("1" if k in pos else "0" for k in range(4))


def p_acentos(n, grupos, titulo, en, intro):
    img, d = pagina(n, titulo, en)
    y = parrafo(d, 110, 280, intro, 32, GRI) + 20
    for nom, pos in grupos:
        a = _acc(pos)
        der = "".join("R" if c == "1" else "L" for c in a)
        d.text((110, y), nom, font=F(40), fill=BLA); y += 64
        x0 = 140; cw = 640 / 4
        for k, (st, lab) in enumerate((("RLRL", "Manos alternadas"), (der, "La derecha acentúa"))):
            xb = x0 + k * 760
            d.rounded_rectangle([xb - 20, y - 14, xb + 680, y + 170], 18, fill=PAN)
            d.text((xb, y - 4), lab, font=F(26), fill=GRI)
            for i in range(4):
                cx = xb + 20 + cw * i + cw / 2 - 20; l = LAB[i]
                d.text((cx, y + 48), l, font=F(30 if i == 0 else 24, i == 0), fill=BLA if i == 0 else GRI2, anchor="mm")
                if a[i] == "1": d.ellipse([cx - 19, y + 72, cx + 19, y + 110], fill=ACC)
                else: d.ellipse([cx - 10, y + 81, cx + 10, y + 101], fill=(196, 204, 222))
                d.text((cx, y + 140), st[i], font=F(32), fill=ACC if a[i] == "1" else BLA, anchor="mm")
        y += 212
    if len(grupos) == 4 and len(grupos[0][1]) == 1:
        y += 10
        d.text((110, y), "Así se ve un compás completo: acento en la e, manos alternadas", font=F(36), fill=BLA)
        linea(d, 140, y + 80, "RLRL" * 4, "0100" * 4)
    return img


def p_izquierda(n):
    img, d = pagina(n, "Para la mano izquierda", "For your weak hand (left)")
    y = parrafo(d, 110, 280, "Casi todos tenemos una mano más débil. Estos ejercicios ponen a la izquierda a empezar y a marcar los acentos. Tócalos más lento que los de la derecha y no te frustres: la izquierda mejora rápido si la practicas todos los días.", 32, GRI) + 30
    for nom, st, ac in [("Acento en el 1, empezando con la izquierda", "LRLR" * 4, "1000" * 4),
                        ("Acento en la y, empezando con la izquierda", "LRLR" * 4, "0010" * 4),
                        ("La izquierda acentúa en el 1", "LRRR" * 4, "1000" * 4),
                        ("La izquierda acentúa en la e", "RLRR" * 4, "0100" * 4)]:
        d.text((110, y), nom, font=F(40), fill=BLA); y = linea(d, 140, y + 86, st, ac) + 20
    return img


def p_figuras(n):
    img, d = pagina(n, "Las 6 figuras de un tiempo", "The 6 one-beat rhythmic figures")
    y = parrafo(d, 110, 280, "Si a un tiempo de 4 semicorcheas le quitas algunas notas, nacen las figuras. Abajo de cada una ves dónde cae en la tablatura (1 e y a) y una palabra para contarla.", 32, GRI) + 20
    orden = ["cuartina", "galopa", "galopa_inversa", "saltillo", "saltillo_inverso", "sincopa"]
    EN = {"cuartina": "four sixteenths", "galopa": "gallop", "galopa_inversa": "reverse gallop",
          "saltillo": "dotted rhythm", "saltillo_inverso": "reverse dotted", "sincopa": "syncopation"}
    for k, f in enumerate(orden):
        s, nom, pal, esc = G.FIG[f]
        cx0 = 110 + (k % 2) * 740; cy0 = y + (k // 2) * 590
        d.rounded_rectangle([cx0, cy0, cx0 + 700, cy0 + 550], 24, fill=PAN)
        d.text((cx0 + 34, cy0 + 26), nom, font=F(46), fill=BLA)
        d.text((cx0 + 36, cy0 + 86), f"{esc}  ·  {EN[f]}", font=F(24, False), fill=GRI2)
        G.notacion(d, cx0 + 190, cx0 + 560, cy0 + 330, s, escala=.6)
        for i in range(4):
            bx = cx0 + 110 + i * 125
            d.rounded_rectangle([bx, cy0 + 380, bx + 105, cy0 + 470], 14, fill=ACC if s[i] == "X" else (40, 46, 62))
            d.text((bx + 52, cy0 + 425), LAB[i], font=F(40), fill=(20, 22, 28) if s[i] == "X" else GRI2, anchor="mm")
        if pal: d.text((cx0 + 350, cy0 + 510), " - ".join(pal), font=F(34), fill=ACC, anchor="mm")
    return img


def p_redobles(n):
    img, d = pagina(n, "Redobles con figuras", "Drum fills built with the figures")
    y = parrafo(d, 110, 280, "Con batería: toca un ritmo (por ejemplo rock básico) en los tiempos 1 y 2, y el redoble en los tiempos 3 y 4. Al volver al 1, golpea el crash. Sin batería: toca la línea de la caja en la rodilla izquierda y los toms en la derecha, solo para aprender las manos.", 30, GRI) + 16
    filas = [("snare", "Caja"), ("t1", "Tom 1"), ("t2", "Tom 2"), ("t3", "Tom de piso")]
    lab8 = ["3", "e", "y", "a", "4", "e", "y", "a"]
    for k, f in enumerate(["galopa", "cuartina", "galopa_inversa", "saltillo", "saltillo_inverso", "sincopa"]):
        hits, stick, sub = G.REDOBLE[f]; nom = G.FIG[f][1]
        cx0 = 110 + (k % 2) * 740; cy0 = y + (k // 2) * 600
        d.rounded_rectangle([cx0, cy0, cx0 + 700, cy0 + 560], 24, fill=PAN)
        d.text((cx0 + 30, cy0 + 22), f"Redoble con {nom.lower()}", font=F(36), fill=BLA)
        d.text((cx0 + 32, cy0 + 72), sub, font=F(24, False), fill=GRI2)
        gx = cx0 + 200; cw = 58
        for i, l in enumerate(lab8):
            d.text((gx + cw * i + cw / 2, cy0 + 130), l, font=F(30 if l.isdigit() else 22, l.isdigit()), fill=BLA if l.isdigit() else GRI2, anchor="mm")
        usadas = [(c, e) for c, e in filas if c in hits]
        for r, (c, e) in enumerate(usadas):
            yy = cy0 + 190 + r * 80
            d.text((cx0 + 30, yy), e, font=F(28), fill=GRI, anchor="lm")
            d.line([gx, yy, gx + cw * 8, yy], fill=(52, 60, 80), width=2)
            for i, ch in enumerate(hits[c]):
                if ch == "x": d.ellipse([gx + cw * i + cw / 2 - 18, yy - 18, gx + cw * i + cw / 2 + 18, yy + 18], fill=BLA)
        ym = cy0 + 190 + len(usadas) * 80 + 20
        d.text((cx0 + 30, ym), "Manos", font=F(28), fill=GRI, anchor="lm")
        for i, m in enumerate(stick):
            if m != "-": d.text((gx + cw * i + cw / 2, ym), m, font=F(34), fill=ACC, anchor="mm")
        d.line([gx + cw * 4, cy0 + 110, gx + cw * 4, ym + 20], fill=(70, 80, 104), width=3)
    return img


def p_rutina(n):
    img, d = pagina(n, "Rutina diaria y plan de 4 semanas", "10-minute daily routine and 4-week plan")
    y = 290
    filas = [("Golpe simple", "60 → 70 → 80 BPM", "2 min y medio"), ("Golpe doble", "60 → 70 → 80 BPM", "2 min y medio"),
             ("Acento en el 1, manos alternadas", "60 → 70 → 80 BPM", "2 min y medio"), ("Acento en el 1, empezando con la izquierda", "60 → 70 BPM", "casi 2 min")]
    d.rounded_rectangle([110, y, W - 110, y + 120 + len(filas) * 96], 24, fill=PAN)
    d.text((150, y + 30), "Ejercicio", font=F(28), fill=GRI); d.text((960, y + 30), "Tempo", font=F(28), fill=GRI); d.text((1290, y + 30), "Tiempo", font=F(28), fill=GRI)
    for i, (a, b, c) in enumerate(filas):
        yy = y + 100 + i * 96
        d.text((150, yy), a, font=F(32 if len(a) < 34 else 26), fill=BLA); d.text((960, yy), b, font=F(30), fill=ACC); d.text((1290, yy), c, font=F(30, False), fill=BLA)
    y += 160 + len(filas) * 96
    y = parrafo(d, 110, y, "Esta rutina está en video en el canal, con conteo y escritura en pantalla, para que la sigas de principio a fin: busca \"Rutina diaria de manos sin batería\".", 30, GRI) + 40
    d.text((110, y), "Plan de 4 semanas (15 a 20 minutos al día)", font=F(44), fill=BLA); y += 80
    for sem, t in [("Semana 1", "Golpe simple y golpe doble a 60 BPM. Todo parejo, sin apurarte."),
                   ("Semana 2", "Paradiddle y acentos en una sola posición (en el 1, en la e, en la y, en la a)."),
                   ("Semana 3", "Acentos en dos y tres posiciones, y los ejercicios de la mano izquierda."),
                   ("Semana 4", "Las 6 figuras: primero la cuartina y la galopa. Con batería, súmale los redobles.")]:
        d.text((110, y), sem, font=F(34), fill=ACC); y = parrafo(d, 330, y, t, 32, BLA, 1210) + 18
    y += 30
    d.text((110, y), "Más ejercicios en el canal", font=F(44), fill=BLA); y += 76
    for nom, url in LISTAS:
        d.text((110, y), nom, font=F(32), fill=BLA); d.text((110, y + 44), url, font=F(28, False), fill=ACC); y += 108
    d.text((110, y + 10), "Guía gratuita. Puedes compartirla, pero no venderla.", font=F(26, False), fill=GRI2)
    return img


def construir(out):
    paginas = [portada(), p_como_leer(2), p_rudimentos(3),
               p_acentos(4, [("Acento en el 1", [0]), ("Acento en la e", [1]), ("Acento en la y", [2]), ("Acento en la a", [3])],
                         "Acentos en un lugar", "One accent per beat",
                         "En cada tiempo hay un solo golpe fuerte. Cambia el lugar y el ejercicio se siente distinto. Tócalo de dos formas: con manos alternadas y con la derecha marcando los fuertes."),
               p_acentos(5, [("Acentos en el 1 y la e", [0, 1]), ("Acentos en el 1 y la y", [0, 2]), ("Acentos en el 1 y la a", [0, 3]),
                             ("Acentos en la e y la y", [1, 2]), ("Acentos en la e y la a", [1, 3]), ("Acentos en la y y la a", [2, 3])],
                         "Dos acentos por tiempo", "Two accents per beat",
                         "Cuando ya te salen los de un acento, junta dos. Repite cada tiempo 4 veces para armar un compás."),
               p_acentos(6, [("Acentos en el 1, la e y la y", [0, 1, 2]), ("Acentos en el 1, la e y la a", [0, 1, 3]),
                             ("Acentos en el 1, la y y la a", [0, 2, 3]), ("Acentos en la e, la y y la a", [1, 2, 3])],
                         "Tres acentos por tiempo", "Three accents per beat",
                         "Aquí lo difícil es la nota suave: hay una sola por tiempo y tiene que sonar bajito aunque esté rodeada de golpes fuertes."),
               p_izquierda(7), p_figuras(8), p_redobles(9), p_rutina(10)]
    paginas[0].save(out, save_all=True, append_images=paginas[1:], resolution=200, quality=90)
    return out


if __name__ == "__main__":
    print(construir(sys.argv[1] if len(sys.argv) > 1 else "/tmp/guia3.pdf"))
