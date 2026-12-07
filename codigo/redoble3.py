"""Redobles en 3 partes (pedido de Priscilla, 5 dic 2026):
1) el redoble solo y rápido (gancho), 2) el redoble solo y lento para aprender, 3) el redoble dentro del ritmo."""
import os, sys, subprocess, tempfile
import drumlib as D, serie_e as E

D.ESTILOS_TODOS["solo_redoble"] = dict(nombre="Solo el redoble", nivel=1, bpm=60, hits={"aro": "x---x-----------"})   # conteo 1, 2 y entra el redoble

D.ESTILOS_TODOS["solo_redoble_ini"] = dict(nombre="Solo el redoble", nivel=1, bpm=60, hits={"aro": "--------x---x---"})  # redoble en 1-2, conteo 3, 4


def al_inicio(fill):
    k = "ini_" + fill
    if k not in D.RELLENOS: D.RELLENOS[k] = dict(D.RELLENOS[fill], inicio=0)
    return k


def solo(fill):
    k = "solo_" + fill
    if k not in D.RELLENOS:
        r = D.RELLENOS[fill]; n = 16 - r["inicio"]; rep = 16 // n
        D.RELLENOS[k] = dict(r, inicio=0, hits={v: (h + "-" * (n - len(h))) * rep for v, h in r["hits"].items()},
                             stick=r["stick"] * rep, **({"gains": list(r["gains"]) * rep} if r.get("gains") else {}))
    return k

def render(n, salida, fill=None, rapido=None, lento=60):
    c = E.cfg_e(n); g, v1, v2 = c["_v"]
    fill = fill or E.registrar(v1)
    rapido = rapido or c["bpm"] + 25
    nom = E.CINTA.get(n, "REDOBLE").capitalize()
    comun = dict(c, sin_portada=True, redoble_oculto=False, hook=None, zona_yt=True, sobrio=True)
    partes = [
        dict(comun, estilo="solo_redoble_ini", bpm=rapido, relleno=al_inicio(fill), rellenos_seq=None, relleno_cada=1, bars=2, sin_crash=True, un_compas=True, ocultar=("aro",),
             sin_portada=False, hook=c["hook"],   # portada al inicio: gancho y miniatura distinta para cada video
             cinta=(c["hook"][0], "E"), linea2=f"1 · Así suena rápido  ·  {rapido} BPM", cta_final=False),
        dict(comun, estilo="solo_redoble", bpm=lento, relleno=fill, rellenos_seq=None, relleno_cada=1, bars=2, sin_crash=True, un_compas=True, ocultar=("aro",),
             cinta=("AHORA LENTO, PARA APRENDER", "E"), linea2=f"2 · {nom}  ·  {lento} BPM", cta_final=False),
        dict(comun, bpm=c["bpm"], relleno=fill, rellenos_seq=None, relleno_cada=2, bars=2, un_compas=True,
             cinta=("AHORA CON EL RITMO", "E"), linea2=f"3 · {D.ESTILOS_TODOS[c['estilo']]['nombre']}  ·  {c['bpm']} BPM", cta_final=True),
    ]
    tmp = tempfile.mkdtemp(); fs = []
    for i, p in enumerate(partes):
        f = os.path.join(tmp, f"p{i}.mp4"); D.render(p, f); fs.append(f)
    inp = sum([["-i", f] for f in fs], [])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-filter_complex",
                    "[0:v][0:a][1:v][1:a][2:v][2:a]concat=n=3:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", salida], check=True)
    return salida

if __name__ == "__main__":
    out = os.environ.get("SALIDA", "/home/claude/work/demo_r3"); os.makedirs(out, exist_ok=True)
    for a in sys.argv[1:]:
        c = E.cfg_e(int(a)); print(render(int(a), os.path.join(out, "r3_" + E.archivo_e(c))))


def render_corto(n, salida, fill=None, lento=60):
    """Versión corta (7 dic 2026, ~13 s para que se repita): portada sobre la parte lenta, después con el ritmo."""
    c = E.cfg_e(n); g, v1, v2 = c["_v"]
    fill = fill or E.registrar(v1)
    nom = E.CINTA.get(n, "REDOBLE").capitalize()
    comun = dict(c, sin_portada=True, redoble_oculto=False, hook=None, zona_yt=True, sobrio=True)
    partes = [
        dict(comun, estilo="solo_redoble", bpm=lento, relleno=fill, rellenos_seq=None, relleno_cada=1, bars=2, sin_crash=True, un_compas=True, ocultar=("aro",),
             sin_portada=False, hook=c["hook"], cinta=("PRIMERO LENTO", "E"), linea2=f"{nom}  ·  {lento} BPM", cta_final=False),
        dict(comun, bpm=c["bpm"], relleno=fill, rellenos_seq=None, relleno_cada=2, bars=2, un_compas=True,
             cinta=("AHORA CON EL RITMO", "E"), linea2=f"{D.ESTILOS_TODOS[c['estilo']]['nombre']}  ·  {c['bpm']} BPM", cta_final=True),
    ]
    tmp = tempfile.mkdtemp(); fs = []
    for i, p in enumerate(partes):
        f = os.path.join(tmp, f"p{i}.mp4"); D.render(p, f); fs.append(f)
    inp = sum([["-i", f] for f in fs], [])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-filter_complex",
                    "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", salida], check=True)
    return salida
