"""Rutina 3 (18 dic 2026): los ejercicios de manos que mejor rindieron en los Shorts, en una rutina guiada
entretenida: gancho con sonido desde el segundo 0, retos con contador de vueltas, mezclas que cambian de
ejercicio en cada compás y las figuras de un tiempo en las manos."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rutina as R, mesa as M, serie_m as SM
mk = M.mk

ACENTOS_ALT = SM.acc("A", "C", "alt")                       # el Short más visto del canal
SIMPLE_ACC = mk("RL" * 8, "1ggg" * 4)
PARADIDDLE = mk("RLRRLRLL" * 2, "1ggg" * 4)
DOBLE_ACC = mk("RRLL" * 4, "1g1g" * 4)
GALOPA = mk("R-RL" * 4, "1g0g" * 4)
FIGURAS = [mk("R-RL" * 4, "1g0g" * 4), mk("RLR-" * 4, "1gg0" * 4), mk("R--L" * 4, "1gg0" * 4), mk("RL-L" * 4, "1g00" * 4)]

B = [dict(corto="Calentar", nombre="Calentamiento: golpe simple", sub="Manos alternadas, todos los golpes iguales",
          en="Warm-up: single strokes, all even", notas=mk("RL" * 8, "0" * 16), bpms=[60, 70]),
     dict(corto="Acentos", nombre="Acentos con manos alternadas", sub="Los acentos cambian de mano",
          en="Accents with alternating hands", notas=ACENTOS_ALT, bpms=[70, 80, ("reto", 90, 10)]),
     dict(corto="Doble", nombre="Golpe doble con acentos", sub="El primer golpe de cada par va fuerte",
          en="Double strokes, first of each pair accented", notas=DOBLE_ACC, bpms=[70, 80]),
     dict(corto="Galopa", nombre="La galopa en las manos", sub="Corchea + 2 semicorcheas: 1 · y a",
          en="The gallop: eighth + two sixteenths", notas=GALOPA, bpms=[70, 80]),
     dict(corto="Paradiddle", nombre="Paradiddle con acentos", sub="RLRR LRLL, fuerte en la primera de cada grupo",
          en="Paradiddle with accents", notas=PARADIDDLE, bpms=[70, 80, ("reto", 90, 10)]),
     dict(corto="Mezcla", nombre="Mezcla: cambia en cada compás", sub="Golpe simple y paradiddle, sin parar",
          en="Mix: switch every bar, no stopping", notas=SIMPLE_ACC, compases=[SIMPLE_ACC, PARADIDDLE],
          nombres_compas=["Golpe simple", "Paradiddle"], bpms=[70, 80]),
     dict(corto="Invertido", nombre="Paradiddle invertido con acentos", sub="El golpe doble se mueve al medio: RLLR LRRL",
          en="Inverted paradiddle with accents", notas=mk("RLLRLRRL" * 2, "1ggg" * 4), bpms=[70, 80]),
     dict(corto="Izquierda", nombre="Solo mano izquierda con acentos", sub="La mano débil también manda",
          en="Left hand only, with accents", notas=mk("L" * 16, "1ggg" * 4), bpms=[70]),
     dict(corto="Corrido", nombre="Paradiddle con el acento corrido", sub="El golpe fuerte va en la segunda nota",
          en="Paradiddle with the accent moved to the 2nd note", notas=mk("RLRRLRLL" * 2, "g1gg" * 4), bpms=[70, 80]),
     dict(corto="Figuras", nombre="Las figuras, una por compás", sub="Galopa, galopa inversa, saltillo y síncopa",
          en="Rhythmic figures, one per bar", notas=FIGURAS[0], compases=FIGURAS,
          nombres_compas=["Galopa", "Galopa inversa", "Saltillo", "Síncopa"], bpms=[70]),
     dict(corto="Reto final", nombre="Reto final: todo seguido", sub="Un ejercicio por compás, sin parar",
          en="Final challenge: one exercise per bar", notas=ACENTOS_ALT, compases=[ACENTOS_ALT, PARADIDDLE, DOBLE_ACC, GALOPA],
          nombres_compas=["Acentos alternados", "Paradiddle", "Golpe doble", "Galopa"], bpms=[("reto", 90, 12)])]

HOOK = dict(lineas=["¿PUEDES CON", "ESTOS 10 EJERCICIOS", "SIN EQUIVOCARTE?"], sub="Rutina de manos, sin batería  ·  70 a 90 BPM",
            en="Can you play these 10 exercises without a mistake?", notas=ACENTOS_ALT, bpm=80, compases_n=2)
TITULO = "¿Puedes con estos 10 ejercicios de manos sin equivocarte?"

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/rutinas/r03_sin_cierre.mp4"
    o, t = R.render(TITULO, B, out, seg_etapa=36, hook=HOOK)
    print(o, round(t, 1))
