"""Serie FIGURAS (9 dic 2026): una figura rítmica de un tiempo (cuartina, galopa, saltillo, síncopa...)
escrita en notación con semicorcheas y, debajo, cómo se ve y suena en la tablatura (1 e y a).
Formato corto que hace loop: portada sobre el compás 1 (solo pulso), luego 2 compases con la figura en la caja."""
import sys, os, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import pretty_midi
import mesa as M, drumlib as DL
W, H, FPS = M.W, M.H, M.FPS
F = M.F; ACC = M.ACC
FIG = {  # casillas 1 e y a; nombre; palabra para contar (una sílaba por golpe); cómo se escribe
    "cuartina": ("XXXX", "Cuartina", ["Rá", "pi", "di", "to"], "4 semicorcheas"),
    "galopa": ("X-XX", "Galopa", ["Ga", "lo", "pa"], "Corchea + 2 semicorcheas"),
    "galopa_inversa": ("XXX-", "Galopa inversa", ["Lo", "pa", "ga"], "2 semicorcheas + corchea"),
    "saltillo": ("X--X", "Saltillo", ["Sal", "to"], "Corchea con puntillo + semicorchea"),
    "saltillo_inverso": ("XX--", "Saltillo inverso", ["To", "sal"], "Semicorchea + corchea con puntillo"),
    "sincopa": ("XX-X", "Síncopa", None, "Semicorchea + corchea + semicorchea"),
}
LAB = ["1", "e", "y", "a"]


def duraciones(s):
    hits = [i for i, c in enumerate(s) if c == "X"]
    return [(h, (hits[k + 1] if k + 1 < len(hits) else 4) - h) for k, h in enumerate(hits)]


def notacion(d, x0, x1, y, s, activo=None, escala=1.0):
    """Dibuja la figura de un tiempo: cabezas en una línea, plicas hacia arriba, barra de corchea y de semicorchea."""
    col = (236, 240, 248); u = (x1 - x0) / 4; hr = 30 * escala; ph = 230 * escala
    d.line([x0 - 40 * escala, y, x1 + 10 * escala, y], fill=(96, 108, 134), width=int(4 * escala))
    notas = duraciones(s); xs = []
    for i, (pos, du) in enumerate(notas):
        cx = x0 + u * pos + u * .35; c = ACC if activo == pos else col
        d.ellipse([cx - hr * 1.25, y - hr * .85, cx + hr * 1.25, y + hr * .85], fill=c)
        sx = cx + hr * 1.15; d.line([sx, y, sx, y - ph], fill=c, width=int(7 * escala)); xs.append((sx, du, c))
        if du == 3: d.ellipse([cx + hr * 1.7, y - 9 * escala, cx + hr * 1.7 + 18 * escala, y + 9 * escala], fill=c)
    bt = 22 * escala; top = y - ph
    if len(xs) > 1:
        d.rectangle([xs[0][0] - 3, top, xs[-1][0] + 3, top + bt], fill=col)
        y2 = top + bt + 16 * escala; hook = 44 * escala
        for i, (sx, du, c) in enumerate(xs):
            if du != 1: continue
            if i + 1 < len(xs) and xs[i + 1][1] == 1: d.rectangle([sx - 3, y2, xs[i + 1][0] + 3, y2 + bt], fill=col)
            elif not (i > 0 and xs[i - 1][1] == 1):
                if i + 1 < len(xs): d.rectangle([sx - 3, y2, sx + hook, y2 + bt], fill=col)
                else: d.rectangle([sx - hook, y2, sx + 3, y2 + bt], fill=col)
    return notas


def portada(cfg):
    if cfg.get("fig") in REDOBLE and not cfg.get("portada_simple"): return portada2(cfg)
    img = M._fondo(); d = ImageDraw.Draw(img); s, nom, pal, esc = FIG[cfg["fig"]]
    tag = "FIGURAS RÍTMICAS  ·  1 TIEMPO"; w = d.textlength(tag, font=F(34))
    d.rounded_rectangle([60, 200, 60 + w + 44, 256], 28, fill=(247, 242, 232)); d.text((82, 208), tag, font=F(34), fill=(16, 18, 24))
    yy = 300
    for ln in cfg["hook"]:
        d.text((60, yy), ln, font=F(96), fill=(240, 244, 251)); yy += 108
    d.rounded_rectangle([60, yy + 14, 220, yy + 26], 6, fill=ACC)
    d.text((60, yy + 52), esc, font=F(40), fill=(168, 180, 204))
    d.rounded_rectangle([60, yy + 130, 880, yy + 560], 30, fill=M.PAN)
    notacion(d, 250, 750, yy + 450, s, escala=1.0)
    if pal: d.text((470, yy + 620), " - ".join(pal), font=F(64), fill=ACC, anchor="mm")
    return img


