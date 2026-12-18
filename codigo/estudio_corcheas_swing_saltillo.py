"""Video de estudio: dos corcheas vs. tresillo (1a y ultima) vs. saltillo.
Uso:
  python3 gen.py still <escena> <segundo> out.png   -> cuadro de prueba
  python3 gen.py render                              -> video completo
"""
import sys, os, math, json, subprocess, glob, random
import numpy as np
import cairocffi as cairo

W, H, FPS, SR = 1920, 1080, 30, 48000
OUT = "/home/claude/video/out"
SMP = "/home/claude/dl/vd/Samples"
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- estilo
def hexc(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2], 16)/255, int(h[2:4], 16)/255, int(h[4:6], 16)/255, a)

BG = hexc('#0D1015'); BG2 = hexc('#151A22'); TXT = hexc('#ECE8DF'); MUTED = hexc('#8C93A0')
GOLD = hexc('#D9B45A'); GREY = hexc('#5A606B'); LINE = hexc('#2A313C')

PAT = {
    'R': dict(div=2, color='#6FB3EA', name='Dos corcheas', sub='rectas (iguales)',
              ratio='1 : 1', pct='50%', frac=0.5,
              tip='1 : 1  -  la 2ª nota cae justo en la mitad del pulso'),
    'T': dict(div=3, color='#D9B45A', name='Tresillo: 1ª y última', sub='el swing del jazz',
              ratio='2 : 1', pct='67%', frac=2/3,
              tip='2 : 1  -  la 2ª nota cae en el último tercio del pulso (swing)'),
    'S': dict(div=4, color='#62C7A2', name='Saltillo', sub='corchea con puntillo + semicorchea',
              ratio='3 : 1', pct='75%', frac=0.75,
              tip='3 : 1  -  la 2ª nota cae en el último cuarto, pegada al pulso siguiente'),
}
ORDER = ['R', 'T', 'S']
SYL = {2: ['y'], 3: ['y', 'a'], 4: ['e', 'y', 'a']}

def font(ctx, size, bold=False, fam='Inter'):
    ctx.select_font_face(fam, cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)

def text(ctx, s, x, y, size, col=TXT, bold=False, align='l', fam='Inter'):
    font(ctx, size, bold, fam)
    ext = ctx.text_extents(s)
    if align == 'c': x -= ext[4]/2
    elif align == 'r': x -= ext[4]
    ctx.set_source_rgba(*col); ctx.move_to(x, y); ctx.show_text(s)
    return ext[4]

def text_w(ctx, s, size, bold=False):
    font(ctx, size, bold); return ctx.text_extents(s)[4]

def wrap(ctx, s, size, maxw, bold=False):
    words, lines, cur = s.split(), [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if text_w(ctx, t, size, bold) <= maxw: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x+w-r, y+r, r, -math.pi/2, 0); ctx.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    ctx.arc(x+r, y+h-r, r, math.pi/2, math.pi); ctx.arc(x+r, y+r, r, math.pi, 3*math.pi/2)
    ctx.close_path()

def with_alpha(c, a): return (c[0], c[1], c[2], c[3]*a)

def paint_bg(ctx):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *BG2); g.add_color_stop_rgba(1, *BG)
    ctx.set_source(g); ctx.paint()

# ---------------------------------------------------------------- geometria
LANES_TOP, LANE_H, LANE_GAP = 165, 250, 14
def lane_y(i): return LANES_TOP + i*(LANE_H + LANE_GAP)
GX0, GX1, PADL = 470, 1870, 30

def xpos(j, frac, bpv):
    bw = (GX1 - GX0 - PADL - 10) / bpv
    return GX0 + PADL + (j + frac)*bw

# ---------------------------------------------------------------- notacion
def notehead(ctx, cx, cy, col, rx=12.5, ry=9.0):
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(-0.36); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, 2*math.pi); ctx.restore()
    ctx.set_source_rgba(*col); ctx.fill()

