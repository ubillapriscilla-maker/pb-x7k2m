"""Cierre en pantalla (9 dic 2026): los Shorts ya no buscan el bucle; al final invitan a ver las rutinas largas
(que son las que suman horas de reproducción). Los videos largos terminan con una pantalla de 20 s pensada
para los elementos de pantalla final de YouTube (video sugerido + suscribirse), que se agregan en YouTube Studio.
Uso: python3 cierre.py short entrada.mp4 salida.mp4   |   python3 cierre.py largo entrada.mp4 salida.mp4"""
import sys, os, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import mesa as M

F = M.F
ACC = (255, 196, 61); BLA = (240, 244, 251); GRI = (150, 162, 186); GRI2 = (112, 124, 148)


def _fondo(w, h):
    img = Image.new("RGB", (w, h)); d = ImageDraw.Draw(img)
    a, b = (16, 22, 36), (8, 10, 16)
    for y in range(h):
        t = y / h; d.line([(0, y), (w, y)], fill=tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3)))
    return img


def tarjeta_short():
    """1080x1920. Todo entre y 300 y y 1400, y hasta x 1000 (zonas seguras de YouTube)."""
    img = _fondo(1080, 1920); d = ImageDraw.Draw(img)
    tag = "¿TE GUSTÓ?"; w = d.textlength(tag, font=F(34))
    d.rounded_rectangle([70, 330, 70 + w + 44, 388], 29, fill=(247, 242, 232)); d.text((92, 339), tag, font=F(34), fill=(16, 18, 24))
    y = 450
    for l in ("PRACTICA", "10 MINUTOS", "CONMIGO"):
        d.text((70, y), l, font=F(104), fill=BLA if l != "10 MINUTOS" else ACC); y += 120
    d.rounded_rectangle([70, y + 20, 230, y + 32], 6, fill=ACC)
    d.text((70, y + 70), "Rutina completa, guiada y sin batería", font=F(40), fill=GRI)
    d.text((70, y + 128), "Practice 10 minutes with me: full routine", font=F(30, False), fill=GRI2)
    yb = y + 250
    d.rounded_rectangle([70, yb, 1000, yb + 230], 30, fill=(24, 29, 42))
    d.text((110, yb + 40), "Está en mi canal:", font=F(42), fill=BLA)
    d.text((110, yb + 104), "toca mi nombre aquí abajo", font=F(42), fill=ACC)
    d.text((110, yb + 166), "It's on my channel: tap my name below", font=F(28, False), fill=GRI2)
    # flecha hacia abajo-izquierda (donde YouTube muestra el nombre del canal)
    ax, ay = 150, yb + 300
    d.polygon([(ax - 34, ay), (ax + 34, ay), (ax, ay + 56)], fill=ACC)
    return img


def tarjeta_largo():
    """1920x1080. Arriba el texto; abajo libre para los elementos de pantalla final de YouTube."""
    img = _fondo(1920, 1080); d = ImageDraw.Draw(img)
    d.text((960, 150), "¡TERMINASTE LA RUTINA DE HOY!", font=F(76), fill=BLA, anchor="mm")
    d.text((960, 232), "You finished today's routine!", font=F(34, False), fill=GRI2, anchor="mm")
    d.text((960, 320), "Mañana repítela y sube 5 BPM, o sigue con la próxima rutina", font=F(40), fill=ACC, anchor="mm")
    d.text((960, 372), "Tomorrow: repeat it 5 BPM faster, or go on to the next routine", font=F(28, False), fill=GRI2, anchor="mm")
    d.text((560, 470), "Siguiente rutina  ·  Next routine", font=F(30), fill=GRI, anchor="mm")
    d.text((1430, 470), "Suscríbete  ·  Subscribe", font=F(30), fill=GRI, anchor="mm")
    d.rounded_rectangle([170, 510, 950, 950], 26, outline=(52, 60, 80), width=3)       # aquí va el video sugerido
    d.ellipse([1250, 560, 1610, 920], outline=(52, 60, 80), width=3)                  # aquí va el botón de suscribirse
    return img


def agregar(tipo, entrada, salida, dur=None):
    tmp = tempfile.mkdtemp(); png = os.path.join(tmp, "c.png")
    (tarjeta_short() if tipo == "short" else tarjeta_largo()).save(png)
    dur = dur or (3.0 if tipo == "short" else 20.0)
    w, h = (1080, 1920) if tipo == "short" else (1920, 1080)
    fc = (f"[0:v]fps=30,format=yuv420p,setsar=1[v0];"
          f"[1:v]scale={w}:{h},fps=30,format=yuv420p,setsar=1,fade=t=in:st=0:d=0.25[v1];"
          f"[0:a]aresample=44100,aformat=channel_layouts=stereo[a0];[2:a]aresample=44100,aformat=channel_layouts=stereo[a1];"
          f"[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", entrada,
                    "-loop", "1", "-t", str(dur), "-i", png,
                    "-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=44100:cl=stereo",
                    "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", salida], check=True)
    return salida


if __name__ == "__main__":
    print(agregar(sys.argv[1], sys.argv[2], sys.argv[3]))
