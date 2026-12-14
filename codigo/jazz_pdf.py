"""Guía personal de estudio de JAZZ en batería (14 dic 2026) para Priscilla. Imprimible (fondo claro).
Las tablaturas de la unidad 1 salen de jazz_patrones.py, igual que el video.
Uso: python3 jazz_pdf.py salida.pdf [capitulos.json]"""
import sys, os, json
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
import jazz_patrones as J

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


class Tab(Flowable):
    """Tablatura en tresillos: compases de 12 pasos, filas por instrumento y fila de manos."""
    def __init__(self, compases, titulo=None, ancho=170 * mm, nota=None, numeros=None):
        super().__init__()
        self.cs = compases; self.titulo = titulo; self.ancho = ancho; self.nota = nota
        self.numeros = numeros or [None] * len(compases)
        todas = {e[1] for c in compases for e in c}
        self.voces = [v for v in J.VOCES if v in todas]
        self.manos = any(e[3] for c in compases for e in c)
        self.rh = 13.5
        self.nr = len(self.voces) + (1 if self.manos else 0)

    def wrap(self, aw, ah):
        self.extra = 10 if any(self.numeros) else 0
        self.h = (16 if self.titulo else 0) + self.extra + 16 + self.nr * self.rh + 6 + (12 if self.nota else 0)
        return self.ancho, self.h

    def draw(self):
        c = self.canv; lab = 66; n = len(self.cs)
        gx0 = lab; gw = (self.ancho - lab) / n; tc = gw / 12
        top = self.h
        if self.titulo:
            c.setFont("DVB", 10); c.setFillColor(INK); c.drawString(0, top - 11, self.titulo); top -= 16
        top -= self.extra
        yl = top - 11
        for b in range(n):
            x0 = gx0 + b * gw
            if self.numeros[b]:
                c.setFont("DVB", 7.5); c.setFillColor(ORO); c.drawString(x0 + 2, yl + 11, self.numeros[b])
            for s in range(12):
                big = s % 3 == 0
                c.setFont("DVB" if big else "DV", 9 if big else 7.5); c.setFillColor(INK if big else MUT)
                c.drawCentredString(x0 + tc * s + tc / 2, yl, J.LAB12[s])
        y0 = top - 16
        filas_inst = len(self.voces)
        c.setStrokeColor(GRID); c.setLineWidth(0.6)
        for r, v in enumerate(self.voces):
            y = y0 - r * self.rh - self.rh / 2
            c.setFont("DV", 8); c.setFillColor(MUT); c.drawString(0, y - 3, J.NOMBRE[v])
            c.line(gx0, y, gx0 + n * gw, y)
        if self.manos:
            y = y0 - filas_inst * self.rh - self.rh / 2
            c.setFont("DV", 8); c.setFillColor(MUT); c.drawString(0, y - 3, "Manos")
        ybot = y0 - filas_inst * self.rh
        for b in range(n):
            x0 = gx0 + b * gw
            for s in range(13):
                x = x0 + tc * s
                if s % 3 == 0:
                    c.setStrokeColor(GRID2 if s in (0, 12) else GRID2); c.setLineWidth(1.1 if s in (0, 12) else 0.6)
                else:
                    c.setStrokeColor(GRID); c.setLineWidth(0.4)
                c.line(x, y0, x, ybot)
            for (st, v, g, mano) in self.cs[b]:
                y = y0 - self.voces.index(v) * self.rh - self.rh / 2; cx = x0 + tc * st + tc / 2
                r = 2.4 if g <= 0.4 else 4.0
                c.setFillColor(ORO if g >= 0.95 else INK); c.circle(cx, y, r, stroke=0, fill=1)
                if mano:
                    c.setFont("DVB", 8.5); c.setFillColor(INK)
                    c.drawCentredString(cx, y0 - filas_inst * self.rh - self.rh / 2 - 3, mano)
        if self.nota:
            c.setFont("DV", 7.8); c.setFillColor(MUT); c.drawString(gx0, 0, self.nota)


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
         suena="El tiempo va en la caja, con redobles presionados (press roll) que arrancan en los tiempos débiles (2 y 4); el bombo marca los "
               "4 tiempos; se suman woodblock y cencerro. Baby Dodds alargaba el press roll hasta el tiempo siguiente: de ahí "
               "salió después el patrón del ride.",
         rud="Redoble de rebotes múltiples (press roll) · redoble de 5 · flam · drag",
         escucha="King Oliver’s Creole Jazz Band, “Dippermouth Blues” (Baby Dodds) · Baby Dodds, "
                 "“Talking and Drum Solos” (1951)",
         tempos="90 a 180", video="Se arma al llegar"),
    dict(n=3, nombre="Cool jazz", epoca="1950",
         suena="Tempos relajados y sonido liviano: escobillas o baquetas muy suaves, mucho espacio y volumen bajo. "
               "Muchas veces el bajo toca “en 2” (dos notas por compás) antes de caminar.",
         rud="Golpe simple y doble a volumen bajo (control de dinámica) · flam suave · drag. Además, la técnica de "
             "escobillas (barrido circular), que no es rudimento pero es la herramienta del estilo.",
         escucha="Miles Davis, “Birth of the Cool” (Max Roach y Kenny Clarke) · Shelly Manne & His Men, "
                 "“This Here” (escobillas)",
         tempos="60 a 140", video="Se arma al llegar"),
    dict(n=4, nombre="Bossa nova (latin jazz 1)", epoca="fines de los 50 y los 60",
         suena="Corcheas parejas, sin swing. Aro (cross-stick) en una clave de 2 compases: compás 1 en el 1, la y del 2 y el 4; "
               "compás 2 en el 2 y la y del 3. Bombo en 1, y del 2, 3, y del 4. Hi-hat o ride en corcheas suaves.",
         rud="Golpe simple en corcheas · paradiddle repartido entre ride y aro · golpe doble",
         escucha="Stan Getz y João Gilberto, “The Girl from Ipanema” (Milton Banana)",
         tempos="100 a 150", video="Se arma al llegar"),
    dict(n=5, nombre="Hard bop", epoca="1955-65",
         suena="Swing con más peso y más blues: shuffle con una nota fantasma antes del golpe de caja en el 2 y el 4, "
               "y el press roll que crece hacia el 1 de la parte siguiente (Art Blakey). Rellenos de tresillos en los toms.",
         rud="Press roll (viene de la unidad 2) · flam accent · Swiss army triplet · golpe simple en tresillos por los toms",
         escucha="Art Blakey, “Moanin’” · Hank Mobley, “This I Dig of You” (Art Blakey)",
         tempos="100 a 180", video="Se arma al llegar"),
    dict(n=6, nombre="Afrocubano (latin jazz 2)", epoca="desde los 40",
         suena="Todo gira alrededor de la clave (3-2 o 2-3). Cáscara en el casco del tom de piso o la campana del ride, "
               "songo con notas fantasma, y el 6/8 afro (bembé) con su campana.",
         rud="Paradiddle · paradiddle-diddle (en 6/8) · golpe doble · flam",
         escucha="Dizzy Gillespie, “Manteca” (con Chano Pozo) · Los Van Van (songo de Changuito)",
         tempos="90 a 180", video="Se arma al llegar"),
    dict(n=7, nombre="Fusión", epoca="1970",
         suena="Jazz con rock y funk: semicorcheas parejas, notas fantasma, ritmos lineales (una sola pieza a la vez) y "
               "compases impares. Es la más cercana a lo que ya tocas, por eso va antes del bebop.",
         rud="Paradiddle doble · redoble de 6 · golpe doble rápido · paradiddle invertido · combinaciones de manos y pie",
         escucha="Herbie Hancock, “Chameleon” (Harvey Mason) · Mahavishnu Orchestra, “The Noonward Race” (Billy Cobham)",
         tempos="80 a 140 (semicorcheas)", video="Se arma al llegar"),
    dict(n=8, nombre="Bebop", epoca="1940",
         suena="Tempos muy rápidos. El ride lleva todo el tiempo y el bombo deja de marcar los 4 tiempos para tirar "
               "“bombas”: acentos sueltos con caja y bombo (Kenny Clarke). El comping conversa con el solista y "
               "aparecen los cambios de 4 compases (trading fours).",
         rud="Golpe simple rápido · golpe simple de 4 y de 7 · drag · ratamacue · flam accent · lesson 25",
         escucha="Charlie Parker, “Ko-Ko” (Max Roach) · Clifford Brown y Max Roach, “Cherokee”",
         tempos="160 a 280", video="Se arma al llegar"),
    dict(n=9, nombre="Modal (Elvin Jones)", epoca="1959-65",
         suena="Tresillos que flotan, usando también la nota del medio del tresillo; frases de 3 tiempos encima del 4/4 "
               "(polirritmia) y el vals de jazz en 3/4.",
         rud="Tresillos con dobles (R L L, R R L) · redoble de 6 en tresillos · paradiddle-diddle · Swiss army triplet · "
             "ejercicios de 3 contra 4",
         escucha="John Coltrane, “My Favorite Things” y “Impressions” (Elvin Jones) · Miles Davis, “So What” (Jimmy Cobb)",
         tempos="120 a 260 (vals 120 a 180)", video="Se arma al llegar"),
    dict(n=10, nombre="Free jazz", epoca="1960",
         suena="Sin pulso fijo ni forma: texturas, dinámica y colores. La batería escucha y reacciona en vez de llevar el tiempo.",
         rud="Todos. Sobre todo rebotes múltiples (texturas), redoble doble abierto, golpe simple con crescendo y flams",
         escucha="Ornette Coleman, “Free Jazz” (Ed Blackwell y Billy Higgins) · John Coltrane, “Interstellar Space” (Rashied Ali)",
         tempos="sin tempo fijo", video="Se arma al llegar"),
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
             "perderte. Ahí me pides el video de la unidad siguiente; antes de armarlo reviso a fondo cómo se toca ese estilo.")]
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
                      P(f"<font color='#C98A0E'><b>{u['video']}</b></font>" if u["n"] == 1 else u["video"], "cel")])
    t = Table(filas, colWidths=[9 * mm, 36 * mm, 70 * mm, 29 * mm, ancho - 144 * mm], repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), ORO_BG), ("LINEBELOW", (0, 0), (-1, -1), 0.5, GRID),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 5),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 5), ("BACKGROUND", (0, 1), (-1, 1), PANEL)]))
    st += [t, Spacer(1, 8),
           P("Los tempos son un rango para practicar, no una regla. Las unidades 2 a 10 tienen aquí lo esencial; los patrones "
             "exactos de cada una se confirman y se escriben completos cuando armemos su video.", "sm")]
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