def draw_notation(ctx, p, j, bpv, ly, col, alpha):
    d = PAT[p]['div']; yl = ly + 98; top = ly + 36
    col = with_alpha(col, alpha); ghost = with_alpha(GREY, alpha)
    if p == 'R': notes = [(0, col), (0.5, col)]
    elif p == 'T': notes = [(0, col), (1/3, ghost), (2/3, col)]
    else: notes = [(0, col), (0.75, col)]
    stems = []
    for f, c in notes:
        cx = xpos(j, f, bpv)
        notehead(ctx, cx, yl, c)
        sx = cx + 10.5
        ctx.set_source_rgba(*c); ctx.set_line_width(2.6)
        ctx.move_to(sx, yl - 3); ctx.line_to(sx, top); ctx.stroke()
        stems.append(sx)
    # barra principal
    ctx.set_source_rgba(*col)
    ctx.rectangle(stems[0] - 1.3, top, stems[-1] - stems[0] + 2.6, 9); ctx.fill()
    if p == 'S':   # semicorchea: barra corta hacia la izquierda + puntillo
        ctx.rectangle(stems[-1] - 30, top + 15, 31.3, 8); ctx.fill()
        cx0 = xpos(j, 0, bpv)
        ctx.arc(cx0 + 24, yl - 6, 4.2, 0, 2*math.pi); ctx.fill()
    if p == 'T':   # corchete de tresillo
        by = top - 16; x0 = stems[0] - 6; x1 = stems[-1] + 6; xm = (x0 + x1)/2
        ctx.set_line_width(2); ctx.set_source_rgba(*col)
        ctx.move_to(x0, by + 8); ctx.line_to(x0, by); ctx.line_to(xm - 14, by); ctx.stroke()
        ctx.move_to(xm + 14, by); ctx.line_to(x1, by); ctx.line_to(x1, by + 8); ctx.stroke()
        font(ctx, 22, True); ctx.set_source_rgba(*col)
        e = ctx.text_extents('3'); ctx.move_to(xm - e[4]/2, by + 8); ctx.show_text('3')

def draw_grid_cell(ctx, p, j, bpv, ly, col, alpha, active, beatnum):
    d = PAT[p]['div']
    x0 = xpos(j, 0, bpv) - 26; x1 = xpos(j + 1, 0, bpv) - 26 - 8
    gy0, gy1 = ly + 124, ly + 184
    if active:
        ctx.set_source_rgba(*with_alpha(col, 0.10)); rrect(ctx, x0, ly + 4, x1 - x0, LANE_H - 8, 14); ctx.fill()
        ctx.set_source_rgba(*with_alpha(col, 0.55)); ctx.set_line_width(1.6)
        rrect(ctx, x0, ly + 4, x1 - x0, LANE_H - 8, 14); ctx.stroke()
    # celda de la grilla
    ctx.set_source_rgba(*with_alpha(hexc('#1B212B'), max(alpha, 0.5)))
    rrect(ctx, x0 + 6, gy0, x1 - x0 - 12, gy1 - gy0, 10); ctx.fill()
    cy = (gy0 + gy1)/2
    for k in range(d):
        x = xpos(j, k/d, bpv)
        played = k in (0, d - 1)
        ctx.set_source_rgba(*with_alpha(LINE, alpha)); ctx.set_line_width(1.5)
        ctx.move_to(x, gy0 + 6); ctx.line_to(x, gy1 - 6); ctx.stroke()
        if played:
            ctx.set_source_rgba(*with_alpha(col, alpha)); ctx.arc(x, cy, 13, 0, 2*math.pi); ctx.fill()
        else:
            ctx.set_source_rgba(*with_alpha(GREY, alpha)); ctx.set_line_width(2.2)
            ctx.arc(x, cy, 7, 0, 2*math.pi); ctx.stroke()
        s = str(beatnum) if k == 0 else SYL[d][k - 1]
        c = with_alpha(TXT if played else GREY, alpha)
        text(ctx, s, x, ly + 226, 26 if played else 23, c, bold=played, align='c')

def draw_lane_label(ctx, p, ly, alpha, label_override=None):
    P = PAT[p]; col = hexc(P['color'])
    ctx.set_source_rgba(*with_alpha(col, alpha)); rrect(ctx, 58, ly + 28, 7, LANE_H - 56, 3); ctx.fill()
    text(ctx, P['name'], 88, ly + 76, 34, with_alpha(TXT, alpha), bold=True)
    text(ctx, label_override or P['sub'], 88, ly + 114, 20, with_alpha(MUTED, alpha))
    text(ctx, P['ratio'], 88, ly + 168, 30, with_alpha(col, alpha), bold=True)
    w = text_w(ctx, P['ratio'], 30, True)
    text(ctx, '   2ª nota al ' + P['pct'], 88 + w, ly + 168, 24, with_alpha(TXT, alpha * 0.85))

# ---------------------------------------------------------------- linea de tiempo
def bar(cells, ghost=False, hidden=False, reveal=None, footer=None, note=None):
    return dict(cells=cells, ghost=ghost, hidden=hidden, reveal=reveal, footer=footer, note=note)

def uni(p, n, **kw): return [bar([{p}]*4, **kw) for _ in range(n)]