def frame(cfg, t, step):
    s, nom, pal, esc = FIG[cfg["fig"]]
    img = M._fondo(); d = ImageDraw.Draw(img)
    DL.cinta(d, (nom.upper(), "M"), f"Figura de 1 tiempo  ·  {cfg['bpm']} BPM")
    gs = int(t / step); pos = gs % 4; tiempo = (gs // 4) % 4
    hit = s[pos] == "X"; fase = (t % step) / step
    d.text((70, 340), esc, font=F(40), fill=(168, 180, 204))
    # notación grande
    d.rounded_rectangle([40, 410, 890, 900], 30, fill=M.PAN)
    notas = notacion(d, 230, 730, 790, s, activo=pos if hit else None)
    if pal:
        k = 0
        for (p, du), sil in zip(notas, pal):
            cx = 230 + (730 - 230) / 4 * p + 125 * .35 + 10
            d.text((cx, 860), sil, font=F(46), fill=ACC if (hit and p == pos) else (200, 206, 220), anchor="mm")
    # tablatura de un tiempo: 4 casillas
    d.text((70, 950), "En la tablatura:", font=F(38), fill=(236, 240, 248))
    x0, x1 = 60, 870; cw = (x1 - x0) / 4
    for i in range(4):
        xa = x0 + cw * i; on = s[i] == "X"; now = i == pos
        d.rounded_rectangle([xa + 8, 1010, xa + cw - 8, 1250], 22, fill=(58, 48, 22) if (now and on) else M.PAN,
                            outline=ACC if now else (60, 68, 88), width=5 if now else 2)
        d.text((xa + cw / 2, 1055), LAB[i], font=F(56 if i == 0 else 44), fill=(236, 240, 248) if i == 0 else (150, 162, 186), anchor="mm")
        if on:
            r = 34 + (10 * (1 - fase) if now else 0)
            d.ellipse([xa + cw / 2 - r, 1160 - r, xa + cw / 2 + r, 1160 + r], fill=ACC if now else (236, 240, 248))
        else:
            d.text((xa + cw / 2, 1160), "–", font=F(64), fill=(90, 100, 124), anchor="mm")
    # los 4 tiempos del compás
    d.text((70, 1300), f"Tiempo {tiempo + 1} de 4", font=F(36), fill=ACC)
    for i in range(4):
        cx = 470 + i * 60
        d.ellipse([cx - 14, 1322 - 14, cx + 14, 1322 + 14], fill=ACC if i <= tiempo else None, outline=ACC, width=3)
    d.text((70, 1372), "Caja: golpe en cada casilla marcada  ·  clic = pulso", font=F(26, False), fill=(168, 180, 204))
    return img


def audio(s, step, bars, total, path, intro=1):
    pm = pretty_midi.PrettyMIDI(); dr = pretty_midi.Instrument(0, is_drum=True)
    for b in range(bars):
        for beat in range(4):
            t0 = (b * 16 + beat * 4) * step
            dr.notes.append(pretty_midi.Note(70 if beat == 0 else 50, 76, t0, t0 + .05))
            if b < intro: continue
            for i, c in enumerate(s):
                if c == "X": tt = t0 + i * step; dr.notes.append(pretty_midi.Note(104 if i == 0 else 92, 38, tt, tt + .1))
    pm.instruments.append(dr)
    td = tempfile.mkdtemp(); mid = os.path.join(td, "a.mid"); wav = os.path.join(td, "a.wav"); pm.write(mid)
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.9", "-R", "0", "-C", "0", "-r", "44100", "-F", wav, M.SF2, mid], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-t", f"{total:.3f}", "-af", "loudnorm=I=-16:TP=-1.5", path], check=True)


def render(cfg, out):
    M.set_tema(cfg.get("tema", "azul")); M.FONDO = M._fondo()
    s = FIG[cfg["fig"]][0]; bars = 3; step = 60 / cfg["bpm"] / 4; bar = 16 * step; total = bars * bar
    td = tempfile.mkdtemp(); wav = os.path.join(td, "a.wav"); audio(s, step, bars, total, wav, intro=0)  # 9 dic: suena desde el segundo 0
    por = portada(cfg)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", out],
                         stdin=subprocess.PIPE)
    for k in range(int(round(total * FPS))):
        t = k / FPS
        tp = bar / 2   # 9 dic: la portada dura 2 s (antes un compás de 4 s solo con clic)
        if t < tp:
            fr = por if t < tp - .15 else Image.blend(frame(cfg, t, step), por, max(0, (tp - t) / .15))
        else: fr = frame(cfg, t, step)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()


