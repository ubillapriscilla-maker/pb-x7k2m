import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mesa as M, serie_m as S
LOOP = {13, 15, 16, 20, 21, 24, 25, 28, 29, 31, 32, 35}
def cfg(n):
    c = S.cfg_m(n); c.update(limpio=True, hook_en=None, reto=n not in LOOP)
    k = c["clave"]
    if k.startswith("libro_"):
        le = k.split("_")[1]; c["hook_sub"] = S.nombre_acento(le, True)
    return c
if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for a in sys.argv[2:]:
        c = cfg(int(a)); f = os.path.join(out, S.archivo_m(c)); print(f, M.render(c, f), flush=True)
