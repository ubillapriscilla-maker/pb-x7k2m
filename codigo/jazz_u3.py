"""Unidad 3 del estudio de jazz: Cool jazz (14 dic 2026). Video privado, para tocar con baquetas suaves.

Lo que se enseña y de dónde sale:
- Swing liviano: el cool jazz usa un swing más liviano, con escobillas o con el platillo tocado con control
  (no un ride que empuja). Bombo "pluma": se siente pero no se escucha (Vic Firth, "Swingin' Easy").
- Hi-hat con baqueta: abierto (chasquido) en 1 y 3, cerrado con el pie en 2 y 4 (Vic Firth).
- Ritmo "en 2": cuando el bajo toca blancas en 1 y 3, el bombo va en 1 y 3, no en los 4 tiempos
  (Rhythm Section 101, "The 2-Feel"). Después el bajo camina y volvemos a "en 4".
- Rudimentos de control de dinámica: acentos con notas fantasma, flams y drags suaves.
Grilla de tresillos, igual que la unidad 1.
"""
import jazz_patrones as J1

G = 3
LAB = J1.LAB12
VOCES = ["ride", "hh", "t1", "t3", "snare", "hhp", "kick"]
NOMBRE = {"ride": "Ride", "hh": "Hi-hat (mano)", "t1": "Tom 1", "t3": "Tom piso", "snare": "Caja",
          "hhp": "Hi-hat (pie)", "kick": "Bombo"}
TAG = "ESTUDIO DE JAZZ  ·  UNIDAD 3: COOL JAZZ"
RIDE_SUAVE = [0.56, 0.62, 0.46, 0.56, 0.62, 0.46]


def liviano(kick=(0, 3, 6, 9)):
    """Ride suave, pie en 2 y 4 y bombo pluma."""
    ev = [(s, "ride", v, None) for s, v in zip(J1.RIDE, RIDE_SUAVE)]
    ev += [(3, "hhp", 0.6, None), (9, "hhp", 0.6, None)]
    return ev + [(s, "kick", 0.3, None) for s in kick]


def en_2():
    """Ritmo en 2: bombo solo en 1 y 3 (el bajo toca blancas)."""
    return liviano(kick=(0, 6))


def hihat_abierto():
    """El patrón del ride en el hi-hat: abierto en 1 y 3, se cierra con el pie en 2 y 4."""
    ev = []
    for s, v in zip(J1.RIDE, RIDE_SUAVE):
        ev.append((s, "hh", v, None, {"abierto": True}) if s in (0, 6) else (s, "hh", v, None))
    ev += [(3, "hhp", 0.6, None), (9, "hhp", 0.6, None)]
    return ev + [(s, "kick", 0.3, None) for s in (0, 3, 6, 9)]


RUD = {
    "acentos": dict(nombre="Acentos y notas fantasma", mano="R L R  L R L (acento en el 3 y el 4)",
                    notas=[(6, "snare", 0.98, "R"), (7, "snare", 0.3, "L"), (8, "snare", 0.3, "R"),
                           (9, "snare", 0.98, "L"), (10, "snare", 0.3, "R"), (11, "snare", 0.3, "L")]),
    "flam": dict(nombre="Flams suaves", mano="lR en el 3  ·  rL en el 4",
                 notas=[(6, "snare", 0.62, "lR", {"flam": "l"}), (9, "snare", 0.62, "rL", {"flam": "r"})]),
    "drag": dict(nombre="Drags suaves", mano="llR en el 3  ·  rrL en el 4",
                 notas=[(6, "snare", 0.62, "llR", {"drag": "ll"}), (9, "snare", 0.62, "rrL", {"drag": "rr"})]),
    "toms": dict(nombre="Flams por los toms", mano="lR en el tom 1  ·  lR en el tom de piso",
                 notas=[(6, "t1", 0.66, "lR", {"flam": "l"}), (9, "t3", 0.66, "lR", {"flam": "l"})]),
}


