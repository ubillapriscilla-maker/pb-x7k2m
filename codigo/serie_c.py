"""Serie C de Shorts: redobles armados con rudimentos sobre ritmos que ya se publicaron.
Uso: python3 serie_c.py N1 N2 ... -> renderiza en /home/claude/work/demo_c/ (o carpeta de salida en SALIDA)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drumlib as D
from drumlib import pat

# Rellenos hechos con rudimentos (digitaciones R/L de los rudimentos estándar PAS)
D.RELLENOS.update({
    "doble_1": dict(nombre="Golpes dobles en la caja (RRLL, 1 tiempo)", inicio=12, hits=pat(snare="xxxx"), stick="RRLL"),
    "doble_2": dict(nombre="Golpes dobles en la caja (RRLL, 2 tiempos)", inicio=8, hits=pat(snare="xxxxxxxx"), stick="RRLLRRLL"),
    "paradiddle_inv": dict(nombre="Paradiddle invertido en la caja", inicio=8, hits=pat(snare="xxxxxxxx"), stick="RLLRLRRL"),
    "doble_toms": dict(nombre="Golpes dobles bajando por los toms", inicio=8, hits=pat(t1="xxxx----", t2="----xxxx"),
                       stick="RRLLRRLL", manos_todas=True),
})
HOOK_REL = {"doble_1": ("¿SABES TOCAR UN REDOBLE SIN FORZAR LA MUÑECA?", "El truco está en el rebote"),
            "doble_2": ("¿SABES TOCAR UN REDOBLE SIN FORZAR LA MUÑECA?", "El truco está en el rebote"),
            "paradiddle": ("¿POR QUÉ ESTE REDOBLE SUENA TAN FLUIDO?", "Son solo 4 golpes: RLRR LRLL"),
            "paradiddle_inv": ("¿Y SI EL PARADIDDLE EMPIEZA AL REVÉS?", "El doble se mueve al medio: RLLR LRRL"),
            "doble_toms": ("¿BAJAS POR LOS TOMS SIN CRUZAR LAS MANOS?", "Golpes dobles del tom 1 al tom 2")}
RUD_DE = {"doble_1": "golpe doble (RRLL)", "doble_2": "golpe doble (RRLL)", "paradiddle": "paradiddle (RLRR LRLL)",
          "paradiddle_inv": "paradiddle invertido (RLLR LRRL)", "doble_toms": "golpe doble (RRLL)"}
NIV = {"doble_1": 3, "doble_2": 3, "paradiddle": 4, "paradiddle_inv": 4, "doble_toms": 4}
ADJ = {1: "fácil", 2: "básico", 3: "intermedio", 4: "avanzado", 5: "experto"}

# (estilo, bpm, relleno): solo ritmos ya publicados en el canal
PLAN_C = [("rock_basico", 70, "doble_1"), ("pop_4_al_piso", 90, "paradiddle"), ("disco", 110, "doble_toms"),
          ("ride_rock", 70, "doble_2"), ("hat_negras", 70, "paradiddle_inv")]


def cfg_c(n):
    est, bpm, rel = PLAN_C[n - 1]
    return dict(n=n, tipo="tec", nivel=NIV[rel], estilo=est, bpm=bpm, relleno=rel, tema="papel", diseno="tablatura", banda=True, sin_musica=True, relleno_cada=2, visual2=True,
                hook=HOOK_REL[rel], redoble_oculto=True)


def archivo_c(c):
    return f"c{c['n']:03d}_{c['estilo']}_{c['relleno']}_{c['bpm']}bpm.mp4"


def meta_c(c):
    st = D.ESTILOS_TODOS[c["estilo"]]; rl = D.RELLENOS[c["relleno"]]; bpm = c["bpm"]; nom = st["nombre"].lower()
    rud = RUD_DE[c["relleno"]]
    titulo = f"Redoble con {rud.split(' (')[0]} sobre {nom} a {bpm} BPM | Cómo tocar batería #shorts"
    if len(titulo) > 100: titulo = f"Redoble con {rud.split(' (')[0]} sobre {nom}, {bpm} BPM #shorts"
    desc = (f"Cómo hacer un redoble con un rudimento: {rl['nombre'].lower()}, sobre un ritmo de {nom} a {bpm} BPM (nivel {ADJ[c['nivel']]}).\n"
            f"El rudimento es el {rud}. Las letras R y L indican la mano (R derecha, L izquierda). El redoble entra al final de cada 2 compases y vuelve el ritmo con un crash.\n"
            "Mira la tablatura de izquierda a derecha, deja el video en repetición y toca junto con él. Cuando te salga limpio, sube 5 BPM.\n"
            "Es parte de un curso de batería para principiantes. El sonido de la batería viene de samples de un set grabado, mezclado para estudiar.\n\n"
            "#shorts #batería #bateria #redobles #rudimentos #comotocarbateria")
    tags = ["redobles de batería", "rudimentos de batería", "cómo tocar un redoble", rud.split(" (")[0], "fills de batería",
            f"{nom} batería", "cómo tocar batería", f"{bpm} bpm", "tablatura batería", "shorts"]
    assert len(titulo) <= 100, titulo
    return dict(titulo=titulo, descripcion=desc, tags=tags)


if __name__ == "__main__":
    out = os.environ.get("SALIDA", "/home/claude/work/demo_c"); os.makedirs(out, exist_ok=True)
    for a in sys.argv[1:]:
        c = cfg_c(int(a)); f = os.path.join(out, archivo_c(c))
        r = D.render(c, f); print(f, r, meta_c(c)["titulo"], flush=True)