if __name__ == "__main__":
    out = "/home/claude/work/demo_figuras"; os.makedirs(out, exist_ok=True)
    cfg = dict(fig="galopa", bpm=60, hook=["¿SABES QUÉ", "ES UNA", "GALOPA?"], tema="azul")
    M.set_tema("azul"); M.FONDO = M._fondo()
    st = 60 / 60 / 4
    portada(cfg).save(f"{out}/p.png"); frame(cfg, st * 2.1, st).save(f"{out}/f.png")
    for k in ("saltillo", "sincopa", "galopa_inversa"):
        frame(dict(cfg, fig=k), st * 0.1, st).save(f"{out}/f_{k}.png")


# 9 dic 2026: después de la figura sola, un redoble hecho con esa figura dentro de un ritmo (mismo video).
REDOBLE = {  # (golpes por tambor en los tiempos 3 y 4 = 8 casillas, manos)
    "galopa": ({"snare": "x-xx----", "t1": "----x---", "t2": "------xx"}, "R-RLR-RL", "Caja en el 3, toms en el 4"),
    "cuartina": ({"snare": "xxxx----", "t1": "----xx--", "t2": "------xx"}, "RLRLRLRL", "Caja en el 3, toms en el 4"),
    "galopa_inversa": ({"snare": "xxx-----", "t3": "----xxx-"}, "RLR-RLR-", "Caja en el 3, tom de piso en el 4"),
    "saltillo": ({"snare": "x--x----", "t2": "----x---", "t1": "-------x"}, "R--LR--L", "Caja en el 3, tom 2 y tom 1 en el 4"),
    "saltillo_inverso": ({"snare": "xx------", "t3": "----xx--"}, "RL--RL--", "Caja en el 3, tom de piso en el 4"),
    "sincopa": ({"snare": "xx-x----", "t2": "----x---", "t1": "-----x-x"}, "RL-LRL-L", "Caja en el 3, tom 2 y tom 1 en el 4"),
}


def con_redoble(cfg, out, estilo="rock_basico", bpm=100):
    import serie_e as E
    hits, stick, sub = REDOBLE[cfg["fig"]]
    nom = FIG[cfg["fig"]][1]
    DL.RELLENOS["fig_" + cfg["fig"]] = dict(nombre=f"Redoble con {nom.lower()}", inicio=8, hits=hits, stick=stick, manos_todas=True)
    base = E.cfg_e(13)
    rc = dict(base, estilo=estilo, bpm=bpm, relleno="fig_" + cfg["fig"], rellenos_seq=None, relleno_cada=1, bars=2, un_compas=True,
              sin_portada=True, hook=None, zona_yt=True, sobrio=True, cinta=(f"REDOBLE CON {nom.upper()}", "E"),
              linea2=f"{DL.ESTILOS_TODOS[estilo]['nombre']}  ·  {bpm} BPM  ·  {sub}", cta_final=True)
    td = tempfile.mkdtemp(); a = os.path.join(td, "a.mp4"); b = os.path.join(td, "b.mp4")
    render(cfg, a); DL.render(rc, b)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a, "-i", b, "-filter_complex", "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][x]",
                    "-map", "[v]", "-map", "[x]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", out], check=True)
    return out