def build_timeline():
    S = []
    def card(num, title, lines, dur=5.0):
        S.append(dict(kind='card', num=num, title=title, lines=lines, dur=dur))
    def play(sec, sub, bpm, bars, bpv=4, sounds=None, guides=False, chapter=None, metro=1.0):
        S.append(dict(kind='play', sec=sec, sub=sub, bpm=bpm, bars=bars, bpv=bpv,
                      sounds=sounds or {}, guides=guides, chapter=chapter, metro=metro))

    S.append(dict(kind='title', dur=6.0, chapter='Inicio'))
    S.append(dict(kind='concept', dur=16.0, chapter='La clave: la primera y la última'))

    # 1. Lupa: un solo pulso, lento
    card('01', 'La lupa: un solo pulso en cámara lenta',
         ['Cada pulso se ve gigante para que notes dónde cae la 2ª nota.',
          'Primero con la subdivisión completa (suave), después solo las dos notas.'])
    S[-1]['chapter'] = '1. La lupa: un pulso en cámara lenta'
    lupa = []
    for rep in range(2):
        for p in ORDER:
            lupa += [bar([{p}], ghost=(p != 'R'))]*2 + [bar([{p}])]*2
    play('La lupa', 'Un pulso a la vez · 40 BPM', 40, lupa, bpv=1, guides=True)

    # 2-4. Cada figura sola
    card('02', 'Dos corcheas (rectas)',
         ['El pulso se divide en 2 partes iguales.', 'Se cuenta: 1 y 2 y 3 y 4 y'])
    S[-1]['chapter'] = '2. Dos corcheas rectas'
    play('Dos corcheas', 'Solas · 60 BPM', 60, uni('R', 6))
    card('03', 'Tresillo: la primera y la última',
         ['El pulso se divide en 3. Primero suenan las 3 (la del medio suave),',
          'después solo la 1ª y la última. Así suena el swing: 1 . a  2 . a'])
    S[-1]['chapter'] = '3. Tresillo: primera y última (swing)'
    play('Tresillo: 1ª y última', 'Sola · 60 BPM', 60, uni('T', 4, ghost=True) + uni('T', 6))
    card('04', 'Saltillo',
         ['El pulso se divide en 4 semicorcheas. Primero suenan las 4 (las del medio suaves),',
          'después solo la 1ª y la última: corchea con puntillo + semicorchea.'])
    S[-1]['chapter'] = '4. Saltillo'
    play('Saltillo', 'Sola · 60 BPM', 60, uni('S', 4, ghost=True) + uni('S', 6))

    # 5. Comparacion a varias velocidades
    card('05', 'Comparación: 2 compases de cada una',
         ['Fíjate en la 2ª nota de cada pulso: cada vez cae más tarde.',
          'Rectas, swing, saltillo. Misma velocidad, distinto lugar.'])
    S[-1]['chapter'] = '5. Comparación a 60, 80, 100 y 120 BPM'
    comp = []
    for _ in range(2):
        for p in ORDER: comp += uni(p, 2)
    for bpm in (60, 80, 100, 120):
        if bpm != 60:
            card('05', f'Más rápido: {bpm} BPM',
                 ['Mientras más rápido, más chica es la diferencia.', 'Escucha igual dónde cae la 2ª nota.'],
                 dur=3.5)
        play('Comparación', f'2 compases de cada una · {bpm} BPM', bpm, comp)

    # 6. Cambio cada compas
    card('06', 'Cambio en cada compás',
         ['Rectas, swing, saltillo, swing... sin aviso largo.',
          'Escucha cómo el swing queda justo entre las otras dos.'])
    S[-1]['chapter'] = '6. Cambio en cada compás'
    seq = ['R', 'T', 'S', 'T'] * 3
    for bpm in (70, 100):
        play('Cambio cada compás', f'{bpm} BPM', bpm, [bar([{p}]*4) for p in seq])

    # 7. Las tres dentro de un mismo compas
    card('07', 'Las tres en un mismo compás',
         ['Cada tiempo del compás tiene una figura distinta.',
          'Tiempo 1 rectas, 2 swing, 3 saltillo, 4 swing (y al revés).'])
    S[-1]['chapter'] = '7. Las tres en un mismo compás'
    A = bar([{'R'}, {'T'}, {'S'}, {'T'}], footer='1 rectas  ·  2 swing  ·  3 saltillo  ·  4 swing')
    B = bar([{'S'}, {'T'}, {'R'}, {'T'}], footer='1 saltillo  ·  2 swing  ·  3 rectas  ·  4 swing')
    for bpm in (60, 90):
        play('Mezcla en el compás', f'{bpm} BPM', bpm, [A, A, B, B, A, A, B, B])

    # 8. Las tres a la vez
    card('08', 'Las tres a la vez',
         ['Hi-hat = rectas  ·  Ride = swing  ·  Caja = saltillo.',
          'La 1ª nota suena junta. Escucha el orden de la 2ª: hi-hat, ride, caja.'])
    S[-1]['chapter'] = '8. Las tres a la vez'
    ft = 'Hi-hat = rectas  ·  Ride = tresillo (swing)  ·  Caja = saltillo'
    sim = [bar([{'R'}]*4, footer=ft)]*2 + [bar([{'R', 'T'}]*4, footer=ft)]*2 + \
          [bar([{'R', 'T', 'S'}]*4, footer=ft)]*4
    play('Las tres a la vez', '50 BPM', 50, sim,
         sounds={'R': 'hh', 'T': 'ride', 'S': 'snare'}, metro=0.6)

    # 9. Test de oido
    card('09', 'Test de oído: ¿cuál es?',
         ['Suenan 2 compases sin pistas. Adivina: rectas, swing o saltillo.',
          'En el 3er compás aparece la respuesta.'], dur=6.0)
    S[-1]['chapter'] = '9. Test de oído'
    for bpm, order in ((80, 'TSRTSSTR'), (110, 'STTRSTRS')):
        qb = []
        for qi, p in enumerate(order):
            qb += [bar([{p}]*4, hidden=True, note=f'Pregunta {qi+1} de {len(order)}')]*2
            qb += [bar([{p}]*4, reveal=p, note=f'Pregunta {qi+1} de {len(order)}')]
        if bpm == 110:
            card('09', 'Ahora más rápido: 110 BPM',
                 ['Aquí el swing y el saltillo se parecen más.', 'Concéntrate en la 2ª nota.'], dur=4.0)
        play('Test de oído', f'{bpm} BPM', bpm, qb)

    # 10. Practica larga
    card('10', 'Práctica larga: toca encima',
         ['4 compases de cada una, sin parar.',
          'Toca en la caja o en las rodillas junto con el video.'])
    S[-1]['chapter'] = '10. Práctica larga'
    pr = []
    for _ in range(2):
        for p in ['R', 'T', 'S', 'T']: pr += uni(p, 4)
    play('Práctica larga', '4 compases de cada una · 70 BPM', 70, pr)

    S.append(dict(kind='outro', dur=14.0, chapter='Resumen'))

    # duraciones exactas en cuadros
    t = 0
    for sc in S:
        if sc['kind'] == 'play':
            beat = 60.0 / sc['bpm']
            sc['beat'] = beat; sc['bar_dur'] = beat*sc['bpv']
            sc['cin'] = 4*beat                     # cuenta de entrada: 4 pulsos
            sc['dur'] = sc['cin'] + len(sc['bars'])*sc['bar_dur'] + 0.8
        sc['frames'] = int(math.ceil(sc['dur']*FPS))
        sc['t0f'] = t; t += sc['frames']
    return S

