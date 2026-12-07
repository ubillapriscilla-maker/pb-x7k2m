"""Serie E: el mismo redoble, primero en la caja y después repartido por la batería (mismas manos, distintos tambores).
Redoble cada 2 compases a 70 BPM: compás 1 (tapado por la portada) y compás 3 en la caja, compases 5 y 7 con dos repartos distintos.
Las variaciones salen de plan/variaciones_redobles.json (sin cruces de manos)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drumlib as D
from drumlib import pat
import serie_d as S
import serie_c  # registra doble_2, paradiddle

VAR = {v["codigo"]: v for v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plan", "variaciones_redobles.json")))}
NOMT = {"snare": "caja", "t1": "tom 1", "t2": "tom 2", "t3": "tom de piso"}
BASE = {"GD": "doble_2", "PD": "paradiddle", "AC": "ac_caja", "PI": "paradiddle_inv"}
RUDN = {"PI": "paradiddle invertido (RLLR LRRL)", "GD": "golpe doble (RRLL)", "PD": "paradiddle (RLRR LRLL)", "AC": "acentos (la derecha acentúa, la izquierda suave)"}
ac = [int(c) for c in S.LETRAS["A"]] + [int(c) for c in S.LETRAS["I"]]
D.RELLENOS["ac_caja"] = dict(nombre="Acentos en la caja", inicio=8, hits={"snare": "x" * 8}, stick="".join(S.digitacion("der", ac)),
                             gains=[1.0 if a else S.GHOST for a in ac])


def _acc(cod):
    """'AC:A,C,alt:1' -> variación de acentos calculada al vuelo (y su base en la caja)."""
    import catalogo_variaciones as CV
    _, letras, i = cod.split(":"); l1, l2, modo = letras.split(",")
    v = CV.acentos_var(l1, l2, modo)[int(i)]
    a = [int(c) for c in S.LETRAS[l1]] + [int(c) for c in S.LETRAS[l2]]
    D.RELLENOS[f"acb_{l1}{l2}_{modo}"] = dict(nombre="Acentos en la caja", inicio=8, hits={"snare": "x" * 8}, stick="".join(S.digitacion(modo, a)),
                                              gains=[1.0 if x else S.GHOST for x in a])
    VAR[cod] = dict(v, mano="".join(v["mano"]))
    return f"acb_{l1}{l2}_{modo}"


def registrar(cod):
    if cod.startswith("AC:") and cod not in VAR: _acc(cod)
    v = VAR[cod]
    D.RELLENOS["v_" + cod] = dict(nombre=cod, inicio=8, hits={t: "".join("x" if s == t else "-" for s in v["seq"]) for t in set(v["seq"])},
                                   stick=v["mano"], manos_todas=True, gains=v.get("gains"))
    return "v_" + cod


# (estilo publicado, variación 1, variación 2, hook, subtítulo)
PLAN_E = [
    ("rock_basico", "GD-03", "GD-13", "¿Y SI SACAS EL GOLPE DOBLE DE LA CAJA?", "Mismas manos, otros tambores"),
    ("pop_4_al_piso", "PD-01", "PD-04", "¿Y SI EL PARADIDDLE SALE DE LA CAJA?", "Mismas manos, repartido por los toms", 85),
    ("hat_negras", "AC-01", "AC-05", "¿DÓNDE PONES LOS ACENTOS?", "Primero en la caja, después en los toms", 85),
    ("ride_rock", "GD-20", "GD-36", "¿Y SI EL GOLPE DOBLE SALTA A LOS TOMS?", "Mismas manos, otro tambor"),
    ("rock_basico", "PD-21", "PD-33", "¿CUÁNTOS REDOBLES SALEN DE UN PARADIDDLE?", "Las manos no cambian, los tambores sí"),
    ("ride_rock", "AC:A,C,alt:1", "AC:A,C,alt:5", "¿Y SI EL ACENTO SE VA A LOS TOMS?", "Manos alternadas, el golpe fuerte en los toms"),
    ("disco", "GD-04", "GD-29", "¿TU GOLPE DOBLE SOLO VIVE EN LA CAJA?", "El mismo RRLL bajando al tom de piso", 95),
    ("hat_negras", "AC:E,J,der:17", "AC:E,J,der:72", "¿MUEVES LOS ACENTOS SIN CRUZAR LAS MANOS?", "La derecha acentúa, la izquierda va suave"),
    # 5 dic 2026: redobles nuevos, nunca mostrados (formato en 3 partes: rápido, lento, con ritmo)
    ("rock_basico", "AC-27", "AC-27", "¿TU MANO DERECHA MARCA LOS ACENTOS?", "Fuerte en el tom de piso, suave en la caja", 85),
    ("pop_4_al_piso", "GD-15", "GD-15", "¿TU GOLPE DOBLE PUEDE SUBIR?", "RRLL del tom de piso al tom 2 y la caja", 90),
    ("disco", "PD-23", "PD-23", "¿PUEDES DAR LA VUELTA CON UN PARADIDDLE?", "Caja, tom 2, tom 1 y de vuelta a la caja", 95),
    ("hiphop_boom_bap", "AC-11", "AC-11", "¿TE SALEN LOS ACENTOS SUBIENDO?", "La derecha acentúa: tom de piso, tom 2 y tom 1", 90),
]


CORTO = lambda n: n >= 4          # desde E4: 6 compases (caja + un reparto), ~17 s
CINTA = {4: "GOLPE DOBLE POR LOS TOMS", 5: "PARADIDDLE POR LOS TOMS", 6: "ACENTOS ALTERNADOS EN LOS TOMS", 7: "GOLPE DOBLE AL TOM DE PISO",
         8: "ACENTOS SIN CRUZAR LAS MANOS", 9: "ACENTOS EN EL TOM DE PISO", 10: "GOLPE DOBLE QUE SUBE", 11: "PARADIDDLE DE VUELTA COMPLETA",
         12: "ACENTOS QUE SUBEN"}


# 5 dic 2026: conceptos en la portada (figura, rudimento, digitación, acentos, dónde entra)
CONCEPTOS = {8: ["Semicorcheas", "Acentos", "RRLL LRLR", "Derecha acentúa"],
             9: ["Semicorcheas", "Acentos", "RLLL RLRL", "Tiempos 3 y 4"],
             10: ["Semicorcheas", "Golpe doble", "RRLL RRLL", "Tiempos 3 y 4"],
             11: ["Semicorcheas", "Paradiddle", "RLRR LRLL", "Tiempos 3 y 4"],
             12: ["Semicorcheas", "Acentos", "RLLL RLRL", "Tiempos 3 y 4"]}

# 5 dic 2026: colores y tempos variados para que la serie no se vea repetida
COLOR = {8: "azul", 9: "violeta", 10: "verde", 11: "azul", 12: "violeta"}
BPM_N = {}


def cfg_e(n):
    est, v1, v2, hk, sub, *bp = PLAN_E[n - 1]
    g = v1[:2]
    base = _acc(v1) if g == "AC" and ":" in v1 else BASE[g]
    # desde E5: sin redoble en la caja; el reparto por los toms se oye desde el primer compás (bajo la portada)
    seq = [registrar(v1), registrar(v1), registrar(v2)] if n >= 4 else ([base, base, registrar(v1)] if CORTO(n) else [base, base, registrar(v1), registrar(v2)])
    return dict(n=n, tipo="tec", nivel=4 if g != "GD" else 3, estilo=est, bpm=BPM_N.get(n, bp[0] if bp else (70 if n == 1 else 85)), relleno=seq[0], rellenos_seq=seq, tema=COLOR.get(n, "papel"),
                diseno="tablatura", banda=True, sin_musica=True, relleno_cada=2, redoble_oculto=True, bars=6 if CORTO(n) else 8, hook=(hk, sub), _v=(g, v1, v2),
                cinta=(CINTA[n], "E") if n in CINTA else None, zona_yt=n >= 8, conceptos=CONCEPTOS.get(n))


def archivo_e(c):
    g, v1, v2 = c["_v"]
    lim = lambda x: x.replace(":", "").replace(",", "")
    return f"e{c['n']:03d}_{c['estilo']}_{lim(v1)}_{lim(v2)}_{c['bpm']}bpm.mp4"


def recorrido(cod):
    seq = VAR[cod]["seq"]; out = []
    for s in seq:
        if not out or out[-1] != NOMT[s]: out.append(NOMT[s])
    return " → ".join(out)


# títulos que parten por el estilo (versión corta, 2 dic)
TIT = {2: "El redoble que suena a pop: paradiddle de la caja a los toms ({bpm} BPM) #shorts",
       3: "El redoble que suena a rock: acentos que bajan por los toms ({bpm} BPM) #shorts",
       4: "El redoble que suena a rock con ride: golpe doble de la caja a los toms ({bpm} BPM) #shorts",
       5: "El redoble que suena a rock: un paradiddle repartido por los toms ({bpm} BPM) #shorts",
       6: "Rock con ride y acentos en los toms: el redoble con manos alternadas ({bpm} BPM) #shorts",
       7: "El redoble que suena a disco: golpe doble bajando al tom de piso ({bpm} BPM) #shorts",
       8: "¿Mueves los acentos sin cruzar las manos? Redoble en semicorcheas: rápido, lento y con ritmo #shorts",
       9: "¿Tu mano derecha marca los acentos? Redoble en semicorcheas: rápido, lento y con ritmo #shorts",
       10: "¿Tu golpe doble puede subir? Del tom de piso a la caja: rápido, lento y con ritmo #shorts",
       11: "¿Puedes dar la vuelta con un paradiddle? Rápido, lento y con ritmo disco #shorts",
       12: "¿Te salen los acentos subiendo por los toms? Rápido, lento y con ritmo hip-hop #shorts"}


def meta_e(c):
    g, v1, v2 = c["_v"]; nom = D.ESTILOS_TODOS[c["estilo"]]["nombre"].lower()
    rud = RUDN[g].split(" (")[0]
    titulo = f"Un {rud}, tres redobles: cómo repartirlo por la batería ({nom}, {c['bpm']} BPM) #shorts"
    if g == "AC": titulo = f"Acentos repartidos por los toms sobre {nom} a {c['bpm']} BPM #shorts"
    if c["n"] >= 6:     # títulos únicos desde el gancho de la portada
        hk0 = c["hook"][0].capitalize(); hk = "¿" + hk0[1].upper() + hk0[2:] if hk0.startswith("¿") else hk0
        nom2 = nom.split(" (")[0]
        titulo = f"{hk} Redoble repartido sobre {nom2}, {c['bpm']} BPM #shorts"
    if c["n"] in TIT: titulo = TIT[c["n"]].format(bpm=c["bpm"])
    if len(titulo) > 100: titulo = titulo.replace(" #shorts", "")
    intro = (f"Un rudimento repartido de dos formas por los toms, con las mismas manos, sobre {nom} a {c['bpm']} BPM.\n" if c["n"] >= 4 else
             f"El mismo redoble con las mismas manos, primero en la caja y después repartido por la batería, sobre {nom} a {c['bpm']} BPM.\n")
    desc = (intro +
            f"Rudimento: {RUDN[g]}.\n" +
            (f"Redoble 1: {recorrido(v1)}.\nRedoble 2: {recorrido(v2)}.\n" if c["n"] >= 4 else
             f"Redoble 1: todo en la caja.\nRedoble 2: {recorrido(v1)}.\n" + ("" if CORTO(c["n"]) else f"Redoble 3: {recorrido(v2)}.\n")) +
            "Las manos no cambian (R derecha, L izquierda) y nunca se cruzan: la derecha siempre queda a la derecha de la izquierda.\n"
            "Si te cuesta, tócalo primero todo en la caja y después mueve las manos a los toms sin cambiar el orden. Así un rudimento se convierte en muchos redobles.\n"
            "Mira la tablatura de izquierda a derecha, deja el video en repetición y toca junto con él.\n\n"
            "#shorts #batería #bateria #redobles #rudimentos #comotocarbateria")
    tags = ["redobles de batería", "cómo repartir un redoble", "rudimentos en los toms", rud, "fills de batería", f"{nom} batería",
            "cómo tocar batería", f"{c['bpm']} bpm", "tablatura batería", "shorts"]
    return dict(titulo=titulo, descripcion=desc, tags=tags)


if __name__ == "__main__":
    out = os.environ.get("SALIDA", "/home/claude/work/demo_e"); os.makedirs(out, exist_ok=True)
    for a in sys.argv[1:]:
        c = cfg_e(int(a)); f = os.path.join(out, archivo_e(c))
        r = D.render({k: v for k, v in c.items() if k != "_v"}, f); print(f, r, meta_e(c)["titulo"], flush=True)


# 7 dic 2026: tanda del 10 al 20 de diciembre (formato corto: lento y con ritmo). Redobles nunca mostrados.
_NUEVOS = [
    (13, "ride_rock", "PD-06", "¿TU PARADIDDLE SUBE A LA CAJA?", "Tom 1 y de vuelta a la caja", 85, "PARADIDDLE QUE SUBE", "azul"),
    (14, "hat_negras", "AC-03", "¿ACENTÚAS EN DOS TOMS DISTINTOS?", "Fuerte en el tom 1 y el tom 2, suave en la caja", 80, "ACENTOS EN DOS TOMS", "violeta"),
    (15, "medio_tiempo", "GD-42", "¿TU GOLPE DOBLE SUENA PAREJO EN UN TOM?", "Todo el redoble en el tom 1", 80, "GOLPE DOBLE EN UN TOM", "verde"),
    (16, "rock_basico", "PI-02", "¿TE SALE EL PARADIDDLE INVERTIDO EN LOS TOMS?", "Del tom 2 a la caja", 80, "PARADIDDLE INVERTIDO QUE SUBE", "azul"),
    (17, "pop_4_al_piso", "GD-37", "¿PUEDES IR Y VOLVER CON UN GOLPE DOBLE?", "Tom de piso, caja y tom 1", 90, "GOLPE DOBLE IDA Y VUELTA", "violeta"),
    (18, "disco", "AC-25", "¿TU DERECHA ACENTÚA SIEMPRE EN EL MISMO TOM?", "Fuerte en el tom 1, suave en la caja", 95, "ACENTOS EN UN SOLO TOM", "verde"),
    (19, "hiphop_boom_bap", "PD-29", "¿PUEDES IR AL TOM 2 Y VOLVER?", "Paradiddle: tom 1, tom 2 y tom 1", 85, "PARADIDDLE IDA Y VUELTA", "azul"),
    (20, "rock_bombo_extra", "GD-09", "¿SUBES DEL TOM 2 A LA CAJA SIN PERDERTE?", "Golpe doble: tom 2, tom 1 y caja", 85, "GOLPE DOBLE QUE SUBE", "violeta"),
    (21, "ride_rock", "AC-21", "¿TE SALEN LOS ACENTOS EN TRES TOMS?", "Fuerte en el tom 2, el tom 1 y el tom de piso", 85, "ACENTOS EN TRES TOMS", "verde"),
    (22, "medio_tiempo", "PI-05", "¿Y SI EL PARADIDDLE INVERTIDO EMPIEZA ABAJO?", "Del tom de piso al tom 2", 75, "PARADIDDLE INVERTIDO DESDE ABAJO", "azul"),
    (23, "rock_basico", "PD-39", "¿RECORRES TODA LA BATERÍA CON UN PARADIDDLE?", "Tom 2, tom de piso, tom 1 y caja", 90, "PARADIDDLE POR TODA LA BATERÍA", "violeta"),
]
_DIG = {"GD": ("Golpe doble", "RRLL RRLL"), "PD": ("Paradiddle", "RLRR LRLL"), "PI": ("Paradiddle invertido", "RLLR LRRL"), "AC": ("Acentos", "RLLL RLRL")}
for _n, _est, _v, _hk, _sub, _bpm, _cin, _col in _NUEVOS:
    while len(PLAN_E) < _n - 1: PLAN_E.append(None)
    if len(PLAN_E) >= _n: PLAN_E[_n - 1] = (_est, _v, _v, _hk, _sub, _bpm)
    else: PLAN_E.append((_est, _v, _v, _hk, _sub, _bpm))
    CINTA[_n] = _cin; COLOR[_n] = _col
    CONCEPTOS[_n] = ["Semicorcheas", _DIG[_v[:2]][0], _DIG[_v[:2]][1], "Tiempos 3 y 4"]