def portada2(cfg):
    """9 dic 2026: portada con más gancho: pregunta-reto con la figura en dorado, chips, la figura escrita
    y, debajo, la batería con los tambores del redoble encendidos (de la figura al redoble)."""
    import kit as KIT
    s, nom, pal, esc = FIG[cfg["fig"]]; hits = REDOBLE[cfg["fig"]][0]
    img = M._fondo(); d = ImageDraw.Draw(img)
    tag = "RETO DE REDOBLES  ·  FIGURAS"; w = d.textlength(tag, font=F(34))
    d.rounded_rectangle([60, 190, 60 + w + 44, 246], 28, fill=ACC); d.text((82, 198), tag, font=F(34), fill=(16, 18, 24))
    yy = 280; clave = nom.split()[0].upper()
    for ln in cfg["hook"]:
        x = 60
        for k, pal_ in enumerate(ln.split(" ")):
            limpio = pal_.strip("¿?").upper()
            c = ACC if limpio.startswith(clave[:5]) else (240, 244, 251)
            d.text((x, yy), pal_ + " ", font=F(100), fill=c); x += d.textlength(pal_ + " ", font=F(100))
        yy += 112
    # 9 dic 2026 (v4): la batería dibujada directo sobre el fondo (sin recuadro), con los tambores del redoble encendidos
    import kit as KIT
    hits = REDOBLE[cfg["fig"]][0]
    yv = yy + 18
    if cfg.get("practica"):
        d.text((60, yv), "100 BPM  ·  toca junto con el video", font=F(48), fill=ACC)
    else:
        d.text((60, yv), "60 BPM", font=F(48), fill=(236, 240, 248))
        xa = 60 + d.textlength("60 BPM", font=F(48)) + 24
        d.line([xa, yv + 29, xa + 100, yv + 29], fill=ACC, width=9); d.polygon([(xa + 100, yv + 12), (xa + 136, yv + 29), (xa + 100, yv + 46)], fill=ACC)
        d.text((xa + 156, yv), "100 BPM", font=F(48), fill=ACC)
    y0 = yv + 90
    d.rounded_rectangle([50, y0, 880, y0 + 250], 26, fill=M.PAN)
    notacion(d, 120, 470, y0 + 200, s, escala=0.75)
    u = (470 - 120) / 4
    for pos, du in duraciones(s):
        cx = 120 + u * pos + u * .35; hr = 30 * .75
        d.ellipse([cx - hr * 1.25, y0 + 200 - hr * .85, cx + hr * 1.25, y0 + 200 + hr * .85], fill=ACC)
    cw = 330 / 4
    for i in range(4):
        xa = 530 + cw * i; on = s[i] == "X"
        d.text((xa + cw / 2, y0 + 70), LAB[i], font=F(38 if i == 0 else 32), fill=(236, 240, 248) if i == 0 else (150, 162, 186), anchor="mm")
        if on: d.ellipse([xa + cw / 2 - 24, y0 + 150 - 24, xa + cw / 2 + 24, y0 + 150 + 24], fill=ACC)
        else: d.text((xa + cw / 2, y0 + 150), "–", font=F(54), fill=(90, 100, 124), anchor="mm")
    if pal: d.text((695, y0 + 215), "-".join(pal).upper(), font=F(28), fill=(150, 162, 186), anchor="mm")
    # 9 dic 2026 (Priscilla): la misma batería realista de los redobles, más chica (la plana se veía fea)
    import kit_chico
    kc = kit_chico.imagen(hits); img = img.convert("RGBA"); img.alpha_composite(kc, (465 - kc.width // 2, y0 + 296)); img = img.convert("RGB")
    d = ImageDraw.Draw(img)
    return img


def practica(cfg, out, estilo="rock_basico", bpm=100, bars=4):
    """9 dic 2026 (prueba A/B): versión de práctica pura. El redoble con la figura en todos los compases,
    en bucle y sin cambios de sección (~10 s). La portada de la figura tapa los primeros 2 s mientras ya suena."""
    import serie_e as E
    hits, stick, sub = REDOBLE[cfg["fig"]]; nom = FIG[cfg["fig"]][1]
    DL.RELLENOS["fig_" + cfg["fig"]] = dict(nombre=f"Redoble con {nom.lower()}", inicio=8, hits=hits, stick=stick, manos_todas=True)
    rc = dict(E.cfg_e(13), estilo=estilo, bpm=bpm, relleno="fig_" + cfg["fig"], rellenos_seq=None, relleno_cada=1, bars=bars, un_compas=True,
              sin_portada=True, hook=None, zona_yt=True, sobrio=True, cinta=(f"REDOBLE CON {nom.upper()}", "E"),
              linea2=f"{DL.ESTILOS_TODOS[estilo]['nombre']}  ·  {bpm} BPM  ·  {sub}", cta_final=False)
    td = tempfile.mkdtemp(); b = os.path.join(td, "b.mp4"); png = os.path.join(td, "p.png")
    DL.render(rc, b)
    M.set_tema(cfg.get("tema", "azul")); M.FONDO = M._fondo(); portada(dict(cfg, practica=True)).save(png)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", b, "-loop", "1", "-t", "2.2", "-i", png, "-filter_complex",
                    "[1:v]format=rgba,fade=t=out:st=1.85:d=0.3:alpha=1[p];[0:v][p]overlay=0:0:eof_action=pass[v]",
                    "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "copy", out], check=True)
    return out
