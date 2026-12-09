"""Inicio con movimiento + inglés en la portada de redobles (serie e) y figuras (serie f), sin volver a renderizar.
Sobre la portada (primeros ~2 s) dibuja: 4 puntos de pulso que se encienden con cada tiempo del audio, y debajo de
la etiqueta superior el gancho en inglés, chico y gris. Todo arriba a la izquierda, fuera de las zonas que tapa YouTube.
Uso: python3 arranque.py entrada.mp4 salida.mp4 BPM DURACION "hook en inglés"   (9 dic 2026)"""
import sys, os, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import mesa as M

F = M.F; ACC = (255, 196, 61); GRI = (150, 162, 186)


def capa(t, bpm, hook_en, x_dots=720, y_dots=218, y_en=262, tam_en=28, parche=None):
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    if parche:   # (y, color): tapa "en bucle para practicar" de las portadas de práctica ya renderizadas
        y, col = parche
        d.rectangle([40, y - 4, 1075, y + 70], fill=tuple(col) + (255,))
        d.text((60, y), "100 BPM  ·  toca junto con el video", font=F(48), fill=ACC + (255,))
    beat = 60.0 / bpm; k = int(t / beat); fase = (t - k * beat) / beat
    for i in range(4):
        cx = x_dots + i * 62; on = (k % 4 == i)
        v = max(0.0, 1 - fase * 1.6) if on else 0.0
        col = tuple(int(60 + (c - 60) * v) for c in ACC) if v > 0 else (52, 58, 74)
        r = 15 + 5 * v
        d.ellipse([cx - r, y_dots - r, cx + r, y_dots + r], fill=col + (255,))
        d.text((cx, y_dots + 34), str(i + 1), font=F(20), fill=(130, 140, 162, 255), anchor="mm")
    if hook_en: d.text((72, y_en), hook_en, font=F(tam_en, False), fill=GRI + (255,))
    return img


def aplicar(entrada, salida, bpm, dur, hook_en, **kw):
    td = tempfile.mkdtemp(); n = int(round(dur * 30))
    for i in range(n):
        capa(i / 30, bpm, hook_en, **kw).save(os.path.join(td, f"c{i:04d}.png"))
    fc = (f"[1:v]format=rgba,fade=t=out:st={dur - 0.15:.2f}:d=0.15:alpha=1[o];"
          f"[0:v][o]overlay=0:0:eof_action=pass[v]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", entrada, "-framerate", "30", "-i", os.path.join(td, "c%04d.png"),
                    "-filter_complex", fc, "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", salida], check=True)
    return salida


if __name__ == "__main__":
    a = sys.argv
    print(aplicar(a[1], a[2], float(a[3]), float(a[4]), a[5]))
