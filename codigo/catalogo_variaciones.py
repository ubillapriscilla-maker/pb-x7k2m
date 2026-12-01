"""PDF interno: todas las variaciones de orquestación de los redobles publicados hoy, para elegir cuáles van a video."""
import sys, os, json, itertools
sys.argv = sys.argv[:2]
from PIL import Image, ImageDraw
import variaciones as V, serie_d as S, pdf_guia2 as G, pdf_tablaturas as P
W, H, M, F = P.W, P.H, P.M, P.F


def acentos_var(l1, l2, modo):
    ac = [int(c) for c in S.LETRAS[l1]] + [int(c) for c in S.LETRAS[l2]]
    mano = S.digitacion(modo, ac); out = []
    k = sum(ac)
    for asg in itertools.product(["t1", "t2", "t3"], repeat=k):
        it = iter(asg); tamb = [next(it) if a else "s" for a in ac]
        if not S.sin_cruces(mano, tamb): continue
        seq = ["snare" if t == "s" else t for t in tamb]
        tt = [S.POS[t] for t in asg]; d = [b - a for a, b in zip(tt, tt[1:]) if b != a]
        forma = "un solo tom" if not d else "baja" if all(x > 0 for x in d) else "sube" if all(x < 0 for x in d) else "baja y vuelve" if d[0] > 0 else "sube y vuelve"
        out.append(dict(seq=seq, forma=forma, mano=mano, gains=[1.0 if a else S.GHOST for a in ac]))
    return out


GRUPOS = [
    ("GD", "Golpe doble (RRLL RRLL)", "Video de hoy: redoble con golpe doble", "RRLLRRLL", None),
    ("PD", "Paradiddle (RLRR LRLL)", "Video de hoy: redoble con paradiddle sobre pop", "RLRRLRLL", None),
    ("PI", "Paradiddle invertido (RLLR LRRL)", "Para la serie de paradiddle", "RLLRLRRL", None),
    ("AC", "Acentos A + I, la derecha marca los acentos", "Video de hoy: acentos que bajan por los toms", "RLLLRLRL", ("A", "I", "der")),
]
ORDEN_F = ["baja", "sube", "baja y vuelve", "sube y vuelve", "un solo tom", "quieto"]


def todas():
    res = []
    for cod, nom, sub, st, ac in GRUPOS:
        vs = acentos_var(*ac) if ac else [dict(v, mano=st, gains=None) for v in V.variantes(st)]
        vs.sort(key=lambda v: (ORDEN_F.index(v["forma"]), v["seq"]))
        for i, v in enumerate(vs, 1):
            res.append(dict(v, codigo=f"{cod}-{i:02d}", grupo=nom, sub=sub, stick=st))
    return res


def paginas(vs):
    pags = []; im = d = None; y = 0
    grupo = None; n = 1
    for v in vs:
        nuevo = v["grupo"] != grupo
        alto = 56 * len(set(v["seq"])) + 74 + 48 + 70
        if im is None or nuevo or y + alto > H - 150:
            if im is not None: P.pie(d, n); pags.append(im); n += 1
            im, d = P.fondo(); y = 90
            if nuevo:
                grupo = v["grupo"]; cnt = sum(1 for x in vs if x["grupo"] == grupo)
                d.text((M, y), grupo, font=F(48), fill=P.TXT)
                d.text((M, y + 66), f"{cnt} variaciones  ·  {v['sub']}", font=F(26, False), fill=P.MUT); y += 130
        d.text((M, y), v["codigo"], font=F(32), fill=G.AZUL)
        d.text((M + 140, y + 4), v["forma"].capitalize(), font=F(28, False), fill=P.MUT)
        h = {t: "".join("x" if s == t else "-" for s in v["seq"]) for t in V.TAMB if t in v["seq"]}
        y = G.tab_n(d, M, y + 46, W - 2 * M, h, 8, etiq=["3", "e", "y", "a", "4", "e", "y", "a"], manos=list(v["mano"]), gains=v["gains"], rh=40) + 18
    P.pie(d, n); pags.append(im)
    return pags


if __name__ == "__main__":
    vs = todas()
    json.dump(vs, open("/home/claude/work/variaciones.json", "w"), ensure_ascii=False, indent=1)
    from collections import Counter
    print(Counter(v["grupo"] for v in vs))
    p = paginas(vs); p[0].save(sys.argv[1], save_all=True, append_images=p[1:], resolution=150); print(len(p), "paginas")
