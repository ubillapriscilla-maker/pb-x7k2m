"""Video PRIVADO de explicación (15 dic 2026): por qué el afrocubano se escribe en 6/8 (y en 12/8).

Pregunta de Priscilla: "abajo hay 4 negras con punto y eso equivale a 6, pero son negras, no corcheas, y arriba hay
mucho más que 8 corcheas". Diapositivas con texto + partitura (con su compás a la vista) + ejemplo que suena, con la
nota que suena en dorado y la cuenta abajo.

Uso: python3 jazz_explica_68.py salida.mp4 [--muestras dir]
"""
import sys, os, json, re, subprocess, tempfile, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import jazz_video as V, jazz_notacion as N

W, H = V.W, V.H
F, ORO, ORO2, CLARO, MUT, PAN, OSC = V.F, V.ORO, V.ORO2, V.CLARO, V.MUT, V.PAN, V.OSC
GM = dict(V.GM)
TAG = "ESTUDIO DE JAZZ  ·  EXPLICACIÓN  ·  6/8"

BELL = (0, 2, 4, 5, 7, 9, 11)
CLAVE = (0, 2, 4, 7, 9)
C6 = ["1", "2", "3", "4", "5", "6"]


def ev(steps, voz, g=0.62, etiquetas=None, x=None):
    out = []
    for j, s in enumerate(steps):
        m = etiquetas[j] if etiquetas else None
        out.append((s, voz, g, m, dict(x)) if x else (s, voz, g, m))
    return out


def corcheas(n, etiquetas=True, voz="hh", fuertes=()):
    return [(k, voz, 0.8 if k in fuertes else 0.55, (C6 * 2)[k] if etiquetas else None) for k in range(n)]


pies12 = lambda: ev((0, 6), "kick", 0.62) + ev((3, 9), "hhp", 0.62)
pies6 = lambda: ev((0,), "kick", 0.62) + ev((3,), "hhp", 0.62)
campana12 = lambda et=True: ev(BELL, "bell", 0.7, ["1", "3", "5", "6", "2", "4", "6"] if et else None)
clave12 = lambda: ev(CLAVE, "aro", 0.72, ["1", "3", "5", "2", "4"])
a68 = lambda evs: [[e for e in evs if e[0] < 6], [(e[0] - 6,) + tuple(e[1:]) for e in evs if e[0] >= 6]]

# ---------------------------------------------------------------- las diapositivas
FILA = lambda etiqueta, compases, G, compas, ppc: dict(etiqueta=etiqueta, compases=compases, G=G, compas=compas, ppc=ppc)
DOCE = dict(G=3, S=12, cuenta=C6 * 2, fuertes={0, 3, 6, 9})

