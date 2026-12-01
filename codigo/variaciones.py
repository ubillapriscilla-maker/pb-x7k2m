"""Variaciones de orquestación de un redoble: reparte cada nota en caja/toms respetando la digitación (R/L),
sin cruzar las manos (la derecha nunca queda a la izquierda de la izquierda: caja < tom 1 < tom 2 < tom de piso)
y con reglas de batería real:
 - un golpe doble (RR o LL) va en el mismo tambor (es un rebote)
 - una mano no salta más de 2 tambores entre golpes seguidos
 - el tambor cambia solo cada 2 notas (en la "e" o en el "a" no se cambia), así el movimiento se lee y se toca limpio
 - máximo 2 cambios de dirección (baja, sube, baja-sube o sube-baja)
 - usa al menos un tom
Forma: 'baja' = de la caja hacia el tom de piso, 'sube' = hacia la caja, 'vuelta' = baja y vuelve / sube y vuelve."""
import itertools
TAMB = ["snare", "t1", "t2", "t3"]
NOMB = {"snare": "Caja", "t1": "Tom 1", "t2": "Tom 2", "t3": "Tom piso"}


def variantes(stick):
    n = len(stick); out = []
    for asg in itertools.product(range(4), repeat=n // 2):
        seq = [asg[i // 2] for i in range(n)]
        ok = True
        for i in range(n - 1):                      # doble en el mismo tambor
            if stick[i] == stick[i + 1] and seq[i] != seq[i + 1]: ok = False
        pos = {}
        for h, p in zip(stick, seq):
            if h in pos and abs(pos[h] - p) > 2: ok = False
            pos[h] = p
            if "R" in pos and "L" in pos and pos["R"] < pos["L"]: ok = False
        if not ok or max(seq) == 0: continue
        d = [b - a for a, b in zip(asg, asg[1:]) if b != a]
        cambios = sum(1 for a, b in zip(d, d[1:]) if (a > 0) != (b > 0))
        if cambios > 1: continue
        forma = "quieto" if not d else ("baja" if d[0] > 0 else "sube") if cambios == 0 else ("baja y vuelve" if d[0] > 0 else "sube y vuelve")
        out.append(dict(seq=[TAMB[p] for p in seq], forma=forma))
    return out


def hits(v, n=None):
    n = n or len(v["seq"])
    return {t: "".join("x" if s == t else "-" for s in v["seq"]) for t in TAMB if t in v["seq"]}


if __name__ == "__main__":
    from collections import Counter
    for nom, st in (("Golpe doble (RRLL RRLL)", "RRLLRRLL"), ("Paradiddle (RLRR LRLL)", "RLRRLRLL"),
                    ("Paradiddle invertido (RLLR LRRL)", "RLLRLRRL"), ("Golpe simple (RLRL RLRL)", "RLRLRLRL")):
        v = variantes(st); print(nom, len(v), dict(Counter(x["forma"] for x in v)))