# ---------------------------------------------------------------- eventos (audio y luces)
def play_events(sc):
    """lista de (t_local, kind, lane, j, k, ghost, bar_index)"""
    ev = []
    beat = sc['beat']; bpv = sc['bpv']
    for i in range(4):
        ev.append((i*beat, 'metro', 'hi' if i == 0 else 'lo', None, None, False, -1))
    for b, br in enumerate(sc['bars']):
        t0 = sc['cin'] + b*sc['bar_dur']
        for j, cell in enumerate(br['cells']):
            tb = t0 + j*beat
            first = (j == 0 and (bpv == 4 or b % 4 == 0))
            ev.append((tb, 'metro', 'hi' if first else 'lo', None, None, False, b))
            for p in cell:
                d = PAT[p]['div']
                for k in range(d):
                    played = k in (0, d - 1)
                    if played or br['ghost']:
                        ev.append((tb + k/d*beat, 'note', p, j, k, not played, b))
    return ev

# ---------------------------------------------------------------- render de escenas
def lane_alpha_state(sc, br):
    """por linea: (alpha, celdas activas)"""
    st = {}
    for p in ORDER:
        act = [p in c for c in br['cells']] if not br['hidden'] else [False]*len(br['cells'])
        if br['reveal']: act = [p == br['reveal']]*len(br['cells'])
        if br['hidden']: a = 0.55
        elif any(act): a = 1.0
        else: a = 0.30
        st[p] = (a, act)
    return st

def draw_header(ctx, title, sub, bpm=None, counter=None):
    text(ctx, title, 60, 72, 44, TXT, bold=True)
    if sub: text(ctx, sub, 62, 112, 24, MUTED)
    if bpm:
        w = text_w(ctx, 'BPM', 26, True)
        text(ctx, 'BPM', W - 60, 74, 26, MUTED, bold=True, align='r')
        text(ctx, str(bpm), W - 60 - w - 12, 76, 64, GOLD, bold=True, align='r')
    if counter: text(ctx, counter, W - 60, 114, 24, MUTED, align='r')
    ctx.set_source_rgba(*LINE); ctx.rectangle(60, 136, W - 120, 1.5); ctx.fill()