S = [
    dict(titulo="Los dos números del compás", sub="Arriba: cuántas caben  ·  Abajo: qué figura se cuenta",
         lineas=["El número de ABAJO dice qué figura se cuenta: 4 = negra, 8 = corchea.",
                 "El número de ARRIBA dice cuántas de esas figuras caben en un compás.",
                 "4/4 = caben 4 negras. Se cuenta 1, 2, 3, 4."],
         filas=[FILA("4/4  ·  4 negras", [ev((0, 2, 4, 6), "snare", 0.62, ["1", "2", "3", "4"])], 2, "4/4", 8)],
         audio=dict(bpm=70, vueltas=3, G=2, S=8, cuenta=["1", "", "2", "", "3", "", "4", ""], fuertes={0},
                    eventos=ev((0, 2, 4, 6), "snare", 0.62)), lee=14),
    dict(titulo="6/8 y 12/8: aquí se cuentan corcheas", sub="El 8 de abajo = corchea (no dice cuántas notas hay)",
         lineas=["6/8 = caben 6 corcheas. 12/8 = caben 12 corcheas.",
                 "Ojo: el 8 de abajo NO significa 8 notas; dice que la unidad es la corchea.",
                 "Escucha: 12 corcheas en 12/8 suenan igual que 2 compases de 6/8."],
         filas=[FILA("Dos compases de 6/8  ·  6 + 6 corcheas", [corcheas(6, fuertes=(0, 3)), corcheas(6, fuertes=(0, 3))], 3, "6/8", 6),
                FILA("Un compás de 12/8  ·  12 corcheas", [corcheas(12, fuertes=(0, 3, 6, 9))], 3, "12/8", 12)],
         audio=dict(bpm=50, vueltas=2, eventos=corcheas(12, False, fuertes=(0, 3, 6, 9)), **DOCE), lee=15),
    dict(titulo="El puntillo: la negra con puntillo vale 3 corcheas", sub="Negra con puntillo = 3 corcheas = 1 pulso",
         lineas=["La negra vale 2 corcheas. El puntillo le suma la mitad: 2 + 1 = 3 corcheas.",
                 "En 6/8 y 12/8 las corcheas se agrupan de a 3: cada grupo es una negra con puntillo.",
                 "Ese grupo es el PULSO, lo que marcas con el pie. En 12/8 hay 4 pulsos."],
         filas=[FILA("12/8  ·  4 negras con puntillo (los pulsos)", [ev((0, 3, 6, 9), "snare", 0.75, ["pulso 1", "pulso 2", "pulso 3", "pulso 4"])], 3, "12/8", 12),
                FILA("12/8  ·  las mismas 12 corcheas", [corcheas(12, fuertes=(0, 3, 6, 9))], 3, "12/8", 12)],
         audio=dict(bpm=50, vueltas=3, eventos=ev((0, 3, 6, 9), "snare", 0.75) + corcheas(12, False), **DOCE), lee=15),
    dict(titulo="Tu pregunta: las 4 negras con puntillo de abajo", sub="4 negras con puntillo × 3 corcheas = 12 corcheas",
         lineas=["Abajo, el bombo y el pie hi-hat marcan 4 negras con puntillo: los 4 pulsos.",
                 "Cada una vale 3 corcheas: 4 × 3 = 12 corcheas. Llenan justo un compás de 12/8.",
                 "No equivalen a 6: equivalen a 12. Por eso arriba caben 12 corcheas, no 8."],
         filas=[FILA("Los pies  ·  bombo en el 1, pie hi-hat en el 4 de cada grupo", [pies12()], 3, "12/8", 12),
                FILA("Las 12 corcheas, para comparar", [corcheas(12, fuertes=(0, 3, 6, 9))], 3, "12/8", 12)],
         audio=dict(bpm=50, vueltas=3, eventos=pies12() + corcheas(12, False), **DOCE), lee=16),
    dict(titulo="Arriba: la campana toca 7 de las 12 corcheas", sub="Primer grupo: 1, 3, 5, 6  ·  segundo grupo: 2, 4, 6",
         lineas=["La campana no toca las 12 corcheas: toca 7 de ellas.",
                 "Del primer grupo de 6 toca la 1, 3, 5 y 6; del segundo, la 2, 4 y 6.",
                 "Los números bajo la campana dicen en qué corchea cae cada golpe."],
         filas=[FILA("La campana (rombos)", [campana12()], 3, "12/8", 12),
                FILA("Las 12 corcheas, para comparar", [corcheas(12, fuertes=(0, 3, 6, 9))], 3, "12/8", 12)],
         audio=dict(bpm=50, vueltas=4, eventos=campana12(False) + corcheas(12, False), **DOCE), lee=16),
    dict(titulo="¿Por qué se llama 6/8 si el video dice 12/8?", sub="2 compases de 6/8 = 1 compás de 12/8: suenan igual",
         lineas=["Cada grupo de 6 corcheas es un compás de 6/8: por eso el ritmo se llama 6/8 afrocubano.",
                 "Pero la campana necesita 12 corcheas para dar una vuelta completa: 2 compases de 6/8.",
                 "En el video los junté en un compás de 12/8: un compás = una vuelta de la campana."],
         filas=[FILA("Escrito en 6/8  ·  2 compases", a68(campana12(False) + pies12()), 3, "6/8", 6),
                FILA("Escrito en 12/8  ·  1 compás (así está en el video)", [campana12(False) + pies12()], 3, "12/8", 12)],
         audio=dict(bpm=50, vueltas=3, eventos=campana12(False) + pies12(), **DOCE), lee=16),
    dict(titulo="¿Y en 4/4? También se puede, con tresillos", sub="12/8 = 4/4 con un tresillo en cada tiempo",
         lineas=["Cada negra con puntillo del 12/8 equivale a una negra de 4/4 dividida en tresillo.",
                 "Es el mismo sonido escrito de otra forma: en 4/4 hay que poner un 3 sobre cada tiempo.",
                 "El swing (unidad 1) también es así: tresillos sobre 4 tiempos. Por eso se llevan tan bien."],
         filas=[FILA("Escrito en 12/8", [campana12(False) + pies12()], 3, "12/8", 12),
                FILA("Escrito en 4/4 con tresillos  ·  suena igual", [campana12(False) + pies12()], 3, "4/4", 12)],
         audio=dict(bpm=50, vueltas=3, eventos=campana12(False) + pies12(), **DOCE), lee=16),
    dict(titulo="Cómo contarlo mientras tocas", sub="Cuenta 1 2 3 4 5 6 en voz alta; el pie, en el 1 y el 4",
         lineas=["Cuenta en voz alta las corcheas: 1 2 3 4 5 6, 1 2 3 4 5 6.",
                 "El pie va en el 1 y en el 4 de cada grupo: son las 4 negras con puntillo.",
                 "Primero solo pies y voz; después suma la campana; al final, la clave."],
         filas=[FILA("Campana (derecha) y pies", [campana12() + pies12()], 3, "12/8", 12),
                FILA("Clave en el aro (izquierda) y pies", [clave12() + pies12()], 3, "12/8", 12)],
         audio=dict(bpm=50, vueltas=4, eventos=campana12(False) + clave12() + pies12(), **DOCE), lee=14),
    dict(titulo="Lo mismo, un poco más rápido", sub="Sigue contando: 1 2 3 4 5 6, 1 2 3 4 5 6",
         lineas=["Mismo ritmo a 65: campana, clave y pies juntos.",
                 "Si te pierdes, vuelve a contar desde el próximo 1.",
                 "Después vuelve a la unidad 6 y tócalo con la banda."],
         filas=[FILA("Campana (derecha) y pies", [campana12() + pies12()], 3, "12/8", 12),
                FILA("Clave en el aro (izquierda) y pies", [clave12() + pies12()], 3, "12/8", 12)],
         audio=dict(bpm=65, vueltas=6, eventos=campana12(False) + clave12() + pies12(), **DOCE), lee=7),
    dict(titulo="Resumen", sub="Lo que tienes que recordar",
         lineas=["El número de abajo es la figura (8 = corchea); el de arriba, cuántas caben.",
                 "12/8 = 12 corcheas = 4 negras con puntillo: los 4 pulsos que marca el pie.",
                 "La campana toca 7 de esas 12 corcheas; la clave, 5.",
                 "6/8 afrocubano es el nombre del ritmo; 12/8 son dos compases de 6/8 juntos.",
                 "En 4/4 sería lo mismo, con un tresillo en cada tiempo."],
         filas=[], audio=None, lee=22),
]
PORTADA = 13.0


