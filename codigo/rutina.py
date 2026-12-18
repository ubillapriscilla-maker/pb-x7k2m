"""Videos largos tipo RUTINA GUIADA (9 dic 2026), horizontales para ver en la TV.
Bloques de ejercicios de manos (sin batería) con conteo entre bloques, barra de progreso de la rutina,
pads L/R grandes y la línea de 16 notas con acentos en dorado."""
import sys, os, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import mesa as M, serie_m as S
W, H, FPS = 1920, 1080, 30
F = M.F; ACC = M.ACC; CL = (236, 240, 248); MUT = (150, 162, 186); PAN = (20, 25, 37)
LAB = [x for n in "1234" for x in (n, "e", "y", "a")]


def fondo():
    import numpy as np
    t = np.linspace(0, 1, H)[:, None, None]
    a = np.array((6, 8, 14)) * (1 - t) + np.array((14, 19, 32)) * t
    return Image.fromarray(a.repeat(W, 1).astype("uint8"), "RGB")


FONDO = None


def cabecera(d, titulo, bloques, ib, resto):
    d.rounded_rectangle([60, 36, 60 + d.textlength("RUTINA GUIADA  ·  SIN BATERÍA", font=F(28)) + 40, 84], 24, fill=ACC)
    d.text((80, 44), "RUTINA GUIADA  ·  SIN BATERÍA", font=F(28), fill=(16, 18, 24))
    d.text((60 + d.textlength("RUTINA GUIADA  ·  SIN BATERÍA", font=F(28)) + 64, 48), "Guided routine  ·  no drum kit", font=F(26), fill=MUT)
    d.text((60, 100), titulo, font=F(60), fill=CL)
    # progreso de la rutina
    x = 60; wtot = 1800; n = len(bloques); wb = (wtot - 10 * (n - 1)) / n
    for i, b in enumerate(bloques):
        xa = x + i * (wb + 10)
        d.rounded_rectangle([xa, 190, xa + wb, 204], 7, fill=ACC if i < ib else ((255, 214, 120) if i == ib else (44, 52, 70)))
        d.text((xa, 214), b, font=F(24), fill=ACC if i == ib else MUT)



PIE = (120, 205, 225)   # color de los pies (hi-hat y bombo), distinto del dorado de los acentos


def pies_txt(p):
    def tiempos(st): return " y ".join(str(x // 4 + 1) for x in st)
    partes = []
    if p.get("hh"): partes.append(f"hi-hat en {tiempos(p['hh'])}")
    if p.get("bombo"): partes.append(f"bombo en {tiempos(p['bombo'])}")
    return "  +  ".join(partes)


def pad(img, cx, cy, r, m, br, acc):
    d = ImageDraw.Draw(img)
    base = (40, 46, 60); c = ACC if (acc and br > 0) else CL
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=base, outline=(70, 80, 100), width=6)
    if br > 0:
        rr = r - 18; col = tuple(int(base[k] + (c[k] - base[k]) * br) for k in range(3))
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col)
    d.text((cx, cy), m, font=F(int(r * .9)), fill=(16, 18, 24) if br > .5 else (120, 132, 156), anchor="mm")