def draw_lanes(ctx, sc, br, bpv, beat_labels=None):
    st = lane_alpha_state(sc, br)
    for i, p in enumerate(ORDER):
        ly = lane_y(i); a, act = st[p]; col = hexc(PAT[p]['color'])
        lab = None
        if sc.get('sounds'):
            lab = {'hh': 'en el hi-hat', 'ride': 'en el ride', 'snare': 'en la caja'}[sc['sounds'][p]]
        draw_lane_label(ctx, p, ly, a, lab)
        for j in range(bpv):
            bn = beat_labels[j] if beat_labels else j + 1
            ca = a if (act[j] or not any(act)) else 0.30
            draw_grid_cell(ctx, p, j, bpv, ly, col, ca, act[j], bn)
            draw_notation(ctx, p, j, bpv, ly, col, ca)

def draw_guides(ctx):
    for p in ORDER:
        P = PAT[p]; x = xpos(0, P['frac'], 1); col = hexc(P['color'])
        ctx.set_source_rgba(*with_alpha(col, 0.55)); ctx.set_line_width(2)
        ctx.set_dash([8, 8]); ctx.move_to(x, LANES_TOP - 4); ctx.line_to(x, lane_y(2) + LANE_H); ctx.stroke()
        ctx.set_dash([])
        text(ctx, P['pct'], x, LANES_TOP - 10, 22, col, bold=True, align='c')

def footer(ctx, s, col=TXT, size=30):
    text(ctx, s, W/2, 1016, size, col, align='c')

def static_play_layer(sc, phase, b):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    paint_bg(ctx)
    bpv = sc['bpv']; nb = len(sc['bars'])
    if phase == 'cin':
        br = sc['bars'][0]
        counter = 'Cuenta de entrada'
    else:
        br = sc['bars'][b]
        counter = (f'Pulso {b+1} / {nb}' if bpv == 1 else f'Compás {b+1} / {nb}')
        if br['note']: counter = br['note'] + '   ·   ' + counter
    draw_header(ctx, sc['sec'], sc['sub'], sc['bpm'], counter)
    labels = None
    if bpv == 1: labels = [((b if b >= 0 else 0) % 4) + 1]
    show = dict(br);
    if phase == 'cin': show = dict(br, hidden=br['hidden'])
    draw_lanes(ctx, sc, show, bpv, labels)
    if sc['guides']: draw_guides(ctx)
    # pie de pagina
    if phase == 'cin':
        footer(ctx, 'Prepárate: cuenta 1, 2, 3, 4...', MUTED)
    elif br['hidden']:
        footer(ctx, '¿Cuál es?  Rectas, swing (tresillo) o saltillo', GOLD, 32)
    elif br['reveal']:
        P = PAT[br['reveal']]
        footer(ctx, f'Respuesta: {P["name"]}  ·  {P["ratio"]}  ·  2ª nota al {P["pct"]}',
               hexc(P['color']), 32)
    elif br['footer']:
        footer(ctx, br['footer'])
    else:
        ps = set().union(*br['cells'])
        if len(ps) == 1:
            p = list(ps)[0]; s = PAT[p]['tip']
            if br['ghost']: s = 'Con la subdivisión completa (suave)  ·  ' + PAT[p]['ratio'] + ' — 2ª nota al ' + PAT[p]['pct']
            footer(ctx, s)
    return surf

def overlay_count(ctx, n, env):
    ctx.set_source_rgba(0.05, 0.06, 0.08, 0.55)
    ctx.rectangle(0, LANES_TOP - 30, W, lane_y(2) + LANE_H - LANES_TOP + 40); ctx.fill()
    size = 230 * (1 + 0.18*env)
    font(ctx, size, True); e = ctx.text_extents(str(n))
    ctx.set_source_rgba(*with_alpha(GOLD, 0.6 + 0.4*env))
    ctx.move_to(W/2 - e[4]/2, 560 + e[3]/2 - 10); ctx.show_text(str(n))

def glow(ctx, x, y, col, env, rmax, a):
    if env <= 0.01: return
    r = rmax*(0.55 + 0.45*env)
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a*env)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    ctx.set_source(g); ctx.arc(x, y, r, 0, 2*math.pi); ctx.fill()

