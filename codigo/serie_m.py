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
    cuarto = {"simple_en_la_e": "Acento en la e", "paradiddle_desplazado": "Acento corrido", "doble_acento_2": "Acento en el segundo"}.get(k, cuarto)
    if k.startswith("libro_"):
        _, le, mo = k.split("_")
        return ["Semicorcheas", acento_corto(le), dig, {"alt": "Manos alternadas", "altizq": "Empieza la izquierda", "izq": "Izquierda acentúa"}.get(mo, "Derecha acentúa")]
    return ["Semicorcheas", rud, dig, cuarto]


def cfg_m(n):
    k, bpm, nom, sub, hk, hs, notas = PLAN_M[n - 1]
    return dict(conceptos=conceptos(k, notas), n=n, clave=k, bpm=bpm, nombre=nom, sub=sub, hook=hk, hook_sub=hs, notas=notas, tema=TEMA_M.get(n, "azul"), reto=n >= 10)


def archivo_m(c): return f"m{c['n']:03d}_{c['clave']}_{c['bpm']}bpm.mp4"


if __name__ == "__main__":
    out = os.environ.get("SALIDA", "/home/claude/work/demo_m"); os.makedirs(out, exist_ok=True)
    for a in sys.argv[1:]:
        c = cfg_m(int(a)); f = os.path.join(out, archivo_m(c)); print(f, M.render(c, f), flush=True)


# 7 dic 2026: tanda del 11 al 20 de diciembre. Sistema de acentos del libro (digitación 1 = alternadas, 2 = la derecha acentúa)
# + dos ejercicios propios. Siempre con reto.
_DESC = {"A": "en el 1 de cada tiempo", "B": "en la e", "C": "en la y", "D": "en la a", "E": "en el 1 y la e", "F": "en la e y la y",
         "G": "en la y y la a", "H": "en el 1 y la a", "I": "en el 1 y la y", "J": "en la e y la a", "L": "en la e, la y y la a",
         "M": "en el 1, la y y la a", "K": "en el 1, la e y la y", "N": "en el 1, la e y la a"}
_TANDA = [  # (n, letra o clave propia, modo, bpm, gancho en 3 líneas)
    (16, "A", "alt", 70, ["¿EMPIEZAS", "FUERTE CADA", "TIEMPO?"]),
    (17, "A", "der", 70, ["¿TU IZQUIERDA", "TOCA SUAVE", "TRES VECES?"]),
    (18, "B", "der", 75, ["¿TU DERECHA", "ENTRA JUSTO", "EN LA E?"]),
    (19, "C", "alt", 75, ["¿ACENTÚAS", "LA Y SIN", "ADELANTARTE?"]),
    (20, "D", "alt", 75, ["¿TU IZQUIERDA", "MARCA", "LA A?"]),
    (21, "D", "der", 75, ["¿TE ATREVES", "CON EL ACENTO", "AL FINAL?"]),
    (22, "E", "alt", 80, ["¿DOS FUERTES", "Y DOS", "SUAVES?"]),
    (23, "I", "alt", 80, ["¿SOLO TU", "DERECHA VA", "FUERTE?"]),
    (24, "J", "alt", 80, ["¿Y SI SOLO", "LA IZQUIERDA", "VA FUERTE?"]),
    (25, "triple_paradiddle", None, 75, ["¿AGUANTAS UN", "TRIPLE", "PARADIDDLE?"]),
    (26, "F", "alt", 80, ["¿ACENTÚAS", "LAS DOS DEL", "MEDIO?"]),
    (27, "F", "der", 75, ["¿TU DERECHA", "TOCA DOS", "SEGUIDAS?"]),
    (28, "G", "alt", 80, ["¿LOS FUERTES", "VAN AL", "FINAL?"]),
    (29, "G", "der", 75, ["¿CAMBIAS", "DE MANO SIN", "PERDERTE?"]),
    (30, "H", "alt", 80, ["¿FUERTE AL", "INICIO Y AL", "FINAL?"]),
    (31, "H", "der", 80, ["¿TU DERECHA", "ABRE Y CIERRA", "CADA TIEMPO?"]),
    (32, "doble_acento_2", None, 80, ["¿ACENTÚAS EL", "SEGUNDO GOLPE", "DEL DOBLE?"]),
    (33, "L", "alt", 85, ["¿EMPIEZAS", "SUAVE Y TERMINAS", "FUERTE?"]),
    (34, "M", "alt", 85, ["¿TE PIERDES", "CON ESTE", "ACENTO?"]),
    (35, "M", "der", 85, ["¿LA IZQUIERDA", "SOLO ENTRA", "EN LA E?"]),
]
_PROPIOS = {
    "triple_paradiddle": ("Triple paradiddle con acentos", "El golpe fuerte va en la primera nota de cada grupo", "Solo manos, en las rodillas",
                          M.mk("RLRLRLRRLRLRLRLL", "1ggggggg1ggggggg")),
    "doble_acento_2": ("Golpe doble con acento en el segundo", "El segundo golpe de cada par va fuerte", "Solo manos, en las rodillas",
                       M.mk("RRLL" * 4, "g1g1" * 4)),
}
RUD.update({"triple_paradiddle": "Triple paradiddle", "doble_acento_2": "Golpe doble"})
_temas = ["verde", "violeta", "azul"]
for _n, _k, _mo, _bpm, _hk in _TANDA:
    if _mo:
        clave = f"libro_{_k}_{_mo}"; nom = f"Acento {_k} · " + ("manos alternadas" if _mo == "alt" else "la derecha acentúa")
        sub = "Golpe fuerte " + _DESC[_k]; hs = f"Ejercicio {_k}, " + ("con manos alternadas" if _mo == "alt" else "la derecha acentúa")
        notas = acc(_k, _k, _mo)
    else:
        clave = _k; nom, sub, hs, notas = _PROPIOS[_k]
    while len(PLAN_M) < _n - 1: PLAN_M.append(None)
    PLAN_M.append((clave, _bpm, nom, sub, _hk, hs, notas))
    TEMA_M[_n] = _temas[_n % 3]