def unidad1(ancho, cap):
    b = J.base
    st = [PageBreak(), P("Unidad 1 · Swing", "h1"),
          P("La base de todo el jazz. Todo lo que viene después (hard bop, bebop, modal) parte de aquí.", "sub"),
          P("Cómo se lee la tablatura", "h2"),
          P("En swing cada tiempo se divide en <b>3 notas (tresillo)</b>: <b>1 · y</b>. La corchea del swing no cae en la mitad "
            "del tiempo sino en la <b>tercera nota del tresillo</b>: por eso la llamamos “y”. La nota del medio (·) casi "
            "no se usa en el ritmo, pero sí en los rellenos. Punto grande = normal, punto chico = suave, dorado = fuerte."),
          Tab([b(kick=False)], "Paso 1 · Ride en swing + hi-hat con el pie en el 2 y el 4", nota="Se dice: tin, tin-y, tin, tin-y. El pie cierra el hi-hat en el 2 y el 4."),
          Spacer(1, 6),
          Tab([b()], "Paso 2 · Agrega el bombo pluma (muy suave en los 4 tiempos)", nota="Talón abajo y poco peso: el bombo se siente, no se escucha."),
          Spacer(1, 4),
          KeepTogether([P("Paso 3 · Comping (la caja acompaña)", "h2"),
          P("El ride y los pies no cambian nunca. Encima, la mano izquierda (y en la D el bombo) toca una figura. Cada una va a 90 y a 110 BPM."),
          Tab([J.comp("A")], f"Figura A: {J.COMP['A']['nombre']}")]), Spacer(1, 3)]
    for k in "BCD":
        st += [Tab([J.comp(k)], f"Figura {k}: {J.COMP[k]['nombre']}"), Spacer(1, 3)]
    st += [KeepTogether([P("Paso 4 · Rudimentos dentro del swing", "h2"),
           P("Frase de 4 compases: 3 de ritmo y en el cuarto, el relleno en el 3 y el 4. Al volver, el 1 va con <b>crash y bombo</b>. "
             "Los pies no paran: el hi-hat sigue en el 4 y el bombo suave sigue debajo del relleno. "
             "El video sube de 70 a 120 BPM, de 10 en 10, con cada rudimento."),
           Tab([J.compas_relleno("simple"), J.con_crash(b())], "El final de la frase (con el golpe simple)",
               numeros=["Comp. 4: relleno", "Vuelve al 1 con crash"])]), Spacer(1, 8)]
    for k in ("simple", "doble", "ppdd"):
        st += [Tab([J.compas_relleno(k)], f"{J.RUD[k]['nombre']}  ·  {J.RUD[k]['mano']}  (compás 4)"), Spacer(1, 3)]
    st += [P("Antes de tocarlos en la batería, tócalos sueltos en las rodillas: 1 minuto cada uno, lento, contando “3 · y 4 · y”.", "sm"),
           KeepTogether([P("Paso 5 · El relleno por la batería", "h2"),
           Tab([J.compas_relleno("toms"), J.con_crash(b())], "Golpe simple: 2 notas en la caja, 2 en el tom 1 y 2 en el tom de piso",
               nota="Las manos se mueven juntas hacia la derecha, sin cruzarse. Cierra en el 1 con crash y bombo.",
               numeros=["Comp. 4: relleno", "Vuelve al 1 con crash"])]),
           P("Paso 6 · Ahora tú, sin batería", "h2"),
           P("Suenan solo el bajo y el piano (un blues en Fa de 12 compases). Toca el ritmo completo, inventa tu comping con las "
             "figuras A a D y haz un relleno cada 4 compases. La tablatura en pantalla es solo una guía."),
           P("El video, paso a paso", "h2")]
    filas = [[P("<b>Minuto</b>", "celb"), P("<b>Paso</b>", "celb"), P("<b>Tempos</b>", "celb")]]
    tempos = {p["n"]: " · ".join(str(x) for x in sorted({bb[0] for bb in p["bloques"]})) for p in J.U1_PASOS}
    for t0, nom in cap:
        n = int(nom.split()[1])
        m, s = divmod(int(t0), 60)
        filas.append([P(f"{m:02d}:{s:02d}", "cel"), P(nom, "cel"), P(tempos[n] + " BPM", "cel")])
    t = Table(filas, colWidths=[22 * mm, 100 * mm, ancho - 122 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), ORO_BG), ("LINEBELOW", (0, 0), (-1, -1), 0.5, GRID),
                           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    st += [t, Spacer(1, 6),
           Caja([P("<b>Semana sugerida:</b> día 1, pasos 1 y 2 · día 2, paso 3 · día 3, paso 4 con golpe simple · día 4, paso 4 "
                   "con golpe doble · día 5, paradiddle-diddle y paso 5 · día 6, paso 6 y repaso · día 7, solo escuchar. "
                   "Si algo no sale, repite esa semana: no hay apuro.")], ancho)]
    return st