def cuadro(blk, t, bloques, ib, resto, conteo=None):
    img = FONDO.copy(); d = ImageDraw.Draw(img)
    cabecera(d, blk["nombre"], bloques, ib, resto)
    notas = blk["notas"]; step = 60 / blk["bpm"] / 4; gs = int(t / step); cur = gs % 16; fase = (t % step) / step
    vuelta = gs // 16 + 1
    d.text((60, 260), f"{blk['bpm']} BPM", font=F(110), fill=ACC)
    d.text((60, 392), blk["sub"], font=F(34), fill=MUT)
    if blk.get("en"): d.text((60, 438), blk["en"], font=F(30, False), fill=(120, 132, 156))
    if blk.get("reto"):          # 18 dic 2026: reto con contador de vueltas
        d.text((60, 490), f"RETO: {blk['reto']} vueltas seguidas sin equivocarte", font=F(40), fill=ACC)
        if blk.get("vuelta"):
            d.text((60, 540), f"Vuelta {blk['vuelta']} de {blk['reto']}", font=F(44), fill=CL)
    elif blk.get("etapa"): d.text((60, 490), blk["etapa"], font=F(40), fill=CL)
    if blk.get("ahora"):          # mezclas: qué ejercicio va en este compás
        d.text((60 + (d.textlength(f"Vuelta {blk['vuelta']} de {blk['reto']}", font=F(44)) + 40 if blk.get("vuelta") else 0), 545),
               blk["ahora"], font=F(30), fill=(255, 214, 120))
    # pads
    m, g = notas[cur]
    for mm, cx in (("L", 1180), ("R", 1600)):
        br = max(0.0, 1 - fase * 1.6) if (m == mm) else 0.0
        pad(img, cx, 400, 150, mm, br, g >= .95)
    d = ImageDraw.Draw(img)
    # línea de 16 notas + debajo la escritura en semicorcheas (9 dic 2026: para ir entendiendo la figura)
    x0, x1 = 60, 1860; cw = (x1 - x0) / 16; y0 = 600
    d.rounded_rectangle([40, y0 - 20, 1880, y0 + 445], 26, fill=PAN)
    import figuras as G
    for bt in range(4):
        sb = "".join("X" if notas[bt * 4 + k][0] != "-" else "-" for k in range(4))
        xa = x0 + cw * bt * 4
        G.notacion(d, xa + .15 * cw, xa + 4.15 * cw, y0 + 410, sb, activo=(cur % 4) if cur // 4 == bt and notas[cur][0] != "-" else None, escala=.55)
    pies = blk.get("pies")          # 18 dic 2026: pie izquierdo (hi-hat) y pie derecho (bombo)
    if pies:
        d.text((1860, y0 - 50), "Pies: " + pies_txt(pies), font=F(28), fill=PIE, anchor="ra")
    elif not blk.get("ahora"):
        d.text((1860, y0 - 50), "Abajo, escrito: 4 semicorcheas = 1 tiempo  ·  4 sixteenths = 1 beat", font=F(26), fill=MUT, anchor="ra")
    Y = dict(acc=78, cir=138, mano=206) if pies else dict(acc=90, cir=160, mano=250)
    for s in range(16):
        cx = x0 + cw * s + cw / 2; big = s % 4 == 0
        d.text((cx, y0 + 30), LAB[s], font=F(46 if big else 32), fill=CL if big else (110, 122, 146), anchor="mm")
        if s % 4 == 0 and s: d.line([x0 + cw * s, y0 + 5, x0 + cw * s, y0 + 300], fill=(70, 80, 104), width=3)
        if pies:
            suena = s == cur
            if s in pies.get("hh", []):
                d.rounded_rectangle([cx - 38, y0 + 242, cx + 38, y0 + 280], 10, fill=PIE if suena else None, outline=PIE, width=3)
                d.text((cx, y0 + 261), "HH", font=F(26), fill=(16, 18, 24) if suena else PIE, anchor="mm")
            if s in pies.get("bombo", []):
                d.ellipse([cx - 20, y0 + 241, cx + 20, y0 + 281], fill=PIE if suena else None, outline=PIE, width=3)
                d.text((cx, y0 + 261), "B", font=F(26), fill=(16, 18, 24) if suena else PIE, anchor="mm")
        mm, g = notas[s]
        if mm == "-": d.text((cx, y0 + Y["cir"]), "–", font=F(60), fill=(80, 90, 114), anchor="mm"); continue
        fuerte = g >= .95; r = 30 if fuerte else 18; c = ACC if fuerte else CL; yc = y0 + Y["cir"]
        if fuerte: d.text((cx, y0 + Y["acc"]), ">", font=F(50), fill=ACC, anchor="mm")
        if s <= cur: d.ellipse([cx - r, yc - r, cx + r, yc + r], fill=c)
        else: d.ellipse([cx - r, yc - r, cx + r, yc + r], outline=c, width=4)
        if s == cur: d.ellipse([cx - r - 10, yc - 10 - r, cx + r + 10, yc + 10 + r], outline=(255, 255, 255), width=4)
        d.text((cx, y0 + Y["mano"]), mm, font=F(44), fill=c if (fuerte or s <= cur) else (120, 132, 156), anchor="mm")
    if pies:
        d.text((60, 1050), "Dorado = golpe fuerte   ·   R / L = mano derecha / izquierda   ·   HH = pie izquierdo (hi-hat)   ·   B = pie derecho (bombo)", font=F(26, False), fill=MUT)
    else:
        d.text((60, 1050), "Dorado = golpe fuerte (gold = accent)   ·   R = mano derecha (right hand)   ·   L = mano izquierda (left hand)", font=F(26, False), fill=MUT)
    if conteo:
        ov = Image.new("RGBA", (W, H), (4, 6, 10, 225)); img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"); d = ImageDraw.Draw(img)
        d.text((W / 2, 220), "SIGUIENTE  ·  NEXT", font=F(40), fill=MUT, anchor="mm")
        d.text((W / 2, 310), blk["nombre"], font=F(80), fill=CL, anchor="mm")
        if blk.get("en"): d.text((W / 2, 392), blk["en"], font=F(38, False), fill=MUT, anchor="mm")
        d.text((W / 2, 460), f"{blk['bpm']} BPM  ·  {blk['sub']}", font=F(40), fill=ACC, anchor="mm")
        if blk.get("pies"): d.text((W / 2, 528), "Pies: " + pies_txt(blk["pies"]), font=F(38), fill=PIE, anchor="mm")
        for i in range(4):
            cx = W / 2 + (i - 1.5) * 200; on = i < conteo
            d.ellipse([cx - 75, 640 - 75, cx + 75, 640 + 75], fill=ACC if on else None, outline=ACC, width=5)
            d.text((cx, 640), str(i + 1), font=F(96), fill=(16, 18, 24) if on else (255, 214, 120), anchor="mm")
    return img



def portada_hook(hook, t):
    """Gancho del inicio: la pregunta en grande mientras ya suena el ejercicio estrella (18 dic 2026)."""
    img = FONDO.copy(); d = ImageDraw.Draw(img)
    tag = "RUTINA GUIADA  ·  SIN BATERÍA"
    d.rounded_rectangle([120, 120, 120 + d.textlength(tag, font=F(30)) + 48, 172], 26, fill=ACC)
    d.text((144, 128), tag, font=F(30), fill=(16, 18, 24))
    y = 230
    for k, l in enumerate(hook["lineas"]):
        d.text((120, y), l, font=F(110), fill=ACC if k == len(hook["lineas"]) - 1 else CL); y += 135
    d.text((120, y + 30), hook["sub"], font=F(42), fill=MUT)
    if hook.get("en"): d.text((120, y + 90), hook["en"], font=F(32, False), fill=(120, 132, 156))
    notas = hook["notas"]; step = 60 / hook["bpm"] / 4; gs = int(t / step); cur = gs % 16; fase = (t % step) / step
    m, g = notas[cur]
    for mm, cx in (("L", 1360), ("R", 1700)):
        br = max(0.0, 1 - fase * 1.6) if (m == mm) else 0.0
        pad(img, cx, 820, 130, mm, br, g >= .95)
    return img


def _audio(notas, bpm, compases, conteo, path):
    import pretty_midi
    step = 60 / bpm / 4; bar = 16 * step; tot = bar * compases
    pm = pretty_midi.PrettyMIDI(); dr = pretty_midi.Instrument(0, is_drum=True)
    for k in range(compases):
        for s_, (m, g) in enumerate(notas):
            t0 = k * bar + s_ * step
            if s_ % 4 == 0: dr.notes.append(pretty_midi.Note(80 if (s_ == 0 or conteo) else 45, 76 if conteo else 33, t0, t0 + .05))
            if not conteo and m != "-": dr.notes.append(pretty_midi.Note(int(120 if g >= .95 else 70), 37, t0, t0 + .1))
    pm.instruments.append(dr); td = tempfile.mkdtemp(); mid = os.path.join(td, "a.mid"); raw = os.path.join(td, "r.wav"); pm.write(mid)
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.9", "-R", "0", "-C", "0", "-r", "44100", "-F", raw, M.SF2, mid], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-t", f"{tot:.3f}", "-af", "volume=2.0", "-ar", "44100", "-ac", "2", path], check=True)
    return tot