class PlayRenderer:
    def __init__(self, sc):
        self.sc = sc; self.ev = play_events(sc)
        self.key = None; self.bg = None
        self.surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        self.arr = np.ndarray((H, W, 4), np.uint8, buffer=self.surf.get_data())
        self.notes = [e for e in self.ev if e[1] == 'note']
    def frame(self, f):
        sc = self.sc; t = f / FPS
        bpv = sc['bpv']; nb = len(sc['bars'])
        if t < sc['cin']: phase, b = 'cin', -1
        else:
            phase = 'play'; b = min(int((t - sc['cin']) / sc['bar_dur']), nb - 1)
        key = (phase, b)
        if key != self.key:
            self.bg = np.ndarray((H, W, 4), np.uint8, buffer=static_play_layer(sc, phase, b).get_data()).copy()
            self.key = key
        np.copyto(self.arr, self.bg)
        self.surf.mark_dirty()
        ctx = cairo.Context(self.surf)
        beat = sc['beat']
        if phase == 'cin':
            n = int(t / beat); env = math.exp(-(t - n*beat)/0.18)
            overlay_count(ctx, n + 1, env)
        else:
            tl = t - sc['cin']; br = sc['bars'][b]
            end = tl >= nb*sc['bar_dur']
            pos = 1.0 if end else (tl - b*sc['bar_dur'])/sc['bar_dur']
            # luces
            if not br['hidden']:
                st = lane_alpha_state(sc, br)
                for (te, kind, p, j, k, gh, eb) in self.notes:
                    dt = t - te
                    if dt < 0 or dt > 0.5: continue
                    a, act = st[p]
                    if eb != b and dt > 0.25: continue
                    env = math.exp(-dt/0.16)
                    col = hexc(PAT[p]['color']); i = ORDER.index(p); ly = lane_y(i)
                    d = PAT[p]['div']; x = xpos(j, k/d, bpv)
                    if gh:
                        glow(ctx, x, ly + 154, col, env, 30, 0.55)
                    else:
                        glow(ctx, x, ly + 154, col, env, 62, 0.85)
                        glow(ctx, x, ly + 98, col, env, 40, 0.5)
                        ctx.set_source_rgba(1, 1, 1, 0.85*env); ctx.arc(x, ly + 154, 13*(0.6+0.4*env), 0, 2*math.pi); ctx.fill()
            # cursor
            x = xpos(0, 0, bpv) + pos*(xpos(bpv, 0, bpv) - xpos(0, 0, bpv))
            ctx.set_source_rgba(1, 1, 1, 0.85); ctx.set_line_width(3)
            ctx.move_to(x, LANES_TOP - 2); ctx.line_to(x, lane_y(2) + LANE_H); ctx.stroke()
            ctx.move_to(x - 9, LANES_TOP - 14); ctx.line_to(x + 9, LANES_TOP - 14); ctx.line_to(x, LANES_TOP - 2)
            ctx.close_path(); ctx.fill()
        self.surf.flush()
        return self.arr

# ---------------------------------------------------------------- tarjetas fijas
def render_card(sc):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    paint_bg(ctx)
    text(ctx, sc['num'], 160, 400, 90, GOLD, bold=True)
    ctx.set_source_rgba(*GOLD); ctx.rectangle(160, 430, 90, 5); ctx.fill()
    text(ctx, sc['title'], 160, 530, 70, TXT, bold=True)
    y = 610
    for ln in sc['lines']:
        for l2 in wrap(ctx, ln, 34, W - 320):
            text(ctx, l2, 160, y, 34, MUTED); y += 52
    return surf

def mini_icon(ctx, p, x, y, scale=1.0):
    """notacion de un pulso dibujada en (x,y) usando una linea virtual"""
    ctx.save(); ctx.translate(x, y); ctx.scale(scale, scale)
    # reutiliza draw_notation con bpv=1 en un sistema local: GX mapeado
    global GX0, GX1, PADL
    o = (GX0, GX1, PADL); GX0, GX1, PADL = 0, 230, 20
    draw_notation(ctx, p, 0, 1, -98, hexc(PAT[p]['color']), 1.0)
    GX0, GX1, PADL = o
    ctx.restore()