def compas_relleno(k):
    """Tiempos 1 y 2 con el ride; 3 y 4 el relleno. Los pies siguen."""
    ev = [e for e in liviano() if e[0] < 6 or e[1] in ("hhp", "kick")]
    return ev + RUD[k]["notas"]


def cierre(ev):
    """En el cool no hace falta el crash: al volver, el 1 va con el bombo marcado y el ride."""
    return [e for e in ev if not (e[0] == 0 and e[1] == "kick")] + [(0, "kick", 0.82, None)]


def frase_relleno(k):
    def f(i):
        if i % 4 == 3:
            return compas_relleno(k)
        return cierre(liviano()) if (i % 4 == 0 and i > 0) else liviano()
    return f


def de_2_a_4(i):
    """Primer coro en 2, segundo coro en 4."""
    return en_2() if i < 12 else liviano()


PASOS = [
    dict(n=1, titulo="El swing liviano", sub="Ride suave, pie en el 2 y el 4 y bombo pluma",
         texto=["Todo más suave que en la unidad 1: la baqueta casi cae sola.", "El ride flota; el pie en el 2 y el 4 lo sostiene.",
                "Tempos lentos: el cool jazz no se apura."],
         bloques=[(60, 12), (70, 12), (80, 12)], fn=lambda i: liviano()),
    dict(n=2, titulo="El hi-hat que respira", sub="Mano en el hi-hat: abierto en 1 y 3, cerrado con el pie en 2 y 4",
         texto=["La derecha toca el patrón del ride sobre el hi-hat.", "En el 1 y el 3 el pie lo deja abierto: suena el chasquido.",
                "En el 2 y el 4 el pie lo cierra. La o en la partitura = abierto."],
         bloques=[(70, 12), (80, 12), (90, 12)], fn=lambda i: hihat_abierto()),
    dict(n=3, titulo="Del ritmo en 2 al ritmo en 4", sub="Primer coro en 2 (bombo en 1 y 3) · segundo coro en 4",
         texto=["En 2: el bajo toca dos notas por compás y el bombo va solo en el 1 y el 3.",
                "En 4: el bajo camina y el bombo vuelve a los 4 tiempos, muy suave.", "El ride y el pie no cambian."],
         bloques=[(70, 24), (80, 24), (90, 24)], fn=de_2_a_4, feel=lambda i: 2 if i < 12 else 4),
    dict(n=4, titulo="Rudimentos suaves dentro del ritmo", sub="3 compases de ritmo + relleno suave en el 3 y el 4",
         texto=["Cada 4 compases, el 3 y el 4 son un relleno, siempre suave.", "Al volver, el 1 va con el bombo marcado, sin crash.",
                "El tempo sube de 10 en 10, de 60 a 110."],
         bloques=[(b, 12, r) for r in ("acentos", "flam", "drag") for b in (60, 70, 80, 90, 100, 110)]),
    dict(n=5, titulo="El relleno por la batería", sub="Flams en el tom 1 y en el tom de piso",
         texto=["Flam en el tom 1 en el 3 y en el tom de piso en el 4.", "La nota chica es de la izquierda, casi pegada.",
                "Las manos van hacia la derecha, sin cruzarse."],
         bloques=[(70, 12, "toms"), (80, 12, "toms"), (90, 12, "toms")]),
    dict(n=6, titulo="Ahora tú, sin batería", sub="Solo bajo y piano: un coro en 2 y otro en 4",
         texto=["La batería no suena: la tocas tú.", "Primer coro en 2, segundo coro en 4, rellenos suaves.",
                "La partitura es solo una guía."],
         bloques=[(80, 24), (100, 24)], fn=de_2_a_4, feel=lambda i: 2 if i < 12 else 4, mudo=True),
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
                            clave=b[2] if len(b) > 2 else None, feel=p.get("feel", lambda i: 4)))
    return out
