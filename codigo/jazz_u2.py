"""Unidad 2 del estudio de jazz: Nueva Orleans / Dixieland (14 dic 2026). Video privado.

Fuente de los patrones base: lección "The Birth of an Icon" (Smithsonian Folkways), que enseña el ritmo de
brass band de Nueva Orleans y el "shimmy beat" de Baby Dodds:
- bombo en los 4 tiempos; mano derecha en la caja en los 4 tiempos;
- mano izquierda: redoble presionado (press roll / buzz) que empieza en el 2 y termina en la "y" del 2,
  y lo mismo en el 4;
- variación de bombo de brass band: compás A en 1, y del 2, 3, y del 4; compás B en 1, y del 2, 3 y 4.
El feel de Nueva Orleans queda "entre medio" del recto y el swing: se escribe en corcheas y se toca con un
swing suave (la "y" un poco tarde).

Grilla: 8 pasos por compás (corcheas) -> "1 y 2 y 3 y 4 y".
Evento: (paso, voz, intensidad, mano, extra) con extra opcional:
  {"z": True}      nota con redoble presionado (z en la plica) ligada a la siguiente
  {"lig": True}    nota donde termina la ligadura (suelta el redoble)
  {"r": True}      nota con 2 barras (golpes dobles RRLL) ligada a la siguiente: redoble de 5
  {"flam": "l"}    flam: nota de adorno de la otra mano justo antes
  {"drag": "ll"}   drag: dos notas de adorno de la otra mano justo antes
"""

G = 2
LAB = ["1", "y", "2", "y", "3", "y", "4", "y"]
SWING = 0.60          # la "y" cae al 60 % del tiempo (recto = 50 %, tresillo = 67 %)
VOCES = ["crash", "t1", "t3", "snare", "kick"]
NOMBRE = {"crash": "Crash", "t1": "Tom 1", "t3": "Tom piso", "snare": "Caja", "kick": "Bombo"}
TAG = "ESTUDIO DE JAZZ  ·  UNIDAD 2: NUEVA ORLEANS"


def pulso():
    """Paso 1: mano derecha en la caja y bombo en los 4 tiempos."""
    return [(s, "snare", 0.62, "R") for s in (0, 2, 4, 6)] + [(s, "kick", 0.55, None) for s in (0, 2, 4, 6)]


def shimmy(bombo=(0, 2, 4, 6)):
    """Shimmy beat de Baby Dodds: la derecha en los 4 tiempos; en el 2 y el 4 la izquierda presiona el redoble
    hasta la y."""
    ev = [(0, "snare", 0.62, "R"), (4, "snare", 0.62, "R"),
          (2, "snare", 0.72, "R+L", {"z": True}), (3, "snare", 0.5, None, {"lig": True}),
          (6, "snare", 0.72, "R+L", {"z": True}), (7, "snare", 0.5, None, {"lig": True})]
    return ev + [(s, "kick", 0.55, None) for s in bombo]


BOMBO_A = (0, 3, 4, 7)      # 1, y del 2, 3, y del 4
BOMBO_B = (0, 3, 4, 6)      # 1, y del 2, 3, 4

# rellenos en el 3 y el 4 del compás 4 (pasos 4 a 7)
RUD = {
    "r5": dict(nombre="Redoble de 5", mano="RRLL R  ·  LLRR L",
               notas=[(4, "snare", 0.62, "RRLL", {"r": True}), (5, "snare", 0.98, "R", {"lig": True}),
                      (6, "snare", 0.62, "LLRR", {"r": True}), (7, "snare", 0.98, "L", {"lig": True})]),
    "flam": dict(nombre="Flams", mano="lR  rL  lR  rL",
                 notas=[(4, "snare", 0.85, "lR", {"flam": "l"}), (5, "snare", 0.85, "rL", {"flam": "r"}),
                        (6, "snare", 0.85, "lR", {"flam": "l"}), (7, "snare", 0.85, "rL", {"flam": "r"})]),
    "drag": dict(nombre="Drags", mano="llR  ·  rrL",
                 notas=[(4, "snare", 0.98, "llR", {"drag": "ll"}), (6, "snare", 0.98, "rrL", {"drag": "rr"})]),
    "toms": dict(nombre="Redoble de 5 con acento en los toms", mano="RRLL R  ·  RRLL R",
                 notas=[(4, "snare", 0.62, "RRLL", {"r": True}), (5, "t1", 0.98, "R", {"lig": True}),
                        (6, "snare", 0.62, "RRLL", {"r": True}), (7, "t3", 0.98, "R", {"lig": True})]),
}