def render_title(sc):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    paint_bg(ctx)
    text(ctx, 'ESTUDIO DE BATERÍA  ·  FIGURAS QUE CUESTA ENTENDER', W/2, 230, 26, GOLD, bold=True, align='c')
    text(ctx, 'Dos corcheas, swing y saltillo', W/2, 340, 88, TXT, bold=True, align='c')
    text(ctx, '¿Dónde cae exactamente la segunda nota?', W/2, 420, 40, MUTED, align='c')
    xs = [W/2 - 520, W/2 - 120, W/2 + 280]
    for x, p in zip(xs, ORDER):
        P = PAT[p]; col = hexc(P['color'])
        ctx.set_source_rgba(*with_alpha(col, 0.08)); rrect(ctx, x - 20, 500, 280, 330, 18); ctx.fill()
        ctx.set_source_rgba(*with_alpha(col, 0.5)); ctx.set_line_width(1.5); rrect(ctx, x - 20, 500, 280, 330, 18); ctx.stroke()
        mini_icon(ctx, p, x + 10, 640, 1.0)
        text(ctx, P['name'], x + 120, 720, 28, TXT, bold=True, align='c')
        text(ctx, P['ratio'], x + 120, 770, 30, col, bold=True, align='c')
        text(ctx, '2ª nota al ' + P['pct'], x + 120, 806, 22, MUTED, align='c')
    text(ctx, 'Varios compases  ·  de 40 a 120 BPM  ·  test de oído al final', W/2, 930, 28, MUTED, align='c')
    return surf

def render_concept(sc):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    paint_bg(ctx)
    draw_header(ctx, 'La clave: siempre se toca la primera y la última',
                'Lo único que cambia es en cuántas partes divides el pulso: 2, 3 o 4')
    fake = dict(sounds={})
    br = dict(cells=[{'R', 'T', 'S'}], ghost=False, hidden=False, reveal=None, footer=None, note=None)
    draw_lanes(ctx, fake, br, 1, [1])
    draw_guides(ctx)
    footer(ctx, 'El swing queda en medio: más tarde que las corcheas rectas, más temprano que el saltillo', GOLD, 29)
    return surf

def render_outro(sc):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    paint_bg(ctx)
    text(ctx, 'Resumen', 160, 190, 70, TXT, bold=True)
    ctx.set_source_rgba(*GOLD); ctx.rectangle(160, 220, 90, 5); ctx.fill()
    y = 330
    rows = [('R', 'Dos corcheas', 'Pulso en 2 partes iguales. Cuenta: 1 y'),
            ('T', 'Tresillo: 1ª y última (swing)', 'Pulso en 3, tocas la 1ª y la 3ª. Cuenta: 1 . a'),
            ('S', 'Saltillo', 'Pulso en 4, tocas la 1ª y la 4ª. Cuenta: 1 . . a')]
    for p, name, desc in rows:
        P = PAT[p]; col = hexc(P['color'])
        ctx.set_source_rgba(*col); rrect(ctx, 160, y - 46, 7, 92, 3); ctx.fill()
        text(ctx, P['ratio'], 200, y, 46, col, bold=True)
        text(ctx, name, 380, y - 6, 38, TXT, bold=True)
        text(ctx, desc + '   ·   2ª nota al ' + P['pct'], 380, y + 36, 26, MUTED)
        y += 150
    lines = ['Si tu swing suena "saltado" y cortado, lo estás tocando como saltillo: llévalo hacia el medio.',
             'En el jazz el swing se relaja según la velocidad, pero para estudiarlo la base es el tresillo.']
    y = 820
    for ln in lines:
        for l2 in wrap(ctx, ln, 30, W - 320):
            text(ctx, l2, 160, y, 30, TXT); y += 46
    return surf

STATIC = {'card': render_card, 'title': render_title, 'concept': render_concept, 'outro': render_outro}

def surf_to_png(surf, path):
    surf.write_to_png(path)

# ---------------------------------------------------------------- audio
def load(path, maxlen):
    import soundfile as sf
    x, sr = sf.read(path, always_2d=True, dtype='float32')
    assert sr == SR
    a = np.abs(x).max(1); on = int(np.argmax(a > a.max()*0.08))
    x = x[max(0, on - 24):]
    n = min(len(x), int(maxlen*SR)); x = x[:n].copy()
    fl = int(0.08*SR); x[-fl:] *= np.linspace(1, 0, fl)[:, None]
    return x

def sample_bank():
    B = {}
    B['snare'] = [load(f'{SMP}/mid/snare/mid_snare_center_vl{v}.flac', 0.9) for v in (29, 30, 31, 32)]
    B['ghost'] = [load(f'{SMP}/mid/snare/mid_snare_center_vl{v}.flac', 0.6) for v in (12, 13, 14)]
    B['hi'] = [load(f'{SMP}/perc/oh/woodblock/woodblock_hi_vl5_rr{r}.wav', 0.35) for r in (1, 2, 3)]
    B['lo'] = [load(f'{SMP}/perc/oh/woodblock/woodblock_lo_vl4_rr{r}.wav', 0.35) for r in (1, 2, 3)]
    B['hh'] = [load(f'{SMP}/mid/hh/mid_hh_closed_vl4_rr{r}.flac', 0.4) for r in (1, 2, 3, 4)]
    B['ride'] = [load(f'{SMP}/mid/ride/mid_ride_ride_vl3_rr{r}.flac', 1.6) for r in (1, 2, 3, 4)]
    G = {'snare': 1.0, 'ghost': 1.0, 'hi': 0.75, 'lo': 0.62, 'hh': 2.6, 'ride': 2.3}
    return B, G