# 9 dic 2026: el 15 repetía el patrón del 10 (acento B) y el 16 el del 1 (golpe simple con acento en el 1, 70 BPM).
# Se reemplazan por ejercicios nuevos de mano débil: digitación alternada empezando con la izquierda.
PLAN_M[14] = ("libro_A_altizq", 75, "Acento A · empezando con la izquierda", "Golpe fuerte en el 1, ahora lo da la izquierda",
              ["¿TU IZQUIERDA", "PUEDE", "EMPEZAR?"], "Ejercicio A, manos alternadas desde la L", acc("A", "A", "alt_izq"))
PLAN_M[15] = ("libro_C_altizq", 75, "Acento C · empezando con la izquierda", "Golpe fuerte en la y, también con la izquierda",
              ["¿ACENTÚAS LA Y", "CON LA", "IZQUIERDA?"], "Ejercicio C, manos alternadas desde la L", acc("C", "C", "alt_izq"))
HOOK_EN = {15: "Can your left hand lead?", 16: "Can you accent the & with your left hand?"}


# 9 dic 2026 (Priscilla): nada de nombres que solo entiende quien tiene el libro ("Acento K"). En pantalla, títulos y
# descripciones se dice DÓNDE va el acento. La letra del libro queda solo en la clave interna.
def _posiciones(le):
    import re
    return re.findall(r"(?:el|la) (1|e|y|a)\b", _DESC[le])


def acento_corto(le):
    """'en el 1, la e y la y' -> 'Acentos: 1 · e · y' (para la ficha)."""
    pos = _posiciones(le)
    return ("Acento: " if len(pos) == 1 else "Acentos: ") + " · ".join(pos)


def nombre_acento(le, largo=False):
    """corto (cinta y título): 'Acentos en 1, e, y'; largo: 'Acentos en el 1, la e y la y'."""
    pos = _posiciones(le)
    if largo or len(pos) == 1:
        return ("Acento " if len(pos) == 1 else "Acentos ") + _DESC[le].replace(" de cada tiempo", "")
    return "Acentos en " + ", ".join(pos)


_MODO = {"alt": "manos alternadas", "der": "la derecha acentúa", "altizq": "desde la izquierda", "izq": "la izquierda acentúa"}
for _i, _r in enumerate(PLAN_M):
    if _r and _r[0].startswith("libro_"):
        _, _le, _mo = _r[0].split("_")
        _nom = nombre_acento(_le)
        PLAN_M[_i] = (_r[0], _r[1], f"{_nom} · {_MODO[_mo]}", _r[3], _r[4], f"{nombre_acento(_le, True)}, {_MODO[_mo]}", _r[6])

HOOK_EN.update({12: "Can you play three accents in a row?", 13: "Can you play it without looking at your hands?",
    14: "Can you move the accent without getting lost?", 17: "Can your left hand play three soft notes?",
    18: "Does your right hand land right on the e?", 19: "Can you accent the & without rushing?", 20: "Can your left hand mark the a?",
    21: "Dare to put the accent at the end?", 22: "Two loud, two soft?", 23: "Only your right hand plays loud?",
    24: "What if only your left hand plays loud?", 25: "Can you handle a triple paradiddle?", 26: "Can you accent the two middle notes?",
    27: "Can your right hand play two in a row?", 28: "Accents at the end of the beat?", 29: "Can you switch hands without getting lost?",
    30: "Loud at the start and at the end?", 31: "Does your right hand open and close every beat?",
    32: "Can you accent the second stroke of the double?", 33: "Start soft, finish loud?", 34: "Do you get lost with this accent?",
    35: "Left hand only on the e?"})