def registro(ancho):
    st = [PageBreak(), P("Registro de avance", "h1"),
          P("Marca el tempo cuando te salga 3 frases seguidas sin errores. Anota la fecha.", "sub"),
          P("Unidad 1 · Swing", "h2")]
    bpms = [70, 80, 90, 100, 110, 120]
    filas = [[P("<b>Qué</b>", "celb")] + [P(f"<b>{x}</b>", "celb") for x in bpms] + [P("<b>Fecha</b>", "celb")]]
    for nom in ["Paso 1 · ride + pie", "Paso 2 · + bombo pluma", "Paso 3 · figura A", "Paso 3 · figura B", "Paso 3 · figura C",
                "Paso 3 · figura D", "Paso 4 · golpe simple", "Paso 4 · golpe doble", "Paso 4 · paradiddle-diddle",
                "Paso 5 · por la batería", "Paso 6 · un coro sin perderme"]:
        filas.append([P(nom, "cel")] + [""] * len(bpms) + [""])
    cw = [52 * mm] + [12 * mm] * len(bpms) + [ancho - 52 * mm - 12 * mm * len(bpms)]
    t = Table(filas, colWidths=cw, rowHeights=[None] + [8 * mm] * (len(filas) - 1))
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), ORO_BG), ("GRID", (0, 0), (-1, -1), 0.5, GRID),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    st += [t, P("Paso 1 y 2 van a 80, 100 y 120; paso 3 a 90 y 110: marca solo las casillas que tiene el video.", "sm"),
           P("Las 10 unidades", "h2")]
    filas = [[P("<b>Unidad</b>", "celb"), P("<b>Empecé</b>", "celb"), P("<b>Tempo más alto limpio</b>", "celb"), P("<b>Terminé</b>", "celb")]]
    for u in UNIDADES:
        filas.append([P(f"{u['n']}. {u['nombre']}", "cel"), "", "", ""])
    t = Table(filas, colWidths=[70 * mm, 30 * mm, 40 * mm, ancho - 140 * mm], rowHeights=[None] + [7.5 * mm] * 10)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), ORO_BG), ("GRID", (0, 0), (-1, -1), 0.5, GRID),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    st += [t]
    return st


def pie(c, doc):
    c.saveState()
    c.setFillColor(ORO); c.rect(18 * mm, A4[1] - 14 * mm, 14 * mm, 1.6 * mm, stroke=0, fill=1)
    c.setFont("DV", 7.8); c.setFillColor(MUT)
    c.drawString(18 * mm, 10 * mm, "Jazz en batería  ·  guía personal de estudio de Priscilla  ·  diciembre 2026")
    c.drawRightString(A4[0] - 18 * mm, 10 * mm, str(doc.page))
    c.restoreState()


def main(salida, cap_json=None):
    cap = json.load(open(cap_json))["capitulos"] if cap_json else []
    doc = BaseDocTemplate(salida, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=20 * mm, bottomMargin=18 * mm,
                          title="Jazz en batería: plan de estudio", author="Priscilla Ubilla")
    fr = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
    doc.addPageTemplates([PageTemplate(id="p", frames=[fr], onPage=pie)])
    ancho = doc.width
    st = portada_y_metodo(ancho) + mapa(ancho) + unidades(ancho) + unidad1(ancho, cap) + registro(ancho)
    doc.build(st)
    print("listo", salida)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