def _seg(frames, n, wav, out):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", "-g", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", out], stdin=subprocess.PIPE)
    for k in range(n): p.stdin.write(frames(k / FPS).tobytes())
    p.stdin.close(); p.wait()


def _audio_total(eventos, tot, path):
    """eventos: (t0, nota_midi, velocidad). Un solo audio continuo, sin cortes entre compases."""
    import pretty_midi
    pm = pretty_midi.PrettyMIDI(); dr = pretty_midi.Instrument(0, is_drum=True)
    for t0, n, v in eventos: dr.notes.append(pretty_midi.Note(v, n, t0, t0 + .08))
    pm.instruments.append(dr); td = tempfile.mkdtemp(); mid = os.path.join(td, "a.mid"); raw = os.path.join(td, "r.wav"); pm.write(mid)
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.9", "-R", "0", "-C", "0", "-r", "44100", "-F", raw, M.SF2, mid], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-t", f"{tot:.3f}", "-af", "volume=2.0", "-ar", "44100", "-ac", "2", path], check=True)


def render(titulo, bloques_def, out, seg_etapa=45, hook=None):
    """bloques_def: dicts con corto, nombre, sub, notas y bpms (lista de tempos, una etapa por tempo).
    18 dic 2026: un tempo puede ser ("reto", bpm, vueltas) = etapa de reto con contador; un bloque puede traer
    "compases" (lista de patrones, uno por compás, en ciclo) y "nombres_compas"; hook = portada con sonido.
    El audio se genera como una sola pista continua y el video en una sola pasada, para que el pulso
    nunca se corra al repetir el compás."""
    global FONDO
    M.set_tema("azul"); FONDO = fondo()
    nombres = [b["corto"] for b in bloques_def]
    tramos = []; eventos = []; t = 0.0

    def tocar(notas, t0b, step, pies=None):
        for st in (pies or {}).get("hh", []): eventos.append((t0b + st * step, 44, 92))
        for st in (pies or {}).get("bombo", []): eventos.append((t0b + st * step, 36, 108))
        for s_, (m, g) in enumerate(notas):
            t0 = t0b + s_ * step
            if s_ % 4 == 0: eventos.append((t0, 33, 80 if s_ == 0 else 45))
            if m != "-": eventos.append((t0, 37, int(120 if g >= .95 else 70)))

    if hook:
        step = 60 / hook["bpm"] / 4; bar = 16 * step
        for k in range(hook.get("compases_n", 2)): tocar(hook["notas"], t + k * bar, step, hook.get("pies"))
        tramos.append(("p", t, hook.get("compases_n", 2) * bar, hook, -1, bar)); t += hook.get("compases_n", 2) * bar
    for ib, b in enumerate(bloques_def):
        comps = b.get("compases") or [b["notas"]]
        normales = [x for x in b["bpms"] if not isinstance(x, tuple)]
        for ie, et in enumerate(b["bpms"]):
            reto = et[2] if isinstance(et, tuple) else None
            bpm = et[1] if reto else et
            blk = dict(b, bpm=bpm, notas=comps[0], reto=reto,
                       etapa=f"Tempo {ie + 1} de {len(normales)}  ·  {ie + 1} of {len(normales)}" if not reto else None)
            step = 60 / bpm / 4; bar = 16 * step
            if reto:
                sig = dict(blk, nombre=f"Reto: {reto} vueltas a {bpm} BPM", en=f"Challenge: {reto} clean rounds at {bpm} BPM")
            else:
                sig = dict(blk, nombre=b["nombre"] if ie == 0 else f"Sube a {bpm} BPM", en=b.get("en") if ie == 0 else f"Speed up to {bpm} BPM")
            for q in range(4): eventos.append((t + q * 4 * step, 76, 80))
            tramos.append(("c", t, bar, sig, ib, bar)); t += bar
            reps = reto or max(2, round(seg_etapa / bar))
            if len(comps) > 1: reps = -(-reps // len(comps)) * len(comps)
            for k in range(reps): tocar(comps[k % len(comps)], t + k * bar, step, b.get("pies"))
            tramos.append(("e", t, reps * bar, blk, ib, bar)); t += reps * bar
    total = t
    td = tempfile.mkdtemp(); wav = os.path.join(td, "a.wav"); _audio_total(eventos, total, wav)
    dt = (f"drawtext=fontfile={M.BOLD}:fontsize=30:fontcolor=0x96A2BA:x=w-60-tw:y=120:"
          f"text='Quedan · Time left  %{{eif\\:floor(({total:.2f}-t)/60)\\:d}}\\:%{{eif\\:mod(floor({total:.2f}-t),60)\\:d\\:2}}'")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                          "-vf", dt, "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", "-g", "60",
                          "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-16:TP=-1.5", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    nfr = int(round(total * FPS)); it = 0; cache = {}
    for k in range(nfr):
        tg = k / FPS
        while it + 1 < len(tramos) and tg >= tramos[it + 1][1]: it += 1
        tipo, t0, dur, blk, ib, bar = tramos[it]; tl = tg - t0
        if tipo == "c":
            conteo = min(4, int(tl / (bar / 4)) + 1); key = (it, conteo)
            if key not in cache: cache = {key: cuadro(blk, 0.0, nombres, ib, 0, conteo=conteo).tobytes()}
        elif tipo == "p":
            tb = tl % bar; key = (it, int(tb * FPS * 2))
            if key not in cache:
                if len(cache) > 400: cache = {}
                cache[key] = portada_hook(blk, tb).tobytes()
        else:
            tb = tl % bar; kb = int(tl // bar); comps = blk.get("compases")
            b2 = blk
            if comps:
                j = kb % len(comps); nc = blk.get("nombres_compas") or []
                b2 = dict(blk, notas=comps[j])
                if nc: b2["ahora"] = f"Ahora: {nc[j]}   ·   después: {nc[(j + 1) % len(nc)]}"
            if blk.get("reto"): b2 = dict(b2, vuelta=min(kb + 1, blk["reto"]))
            key = (it, kb % len(comps) if comps else 0, kb if blk.get("reto") else 0, int(tb * FPS * 2))
            if key not in cache:
                if len(cache) > 400: cache = {}
                cache[key] = cuadro(b2, tb, nombres, ib, 0).tobytes()
        p.stdin.write(cache[key])
    p.stdin.close(); p.wait()
    return out, total


def miniatura(linea1, linea2, bpm_txt, minutos, out, linea_en="Daily hand routine  ·  no drum kit"):
    """Miniatura 1280x720 de la rutina: fondo oscuro, dorado como único acento."""
    global FONDO
    M.set_tema("azul"); FONDO = fondo()
    img = FONDO.copy().resize((1280, 720)); d = ImageDraw.Draw(img)
    d.rounded_rectangle((50, 46, 560, 104), 29, fill=ACC)
    d.text((305, 75), "RUTINA DIARIA · SIN BATERÍA", font=F(30), fill=(12, 14, 20), anchor="mm")
    d.text((50, 150), linea1, font=F(96), fill=CL)
    d.text((50, 262), linea2, font=F(96), fill=ACC)
    d.text((50, 372), linea_en, font=F(40), fill=MUT)
    d.text((50, 440), bpm_txt, font=F(58), fill=CL)
    d.text((50, 522), "Practica conmigo hasta el final", font=F(36), fill=MUT)
    d.text((50, 568), "Practice with me to the end", font=F(32, False), fill=MUT)
    for mm, cx in (("L", 900), ("R", 1120)):
        pad(img, cx, 560, 105, mm, 1.0 if mm == "R" else 0.0, mm == "R")
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((1010, 50, 1230, 170), 20, fill=(20, 24, 34), outline=ACC, width=4)
    d.text((1120, 95), f"{minutos}", font=F(64), fill=ACC, anchor="mm")
    d.text((1120, 148), "MINUTOS · MIN", font=F(24), fill=CL, anchor="mm")
    img.convert("RGB").save(out, quality=90)
    return out
