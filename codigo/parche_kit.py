"""9 dic 2026: cambia la batería plana de la portada de figuras por la realista (kit2) más chica, sin volver a renderizar."""
import sys, os, subprocess, tempfile
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_chico, figuras as FG

Y_TOP, Y_BOT, Y_KIT, X_CENTRO = 978, 1640, 1020, 465

def _cuadro(v, t):
    p = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", v, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(p, np.uint8).reshape(1920, 1080, 3).astype(int)

def aplicar(entrada, salida, fig, fin_fade=2.0):
    """La portada se desvanece entre 1.85 s y fin_fade (2.0 en figuras normales, 2.15 en las de práctica)."""
    f0 = _cuadro(entrada, 0.3)
    bg = np.repeat(f0[Y_TOP:Y_BOT, 1078:1079], 1080, axis=1).astype(np.uint8)
    parche = Image.fromarray(bg).convert("RGBA")
    kit = kit_chico.imagen(FG.REDOBLE[fig][0])
    parche.alpha_composite(kit, (X_CENTRO - kit.width // 2, Y_KIT - Y_TOP))
    td = tempfile.mkdtemp(); n = 0
    for i in range(int(2.6 * 30)):
        t = i / 30
        a = 1.0 if t < 1.85 else max(0.0, (fin_fade - t) / (fin_fade - 1.85))
        cap = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); p2 = parche.copy(); p2.putalpha(Image.eval(p2.getchannel("A"), lambda x: int(x * a)))
        cap.paste(p2, (0, Y_TOP)); cap.save(os.path.join(td, f"c{i:04d}.png")); n += 1
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", entrada, "-framerate", "30", "-i", os.path.join(td, "c%04d.png"),
                    "-filter_complex", "[0:v][1:v]overlay=0:0:eof_action=pass[v]", "-map", "[v]", "-map", "0:a", "-c:v", "libx264",
                    "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", salida], check=True)
    return salida

if __name__ == "__main__":
    print(aplicar(sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 2.0))
