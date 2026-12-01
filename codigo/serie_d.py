"""Serie D: redobles creativos hechos con los ejercicios de acentos y digitaciones (letras A-P de la pagina que paso Priscilla).
Cada letra = 4 semicorcheas con una mascara de acentos, repetida en los 4 tiempos del compas.
Digitaciones de la pagina: 1) manos alternadas (parte con la derecha), 2) derecha guia (acentos con R, suaves con L),
3) alternadas partiendo con la izquierda, 4) izquierda guia (acentos con L, suaves con R).
Idea de Priscilla: usar la mitad de un ejercicio (2 tiempos = 8 notas), primera mitad de una letra + segunda mitad de otra,
y llevar los acentos a los toms respetando R/L y la posicion de cada tambor para que las manos no se crucen."""
import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drumlib as D
from drumlib import pat

# mascara de acentos por letra (posicion 1..4 dentro de cada grupo de 4 semicorcheas), segun los recuadros de la pagina
LETRAS = {"A": "1000", "B": "0100", "C": "0010", "D": "0001", "E": "1100", "F": "0110", "G": "0011", "H": "1001",
          "I": "1010", "J": "0101", "K": "1110", "L": "0111", "M": "1011", "N": "1101", "O": "1111", "P": "0000"}
POS = {"s": 0, "t1": 1, "t2": 2, "t3": 3}   # de izquierda a derecha, vistos desde el baterista: caja, tom 1, tom 2, tom de piso
ORDEN_TOMS = {"bajando": ["t1", "t2", "t3"], "subiendo": ["t3", "t2", "t1"], "tom1": ["t1"], "tom2": ["t2"], "piso": ["t3"]}
GHOST = 0.38


def digitacion(modo, acentos):
    """acentos: lista de 0/1 de 8 notas. Devuelve 8 letras R/L."""
    if modo == "alt":      return ["RL"[i % 2] for i in range(len(acentos))]
    if modo == "alt_izq":  return ["LR"[i % 2] for i in range(len(acentos))]
    if modo == "der":      return ["R" if a else "L" for a in acentos]
    if modo == "izq":      return ["L" if a else "R" for a in acentos]
    raise ValueError(modo)


def sin_cruces(mano, tambores):
    """La derecha nunca queda a la izquierda de la izquierda (posiciones de la caja y los toms)."""
    pos = {"R": 0, "L": 0}
    for m, t in zip(mano, tambores):
        pos[m] = POS[t]
        if pos["R"] < pos["L"]:
            return False
    return True


def armar(l1, l2, modo, orden):
    """Una celda de la letra l1 (tiempo 3) + una celda de la letra l2 (tiempo 4) = 8 notas, 2 tiempos. Acentos en los toms, suaves en la caja."""
    ac = [int(c) for c in LETRAS[l1]] + [int(c) for c in LETRAS[l2]]
    mano = digitacion(modo, ac)
    seq = ORDEN_TOMS[orden]; k = 0; tamb = []
    for a in ac:
        if a:
            tamb.append(seq[k % len(seq)]); k += 1
        else:
            tamb.append("s")
    if not sin_cruces(mano, tamb):
        return None
    hits = {v: "".join("x" if t == v else "-" for t in tamb) for v in ("s", "t1", "t2", "t3")}
    hits = {("snare" if k_ == "s" else k_): v for k_, v in hits.items() if "x" in v}
    return dict(ac=ac, mano="".join(mano), tamb=tamb, hits=hits, gains=[1.0 if a else GHOST for a in ac])


MODOS = ["alt", "der", "alt_izq", "izq"]
NOM_MODO = {"alt": "manos alternadas (RLRL)", "der": "la derecha marca los acentos y la izquierda toca suave",
            "alt_izq": "manos alternadas empezando con la izquierda", "izq": "la izquierda marca los acentos y la derecha toca suave"}


def catalogo():
    out = []
    for l1, l2 in itertools.product(LETRAS, LETRAS):
        if "".join(LETRAS[l1]) == "0000" or LETRAS[l2] == "0000":
            continue
        if LETRAS[l1] == "1111" or LETRAS[l2] == "1111":
            continue
        for modo in MODOS:
            for orden in ORDEN_TOMS:
                r = armar(l1, l2, modo, orden)
                if r:
                    out.append((l1, l2, modo, orden, r))
    return out


def registrar(l1, l2, modo, orden, nombre):
    r = armar(l1, l2, modo, orden)
    clave = f"ac_{l1}{l2}_{modo}_{orden}"
    D.RELLENOS[clave] = dict(nombre=nombre, inicio=8, hits=pat(**r["hits"]), stick=r["mano"], manos_todas=True, gains=r["gains"])
    return clave, r


if __name__ == "__main__":
    c = catalogo()
    print(len(c), "combinaciones validas sin cruces")
    from collections import Counter
    print(Counter(x[2] for x in c)); print(Counter(x[3] for x in c))


