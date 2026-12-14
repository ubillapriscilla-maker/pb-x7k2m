"""Patrones del estudio personal de JAZZ de Priscilla (14 dic 2026). Videos privados, solo para su estudio.

Una sola fuente para el video y para la guía PDF: lo que suena, lo que se ve en la tablatura y lo que está
impreso en la guía salen de aquí.

Grilla de tresillos: 12 pasos por compás de 4/4 -> "1 · y  2 · y  3 · y  4 · y".
En swing la corchea de "y" cae en la TERCERA nota del tresillo (no en la mitad del tiempo).
Evento: (paso, voz, intensidad 0-1, mano o None). Intensidad <= 0.4 se dibuja chica (suave);
>= 0.95 se dibuja dorada (acento).
"""

LAB12 = ["1", "·", "y", "2", "·", "y", "3", "·", "y", "4", "·", "y"]
RIDE = [0, 3, 5, 6, 9, 11]
RIDE_VEL = [0.72, 0.84, 0.58, 0.72, 0.84, 0.58]       # 2 y 4 un poco más presentes; la "y" más liviana

VOCES = ["crash", "ride", "t1", "t3", "snare", "hhp", "kick"]          # orden de filas en pantalla
NOMBRE = {"crash": "Crash", "ride": "Ride", "t1": "Tom 1", "t3": "Tom piso", "snare": "Caja",
          "hhp": "Hi-hat (pie)", "kick": "Bombo"}


def base(ride=True, hhp=True, kick=True):
    ev = []
    if ride:
        ev += [(s, "ride", v, None) for s, v in zip(RIDE, RIDE_VEL)]
    if hhp:
        ev += [(3, "hhp", 0.7, None), (9, "hhp", 0.7, None)]
    if kick:
        ev += [(s, "kick", 0.34, None) for s in (0, 3, 6, 9)]       # bombo "pluma": se siente más de lo que se oye
    return ev


# ---------------- comping (la caja y el bombo acompañan mientras el ride lleva el tiempo)
COMP = {
    "A": dict(nombre="Caja en la y del 2", extra=[(5, "snare", 0.7, "L")]),
    "B": dict(nombre="Caja en la y del 4", extra=[(11, "snare", 0.7, "L")]),
    "C": dict(nombre="Charleston: caja en el 1 y en la y del 2", extra=[(0, "snare", 0.7, "L"), (5, "snare", 0.7, "L")]),
    "D": dict(nombre="Caja en la y del 2 + bombo fuerte en la y del 4",
              extra=[(5, "snare", 0.7, "L"), (11, "kick", 1.0, None)]),
}


def comp(k):
    return base() + COMP[k]["extra"]


# ---------------- rudimentos como relleno de 2 tiempos (el 3 y el 4 del compás 4 de cada frase)
RUD = {
    "simple": dict(nombre="Golpe simple en tresillos", mano="R L R  L R L",
                   notas=[("snare", "R"), ("snare", "L"), ("snare", "R"), ("snare", "L"), ("snare", "R"), ("snare", "L")]),
    "doble": dict(nombre="Golpe doble en tresillos", mano="R R L  L R R",
                  notas=[("snare", "R"), ("snare", "R"), ("snare", "L"), ("snare", "L"), ("snare", "R"), ("snare", "R")]),
    "ppdd": dict(nombre="Paradiddle-diddle", mano="R L R  R L L",
                 notas=[("snare", "R"), ("snare", "L"), ("snare", "R"), ("snare", "R"), ("snare", "L"), ("snare", "L")]),
    "toms": dict(nombre="Golpe simple por la batería", mano="R L R  L R L",
                 notas=[("snare", "R"), ("snare", "L"), ("t1", "R"), ("t1", "L"), ("t3", "R"), ("t3", "L")]),
}


def compas_relleno(k):
    """Compás 4 de la frase: tiempos 1 y 2 con ride; 3 y 4 relleno. Los pies siguen (pie en el 4, bombo suave)."""
    ev = [e for e in base() if e[0] < 6 or e[1] in ("hhp", "kick")]
    for i, (voz, mano) in enumerate(RUD[k]["notas"]):
        ev.append((6 + i, voz, 0.86 if i in (0, 3) else 0.78, mano))
    return ev