# ---------------------------------------------------------------- tiempo
def linea():
    est = []; t = PORTADA
    est.append((("portada",), 0.0, PORTADA))
    caps = []
    for i, s in enumerate(S):
        caps.append((t, s["titulo"]))
        est.append((("lee", i), t, s["lee"])); t += s["lee"]
        a = s["audio"]
        if a:
            pulso = 60.0 / a["bpm"]; paso = pulso / a["G"]; np_ = a["S"] // a["G"]
            for k in range(np_):
                est.append((("conteo", i, k), t + k * pulso, pulso))
            t += np_ * pulso
            for v in range(a["vueltas"]):
                for st in range(a["S"]):
                    est.append((("toca", i, v, st), t + (v * a["S"] + st) * paso, paso))
            t += a["vueltas"] * a["S"] * paso
            est.append((("lee", i), t, 1.5)); t += 1.5
    return est, caps, t


def eventos_audio():
    out = []; t = PORTADA
    for s in S:
        t += s["lee"]; a = s["audio"]
        if not a:
            continue
        pulso = 60.0 / a["bpm"]; paso = pulso / a["G"]; np_ = a["S"] // a["G"]
        for k in range(np_):
            out.append((t + k * pulso, 9, 76 if k == 0 else 77, 84 if k == 0 else 66, 0.08))
        t += np_ * pulso
        for v in range(a["vueltas"]):
            for (st, voz, g, *_r) in a["eventos"]:
                out.append((t + (v * a["S"] + st) * paso, 9, GM[voz], int(10 + g * 108), 0.2))
        t += a["vueltas"] * a["S"] * paso + 1.5
    return out


