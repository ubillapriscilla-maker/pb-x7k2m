"""Guía personal de estudio de JAZZ en batería (14 dic 2026) para Priscilla. Imprimible (fondo claro).
Las tablaturas de la unidad 1 salen de jazz_patrones.py, igual que el video.
Uso: python3 jazz_pdf.py salida.pdf [capitulos.json]"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                Flowable, PageBreak, KeepTogether)
import jazz_unidades as JU
import jazz_patrones as J
import jazz_u2 as J2
import jazz_u3 as J3
import jazz_notacion as N
import io
from reportlab.lib.utils import ImageReader

pdfmetrics.registerFont(TTFont("DV", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
from reportlab.lib.fonts import addMapping
addMapping("DV", 0, 0, "DV"); addMapping("DV", 1, 0, "DVB"); addMapping("DV", 0, 1, "DV"); addMapping("DV", 1, 1, "DVB")

INK = colors.HexColor("#161A22"); ORO = colors.HexColor("#C98A0E"); ORO_BG = colors.HexColor("#FFF5DC")
MUT = colors.HexColor("#5B6474"); GRID = colors.HexColor("#D3D9E3"); GRID2 = colors.HexColor("#8A94A6")
PANEL = colors.HexColor("#F4F6F9")

S = dict(
    h1=ParagraphStyle("h1", fontName="DVB", fontSize=25, leading=30, textColor=INK, spaceAfter=4),
    h2=ParagraphStyle("h2", fontName="DVB", fontSize=16, leading=20, textColor=INK, spaceBefore=10, spaceAfter=5),
    h3=ParagraphStyle("h3", fontName="DVB", fontSize=12, leading=15, textColor=INK, spaceBefore=6, spaceAfter=3),
    p=ParagraphStyle("p", fontName="DV", fontSize=10, leading=14.2, textColor=INK, spaceAfter=4),
    sm=ParagraphStyle("sm", fontName="DV", fontSize=8.6, leading=11.6, textColor=MUT, spaceAfter=3),
    sub=ParagraphStyle("sub", fontName="DV", fontSize=12, leading=16, textColor=MUT, spaceAfter=8),
    li=ParagraphStyle("li", fontName="DV", fontSize=10, leading=14, textColor=INK, leftIndent=14, bulletIndent=3, spaceAfter=3),
    cel=ParagraphStyle("cel", fontName="DV", fontSize=8.4, leading=10.8, textColor=INK),
    celb=ParagraphStyle("celb", fontName="DVB", fontSize=8.6, leading=11, textColor=INK),
)
P = lambda t, s="p": Paragraph(t, S[s])


def li(items):
    return [Paragraph(t, S["li"], bulletText="•") for t in items]


def num(items):
    return [Paragraph(t, S["li"], bulletText=f"{i + 1}.") for i, t in enumerate(items)]


class Caja(Flowable):
    """Recuadro con borde dorado a la izquierda y texto adentro."""
    def __init__(self, flowables, ancho, fondo=ORO_BG):
        super().__init__(); self.f = flowables; self.ancho = ancho; self.fondo = fondo

    def wrap(self, aw, ah):
        self.h = sum(f.wrap(self.ancho - 26, ah)[1] + f.getSpaceAfter() for f in self.f) + 16
        return self.ancho, self.h

    def draw(self):
        c = self.canv
        c.setFillColor(self.fondo); c.roundRect(0, 0, self.ancho, self.h, 6, stroke=0, fill=1)
        c.setFillColor(ORO); c.rect(0, 0, 4, self.h, stroke=0, fill=1)
        y = self.h - 8
        for f in self.f:
            w, h = f.wrap(self.ancho - 26, 10000); y -= h; f.drawOn(c, 16, y); y -= f.getSpaceAfter()


CFG1 = dict(lab=J.LAB12, voces=J.VOCES, nombre=J.NOMBRE, G=3)
CFG2 = dict(lab=J2.LAB, voces=J2.VOCES, nombre=J2.NOMBRE, G=2)
CFG3 = dict(lab=J3.LAB, voces=J3.VOCES, nombre=J3.NOMBRE, G=3)


def _n(e):
    return (e[0], e[1], e[2], e[3], e[4] if len(e) > 4 else {})


class Partitura(Flowable):
    """Figuras rítmicas (Verovio) de los mismos compases que la tablatura de abajo."""
    def __init__(self, compases, cfg, ancho=170 * mm, alto_max=78, metro=True, mei=None):
        super().__init__()
        svg = N.svg(compases, cfg["G"], metro=metro, compas=cfg.get("compas", "4/4")) if mei is None else N.svg_mei(mei)
        m = re.search(r'width="([\d.]+)px" height="([\d.]+)px"', svg)
        w0, h0 = float(m.group(1)), float(m.group(2))
        z = min(ancho / w0, alto_max / h0, 2.2)
        self.w, self.h = w0 * z, h0 * z
        self.img = N.png(svg, self.w * 4, fondo=(255, 255, 255))
        self.ancho = ancho

    def wrap(self, aw, ah):
        return self.ancho, self.h + 2

    def draw(self):
        self.canv.drawImage(ImageReader(self.img), (self.ancho - self.w) / 2, 0, self.w, self.h)


class Tab(Flowable):
    """Tablatura: compases de 4*G pasos, filas por instrumento y fila de manos."""
    def __init__(self, compases, titulo=None, ancho=170 * mm, nota=None, numeros=None, cfg=None):
        super().__init__()
        self.cfg = cfg or CFG1
        self.cs = [[_n(e) for e in c] for c in compases]; self.titulo = titulo; self.ancho = ancho; self.nota = nota
        self.numeros = numeros or [None] * len(compases)
        todas = {e[1] for c in self.cs for e in c}
        self.voces = [v for v in self.cfg["voces"] if v in todas]
        self.manos = any(e[3] for c in self.cs for e in c)
        self.rh = 13.5
        self.nr = len(self.voces) + (1 if self.manos else 0)

    def wrap(self, aw, ah):
        self.extra = 10 if any(self.numeros) else 0
        self.h = (16 if self.titulo else 0) + self.extra + 16 + self.nr * self.rh + 6 + (12 if self.nota else 0)
        return self.ancho, self.h

    def draw(self):
        c = self.canv; lab = 66; n = len(self.cs); G = self.cfg["G"]; S = 4 * G
        gx0 = lab; gw = (self.ancho - lab) / n; tc = gw / S
        top = self.h
        if self.titulo:
            c.setFont("DVB", 10); c.setFillColor(INK); c.drawString(0, top - 11, self.titulo); top -= 16
        top -= self.extra
        yl = top - 11
        for b in range(n):
            x0 = gx0 + b * gw
            if self.numeros[b]:
                c.setFont("DVB", 7.5); c.setFillColor(ORO); c.drawString(x0 + 2, yl + 11, self.numeros[b])
            for s in range(S):
                big = s % G == 0
                c.setFont("DVB" if big else "DV", 9 if big else 7.5); c.setFillColor(INK if big else MUT)
                c.drawCentredString(x0 + tc * s + tc / 2, yl, self.cfg["lab"][s])
        y0 = top - 16; fi = len(self.voces)
        c.setStrokeColor(GRID); c.setLineWidth(0.6)
        for r, v in enumerate(self.voces):
            y = y0 - r * self.rh - self.rh / 2
            c.setFont("DV", 8); c.setFillColor(MUT); c.drawString(0, y - 3, self.cfg["nombre"][v])
            c.line(gx0, y, gx0 + n * gw, y)
        if self.manos:
            y = y0 - fi * self.rh - self.rh / 2
            c.setFont("DV", 8); c.setFillColor(MUT); c.drawString(0, y - 3, "Manos")
        ybot = y0 - fi * self.rh
        for b in range(n):
            x0 = gx0 + b * gw
            for s in range(S + 1):
                x = x0 + tc * s
                if s % G == 0:
                    c.setStrokeColor(GRID2); c.setLineWidth(1.1 if s in (0, S) else 0.6)
                else:
                    c.setStrokeColor(GRID); c.setLineWidth(0.4)
                c.line(x, y0, x, ybot)
            for (st, v, g, mano, x) in self.cs[b]:
                y = y0 - self.voces.index(v) * self.rh - self.rh / 2; cx = x0 + tc * st + tc / 2
                r = 2.4 if g <= 0.4 else 4.0
                col = ORO if g >= 0.95 else INK
                if x.get("z"):
                    c.setStrokeColor(col); c.setLineWidth(1)
                    pts = [(cx + k, y + (1.8 if (k // 2) % 2 else -1.8)) for k in range(0, int(tc * x.get("largo", 1)), 2)]
                    for a, bb in zip(pts, pts[1:]):
                        c.line(a[0], a[1], bb[0], bb[1])
                if x.get("flam") or x.get("drag"):
                    c.setFillColor(col)
                    for j in range(1 if x.get("flam") else 2):
                        c.circle(cx - r - 3 - j * 4, y, 1.5, stroke=0, fill=1)
                c.setFillColor(col); c.circle(cx, y, r, stroke=0, fill=1)
                if x.get("r"):
                    c.setStrokeColor(colors.white); c.setLineWidth(0.9)
                    for j in (-1.4, 1.4):
                        c.line(cx - 2.6 + j, y - 3, cx + 2.6 + j, y + 3)
                if mano:
                    c.setFont("DVB", 8.5 if len(mano) <= 2 else 6.2); c.setFillColor(INK)
                    c.drawCentredString(cx, y0 - fi * self.rh - self.rh / 2 - 3, mano)
        if self.nota:
            c.setFont("DV", 7.8); c.setFillColor(MUT); c.drawString(gx0, 0, self.nota)


def patron(compases, titulo, cfg=None, nota=None, numeros=None, alto=108):
    """Partitura arriba y tablatura abajo, siempre juntas en la misma página."""
    cfg = cfg or CFG1
    return KeepTogether([P(f"<b>{titulo}</b>", "h3"), Partitura(compases, cfg, alto_max=alto, metro=False),
                         Tab(compases, None, nota=nota, numeros=numeros, cfg=cfg), Spacer(1, 5)])


# ------------------------------------------------------------------ contenido
UNIDADES = [
    dict(n=1, nombre="Swing (y big band)", epoca="1930-40, y la base de todo el jazz moderno",
         suena="El ride lleva el tiempo (“tin, tin-y, tin, tin-y”), el pie cierra el hi-hat en el 2 y el 4, el bombo "
               "toca suave los 4 tiempos y la caja acompaña (comping). En la época de las big band bateristas como Jo Jones "
               "llevaban mucho el tiempo en el hi-hat; el ride como base se volvió el estándar con Kenny Clarke.",
         rud="Golpe simple en tresillos (R L R  L R L) · golpe doble (R R L  L R R) · paradiddle-diddle (R L R R L L)",
         escucha="Count Basie, “Jumpin’ at the Woodside” (Jo Jones) · Miles Davis, “Freddie Freeloader” (Jimmy Cobb)",
         tempos="70 a 120 en el video 1; meta siguiente 160", video="Listo (privado)"),
    dict(n=2, nombre="Dixieland / Nueva Orleans", epoca="1910-20",
         suena="El tiempo va en la caja: la mano derecha marca los 4 tiempos y la izquierda hace un redoble presionado "
               "(press roll) del 2 a la y del 2, y del 4 a la y del 4: es el shimmy beat de Baby Dodds. El bombo marca los "
               "4 tiempos o se adelanta a la y, como en las brass bands. El press roll largo de Dodds es el antepasado del "
               "patrón del ride.",
         rud="Redoble presionado (press roll) · redoble de 5 · flam · drag",
         escucha="Baby Dodds, \u201cCareless Love Blues\u201d y el disco \u201cTalking and Drum Solos\u201d (Smithsonian Folkways) · "
                 "Eureka Brass Band, \u201cLord, Lord, Lord\u201d",
         tempos="70 a 120 en el video 2", video="Listo (privado)"),
    dict(n=3, nombre="Cool jazz", epoca="1950",
         suena="Swing más liviano: el platillo se toca con control (o con escobillas) en vez de empujar, tempos tranquilos "
               "y mucho espacio. Cuando el bajo toca \u201cen 2\u201d (dos notas por compás), el bombo va solo en el 1 y el 3; "
               "cuando camina, vuelve a los 4 tiempos, muy suave.",
         rud="Acentos con notas fantasma · flam suave · drag suave. Las escobillas, cuando las tengas.",
         escucha="Miles Davis, \u201cBirth of the Cool\u201d (Max Roach y Kenny Clarke) · Shelly Manne & His Men, "
                 "\u201cThis Here\u201d (escobillas) · Gerry Mulligan Quartet con Chico Hamilton",
         tempos="60 a 110 en el video 3", video="Listo (privado)"),
    dict(n=4, nombre="Bossa nova (latin jazz 1)", epoca="fines de los 50 y los 60",
         suena="Corcheas parejas, sin swing. Hi-hat (o ride) en corcheas suaves, bombo como el surdo en 1, y del 2, 3 y y del 4, "
               "y la izquierda en el aro con la clave de bossa: compás A en el 1, la y del 2 y el 4; compás B en el 2 y la y del 3.",
         rud="Golpe simple en semicorcheas · paradiddle (también repartido entre tom de piso y caja) · golpe doble",
         escucha="Stan Getz y João Gilberto, “The Girl from Ipanema” (Milton Banana)",
         tempos="70 a 120 en el video 4", video="Listo (privado)"),
    dict(n=5, nombre="Hard bop", epoca="1955-65",
         suena="Swing con más peso y más blues: hi-hat fuerte en el 2 y el 4, caja en el 2 y el 4 con una nota fantasma justo "
               "antes (el shuffle de “Moanin’”) y el press roll que crece hacia el 1 (Art Blakey).",
         rud="Flam accent · Swiss army triplet (también por los toms) · press roll largo (viene de la unidad 2)",
         escucha="Art Blakey, “Moanin’” · Hank Mobley, “This I Dig of You” (Art Blakey)",
         tempos="80 a 130 en el video 5", video="Listo (privado)"),
    dict(n=6, nombre="Afrocubano en 6/8 (latin jazz 2)", epoca="desde los 40",
         suena="El 6/8 afrocubano (bembé): la campana de 6/8 en la campana del ride, la clave de 6/8 en el aro, el bombo en el "
               "1 de cada grupo de 6 y el pie en el 4. La cáscara, el mambo y el songo quedan para la serie de ritmos latinos.",
         rud="Paradiddle-diddle · golpe doble · golpe simple (cada uno llena medio compás de 6/8)",
         escucha="Dizzy Gillespie, “Manteca” (con Chano Pozo)",
         tempos="60 a 110 en el video 6 (BPM de la negra con puntillo)", video="Listo (privado)"),
    dict(n=7, nombre="Fusión", epoca="1970",
         suena="Jazz con rock y funk: semicorcheas parejas, notas fantasma, el backbeat adelantado de “Chameleon” y "
               "grooves lineales (una sola pieza a la vez). Es la más cercana a lo que ya tocas, por eso va antes del bebop.",
         rud="Paradiddle · paradiddle invertido · redoble de 6 + 2 golpes",
         escucha="Herbie Hancock, “Chameleon” (Harvey Mason) · Mahavishnu Orchestra, “The Noonward Race” (Billy Cobham)",
         tempos="70 a 120 en el video 7", video="Listo (privado)"),
    dict(n=8, nombre="Bebop", epoca="1940",
         suena="Tempos muy rápidos. El ride lleva todo el tiempo y el bombo deja de marcar los 4 tiempos para tirar "
               "“bombas”: acentos sueltos con caja y bombo (Kenny Clarke). Aparecen los cambios de 4 compases (trading fours).",
         rud="Golpe simple de 4 · golpe simple de 7 · ratamacue",
         escucha="Charlie Parker, “Ko-Ko” (Max Roach) · Clifford Brown y Max Roach, “Cherokee”",
         tempos="140 a 200 el ritmo y 120 a 220 los rudimentos, en el video 8", video="Listo (privado)"),
    dict(n=9, nombre="Modal (Elvin Jones)", epoca="1959-65",
         suena="Tresillos que flotan, usando también la nota del medio del tresillo: caja y bombo repartiendo el tresillo, "
               "3 contra 4 y frases de 3 tiempos encima del 4/4. El vals de jazz en 3/4 queda para más adelante.",
         rud="Tresillos R L L y R R L · redoble de 6 en tresillos",
         escucha="John Coltrane, “My Favorite Things” e “Impressions” (Elvin Jones) · Miles Davis, “So What” (Jimmy Cobb)",
         tempos="100 a 140 el ritmo y 100 a 200 los rudimentos, en el video 9", video="Listo (privado)"),
    dict(n=10, nombre="Free jazz", epoca="1960",
         suena="Sin pulso fijo ni forma: texturas, dinámica y colores. La batería escucha y reacciona en vez de llevar el tiempo.",
         rud="Redoble presionado con matices · redoble doble abierto · flams por la batería · golpe simple con acentos sueltos",
         escucha="Ornette Coleman, “Free Jazz” (Ed Blackwell y Billy Higgins) · John Coltrane, “Interstellar Space” (Rashied Ali)",
         tempos="60 a 110 en el video 10, y un tramo libre", video="Listo (privado)"),
]


def portada_y_metodo(ancho):
    st = [P("Jazz en batería", "h1"),
          P("Mi plan de estudio  ·  10 estilos de menor a mayor dificultad, con sus rudimentos y un video privado por estilo", "sub"),
          Caja([P("<b>La idea en una línea:</b> cada estilo se aprende igual. Primero el ritmo base, después se le suman capas, "
                  "y los rudimentos se tocan <b>dentro del ritmo</b>, lento, subiendo el tempo de a poco. Los videos son "
                  "privados en tu canal: solo tú los ves.")], ancho),
          P("El método (igual en todas las unidades)", "h2")]
    st += num([
        "<b>Escucha antes de tocar.</b> 5 minutos con los temas de la unidad. Fíjate solo en la batería: qué toca el ride, cuándo suena la caja.",
        "<b>Ritmo base al tempo más lento del video.</b> Cuenta en voz alta. Si no puedes contar mientras tocas, está muy rápido.",
        "<b>El rudimento suelto, en las rodillas o en la caja.</b> Lento, con la mano que dice la guía. Sin ritmo todavía.",
        "<b>El rudimento dentro del ritmo.</b> 3 compases de ritmo y en el cuarto, el relleno. Es lo que hace el paso 4 de cada video.",
        "<b>Subir el tempo solo cuando sale limpio.</b> Si un tempo te sale 3 frases seguidas sin errores, pasas al siguiente. "
        "Si te equivocas, repite esa parte del video antes de seguir.",
        "<b>Anota.</b> En la última página registras hasta qué tempo te salió limpio cada cosa.",
    ])
    st += [P("<b>Regla de oro:</b> lento y limpio vale más que rápido y sucio. Cuando un rudimento es muy rápido en la grabación original, "
             "lo practicas igual que en el video: dentro del ritmo, desde 70 BPM, de 10 en 10."),
           P("Rutina diaria sugerida (30 minutos)", "h2")]
    t = Table([[P("<b>5 min</b>", "cel"), P("Escuchar un tema de la unidad", "cel")],
               [P("<b>5 min</b>", "cel"), P("Rudimento del día en las rodillas, lento", "cel")],
               [P("<b>15 min</b>", "cel"), P("El paso del día con el video (no hace falta ver el video completo)", "cel")],
               [P("<b>5 min</b>", "cel"), P("Paso 6, “sin batería”: tocar libre sobre el bajo y el piano", "cel")]],
              colWidths=[22 * mm, ancho - 22 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), PANEL), ("LINEBELOW", (0, 0), (-1, -2), 0.5, GRID),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 3),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    st += [t, P("Cómo viene cada video", "h2")]
    st += li(["<b>Paso 1 y 2:</b> el ritmo base, armado por capas.",
              "<b>Paso 3:</b> variaciones o comping (lo que acompaña encima del ritmo).",
              "<b>Paso 4:</b> los rudimentos del estilo dentro del ritmo, de 70 a 120 BPM, de 10 en 10.",
              "<b>Paso 5:</b> el mismo relleno repartido por la batería.",
              "<b>Paso 6:</b> sin batería: suena solo la banda y tocas tú.",
              "Antes de cada tempo hay un conteo de 4. Arriba ves el tempo actual y los que vienen; abajo, en qué compás vas."])
    st += [P("Cuándo pasar a la unidad siguiente", "h3"),
           P("Cuando el paso 4 te sale limpio al tempo más alto del video y puedes tocar un coro completo del paso 6 sin "
             "perderte. Ahí pasas a la unidad siguiente: los 10 videos ya están en tu lista privada, en orden.")]
    return st


def mapa(ancho):
    st = [PageBreak(), P("El mapa: 10 unidades", "h1"),
          P("Ordenadas de menor a mayor dificultad para ti (no por año). La fusión va antes del bebop porque usa semicorcheas "
            "parejas, más cerca de lo que ya tocas; el bebop exige tempos muy rápidos y el modal necesita todo lo anterior.", "sub")]
    filas = [[P("<b>#</b>", "celb"), P("<b>Estilo</b>", "celb"), P("<b>Rudimentos principales</b>", "celb"),
              P("<b>Tempos para estudiar</b>", "celb"), P("<b>Video</b>", "celb")]]
    for u in UNIDADES:
        filas.append([P(str(u["n"]), "celb"), P(f"<b>{u['nombre']}</b><br/><font color='#5B6474'>{u['epoca']}</font>", "cel"),
                      P(u["rud"], "cel"), P(u["tempos"], "cel"),
                      P(f"<font color='#C98A0E'><b>{u['video']}</b></font>" if u["video"].startswith("Listo") else u["video"], "cel")])
    t = Table(filas, colWidths=[9 * mm, 36 * mm, 70 * mm, 29 * mm, ancho - 144 * mm], repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), ORO_BG), ("LINEBELOW", (0, 0), (-1, -1), 0.5, GRID),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 5),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 5), ("BACKGROUND", (0, 1), (-1, -1), PANEL)]))
    st += [t, Spacer(1, 8),
           P("Los tempos son un rango para practicar, no una regla. Cada unidad tiene más adelante su sección completa, con la "
             "partitura y la tablatura de su video.", "sm")]
    return st


def unidades(ancho):
    st = [PageBreak(), P("Las 10 unidades, una por una", "h1"), Spacer(1, 4)]
    for u in UNIDADES:
        bloque = [P(f"<font color='#C98A0E'>{u['n']}.</font> {u['nombre']}  <font size=9 color='#5B6474'>· {u['epoca']}</font>", "h2"),
                  P(f"<b>Cómo suena la batería:</b> {u['suena']}"),
                  P(f"<b>Rudimentos:</b> {u['rud']}"),
                  P(f"<b>Escucha:</b> {u['escucha']}"),
                  P(f"<b>Tempos para estudiar:</b> {u['tempos']}  ·  <b>Video:</b> {u['video']}", "sm")]
        st.append(KeepTogether(bloque))
    return st


def lectura(ancho):
    st = [PageBreak(), P("Cómo leer la partitura de batería", "h1"),
          P("Cada ejercicio viene dos veces: arriba en partitura (las figuras rítmicas) y abajo en tablatura. Son exactamente "
            "los mismos golpes; usa la tablatura para ubicarte y la partitura para aprender a leer.", "sub"),
          Partitura(None, CFG1, alto_max=92, mei=N.mei_leyenda()), Spacer(1, 6),
          P("Dónde va cada pieza", "h2")]
    st += li(["<b>Platillos</b> (crash, ride y pie de hi-hat) se escriben con cabeza en <b>x</b>; los tambores, con cabeza redonda.",
              "<b>Plica hacia arriba = manos. Plica hacia abajo = pies</b> (bombo y pie de hi-hat).",
              "Debajo del pentagrama va la mano que toca: <b>R</b> derecha, <b>L</b> izquierda. Letra minúscula = nota de adorno."])
    st += [P("Los símbolos que vas a encontrar", "h2")]
    st += li(["<b>3</b> sobre las notas: tresillo, 3 notas en el tiempo de 2. En swing la “y” es la última nota del tresillo.",
              "<b>></b> acento: golpe más fuerte (en la tablatura, dorado).",
              "<b>z</b> en la plica: redoble presionado (press roll). La baqueta se aprieta contra el parche y rebota sola.",
              "<b>Nota entre paréntesis:</b> nota fantasma, casi sin sonido. <b>o</b> sobre el hi-hat: abierto.",
              "<b>2 barras</b> en la plica: golpes dobles (R R L L) dentro de esa nota.",
              "<b>Nota chica antes de la nota:</b> adorno. Una = flam; dos = drag.",
              "<b>Línea curva</b> entre dos notas iguales (ligadura): el redoble sigue hasta la segunda nota y ahí se suelta."])
    st += [Caja([P("<b>Sobre el swing:</b> en las partituras de jazz el swing casi siempre se escribe con corcheas normales y la "
                   "palabra “Swing” arriba; el músico ya sabe que se tocan atresilladas. En esta guía lo escribimos en "
                   "tresillos para que veas exactamente dónde cae cada golpe. Cuando leas partituras de otros, piensa "
                   "“corchea = tresillo de negra y corchea”.")], ancho)]
    return st


def unidad1(ancho, cap):
    b = J.base
    st = [PageBreak(), P("Unidad 1 · Swing", "h1"),
          P("La base de todo el jazz. Todo lo que viene después (hard bop, bebop, modal) parte de aquí.", "sub"),
          P("En la tablatura cada tiempo se divide en <b>3 notas (tresillo)</b>: <b>1 · y</b>. La nota del medio (·) casi no "
            "se usa en el ritmo, pero sí en los rellenos. Punto grande = normal, punto chico = suave, dorado = fuerte."),
          patron([b(kick=False)], "Paso 1 · Ride en swing + hi-hat con el pie en el 2 y el 4",
                 nota="Se dice: tin, tin-y, tin, tin-y. El pie cierra el hi-hat en el 2 y el 4."),
          patron([b()], "Paso 2 · Agrega el bombo pluma (muy suave en los 4 tiempos)",
                 nota="Talón abajo y poco peso: el bombo se siente, no se escucha."),
          KeepTogether([P("Paso 3 · Comping (la caja acompaña)", "h2"),
          P("El ride y los pies no cambian nunca. Encima, la mano izquierda (y en la D el bombo) toca una figura. Cada una va a 90 y a 110 BPM."),
          patron([J.comp("A")], f"Figura A: {J.COMP['A']['nombre']}")])]
    for k in "BCD":
        st.append(patron([J.comp(k)], f"Figura {k}: {J.COMP[k]['nombre']}"))
    st += [P("Paso 4 · Rudimentos dentro del swing", "h2"),
           P("Frase de 4 compases: 3 de ritmo y en el cuarto, el relleno en el 3 y el 4. Al volver, el 1 va con <b>crash y bombo</b>. "
             "Los pies no paran. El video sube de 70 a 120 BPM, de 10 en 10, con cada rudimento."),
           patron([J.compas_relleno("simple"), J.con_crash(b())], "El final de la frase (con el golpe simple)",
                  numeros=["Comp. 4: relleno", "Vuelve al 1 con crash"])]
    for k in ("simple", "doble", "ppdd"):
        st.append(patron([J.compas_relleno(k)], f"{J.RUD[k]['nombre']}  ·  {J.RUD[k]['mano']}  (compás 4)"))
    st += [P("Antes de tocarlos en la batería, tócalos sueltos en las rodillas: 1 minuto cada uno, lento, contando “3 · y 4 · y”.", "sm"),
           KeepTogether([P("Paso 5 · El relleno por la batería", "h2"),
           patron([J.compas_relleno("toms"), J.con_crash(b())], "Golpe simple: 2 notas en la caja, 2 en el tom 1 y 2 en el tom de piso",
                  nota="Las manos se mueven juntas hacia la derecha, sin cruzarse. Cierra en el 1 con crash y bombo.",
                  numeros=["Comp. 4: relleno", "Vuelve al 1 con crash"])]),
           P("Paso 6 · Ahora tú, sin batería", "h2"),
           P("Suenan solo el bajo y el piano (un blues en Fa de 12 compases). Toca el ritmo completo, inventa tu comping con las "
             "figuras A a D y haz un relleno cada 4 compases. La partitura en pantalla es solo una guía.")]
    st += tabla_video(ancho, cap, J.U1_PASOS)
    st += [Caja([P("<b>Semana sugerida:</b> día 1, pasos 1 y 2 · día 2, paso 3 · día 3, paso 4 con golpe simple · día 4, paso 4 "
                   "con golpe doble · día 5, paradiddle-diddle y paso 5 · día 6, paso 6 y repaso · día 7, solo escuchar. "
                   "Si algo no sale, repite esa semana: no hay apuro.")], ancho)]
    return st


def cfg_de(U):
    return dict(lab=U.LAB, voces=U.VOCES, nombre=U.NOMBRE, G=U.G, compas=U.COMPAS)


def unidad_gen(ancho, cap, U):
    g = U.GUIA; c = cfg_de(U); R = U.RUD
    st = [PageBreak(), P(g["titulo"], "h1"), P(g["sub"], "sub"), P(g["intro"])]
    for (tit, comps, nums, nota) in g["patrones"]:
        st.append(patron(comps, tit, cfg=c, numeros=nums, nota=nota))
    paso4 = next(p for p in U.PASOS if p["n"] == 4)
    tem = sorted({b[0] for b in paso4["bloques"]})
    if g.get("rud_compas"):
        intro4 = (f"Aquí el rudimento ocupa el compás completo: es una textura, no un relleno. Cuida los matices. "
                  f"El video sube de {tem[0]} a {tem[-1]} BPM.")
    else:
        intro4 = (f"3 compases de ritmo y en el cuarto, el relleno. Al volver, el 1 va con <b>crash y bombo</b>. "
                  f"Los pies no paran. El video sube de {tem[0]} a {tem[-1]} BPM.")
    bloque = []
    for j, (k, nota) in enumerate(g["rud"]):
        comp = R[k]["fn"](2 if g.get("rud_compas") else 3)
        pt = patron([comp], f"{R[k]['nombre']}  ·  {R[k]['mano']}", cfg=c, nota=nota)
        if j == 0:
            st.append(KeepTogether([P("Paso 4 · " + paso4["titulo"], "h2"), P(intro4), pt]))
        else:
            st.append(pt)
    st.append(P("Antes de tocarlos en la batería, tócalos sueltos en las rodillas: 1 minuto cada uno, lento, contando en voz alta.", "sm"))
    if g.get("toms"):
        k, nota = g["toms"]; p5 = next(p for p in U.PASOS if p["n"] == 5)
        st.append(KeepTogether([P("Paso 5 · " + p5["titulo"], "h2"),
                                patron([R[k]["fn"](3), R[k]["fn"](4)], R[k]["nombre"], cfg=c, nota=nota,
                                       numeros=["Comp. 4: relleno", "Vuelve al 1 con crash"])]))
    st += [P(g.get("sin_titulo") or ("Paso 6 · Ahora tú, sin batería" if U.n != 10 else "Pasos 5 y 6 · Respondes tú y tocas libre"), "h2"), P(g["sin"])]
    st += tabla_video(ancho, cap, U.PASOS)
    st += [Caja([P(f"<b>Semana sugerida:</b> {g['semana']}. Si algo no sale, repite esa semana: no hay apuro.")], ancho)]
    return st


def tabla_video(ancho, cap, pasos):
    st = [P("El video, paso a paso", "h2")]
    filas = [[P("<b>Minuto</b>", "celb"), P("<b>Paso</b>", "celb"), P("<b>Tempos</b>", "celb")]]
    tempos = {p["n"]: " · ".join(str(x) for x in sorted({bb[0] for bb in p["bloques"]})) for p in pasos}
    for t0, nom in cap:
        n = int(nom.split()[1]); m, s = divmod(int(t0), 60)
        filas.append([P(f"{m:02d}:{s:02d}", "cel"), P(nom, "cel"), P(tempos[n] + " BPM", "cel")])
    t = Table(filas, colWidths=[22 * mm, 100 * mm, ancho - 122 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), ORO_BG), ("LINEBELOW", (0, 0), (-1, -1), 0.5, GRID),
                           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return [KeepTogether(st + [t]), Spacer(1, 6)]


def unidad2(ancho, cap):
    c2 = CFG2
    st = [PageBreak(), P("Unidad 2 · Nueva Orleans (Dixieland)", "h1"),
          P("El shimmy beat de Baby Dodds, el redoble presionado y el bombo de las brass bands.", "sub"),
          P("<b>De dónde salen estos ritmos:</b> de la lección “The Birth of an Icon” de Smithsonian Folkways, que enseña "
            "el ritmo de brass band de Nueva Orleans y el shimmy beat de Baby Dodds. El sonido de Nueva Orleans queda <b>entre "
            "medio del recto y el swing</b>: se escribe en corcheas (“1 y 2 y”) y la “y” se toca un poquito tarde."),
          Caja([P("<b>El redoble presionado (press roll):</b> la mano izquierda baja con un poco de presión y deja que la baqueta "
                  "rebote sola varias veces contra el parche, como un zumbido. Empieza en el 2 y se suelta en la “y” del 2; "
                  "igual en el 4. La mano derecha da el golpe del 2 al mismo tiempo. Antes de usarlo en el ritmo, practica "
                  "solo el zumbido en la caja: 4 cortos y parejos por compás, sin apretar de más.")], ancho), Spacer(1, 6),
          patron([J2.pulso()], "Paso 1 · El pulso: mano derecha en la caja y bombo en los 4 tiempos", cfg=c2),
          patron([J2.shimmy()], "Paso 2 · El shimmy beat de Baby Dodds", cfg=c2,
                 nota="En el 2 y el 4: R golpea y L presiona el redoble hasta la y (línea ondulada en la tablatura)."),
          patron([J2.shimmy(J2.BOMBO_A), J2.shimmy(J2.BOMBO_B)], "Paso 3 · El bombo de brass band (compás A y compás B)", cfg=c2,
                 numeros=["Compás A", "Compás B"]),
          KeepTogether([P("Paso 4 · Rudimentos dentro del ritmo", "h2"),
          P("Igual que en la unidad 1: 3 compases de shimmy y en el cuarto, el relleno en el 3 y el 4; al volver, crash y bombo. "
            "El bombo sigue en los 4 tiempos debajo del relleno. El video sube de 70 a 120 BPM, de 10 en 10."),
          patron([J2.compas_relleno("r5")], f"{J2.RUD['r5']['nombre']}  ·  {J2.RUD['r5']['mano']}  (compás 4)", cfg=c2)])]
    for k in ("flam", "drag"):
        st.append(patron([J2.compas_relleno(k)], f"{J2.RUD[k]['nombre']}  ·  {J2.RUD[k]['mano']}  (compás 4)", cfg=c2))
    st += [P("<b>Redoble de 5:</b> los 4 golpes dobles (R R L L) llenan la corchea y el quinto golpe es el acento en la “y”. "
             "<b>Flam:</b> la nota chica casi pegada a la principal, de la otra mano. <b>Drag:</b> dos notas chicas de la otra mano "
             "antes del golpe.", "sm"),
           KeepTogether([P("Paso 5 · El relleno por la batería", "h2"),
           patron([J2.compas_relleno("toms"), J2.con_crash(J2.shimmy())], "Redoble de 5 con el acento en el tom 1 y en el tom de piso",
                  cfg=c2, numeros=["Comp. 4: relleno", "Vuelve al 1 con crash"],
                  nota="Los dobles van en la caja; el acento final se mueve al tom. Las dos veces empieza la derecha.")]),
           P("Paso 6 · Ahora tú, sin batería", "h2"),
           P("Suenan solo el bajo (en 2, como la tuba de las bandas) y el piano en el 2 y el 4, sobre un blues tradicional en Si "
             "bemol. Toca el shimmy beat, mezcla los compases A y B del bombo y haz un relleno cada 4 compases.")]
    st += tabla_video(ancho, cap, J2.PASOS)
    st += [Caja([P("<b>Semana sugerida:</b> día 1, paso 1 y el zumbido solo · día 2, paso 2 · día 3, paso 3 · día 4, paso 4 con "
                   "redoble de 5 · día 5, flams y drags · día 6, pasos 5 y 6 · día 7, solo escuchar a Baby Dodds.")], ancho)]
    return st


def unidad3(ancho, cap):
    c3 = CFG3
    st = [PageBreak(), P("Unidad 3 · Cool jazz", "h1"),
          P("Tocar suave, con espacio y sin apuro. Con baquetas; cuando tengas escobillas armamos su versión.", "sub"),
          P("<b>De dónde salen estos ritmos:</b> el cool jazz tiene un swing más liviano: el platillo se toca con control (o con "
            "escobillas) en vez de empujar. El bombo pluma “se siente pero no se escucha” y el hi-hat con baqueta "
            "abierto en 1 y 3 y cerrado en 2 y 4 viene del método “Swingin’ Easy” de Vic Firth. Cuando el bajo toca "
            "“en 2” (blancas en 1 y 3), el bombo va solo en 1 y 3, no en los 4 tiempos."),
          patron([J3.liviano()], "Paso 1 · El swing liviano: ride suave, pie en el 2 y el 4, bombo pluma", cfg=c3,
                 nota="Todo más suave que en la unidad 1. Tempos 60, 70 y 80."),
          patron([J3.hihat_abierto()], "Paso 2 · El hi-hat que respira (mano en el hi-hat)", cfg=c3,
                 nota="o = el pie deja el hi-hat abierto (chasquido). En el 2 y el 4 el pie lo cierra."),
          patron([J3.en_2(), J3.liviano()], "Paso 3 · Ritmo en 2 (bombo en 1 y 3) y ritmo en 4", cfg=c3,
                 numeros=["En 2 (primer coro)", "En 4 (segundo coro)"],
                 nota="En el video, el primer coro de 12 compases va en 2 y el segundo en 4, como cuando el bajo empieza a caminar."),
          KeepTogether([P("Paso 4 · Rudimentos suaves dentro del ritmo", "h2"),
                        P("3 compases de ritmo y en el cuarto un relleno suave en el 3 y el 4. Al volver, el 1 va con el bombo "
                          "marcado y sin crash. El video sube de 60 a 110 BPM, de 10 en 10."),
                        patron([J3.compas_relleno("acentos")], f"{J3.RUD['acentos']['nombre']}  ·  {J3.RUD['acentos']['mano']}",
                               cfg=c3)])]
    for k in ("flam", "drag"):
        st.append(patron([J3.compas_relleno(k)], f"{J3.RUD[k]['nombre']}  ·  {J3.RUD[k]['mano']}", cfg=c3))
    st += [P("<b>Notas fantasma:</b> las notas entre paréntesis (puntos chicos en la tablatura) se tocan casi sin levantar la "
             "baqueta, apenas se oyen. El contraste entre el acento y la fantasma es lo que se practica aquí.", "sm"),
           KeepTogether([P("Paso 5 · El relleno por la batería", "h2"),
                         patron([J3.compas_relleno("toms"), J3.cierre(J3.liviano())], "Flams en el tom 1 y en el tom de piso", cfg=c3,
                                numeros=["Comp. 4: relleno", "Vuelve al 1"],
                                nota="La nota chica es de la izquierda; la derecha va del tom 1 al tom de piso, sin cruzar las manos.")]),
           P("Paso 6 · Ahora tú, sin batería", "h2"),
           P("Suenan solo el bajo y el piano sobre un blues menor en Do: el primer coro en 2 y el segundo en 4. Toca el ritmo "
             "que corresponde a cada coro y un relleno suave cada 4 compases.")]
    st += tabla_video(ancho, cap, J3.PASOS)
    st += [Caja([P("<b>Semana sugerida:</b> día 1, paso 1 · día 2, paso 2 · día 3, paso 3 · día 4, paso 4 con acentos y "
                   "fantasmas · día 5, flams y drags suaves · día 6, pasos 5 y 6 · día 7, escuchar “Birth of the Cool”.")], ancho)]
    return st


def tabla_registro(ancho, filas_txt, bpms=(70, 80, 90, 100, 110, 120)):
    filas = [[P("<b>Qué</b>", "celb")] + [P(f"<b>{x}</b>", "celb") for x in bpms] + [P("<b>Fecha</b>", "celb")]]
    for nom in filas_txt:
        filas.append([P(nom, "cel")] + [""] * len(bpms) + [""])
    cw = [52 * mm] + [12 * mm] * len(bpms) + [ancho - 52 * mm - 12 * mm * len(bpms)]
    t = Table(filas, colWidths=cw, rowHeights=[None] + [7.4 * mm] * (len(filas) - 1))
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), ORO_BG), ("GRID", (0, 0), (-1, -1), 0.5, GRID),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    return t


def registro(ancho):
    st = [PageBreak(), P("Registro de avance", "h1"),
          P("Marca el tempo cuando te salga 3 frases seguidas sin errores. Anota la fecha. Marca solo las casillas que tiene el video.", "sub"),
          KeepTogether([P("Unidad 1 · Swing", "h2"), tabla_registro(ancho, ["Paso 1 · ride + pie", "Paso 2 · + bombo pluma", "Paso 3 · figura A", "Paso 3 · figura B",
                                 "Paso 3 · figura C", "Paso 3 · figura D", "Paso 4 · golpe simple", "Paso 4 · golpe doble",
                                 "Paso 4 · paradiddle-diddle", "Paso 5 · por la batería", "Paso 6 · un coro sin perderme"])]),
          KeepTogether([P("Unidad 2 · Nueva Orleans", "h2"), tabla_registro(ancho, ["Paso 1 · pulso", "Paso 2 · shimmy beat", "Paso 3 · bombo A y B", "Paso 4 · redoble de 5",
                                 "Paso 4 · flams", "Paso 4 · drags", "Paso 5 · por la batería", "Paso 6 · un coro sin perderme"])]),
          KeepTogether([P("Unidad 3 · Cool jazz", "h2"), tabla_registro(ancho, ["Paso 1 · swing liviano", "Paso 2 · hi-hat abierto", "Paso 3 · en 2 y en 4",
                                 "Paso 4 · acentos y fantasmas", "Paso 4 · flams suaves", "Paso 4 · drags suaves",
                                 "Paso 5 · por la batería", "Paso 6 · dos coros sin perderme"], bpms=(60, 70, 80, 90, 100, 110))]),
          ]
    for n, U in JU.UNIDADES.items():
        st.append(KeepTogether([P(U.GUIA["titulo"], "h2"), tabla_registro(ancho, U.GUIA["registro"], bpms=U.BPMS)]))
    filas = [[P("<b>Unidad</b>", "celb"), P("<b>Empecé</b>", "celb"), P("<b>Tempo más alto limpio</b>", "celb"), P("<b>Terminé</b>", "celb")]]
    for u in UNIDADES:
        filas.append([P(f"{u['n']}. {u['nombre']}", "cel"), "", "", ""])
    t = Table(filas, colWidths=[70 * mm, 30 * mm, 40 * mm, ancho - 140 * mm], rowHeights=[None] + [7 * mm] * 10)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), ORO_BG), ("GRID", (0, 0), (-1, -1), 0.5, GRID),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    st += [KeepTogether([P("Las 10 unidades", "h2"), t])]
    return st


def pie(c, doc):
    c.saveState()
    c.setFillColor(ORO); c.rect(18 * mm, A4[1] - 14 * mm, 14 * mm, 1.6 * mm, stroke=0, fill=1)
    c.setFont("DV", 7.8); c.setFillColor(MUT)
    c.drawString(18 * mm, 10 * mm, "Jazz en batería  ·  guía personal de estudio de Priscilla  ·  diciembre 2026")
    c.drawRightString(A4[0] - 18 * mm, 10 * mm, str(doc.page))
    c.restoreState()


def main(salida, cap1=None, cap2=None, cap3=None, caps=None):
    cap = json.load(open(cap1))["capitulos"] if cap1 else []
    capb = json.load(open(cap2))["capitulos"] if cap2 else []
    capc = json.load(open(cap3))["capitulos"] if cap3 else []
    doc = BaseDocTemplate(salida, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=20 * mm, bottomMargin=18 * mm,
                          title="Jazz en batería: plan de estudio", author="Priscilla Ubilla")
    fr = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
    doc.addPageTemplates([PageTemplate(id="p", frames=[fr], onPage=pie)])
    ancho = doc.width
    st = portada_y_metodo(ancho) + mapa(ancho) + unidades(ancho) + lectura(ancho) + unidad1(ancho, cap) + unidad2(ancho, capb) + unidad3(ancho, capc)
    for n, U in JU.UNIDADES.items():
        f = (caps or {}).get(n)
        st += unidad_gen(ancho, json.load(open(f))["capitulos"] if f else [], U)
    st += registro(ancho)
    doc.build(st)
    print("listo", salida)


if __name__ == "__main__":
    a = sys.argv[1:]
    pos = [x for x in a if "=" not in x]; caps = {int(x.split("=")[0]): x.split("=", 1)[1] for x in a if "=" in x}
    main(pos[0], pos[1] if len(pos) > 1 else None, pos[2] if len(pos) > 2 else None, pos[3] if len(pos) > 3 else None, caps)