def con_crash(ev):
    """Primer tiempo después de un relleno: crash (mano derecha, en vez del ride) y bombo marcado."""
    out = [e for e in ev if not (e[0] == 0 and e[1] in ("ride", "kick"))]
    return out + [(0, "crash", 1.0, None), (0, "kick", 0.95, None)]


def frase_relleno(k):
    """Función compás -> eventos para bloques de 12 compases: 3 de ritmo + 1 con relleno, y crash al volver."""
    def f(i):
        if i % 4 == 3:
            return compas_relleno(k)
        ev = base()
        return con_crash(ev) if (i % 4 == 0 and i > 0) else ev
    return f


# ---------------- la unidad 1 completa, tal como va en el video
U1_PASOS = [
    dict(n=1, titulo="El ride y el pie", sub="Ride en swing + hi-hat con el pie en el 2 y el 4",
         texto=["La mano derecha toca el ride: 1, 2 y, 3, 4 y.", "El pie izquierdo cierra el hi-hat en el 2 y el 4.",
                "Cuenta en voz alta. Relaja el brazo: el ride se toca liviano."],
         bloques=[(80, 12), (100, 12), (120, 12)], fn=lambda i: base(kick=False)),
    dict(n=2, titulo="Agrega el bombo pluma", sub="Bombo muy suave en los 4 tiempos",
         texto=["El bombo toca 1, 2, 3, 4 casi sin sonar: se siente, no se escucha.",
                "Talón abajo y poco peso en el pie.", "Si el bombo tapa al bajo, estás tocando muy fuerte."],
         bloques=[(80, 12), (100, 12), (120, 12)], fn=lambda i: base()),
    dict(n=3, titulo="Comping: la caja acompaña", sub="Cuatro figuras sobre el ritmo completo",
         texto=["El ride y los pies no cambian nunca.", "La mano izquierda agrega la caja (y en la D, el bombo).",
                "Cada figura va a 90 y luego a 110 BPM."],
         bloques=[(90, 12, "A"), (110, 12, "A"), (90, 12, "B"), (110, 12, "B"), (90, 12, "C"), (110, 12, "C"),
                  (90, 12, "D"), (110, 12, "D")], fn=None),
    dict(n=4, titulo="Rudimentos dentro del swing", sub="3 compases de ritmo + relleno en el 3 y el 4",
         texto=["Cada 4 compases, el 3 y el 4 son un relleno de tresillos.", "Al volver, el 1 va con crash y bombo.",
                "Empieza lento: el tempo sube de 10 en 10, de 70 a 120."],
         bloques=[(b, 12, r) for r in ("simple", "doble", "ppdd") for b in (70, 80, 90, 100, 110, 120)], fn=None),
    dict(n=5, titulo="El relleno por la batería", sub="Golpe simple: caja, tom 1 y tom de piso",
         texto=["Las mismas 6 notas, 2 en cada tambor.", "Las manos se mueven juntas hacia la derecha.",
                "Cierra en el 1 con crash y bombo."],
         bloques=[(80, 12, "toms"), (100, 12, "toms"), (120, 12, "toms")], fn=None),
    dict(n=6, titulo="Ahora tú, sin batería", sub="Solo bajo y piano: toca el ritmo y tus rellenos",
         texto=["La batería no suena: la tocas tú.", "Ritmo completo, comping libre y un relleno cada 4 compases.",
                "La tablatura es solo una guía."],
         bloques=[(100, 24), (120, 24)], fn=lambda i: base(), mudo=True),
]


def bloques_u1():
    """Lista plana de bloques: dict(paso, bpm, bars, fn(i)->eventos, etiqueta, mudo)."""
    out = []
    for p in U1_PASOS:
        for b in p["bloques"]:
            bpm, bars = b[0], b[1]
            if p["n"] == 3:
                k = b[2]; fn = (lambda k: (lambda i: comp(k)))(k); et = f"Figura {k}: {COMP[k]['nombre']}"
            elif p["n"] in (4, 5):
                k = b[2]; fn = frase_relleno(k); et = f"{RUD[k]['nombre']}  ·  {RUD[k]['mano']}"
            else:
                fn = p["fn"]; et = p["sub"]
            out.append(dict(paso=p, bpm=bpm, bars=bars, fn=fn, etiqueta=et, mudo=p.get("mudo", False),
                            clave=b[2] if len(b) > 2 else None))
    return out