def compas_relleno(k):
    """Tiempos 1 y 2 con el shimmy; 3 y 4 el relleno. El bombo sigue en los 4 tiempos."""
    ev = [e for e in shimmy() if e[0] < 4 or e[1] == "kick"]
    return ev + RUD[k]["notas"]


def con_crash(ev):
    out = [e for e in ev if not (e[0] == 0 and e[1] in ("snare", "kick"))]
    return out + [(0, "crash", 1.0, "R"), (0, "kick", 0.95, None)]


def frase_relleno(k):
    def f(i):
        if i % 4 == 3:
            return compas_relleno(k)
        ev = shimmy()
        return con_crash(ev) if (i % 4 == 0 and i > 0) else ev
    return f


PASOS = [
    dict(n=1, titulo="El pulso de Nueva Orleans", sub="Mano derecha en la caja y bombo en los 4 tiempos",
         texto=["La mano derecha toca la caja en 1, 2, 3, 4.", "El bombo acompaña en los mismos 4 tiempos.",
                "Firme y parejo: es la base de la marcha de Nueva Orleans."],
         bloques=[(80, 12), (100, 12), (120, 12)], fn=lambda i: pulso()),
    dict(n=2, titulo="El shimmy beat de Baby Dodds", sub="Redoble presionado en el 2 y el 4",
         texto=["La derecha sigue en los 4 tiempos.", "En el 2 y el 4 la izquierda presiona la baqueta contra el parche",
                "y deja que rebote hasta la y. Suelta ahí."],
         bloques=[(b, 12) for b in (70, 80, 90, 100, 110, 120)], fn=lambda i: shimmy()),
    dict(n=3, titulo="El bombo de brass band", sub="Compás A: 1, y del 2, 3, y del 4  ·  compás B: 1, y del 2, 3, 4",
         texto=["Las manos siguen con el shimmy beat.", "El bombo se adelanta a la y del 2 (y del 4 en el compás A).",
                "Los dos compases se alternan: A, B, A, B."],
         bloques=[(80, 12), (100, 12), (120, 12)], fn=lambda i: shimmy(BOMBO_A if i % 2 == 0 else BOMBO_B)),
    dict(n=4, titulo="Rudimentos dentro del ritmo", sub="3 compases de shimmy + relleno en el 3 y el 4",
         texto=["Cada 4 compases, el 3 y el 4 son un relleno.", "Al volver, el 1 va con crash y bombo.",
                "El tempo sube de 10 en 10, de 70 a 120."],
         bloques=[(b, 12, r) for r in ("r5", "flam", "drag") for b in (70, 80, 90, 100, 110, 120)]),
    dict(n=5, titulo="El relleno por la batería", sub="Redoble de 5 con el acento en tom 1 y tom de piso",
         texto=["Los dobles (RRLL) van en la caja.", "El acento final cae en el tom 1 y después en el tom de piso.",
                "Cierra en el 1 con crash y bombo."],
         bloques=[(80, 12, "toms"), (100, 12, "toms"), (120, 12, "toms")]),
    dict(n=6, titulo="Ahora tú, sin batería", sub="Solo bajo y piano: toca el shimmy beat y tus rellenos",
         texto=["La batería no suena: la tocas tú.", "Shimmy beat, bombo de brass band y un relleno cada 4 compases.",
                "La partitura es solo una guía."],
         bloques=[(100, 24), (120, 24)], fn=lambda i: shimmy(), mudo=True),
]


def bloques():
    out = []
    for p in PASOS:
        for b in p["bloques"]:
            bpm, bars = b[0], b[1]
            if p["n"] in (4, 5):
                k = b[2]; fn = frase_relleno(k); et = f"{RUD[k]['nombre']}  ·  {RUD[k]['mano']}"
            else:
                fn = p["fn"]; et = p["sub"]
            out.append(dict(paso=p, bpm=bpm, bars=bars, fn=fn, etiqueta=et, mudo=p.get("mudo", False),
                            clave=b[2] if len(b) > 2 else None))
    return out
