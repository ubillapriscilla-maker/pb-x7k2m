"""9 dic 2026 (Priscilla): en las portadas de figuras va la misma batería realista de los redobles (kit2), más chica."""
from PIL import Image, ImageFont
import kit2, drumlib as DL

def imagen(hits, escala=0.70, tam_txt=32):
    lien = Image.new("RGBA", (1080, 600), (0, 0, 0, 0))
    col = {v: DL.TEMAS["azul"]["acc"] for v in hits}
    kit2.dibujar(lien, 0, DL.TEMAS["azul"], col, {v: 1.0 for v in hits}, False, False, ImageFont.truetype(DL.BOLD, tam_txt))
    bb = lien.getchannel("A").getbbox(); lien = lien.crop(bb)
    return lien.resize((int(lien.width * escala), int(lien.height * escala)), Image.LANCZOS)

if __name__ == "__main__":
    im = imagen({"snare": 1, "t1": 1, "t2": 1}); print(im.size)
    bg = Image.new("RGB", im.size, (14, 16, 22)); bg.paste(im, (0, 0), im); bg.save("/tmp/kc.png")
