"""Rutina 3 (18 dic 2026, versión 2): de las figuras a la cuartina, con los pies.
Priscilla: empezar por las figuras y terminar con la cuartina, que las contiene a todas; sumar el pie del hi-hat
en 1 y 3, después en 2 y 4, y con el hi-hat en 2 y 4 sumar el bombo en 1 y 3. Manos en las rodillas, pies en el suelo."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rutina as R, mesa as M, serie_m as SM
mk = M.mk

HH13 = dict(hh=[0, 8])
HH24 = dict(hh=[4, 12])
HH24_B13 = dict(hh=[4, 12], bombo=[0, 8])


def fig(st, ac): return mk(st * 4, ac * 4)


SALTILLO = fig("R--L", "1000"); SALT_INV = fig("RL--", "1000"); GALOPA = fig("R-RL", "1000")
GALOPA_INV = fig("RLR-", "1000"); SINCOPA = fig("RL-L", "1000")
CUARTINA = mk("RL" * 8, "1000" * 4)
ACENTOS_ALT = SM.acc("A", "C", "alt")                    # el Short más visto del canal
PARADIDDLE = mk("RLRRLRLL" * 2, "1ggg" * 4)
# la cuartina las contiene a todas: el acento dibuja cada figura dentro de las 4 semicorcheas
DENTRO = [("Saltillo", "1gg1"), ("Saltillo inverso", "11gg"), ("Galopa", "1g11"), ("Galopa inversa", "111g"), ("Síncopa", "11g1")]

B = [dict(corto="Saltillo", nombre="Saltillo", sub="Corchea con puntillo + semicorchea:  1 · · a",
          en="Dotted eighth + sixteenth", notas=SALTILLO, pies=HH13, bpms=[60, 70]),
     dict(corto="Salt. inverso", nombre="Saltillo inverso", sub="Semicorchea + corchea con puntillo:  1 e · ·",
          en="Sixteenth + dotted eighth", notas=SALT_INV, pies=HH13, bpms=[60, 70]),
     dict(corto="Galopa", nombre="Galopa", sub="Corchea + 2 semicorcheas:  1 · y a",
          en="Eighth + two sixteenths", notas=GALOPA, pies=HH13, bpms=[70, 80]),
     dict(corto="Galopa inv.", nombre="Galopa inversa", sub="2 semicorcheas + corchea:  1 e y ·",
          en="Two sixteenths + eighth", notas=GALOPA_INV, pies=HH24, bpms=[70, 80]),
     dict(corto="Síncopa", nombre="Síncopa", sub="Semicorchea + corchea + semicorchea:  1 e · a",
          en="Sixteenth + eighth + sixteenth", notas=SINCOPA, pies=HH24_B13, bpms=[70, 80]),
     dict(corto="Mezcla", nombre="Las figuras, una por compás", sub="Saltillo, galopa, galopa inversa y síncopa",
          en="One figure per bar", notas=SALTILLO, compases=[SALTILLO, GALOPA, GALOPA_INV, SINCOPA],
          nombres_compas=["Saltillo", "Galopa", "Galopa inversa", "Síncopa"], pies=HH24_B13, bpms=[70, ("reto", 80, 8)]),
     dict(corto="Cuartina", nombre="La cuartina: las 4 semicorcheas", sub="Manos alternadas:  1 e y a",
          en="Four sixteenths, alternating hands", notas=CUARTINA, pies=HH24_B13, bpms=[70, 80]),
     dict(corto="Acentos", nombre="Acentos con manos alternadas", sub="Cuartinas con acentos que cambian de mano",
          en="Sixteenths with accents on alternating hands", notas=ACENTOS_ALT, pies=HH24_B13, bpms=[70, 80, ("reto", 90, 10)]),
     dict(corto="Paradiddle", nombre="Paradiddle con acentos", sub="RLRR LRLL, fuerte en la primera de cada grupo",
          en="Paradiddle with accents", notas=PARADIDDLE, pies=HH24_B13, bpms=[70, 80]),
     dict(corto="Todas", nombre="La cuartina las contiene a todas", sub="El acento dibuja cada figura",
          en="The accent draws each figure inside the sixteenths", notas=mk("RL" * 8, DENTRO[0][1] * 4),
          compases=[mk("RL" * 8, a * 4) for _, a in DENTRO], nombres_compas=[n for n, _ in DENTRO], pies=HH24_B13,
          bpms=[70, 80, ("reto", 90, 10)])]

HOOK = dict(lineas=["¿PUEDES CON", "ESTOS 10 EJERCICIOS", "SIN EQUIVOCARTE?"],
            sub="Manos en las rodillas, pies en el suelo  ·  60 a 90 BPM",
            en="Can you play these 10 exercises without a mistake?", notas=ACENTOS_ALT, bpm=80, compases_n=2, pies=HH24_B13)
TITULO = "¿Puedes con estos 10 ejercicios sin equivocarte? De las figuras a la cuartina"

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/rutinas/r03_sin_cierre.mp4"
    o, t = R.render(TITULO, B, out, seg_etapa=36, hook=HOOK)
    print(o, round(t, 1))