def build_audio(S):
    total = S[-1]['t0f'] + S[-1]['frames']
    buf = np.zeros((int(total/FPS*SR) + SR, 2), np.float32)
    B, G = sample_bank(); rng = random.Random(7)
    def add(name, t, gain=1.0):
        s = rng.choice(B[name]); i = int(round(t*SR))
        buf[i:i+len(s)] += s*G[name]*gain
    for sc in S:
        if sc['kind'] != 'play': continue
        t0 = sc['t0f']/FPS
        for (te, kind, p, j, k, gh, b) in play_events(sc):
            if kind == 'metro': add(p, t0 + te, sc['metro'])
            else:
                snd = sc['sounds'].get(p, 'snare')
                if gh: add('ghost', t0 + te)
                else: add(snd, t0 + te)
    pk = np.abs(buf).max()
    buf *= 0.89/pk
    return buf, total

# ---------------------------------------------------------------- encode
ENC = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-g', '60']

def render_scene(idx_sc):
    idx, sc = idx_sc
    out = f'{OUT}/scene_{idx:03d}.mp4'
    if os.path.exists(out): return out
    tmp = f'{OUT}/tmp_{idx:03d}.mp4'
    if sc['kind'] in STATIC:
        png = f'{OUT}/still_{idx:03d}.png'
        STATIC[sc['kind']](sc).write_to_png(png)
        dur = sc['frames']/FPS
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', png,
               '-vf', f'format=yuv420p,loop=-1:1,trim=duration={dur:.4f}'] + ENC + [tmp]
        subprocess.run(cmd, check=True)
    else:
        r = PlayRenderer(sc)
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}',
               '-r', str(FPS), '-i', '-'] + ENC + ['-frames:v', str(sc['frames']), tmp]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for f in range(sc['frames']):
            p.stdin.write(r.frame(f).tobytes())
        p.stdin.close(); assert p.wait() == 0
    os.rename(tmp, out)
    return out

def still(i, sec, path):
    S = build_timeline(); sc = S[i]
    if sc['kind'] in STATIC: STATIC[sc['kind']](sc).write_to_png(path); return
    r = PlayRenderer(sc); arr = r.frame(int(sec*FPS))
    import cv2; cv2.imwrite(path, arr[:, :, :3])

if __name__ == '__main__':
    if sys.argv[1] == 'list':
        S = build_timeline()
        for i, sc in enumerate(S):
            print(i, sc['kind'], sc.get('sec', sc.get('title', '')), sc.get('bpm', ''), round(sc['dur'], 2), sc['t0f']/FPS)
        print('total', (S[-1]['t0f'] + S[-1]['frames'])/FPS)
    elif sys.argv[1] == 'still':
        still(int(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
    elif sys.argv[1] == 'render':
        from multiprocessing import Pool
        S = build_timeline()
        order = sorted(range(len(S)), key=lambda i: -S[i]['frames'] if S[i]['kind'] == 'play' else 0)
        with Pool(2) as pool:
            for o in pool.imap_unordered(render_scene, [(i, S[i]) for i in order]): print('ok', o, flush=True)
        with open(f'{OUT}/list.txt', 'w') as fh:
            for i in range(len(S)): fh.write(f"file 'scene_{i:03d}.mp4'\n")
        buf, total = build_audio(S)
        import soundfile as sf; sf.write(f'{OUT}/audio.wav', buf[:int(total/FPS*SR)], SR)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/list.txt',
                        '-c', 'copy', f'{OUT}/video_only.mp4'], check=True)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{OUT}/video_only.mp4', '-i', f'{OUT}/audio.wav',
                        '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                        f'{OUT}/final.mp4'], check=True)
        # capitulos
        ch = []
        for sc in S:
            if sc.get('chapter'):
                s = int(sc['t0f']/FPS); ch.append(f"{s//60}:{s%60:02d} {sc['chapter']}")
        open(f'{OUT}/chapters.txt', 'w').write('\n'.join(ch))
        print('\n'.join(ch))
    elif sys.argv[1] == 'audio':
        S = build_timeline(); buf, total = build_audio(S)
        import soundfile as sf; sf.write(f'{OUT}/audio.wav', buf[:int(total/FPS*SR)], SR)
