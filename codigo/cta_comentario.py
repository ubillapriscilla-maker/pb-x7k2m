"""10 dic 2026 (Priscilla): en la última vuelta, "Sígueme: mañana otro ejercicio" pasa a una pregunta para comentar,
sin volver a renderizar. Busca dónde aparece el texto, lo tapa con el color de fondo y escribe la pregunta igual de grande."""
import sys, os, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drumlib as DL

TXT = {"m": "¿Te salió? Cuéntame en los comentarios", "e": "¿Te salió el redoble? Cuéntame en los comentarios",
       "f": "¿Te salió el redoble? Cuéntame en los comentarios"}

def _cuadro(v, t):
    p = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", v, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(p, np.uint8).reshape(1920, 1080, 3)

def _dur(v):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v], capture_output=True, text=True).stdout)

def aplicar(entrada, salida, tipo):
    dur = _dur(entrada); fin = _cuadro(entrada, dur - 0.5).astype(int)
    # zona del texto: arriba (y 250-420), donde cambia entre el final y un momento anterior sin "Sígueme"
    y0, y1 = {"m": (325, 388), "e": (262, 306), "f": (262, 306)}[tipo]
    t_s = None
    for k in range(1, 200):
        t = dur - 0.5 - k / 30
        if t < 2.5: break
        a = _cuadro(entrada, t).astype(int)
        if abs(a[y0:y1] - fin[y0:y1]).max(axis=2).max() > 90:   # aquí todavía no estaba el texto
            t_s = t + 1 / 30; antes = a; break
    if t_s is None: raise SystemExit("no encontré la línea en " + entrada)
    dif = abs(antes[y0:y1] - fin[y0:y1]).max(axis=2) > 60
    ys, xs = np.where(dif); top, bot = y0 + ys.min(), y0 + ys.max(); left = xs.min()
    # tamaño de letra que da la misma altura que "Sígueme: mañana otro ejercicio"
    d0 = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    tam = 20
    while True:
        bb = d0.textbbox((0, 0), "Sígueme: mañana otro ejercicio", font=ImageFont.truetype(DL.BOLD, tam + 1))
        if bb[3] - bb[1] > bot - top + 1: break
        tam += 1
    f = ImageFont.truetype(DL.BOLD, tam)
    reg = fin[top:bot + 1, left:]
    br = reg.sum(axis=2); color = tuple(int(c) for c in reg.reshape(-1, 3)[br.argmax()])
    if tipo == "m": color = (255, 196, 61)   # mismo dorado de "VUELTA x DE 3"
    fondo = tuple(int(c) for c in antes[(top + bot) // 2, max(0, left - 6)])
    capa = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    ancho_viejo = xs.max() - xs.min()
    d.rectangle([left - 3, top - 3, min(1040, left + ancho_viejo + 6), bot + 4], fill=fondo + (255,))
    while d.textlength(TXT[tipo], font=f) > 1000 - left: tam -= 1; f = ImageFont.truetype(DL.BOLD, tam)
    bb = d.textbbox((0, 0), "Sígueme", font=f)
    d.text((left - bb[0], top - bb[1]), TXT[tipo], font=f, fill=color)
    td = tempfile.mkdtemp(); png = os.path.join(td, "c.png"); capa.save(png)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", entrada, "-loop", "1", "-i", png, "-filter_complex",
                    f"[0:v][1:v]overlay=0:0:enable='gte(t,{t_s:.3f})':shortest=1[v]", "-map", "[v]", "-map", "0:a", "-c:v", "libx264",
                    "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", salida], check=True)
    return salida, round(t_s, 2), tam

if __name__ == "__main__":
    print(aplicar(sys.argv[1], sys.argv[2], sys.argv[3]))
