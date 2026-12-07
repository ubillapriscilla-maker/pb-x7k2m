"""Serie M (manos en las rodillas): los rudimentos y ejercicios de acentos ya usados en el canal, en formato sin batería."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mesa as M
import serie_d as S


def acc(l1, l2, modo):
    a = [int(c) for c in S.LETRAS[l1]] + [int(c) for c in S.LETRAS[l2]]
    st = "".join(S.digitacion(modo, a)); ac = "".join("1" if x else "g" for x in a)
    return M.mk(st * 2, ac * 2)


PLAN_M = [
    ("golpe_simple", 70, "Golpe simple con acentos", "Una y una, con el golpe fuerte en cada tiempo", ["¿PUEDES TOCAR", "ESTO CON LOS", "OJOS CERRADOS?"],
     "Solo manos, en las rodillas", M.mk("RL" * 8, "1ggg" * 4)),
    ("golpe_doble", 70, "Golpe doble", "Dos golpes con cada mano", ["¿PUEDES HACER", "DOS GOLPES CON", "CADA MANO?"], "Golpe doble: RRLL",
     M.mk("RRLL" * 4, "0" * 16)),
    ("paradiddle", 70, "Paradiddle con acentos", "El golpe fuerte va en la primera nota de cada grupo", ["¿PUEDES TOCAR", "ESTO EN TUS", "RODILLAS?"],
     "Solo manos, sin batería", M.mk("RLRRLRLL" * 2, "1ggg" * 4)),
    ("paradiddle_inv", 70, "Paradiddle invertido con acentos", "El golpe doble se mueve al medio", ["¿Y ESTE TE", "SALE A LA", "PRIMERA?"],
     "Solo manos, en las rodillas", M.mk("RLLRLRRL" * 2, "1ggg" * 4)),
    ("acentos_AI", 70, "Acentos con la derecha", "La derecha acentúa, la izquierda toca suave", ["¿TE ATREVES", "CON ESTE", "EJERCICIO?"],
     "Solo manos, en las rodillas", acc("A", "I", "der")),
    ("acentos_AC", 70, "Acentos con manos alternadas", "Los acentos cambian de mano", ["¿PUEDES TOCAR", "ESTO SIN", "EQUIVOCARTE?"],
     "Solo manos, en las rodillas", acc("A", "C", "alt")),
    ("acentos_EJ", 70, "Acentos que cambian de lugar", "Dos fuertes seguidos, luego en el y", ["¿CUÁNTAS VECES", "TE SALE", "SEGUIDO?"],
     "Solo manos, en las rodillas", acc("E", "J", "der")),
    # 5 dic 2026: nuevos, siempre con acentos y pregunta desafío
    ("izquierda_sola", 70, "Solo mano izquierda con acentos", "La mano débil también manda", ["¿TU MANO", "IZQUIERDA", "AGUANTA ESTO?"],
     "Solo la izquierda, en la rodilla", M.mk("L" * 16, "1ggg" * 4)),
    ("doble_acentos", 80, "Golpe doble con acentos", "El primer golpe de cada par va fuerte", ["¿TU GOLPE", "DOBLE SUENA", "PAREJO?"],
     "Solo manos, en las rodillas", M.mk("RRLL" * 4, "1g1g" * 4)),
    # 7 dic 2026: ejercicios literales del sistema de acentos del libro (una letra repetida todo el compás,
    # digitación 1 = manos alternadas, digitación 2 = la derecha acentúa y la izquierda toca suave)
    ("libro_B_alt", 75, "Acento B · manos alternadas", "El golpe fuerte cae en la e de cada tiempo", ["¿PUEDES ACENTUAR", "LA NOTA QUE", "NADIE ESPERA?"],
     "Ejercicio B, con manos alternadas", acc("B", "B", "alt")),
    ("libro_C_der", 80, "Acento C · la derecha acentúa", "Fuerte en la y, todo lo demás suave con la izquierda", ["¿TU IZQUIERDA", "AGUANTA TRES", "SEGUIDAS?"],
     "Ejercicio C, la derecha acentúa", acc("C", "C", "der")),
    ("libro_K_alt", 80, "Acento K · manos alternadas", "Tres fuertes y uno suave en cada tiempo", ["¿AGUANTAS TRES", "ACENTOS", "SEGUIDOS?"],
     "Ejercicio K, con manos alternadas", acc("K", "K", "alt")),
    ("libro_N_der", 85, "Acento N · la derecha acentúa", "Fuerte, fuerte, suave, fuerte", ["¿LO TOCAS", "SIN MIRAR", "LAS MANOS?"],
     "Ejercicio N, la derecha acentúa", acc("N", "N", "der")),
    # 7 dic 2026: los dos propios se mantienen (Priscilla: "los vamos a usar igual")
    ("paradiddle_desplazado", 75, "Paradiddle con el acento corrido", "El golpe fuerte va en la segunda nota", ["¿PUEDES MOVER", "EL ACENTO SIN", "PERDERTE?"],
     "Solo manos, en las rodillas", M.mk("RLRRLRLL" * 2, "g1gg" * 4)),
    ("simple_en_la_e", 90, "Golpe simple con acento en la e", "El golpe fuerte cae entre los tiempos", ["¿Y SI LO", "SUBES A", "90 BPM?"],
     "El acento en la e, ahora más rápido", M.mk("RL" * 8, "g1gg" * 4)),
]
# colores alternados (5 dic 2026)
TEMA_M = {14: "violeta", 15: "azul", 1: "verde", 4: "azul", 8: "violeta", 9: "azul", 10: "verde", 11: "violeta", 12: "azul", 13: "verde"}

RUD = {"golpe_simple": "Golpe simple", "golpe_doble": "Golpe doble", "paradiddle": "Paradiddle", "paradiddle_inv": "Paradiddle invertido",
       "izquierda_sola": "Mano izquierda", "doble_acentos": "Golpe doble", "paradiddle_desplazado": "Paradiddle", "simple_en_la_e": "Golpe simple"}


def conceptos(k, notas):
    st = "".join(m for m, _ in notas[:8]); dig = st[:4] + " " + st[4:]
    rud = RUD.get(k, "Acentos")
    hay = any(g >= .95 for _, g in notas)
    cuarto = "Con acentos" if (hay and rud != "Acentos") else ("Manos alternadas" if "alt" in k or k.startswith("acentos_A") and "C" in k else "Sin acentos")
    if rud == "Acentos": cuarto = "Manos alternadas" if all(a != b for a, b in zip(st, st[1:])) else "Derecha acentúa"
    cuarto = {"simple_en_la_e": "Acento en la e", "paradiddle_desplazado": "Acento corrido"}.get(k, cuarto)
    if k.startswith("libro_"):
        _, le, mo = k.split("_")
        return ["Semicorcheas", f"Acento {le}", dig, "Manos alternadas" if mo == "alt" else "Derecha acentúa"]
    return ["Semicorcheas", rud, dig, cuarto]


def cfg_m(n):
    k, bpm, nom, sub, hk, hs, notas = PLAN_M[n - 1]
    return dict(conceptos=conceptos(k, notas), n=n, clave=k, bpm=bpm, nombre=nom, sub=sub, hook=hk, hook_sub=hs, notas=notas, tema=TEMA_M.get(n, "azul"), reto=n >= 10)


def archivo_m(c): return f"m{c['n']:03d}_{c['clave']}_{c['bpm']}bpm.mp4"


if __name__ == "__main__":
    out = os.environ.get("SALIDA", "/home/claude/work/demo_m"); os.makedirs(out, exist_ok=True)
    for a in sys.argv[1:]:
        c = cfg_m(int(a)); f = os.path.join(out, archivo_m(c)); print(f, M.render(c, f), flush=True)
