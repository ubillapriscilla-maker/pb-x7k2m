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
BASE = {"GD": "doble_2", "PD": "paradiddle", "AC": "ac_caja"}
RUDN = {"GD": "golpe doble (RRLL)", "PD": "paradiddle (RLRR LRLL)", "AC": "acentos (la derecha acentúa, la izquierda suave)"}
ac = [int(c) for c in S.LETRAS["A"]] + [int(c) for c in S.LETRAS["I"]]
D.RELLENOS["ac_caja"] = dict(nombre="Acentos en la caja", inicio=8, hits={"snare": "x" * 8}, stick="".join(S.digitacion("der", ac)),
                             gains=[1.0 if a else S.GHOST for a in ac])


def registrar(cod):
    v = VAR[cod]
    D.RELLENOS["v_" + cod] = dict(nombre=cod, inicio=8, hits={t: "".join("x" if s == t else "-" for s in v["seq"]) for t in set(v["seq"])},
                                   stick=v["mano"], manos_todas=True, gains=v.get("gains"))
    return "v_" + cod


# (estilo publicado, variación 1, variación 2, hook, subtítulo)
PLAN_E = [
    ("rock_basico", "GD-03", "GD-13", "¿Y SI SACAS EL GOLPE DOBLE DE LA CAJA?", "Mismas manos, otros tambores"),
    ("pop_4_al_piso", "PD-01", "PD-04", "EL PARADIDDLE NO ES SOLO DE CAJA", "Mismas manos, repartido por los toms"),
    ("hat_negras", "AC-01", "AC-05", "¿DÓNDE PONES LOS ACENTOS?", "Primero en la caja, después en los toms"),
    ("ride_rock", "GD-20", "GD-36", "UN SOLO RUDIMENTO, TRES REDOBLES", "Golpe doble: caja, toms y vuelta"),
    ("rock_basico", "PD-21", "PD-33", "¿CUÁNTOS REDOBLES SALEN DE UN PARADIDDLE?", "Las manos no cambian, los tambores sí"),
]


def cfg_e(n):
    est, v1, v2, hk, sub = PLAN_E[n - 1]
    g = v1[:2]
    seq = [BASE[g], BASE[g], registrar(v1), registrar(v2)]
    return dict(n=n, tipo="tec", nivel=4 if g != "GD" else 3, estilo=est, bpm=70, relleno=seq[0], rellenos_seq=seq, tema="papel",
                diseno="tablatura", banda=True, sin_musica=True, relleno_cada=2, redoble_oculto=True, bars=8, hook=(hk, sub), _v=(g, v1, v2))


def archivo_e(c):
    g, v1, v2 = c["_v"]
    return f"e{c['n']:03d}_{c['estilo']}_{v1}_{v2}_70bpm.mp4"


def recorrido(cod):
    seq = VAR[cod]["seq"]; out = []
    for s in seq:
        if not out or out[-1] != NOMT[s]: out.append(NOMT[s])
    return " → ".join(out)


def meta_e(c):
    g, v1, v2 = c["_v"]; nom = D.ESTILOS_TODOS[c["estilo"]]["nombre"].lower()
    rud = RUDN[g].split(" (")[0]
    titulo = f"Un {rud}, tres redobles: cómo repartirlo por la batería ({nom}, 70 BPM) #shorts"
    if g == "AC": titulo = f"Acentos repartidos por los toms sobre {nom} a 70 BPM #shorts"
    if len(titulo) > 100: titulo = titulo.replace(" #shorts", "")
    desc = (f"El mismo redoble con las mismas manos, primero en la caja y después repartido por la batería, sobre {nom} a 70 BPM.\n"
            f"Rudimento: {RUDN[g]}.\n"
            f"Redoble 1: todo en la caja.\nRedoble 2: {recorrido(v1)}.\nRedoble 3: {recorrido(v2)}.\n"
            "Las manos no cambian (R derecha, L izquierda) y nunca se cruzan: la derecha siempre queda a la derecha de la izquierda.\n"
            "Practica primero en la caja, después mueve las manos a los toms sin cambiar el orden. Así un rudimento se convierte en muchos redobles.\n"
            "Mira la tablatura de izquierda a derecha, deja el video en repetición y toca junto con él.\n\n"
            "#shorts #batería #bateria #redobles #rudimentos #comotocarbateria")
    tags = ["redobles de batería", "cómo repartir un redoble", "rudimentos en los toms", rud, "fills de batería", f"{nom} batería",
            "cómo tocar batería", "70 bpm", "tablatura batería", "shorts"]
    return dict(titulo=titulo, descripcion=desc, tags=tags)


if __name__ == "__main__":
    out = os.environ.get("SALIDA", "/home/claude/work/demo_e"); os.makedirs(out, exist_ok=True)
    for a in sys.argv[1:]:
        c = cfg_e(int(a)); f = os.path.join(out, archivo_e(c))
        r = D.render({k: v for k, v in c.items() if k != "_v"}, f); print(f, r, meta_e(c)["titulo"], flush=True)