# ------------------------------------------------------------------ videos
ORDEN_TXT = {"bajando": "que bajan por los toms", "subiendo": "que suben por los toms", "tom1": "en el tom 1", "tom2": "en el tom 2",
             "piso": "en el tom de piso"}
HOOK_D = {"bajando": "¿SABES USAR LOS TOMS COMO ACENTOS?", "subiendo": "¿SUBES DEL PISO AL TOM 1 SIN CRUZARTE?",
          "piso": "¿Y SI EL ACENTO CAE EN EL TOM DE PISO?", "tom1": "¿SABES ACENTUAR SOLO EN EL TOM 1?", "tom2": "¿SABES ACENTUAR SOLO EN EL TOM 2?"}
SUB_D = {"bajando": "Caja suave, golpe fuerte bajando por los toms", "subiendo": "Caja suave, golpe fuerte subiendo por los toms",
         "piso": "Caja suave, golpe fuerte en el piso", "tom1": "Caja suave, golpe fuerte en el tom 1", "tom2": "Caja suave, golpe fuerte en el tom 2"}
ADJ = {1: "fácil", 2: "básico", 3: "intermedio", 4: "avanzado", 5: "experto"}


def txt_mask(m):
    pos = [str(i + 1) for i, c in enumerate(m) if c == "1"]
    return ("en la nota " + pos[0]) if len(pos) == 1 else ("en las notas " + ", ".join(pos[:-1]) + " y " + pos[-1])


# (estilo base, bpm, letra 1, letra 2, digitacion, orden de toms)
PLAN_D = [("rock_basico", 70, "A", "I", "der", "bajando"), ("ride_rock", 70, "A", "C", "alt", "piso"), ("hat_negras", 75, "E", "J", "der", "subiendo")]


def cfg_d(n):
    est, bpm, l1, l2, modo, orden = PLAN_D[n - 1]
    nombre = "Acentos " + ORDEN_TXT[orden]
    clave, r = registrar(l1, l2, modo, orden, nombre)
    c = dict(n=n, tipo="tec", nivel=4, estilo=est, bpm=bpm, relleno=clave, tema="papel", diseno="tablatura", banda=True, sin_musica=True, relleno_cada=2, visual2=True,
             hook=(HOOK_D[orden], SUB_D[orden]),
             redoble_oculto=True)
    c["_info"] = (l1, l2, modo, orden)
    return c


def archivo_d(c):
    l1, l2, modo, orden = c["_info"]
    return f"d{c['n']:03d}_{c['estilo']}_{l1}{l2}_{modo}_{orden}_{c['bpm']}bpm.mp4"


def meta_d(c):
    l1, l2, modo, orden = c["_info"]; bpm = c["bpm"]; nom = D.ESTILOS_TODOS[c["estilo"]]["nombre"].lower()
    titulo = f"Redoble con acentos {ORDEN_TXT[orden]} sobre {nom} a {bpm} BPM #shorts"
    if len(titulo) > 100: titulo = f"Redoble con acentos {ORDEN_TXT[orden]}, {bpm} BPM #shorts"
    desc = (f"Cómo tocar un redoble con acentos, sobre un ritmo de {nom} a {bpm} BPM (nivel {ADJ[c['nivel']]}).\n"
            f"Son 8 notas (semicorcheas) en los tiempos 3 y 4. Tiempo 3: acentos {txt_mask(LETRAS[l1])} del grupo de 4. "
            f"Tiempo 4: acentos {txt_mask(LETRAS[l2])}. Los acentos van en los toms y las notas suaves en la caja.\n"
            f"Manos: {NOM_MODO[modo]}. Las letras R y L indican la mano (R derecha, L izquierda); el recorrido no cruza las manos.\n"
            "Mira la tablatura de izquierda a derecha, deja el video en repetición y toca junto con él. Cuando te salga limpio, sube 5 BPM.\n"
            "Es parte de un curso de batería para principiantes. El sonido de la batería viene de samples de un set grabado, mezclado para estudiar.\n\n"
            "#shorts #batería #bateria #redobles #acentos #comotocarbateria")
    tags = ["redobles de batería", "acentos batería", "ejercicios de batería", "cómo tocar un redoble", "fills de batería",
            f"{nom} batería", "cómo tocar batería", f"{bpm} bpm", "tablatura batería", "shorts"]
    assert len(titulo) <= 100, titulo
    return dict(titulo=titulo, descripcion=desc, tags=tags)


if __name__ == "__main__" and len(sys.argv) > 1:
    out = os.environ.get("SALIDA", "/home/claude/work/demo_d"); os.makedirs(out, exist_ok=True)
    for a in sys.argv[1:]:
        c = cfg_d(int(a)); f = os.path.join(out, archivo_d(c))
        info = D.RELLENOS[c["relleno"]]
        print(info["stick"], info["hits"], flush=True)
        r = D.render(c, f); print(f, r, meta_d(c)["titulo"], flush=True)