def audio(total, salida):
    import mido
    TPB = 960
    mid = mido.MidiFile(ticks_per_beat=TPB); tr = mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=1_000_000, time=0))
    msgs = [(0, mido.Message("program_change", channel=9, program=32)), (0, mido.Message("control_change", channel=9, control=7, value=112)),
            (0, mido.Message("control_change", channel=9, control=91, value=30))]
    for (t, ch, n, v, d) in eventos_audio():
        msgs.append((int(t * TPB), mido.Message("note_on", channel=ch, note=n, velocity=max(1, min(127, v)))))
        msgs.append((int((t + d) * TPB), mido.Message("note_off", channel=ch, note=n, velocity=0)))
    msgs.sort(key=lambda x: (x[0], 0 if x[1].type == "note_off" else 1))
    last = 0
    for tk, m in msgs:
        tr.append(m.copy(time=tk - last)); last = tk
    td = tempfile.mkdtemp(); mp = os.path.join(td, "e.mid"); raw = os.path.join(td, "raw.wav")
    mid.save(mp)
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.55", "-R", "1", "-C", "0", "-r", "44100", "-F", raw, V.SF2, mp], check=True)
    w = wave.open(raw); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, 2).astype(np.float32); w.close()
    n = int(total * 44100)
    x = x[:n] if len(x) >= n else np.vstack([x, np.zeros((n - len(x), 2), np.float32)])
    x *= (0.89 * 32767) / max(1.0, np.abs(x).max())
    w = wave.open(salida, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(44100)
    w.writeframes(x.astype(np.int16).tobytes()); w.close()


# ---------------------------------------------------------------- dibujo
_SVG = {}; _PNG = {}


def sonando(evs, st, pies):
    pasos = [e[0] for e in evs if (e[1] in N.PIES) == pies and e[0] <= st]
    return max(pasos) if pasos else None


def nota_img(fila, box, st=None):
    key = repr((fila["compases"], fila["G"], fila["compas"]))
    if key not in _SVG:
        _SVG[key] = N.svg(fila["compases"], fila["G"], metro=True, compas=fila["compas"])
    s = _SVG[key]; res = ()
    if st is not None:
        bar, k = divmod(st, fila["ppc"])
        if bar < len(fila["compases"]):
            evs = fila["compases"][bar]; res = []
            h = sonando(evs, k, False); p = sonando(evs, k, True)
            if h is not None:
                res.append(f"b{bar}m{h}")
            if p is not None:
                res.append(f"b{bar}p{p}")
    k2 = (key, tuple(res), box)
    if k2 not in _PNG:
        m = re.search(r'width="([\d.]+)px" height="([\d.]+)px"', s)
        w0, h0 = float(m.group(1)), float(m.group(2))
        z = min(4.2, (box[2] - box[0]) / w0, (box[3] - box[1]) / h0)
        _PNG[k2] = N.png(s, w0 * z, resaltar=res, color=CLARO, color_res=ORO)
    return _PNG[k2]


def cabecera(d, titulo, sub):
    w = d.textlength(TAG, font=F(28))
    d.rounded_rectangle([60, 40, 60 + w + 44, 90], 25, fill=(247, 242, 232)); d.text((82, 48), TAG, font=F(28), fill=OSC)
    d.text((60, 108), titulo, font=V.ajusta(d, titulo, 64, 1330), fill=CLARO)
    d.rounded_rectangle([60, 196, 200, 206], 5, fill=ORO)
    d.text((60, 222), sub, font=V.ajusta(d, sub, 36, 1780), fill=ORO2)


def envuelve(d, texto, fuente, ancho):
    lineas, act = [], ""
    for p in texto.split():
        prueba = (act + " " + p).strip()
        if d.textlength(prueba, font=fuente) <= ancho:
            act = prueba
        else:
            lineas.append(act); act = p
    return lineas + [act]


def cuadro(i, fase, k=None, v=None, st=None):
    s = S[i]; a = s["audio"]
    fr = V.fondo().copy(); d = ImageDraw.Draw(fr)
    cabecera(d, s["titulo"], s["sub"])
    if s["filas"]:
        fz = F(33); y = 318
        for linea in s["lineas"]:
            d.ellipse([60, y - 8, 76, y + 8], fill=ORO)
            for t in envuelve(d, linea, fz, 560):
                d.text((94, y), t, font=fz, fill=CLARO, anchor="lm"); y += 46
            y += 26
    else:
        y = 330
        for linea in s["lineas"]:
            d.ellipse([66, y - 9, 82, y + 7], fill=ORO)
            d.text((102, y), linea, font=V.ajusta(d, linea, 44, 1740), fill=CLARO, anchor="lm"); y += 100
    if a:
        bt = f"{a['bpm']} BPM"; bw = d.textlength(bt, font=F(64))
        d.text((W - 60 - bw, 36), bt, font=F(64), fill=ORO)
        unidad = "pulso = negra con puntillo" if a["G"] == 3 else "pulso = negra"
        uw = d.textlength(unidad, font=F(26)); d.text((W - 60 - uw, 112), unidad, font=F(26), fill=MUT)
        estado = {"lee": "Lee primero", "conteo": "Prepárate", "toca": f"Escucha  ·  vuelta {(v or 0) + 1} de {a['vueltas']}"}[fase]
        ew = d.textlength(estado, font=F(30)); d.rounded_rectangle([W - 60 - ew - 44, 156, W - 60, 204], 24, outline=ORO, width=3)
        d.text((W - 60 - ew - 22, 162), estado, font=F(30), fill=ORO2)
    nf = len(s["filas"])
    if nf:
        X0 = 690; y0 = 284; y1 = 968 if a else 1040; hf = (y1 - y0 - 14 * (nf - 1)) / nf
        for j, fila in enumerate(s["filas"]):
            fy = y0 + j * (hf + 14)
            d.rounded_rectangle([X0, fy, W - 40, fy + hf], 22, fill=PAN)
            d.text((X0 + 24, fy + 12), fila["etiqueta"], font=V.ajusta(d, fila["etiqueta"], 28, W - X0 - 110), fill=ORO2)
            box = (X0 + 30, int(fy + 52), W - 70, int(fy + hf - 10))
            img = nota_img(fila, box, st if fase == "toca" else None)
            fr.paste(img, (int(box[0] + (box[2] - box[0] - img.width) / 2), int(box[1] + (box[3] - box[1] - img.height) / 2)), img)
        d = ImageDraw.Draw(fr)
    if a:
        cu = a["cuenta"]; n = len(cu); x0, x1 = 300, W - 300; cw = (x1 - x0) / n
        d.text((60, 1022), "Cuenta:", font=F(32), fill=MUT, anchor="lm")
        for j, c in enumerate(cu):
            cx = x0 + cw * (j + 0.5); on = fase == "toca" and j == st
            fuerte = j in a["fuertes"]
            if on:
                d.ellipse([cx - 30, 1022 - 30, cx + 30, 1022 + 30], fill=ORO)
            if c:
                d.text((cx, 1022), c, font=F(44 if fuerte else 34), fill=OSC if on else (CLARO if fuerte else MUT), anchor="mm")
            elif on:
                d.text((cx, 1022), "·", font=F(40), fill=OSC, anchor="mm")
    if fase == "conteo":
        np_ = a["S"] // a["G"]
        ov = Image.new("RGBA", (W, H), (4, 6, 10, 200)); fr = Image.alpha_composite(fr.convert("RGBA"), ov).convert("RGB")
        d = ImageDraw.Draw(fr)
        d.text((W / 2, 380), f"PREPÁRATE  ·  {a['bpm']} BPM", font=F(66), fill=ORO, anchor="mm")
        for j in range(np_):
            cx = W / 2 + (j - (np_ - 1) / 2) * 220; on = j <= k
            d.ellipse([cx - 85, 600 - 85, cx + 85, 600 + 85], fill=ORO if on else None, outline=ORO, width=5)
            d.text((cx, 600), str(j + 1), font=F(110), fill=OSC if on else ORO2, anchor="mm")
        d.text((W / 2, 780), "Los clics marcan los pulsos", font=F(40), fill=CLARO, anchor="mm")
    return fr


def portada(caps):
    fr = V.fondo().copy(); d = ImageDraw.Draw(fr)
    w = d.textlength(TAG, font=F(32))
    d.rounded_rectangle([160, 110, 160 + w + 52, 168], 29, fill=(247, 242, 232)); d.text((186, 118), TAG, font=F(32), fill=OSC)
    t = "¿Por qué el afrocubano se escribe en 6/8?"
    d.text((160, 200), t, font=V.ajusta(d, t, 84, 1600), fill=CLARO)
    d.rounded_rectangle([160, 314, 340, 326], 6, fill=ORO)
    b = "Tu duda: abajo hay 4 negras con puntillo y arriba muchas más que 8 corcheas. Aquí va paso a paso."
    d.text((160, 350), b, font=V.ajusta(d, b, 36, 1600), fill=MUT)
    y = 440
    for (t0, nom) in caps:
        m, ss = divmod(int(t0), 60)
        d.text((160, y), f"{m:02d}:{ss:02d}", font=F(38), fill=ORO); d.text((330, y), nom, font=F(38), fill=CLARO); y += 58
    return fr


def dibuja(clave, caps):
    if clave[0] == "portada":
        return portada(caps)
    if clave[0] == "lee":
        return cuadro(clave[1], "lee")
    if clave[0] == "conteo":
        return cuadro(clave[1], "conteo", k=clave[2])
    return cuadro(clave[1], "toca", v=clave[2], st=clave[3])


def main(salida, muestras=None):
    est, caps, total = linea()
    print(f"{total/60:.1f} min, {len(est)} estados", flush=True)
    json.dump(dict(total=total, capitulos=caps), open(os.path.splitext(salida)[0] + "_capitulos.json", "w"), ensure_ascii=False, indent=1)
    if muestras:
        os.makedirs(muestras, exist_ok=True)
        el = [("portada",)] + [("lee", i) for i in range(len(S))] + [("toca", i, 0, 5) for i in range(len(S)) if S[i]["audio"]] + [("conteo", 1, 1)]
        for c in el:
            dibuja(c, caps).save(os.path.join(muestras, "_".join(map(str, c)) + ".jpg"), quality=88)
        print("muestras", len(el)); return
    work = os.path.splitext(salida)[0] + "_frames"; os.makedirs(work, exist_ok=True)
    wav = os.path.splitext(salida)[0] + ".wav"; audio(total, wav)
    lista = os.path.join(work, "lista.txt"); hechos = set()
    with open(lista, "w") as f:
        for c, t0, dur in est:
            ruta = os.path.join(work, "_".join(map(str, c)) + ".jpg")
            if c not in hechos:
                if not os.path.exists(ruta):
                    dibuja(c, caps).save(ruta, quality=90)
                hechos.add(c)
            f.write(f"file '{ruta}'\nduration {dur:.6f}\n")
        f.write(f"file '{ruta}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista, "-i", wav,
                    "-vf", f"fps={V.FPS}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "30", "-tune", "stillimage",
                    "-pix_fmt", "yuv420p", "-g", "120", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100",
                    "-c:a", "aac", "-b:a", "128k", "-t", f"{total:.3f}", "-movflags", "+faststart", salida], check=True)
    print("listo", salida, flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[a.index("--muestras") + 1] if "--muestras" in a else None)
