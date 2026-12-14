"""Unidades 4 a 10 del estudio de jazz de Priscilla (14 dic 2026). Videos privados.

Cada unidad: grilla (G pasos por tiempo), pasos del video, bloques y la ficha para la guía PDF.
Fuentes de los patrones (verificadas antes de armar cada video):
- 4 Bossa nova: hi-hat en corcheas parejas, aro (cross-stick) con la clave de bossa 3-2 (como la clave son, pero la
  segunda nota del "2" se atrasa una corchea), bombo como el surdo: 1, y del 2, 3, y del 4.
- 5 Hard bop: shuffle de "Moanin'" (Art Blakey): ride de jazz, fantasmas en la caja alternando con el backbeat en 2 y 4;
  el hi-hat fuerte en 2 y 4; el press roll que crece hacia el 1.
- 6 Afrocubano 6/8 (bembé): campana de 6/8 (7 golpes en 12 corcheas) y la clave de 6/8; se puede pensar en 6/8 o en
  tresillos de 4/4.
- 7 Fusión: semicorcheas con notas fantasma (backbeat en 2 y 4), el backbeat adelantado de "Chameleon" (caja en la
  semicorchea antes del 2) y ejercicios lineales (ninguna pieza suena junto a otra).
- 8 Bebop: ride liviano, el bombo deja de marcar y "tira bombas" (Kenny Clarke), cambios de 4 compases.
- 9 Modal: tresillos que usan la nota del medio, 3 contra 4 y frases de 3 tiempos sobre 4/4 (Elvin Jones).
- 10 Free: texturas, dinámica, pregunta y respuesta y tocar libre sobre una nota pedal.
Evento: (paso, voz, intensidad, mano, extra). Ver jazz_u2.py para los extras (z, lig, r, flam, drag);
aquí se suman {"largo": n} (redoble presionado de n pasos) y {"cresc": True} (crece).
"""
from types import SimpleNamespace as NS
import jazz_patrones as J1

LAB16 = ["1", "e", "y", "a", "2", "e", "y", "a", "3", "e", "y", "a", "4", "e", "y", "a"]
LAB12 = J1.LAB12
LAB68 = ["1", "2", "3", "4", "5", "6", "1", "2", "3", "4", "5", "6"]
NOM = {"crash": "Crash", "ride": "Ride", "bell": "Campana", "hh": "Hi-hat", "t1": "Tom 1", "t3": "Tom piso",
       "snare": "Caja", "aro": "Aro", "hhp": "Hi-hat (pie)", "kick": "Bombo"}
ORDEN = ["crash", "bell", "ride", "hh", "t1", "t3", "snare", "aro", "hhp", "kick"]


def ev(steps, voz, g, mano=None, x=None):
    return [(s, voz, g, mano, dict(x)) if x else (s, voz, g, mano) for s in steps]


def notas(lista):
    """[(paso, voz, mano)] -> eventos de relleno (primer golpe de cada tiempo un poco más fuerte)."""
    return [(s, v, 0.84, m) for (s, v, m) in lista]


def con_crash(e, mano_crash=None):
    out = [x for x in e if not (x[0] == 0 and x[1] in ("ride", "hh", "bell", "kick"))]
    return out + [(0, "crash", 1.0, mano_crash), (0, "kick", 0.95, None)]


def frase(base, relleno, mitad, cierre=con_crash):
    """3 compases de ritmo + compás 4 con el relleno en la segunda mitad; al volver, cierre en el 1."""
    def f(i):
        if i % 4 == 3:
            b = [e for e in base(i) if e[0] < mitad or e[1] in ("hhp", "kick")]
            return b + relleno
        e = base(i)
        return cierre(e) if (i % 4 == 0 and i > 0) else e
    return f


def bloques_de(pasos, rud):
    out = []
    for p in pasos:
        for b in p["bloques"]:
            bpm, bars = b[0], b[1]
            clave = b[2] if len(b) > 2 else None
            if clave and clave in rud:
                fn = rud[clave]["fn"]; et = f"{rud[clave]['nombre']}  ·  {rud[clave]['mano']}"
            else:
                fn = p["fn"]; et = p["sub"]
            out.append(dict(paso=p, bpm=bpm, bars=bars, fn=fn, etiqueta=et, mudo=p.get("mudo", False), clave=clave,
                            feel=p.get("feel", lambda i: 4), banda=p.get("banda", lambda i: True),
                            llamada=p.get("llamada", False), libre=p.get("libre", False)))
    return out


def P(n, titulo, sub, texto, bloques, fn=None, **kw):
    return dict(n=n, titulo=titulo, sub=sub, texto=texto, bloques=bloques, fn=fn, **kw)


T6 = lambda: [70, 80, 90, 100, 110, 120]


# =========================================================================== 4 · BOSSA NOVA (semicorcheas, recto)
def _u4():
    HH = lambda: ev(range(0, 16, 2), "hh", 0.5)
    KICK = lambda: ev((0, 6, 8, 14), "kick", 0.55)
    CA, CB = (0, 6, 12), (4, 10)                         # clave de bossa 3-2: compás A y compás B
    clave = lambda pos: ev(pos, "aro", 0.72, "L")
    surdo = lambda i: HH() + KICK()
    def bossa(i, rev=False):
        a = (i % 2 == 0) != rev
        return HH() + KICK() + clave(CA if a else CB)
    def ride_bossa(i):
        return ev(range(0, 16, 2), "ride", 0.5) + ev((4, 12), "hhp", 0.6) + KICK() + clave(CB if i % 2 == 0 else CA)
    rud = {
        "simple": dict(nombre="Golpe simple en semicorcheas", mano="R L R L  R L R L",
                       notas=notas([(8 + k, "snare", "RL"[k % 2]) for k in range(8)])),
        "ppd": dict(nombre="Paradiddle", mano="R L R R  L R L L",
                    notas=notas([(8 + k, "snare", m) for k, m in enumerate("RLRRLRLL")])),
        "doble": dict(nombre="Golpe doble", mano="R R L L  R R L L",
                      notas=notas([(8 + k, "snare", m) for k, m in enumerate("RRLLRRLL")])),
        "toms": dict(nombre="Paradiddle repartido: R en el tom de piso, L en la caja", mano="R L R R  L R L L",
                     notas=notas([(8 + k, "t3" if m == "R" else "snare", m) for k, m in enumerate("RLRRLRLL")])),
    }
    for k in rud:
        rud[k]["fn"] = frase(bossa, rud[k]["notas"], 8)
    pasos = [
        P(1, "El hi-hat y el surdo", "Hi-hat en corcheas parejas y bombo en 1, y del 2, 3, y del 4",
          ["Corcheas parejas, sin swing: aquí no hay tresillos.", "El bombo imita al surdo brasileño: suave, talón abajo.",
           "Cuenta 1 e y a: el bombo cae en el 1, la y del 2, el 3 y la y del 4."], [(70, 12), (85, 12), (100, 12)], surdo),
        P(2, "La clave de bossa en el aro", "Clave 3-2 con la izquierda en el aro (cross-stick)",
          ["La izquierda apoya la baqueta en la caja y golpea el aro.", "Compás A: 1, y del 2 y 4. Compás B: 2 y la y del 3.",
           "Se alternan A y B: es la clave de bossa 3-2."], [(70, 12), (85, 12), (100, 12), (115, 12)], bossa),
        P(3, "Ride, pie y clave 2-3", "La derecha al ride, el pie en 2 y 4 y la clave empieza por el compás B",
          ["La derecha pasa al ride, siempre en corcheas.", "El pie cierra el hi-hat en el 2 y el 4.",
           "La clave se da vuelta: primero el compás B, después el A (2-3)."], [(80, 12), (100, 12), (120, 12)], ride_bossa),
        P(4, "Rudimentos dentro de la bossa", "3 compases de ritmo + relleno de semicorcheas en el 3 y el 4",
          ["Cada 4 compases, el 3 y el 4 son un relleno en la caja.", "El bombo sigue. Al volver, crash y bombo en el 1.",
           "El tempo sube de 10 en 10, de 70 a 120."], [(b, 12, r) for r in ("simple", "ppd", "doble") for b in T6()]),
        P(5, "El relleno por la batería", "Paradiddle: la derecha en el tom de piso y la izquierda en la caja",
          ["R en el tom de piso, L en la caja.", "Las manos no se cruzan.", "Cierra en el 1 con crash y bombo."],
          [(70, 12, "toms"), (85, 12, "toms"), (100, 12, "toms")]),
        P(6, "Ahora tú, sin batería", "Solo bajo y piano: toca la bossa y tus rellenos",
          ["La batería no suena: la tocas tú.", "Hi-hat, surdo y clave; un relleno cada 4 compases.", "La partitura es solo una guía."],
          [(100, 24), (115, 24)], bossa, mudo=True),
    ]
    info = dict(tag="ESTUDIO DE JAZZ  ·  UNIDAD 4: BOSSA NOVA", titulo="Bossa nova: el jazz que llegó de Brasil",
                bajada="Corcheas parejas, el surdo en el bombo, la clave en el aro y rudimentos en semicorcheas.",
                musica="Video privado de estudio  ·  bajo y piano: bossa en Do", estilo="bossa",
                leyenda="x en la línea de la caja = aro (cross-stick)  ·  dorado = golpe fuerte  ·  1 e y a = semicorcheas",
                fin=["Repite el paso donde más te equivocaste, no el video completo.",
                     "Meta de la unidad: la bossa con clave y los 3 rellenos a 120 BPM sin errores.",
                     "Anota en tu guía hasta qué tempo te salió limpio."])
    guia = dict(
        titulo="Unidad 4 · Bossa nova", sub="El jazz que llegó de Brasil a fines de los 50: suave, en corcheas parejas.",
        intro="La bossa nace del samba. En la batería, el hi-hat lleva corcheas parejas, el bombo imita al surdo (1, y del 2, 3, "
              "y del 4) y la izquierda toca en el aro la <b>clave de bossa</b>: parecida a la clave cubana, pero la segunda nota "
              "del “2” se atrasa una corchea. Aquí la grilla es de semicorcheas: <b>1 e y a</b>.",
        patrones=[("Paso 1 · Hi-hat y surdo", [surdo(0)], None, None),
                  ("Paso 2 · La clave de bossa 3-2 en el aro (compás A y compás B)", [bossa(0), bossa(1)], ["Compás A", "Compás B"], None),
                  ("Paso 3 · Ride, pie en 2 y 4 y clave 2-3", [ride_bossa(0), ride_bossa(1)], ["Compás B", "Compás A"], None)],
        rud=[("simple", None), ("ppd", None), ("doble", None)],
        toms=("toms", "R en el tom de piso, L en la caja; cierra en el 1 con crash y bombo."),
        sin="Suenan solo el bajo y el piano sobre una bossa en Do. Toca el ritmo con la clave y un relleno cada 4 compases.",
        semana="día 1, paso 1 · día 2, paso 2 · día 3, paso 3 · día 4, golpe simple · día 5, paradiddle y golpe doble · "
               "día 6, pasos 5 y 6 · día 7, escuchar a João Gilberto y Stan Getz.",
        registro=["Paso 1 · hi-hat y surdo", "Paso 2 · clave 3-2", "Paso 3 · ride y clave 2-3", "Paso 4 · golpe simple",
                  "Paso 4 · paradiddle", "Paso 4 · golpe doble", "Paso 5 · por la batería", "Paso 6 · un coro sin perderme"])
    return NS(n=4, G=4, LAB=LAB16, COMPAS="4/4", SWING=None, VOCES=ORDEN, NOMBRE=NOM, PASOS=pasos, RUD=rud,
              bloques=lambda: bloques_de(pasos, rud), INFO=info, GUIA=guia, BPMS=(70, 80, 90, 100, 110, 120))


# =========================================================================== 5 · HARD BOP (tresillos)
def _u5():
    def bb(i=0, fantasma=False):
        e = ev(J1.RIDE, "ride", 0.8) + ev((3, 9), "hhp", 0.85) + ev((0, 3, 6, 9), "kick", 0.34)
        e += ev((3, 9), "snare", 0.82, "L")
        if fantasma:
            e += ev((2, 8), "snare", 0.3, "L")
        return e
    shuffle = lambda i: bb(i, True)
    press = [(9, "snare", 0.75, "L", {"z": True, "largo": 3, "cresc": True})]
    def con_press(i):
        if i % 4 == 3:
            return [e for e in shuffle(i) if e[0] < 9 or e[1] in ("hhp", "kick")] + press
        return con_crash(shuffle(i)) if (i % 4 == 0 and i > 0) else shuffle(i)
    rud = {
        "flamacc": dict(nombre="Flam accent", mano="lR L R  ·  rL R L",
                        notas=[(6, "snare", 0.98, "lR", {"flam": "l"}), (7, "snare", 0.6, "L"), (8, "snare", 0.6, "R"),
                               (9, "snare", 0.98, "rL", {"flam": "r"}), (10, "snare", 0.6, "R"), (11, "snare", 0.6, "L")]),
        "swiss": dict(nombre="Swiss army triplet", mano="lR R L  ·  lR R L",
                      notas=[(6, "snare", 0.98, "lR", {"flam": "l"}), (7, "snare", 0.6, "R"), (8, "snare", 0.6, "L"),
                             (9, "snare", 0.98, "lR", {"flam": "l"}), (10, "snare", 0.6, "R"), (11, "snare", 0.6, "L")]),
        "press": dict(nombre="Press roll largo de Blakey", mano="redoble del 3 al 4, creciendo hasta el crash",
                      notas=[(6, "snare", 0.75, "R+L", {"z": True, "largo": 6, "cresc": True})]),
        "toms": dict(nombre="Swiss army triplet por los toms", mano="lR R L en el tom 1  ·  lR R L en el tom de piso",
                     notas=[(6, "t1", 0.98, "lR", {"flam": "l"}), (7, "t1", 0.6, "R"), (8, "snare", 0.6, "L"),
                            (9, "t3", 0.98, "lR", {"flam": "l"}), (10, "t3", 0.6, "R"), (11, "snare", 0.6, "L")]),
    }
    for k in rud:
        rud[k]["fn"] = frase(shuffle, rud[k]["notas"], 6)
    pasos = [
        P(1, "El backbeat de hard bop", "Ride, hi-hat fuerte en 2 y 4 y caja en 2 y 4",
          ["El ride sigue igual que en la unidad 1.", "El pie cierra el hi-hat con fuerza en el 2 y el 4, como Art Blakey.",
           "La caja marca el 2 y el 4: más peso que en el swing."], [(90, 12), (110, 12), (130, 12)], bb),
        P(2, "El shuffle de Moanin'", "Nota fantasma en la caja justo antes del 2 y del 4",
          ["La izquierda toca una fantasma en la y del 1 y en la y del 3.", "Enseguida, el golpe fuerte en el 2 y el 4.",
           "Fantasma casi sin sonido; backbeat claro."], [(90, 12), (110, 12), (130, 12)], shuffle),
        P(3, "El press roll de Blakey", "Cada 4 compases, redoble presionado en el 4 que crece hasta el crash",
          ["En el compás 4, el 4 es un redoble presionado.", "Empieza suave y crece hasta el 1.",
           "Ahí cae el crash con el bombo."], [(90, 12), (110, 12), (130, 12)], con_press),
        P(4, "Rudimentos dentro del shuffle", "3 compases de shuffle + relleno en el 3 y el 4",
          ["Cada 4 compases, el 3 y el 4 son un relleno.", "Al volver, crash y bombo en el 1.",
           "El tempo sube de 10 en 10, de 80 a 130."],
          [(b, 12, r) for r in ("flamacc", "swiss", "press") for b in (80, 90, 100, 110, 120, 130)]),
        P(5, "El relleno por la batería", "Swiss army triplet: tom 1 y tom de piso, la izquierda en la caja",
          ["lR R en el tom, L en la caja.", "Primero el tom 1, después el tom de piso.", "Cierra en el 1 con crash y bombo."],
          [(90, 12, "toms"), (110, 12, "toms"), (130, 12, "toms")]),
        P(6, "Ahora tú, sin batería", "Solo bajo y piano: toca el shuffle y tus rellenos",
          ["La batería no suena: la tocas tú.", "Shuffle, press roll y un relleno cada 4 compases.", "La partitura es solo una guía."],
          [(110, 24), (130, 24)], shuffle, mudo=True),
    ]
    info = dict(tag="ESTUDIO DE JAZZ  ·  UNIDAD 5: HARD BOP", titulo="Hard bop: el swing con peso",
                bajada="El backbeat, el shuffle de Moanin', el press roll de Blakey y rudimentos con flams.",
                musica="Video privado de estudio  ·  bajo y piano: blues menor en Fa", estilo="hardbop",
                leyenda="Dorado = golpe fuerte  ·  nota entre paréntesis = fantasma  ·  z = redoble presionado",
                fin=["Repite el paso donde más te equivocaste, no el video completo.",
                     "Meta de la unidad: el shuffle con press roll y los 3 rellenos a 130 BPM sin errores.",
                     "Anota en tu guía hasta qué tempo te salió limpio."])
    guia = dict(
        titulo="Unidad 5 · Hard bop", sub="Fines de los 50: el swing con más peso, blues y gospel.",
        intro="El hard bop toma el swing y le pone peso. En “Moanin’” de Art Blakey el ride sigue con el patrón de jazz, "
              "y la caja alterna <b>notas fantasma con golpes fuertes en el 2 y el 4</b>: es el shuffle. Blakey cerraba el "
              "hi-hat con fuerza en el 2 y el 4, y su <b>press roll</b> crecía hasta caer en el 1.",
        patrones=[("Paso 1 · El backbeat de hard bop", [bb(0)], None, None),
                  ("Paso 2 · El shuffle de Moanin' (fantasma antes del 2 y del 4)", [shuffle(0)], None, None),
                  ("Paso 3 · El press roll de Blakey (compás 4 y vuelta al 1)", [con_press(3), con_press(4)],
                   ["Comp. 4: press roll", "Vuelve al 1 con crash"], "La z en la plica = redoble presionado; crece hasta el crash.")],
        rud=[("flamacc", None), ("swiss", None), ("press", None)],
        toms=("toms", "La izquierda queda en la caja; la derecha va del tom 1 al tom de piso."),
        sin="Suenan solo el bajo y el piano sobre un blues menor en Fa. Toca el shuffle, el press roll y un relleno cada 4 compases.",
        semana="día 1, paso 1 · día 2, paso 2 · día 3, paso 3 · día 4, flam accent · día 5, swiss army triplet y press roll · "
               "día 6, pasos 5 y 6 · día 7, escuchar “Moanin’”.",
        registro=["Paso 1 · backbeat", "Paso 2 · shuffle", "Paso 3 · press roll", "Paso 4 · flam accent",
                  "Paso 4 · swiss army triplet", "Paso 4 · press roll largo", "Paso 5 · por la batería", "Paso 6 · un coro sin perderme"])
    return NS(n=5, G=3, LAB=LAB12, COMPAS="4/4", SWING=None, VOCES=ORDEN, NOMBRE=NOM, PASOS=pasos, RUD=rud,
              bloques=lambda: bloques_de(pasos, rud), INFO=info, GUIA=guia, BPMS=(80, 90, 100, 110, 120, 130))


# =========================================================================== 6 · AFROCUBANO 6/8 (12/8)
def _u6():
    BELL = (0, 2, 4, 5, 7, 9, 11)
    CLAVE = (0, 2, 4, 7, 9)
    pies = lambda: ev((0, 6), "kick", 0.6) + ev((3, 9), "hhp", 0.6)
    campana = lambda i: ev(BELL, "bell", 0.7, "R") + pies()
    clave = lambda i: ev(CLAVE, "aro", 0.72, "L") + pies()
    juntas = lambda i: ev(BELL, "bell", 0.7) + ev(CLAVE, "aro", 0.72, "L") + pies()
    rud = {
        "ppdd": dict(nombre="Paradiddle-diddle", mano="R L R R L L",
                     notas=notas([(6 + k, "snare", m) for k, m in enumerate("RLRRLL")])),
        "doble": dict(nombre="Golpe doble", mano="R R L L R R",
                      notas=notas([(6 + k, "snare", m) for k, m in enumerate("RRLLRR")])),
        "simple": dict(nombre="Golpe simple", mano="R L R L R L",
                       notas=notas([(6 + k, "snare", m) for k, m in enumerate("RLRLRL")])),
        "toms": dict(nombre="Paradiddle-diddle: R en el tom 1, L en la caja", mano="R L R R L L",
                     notas=notas([(6 + k, "t1" if m == "R" else "snare", m) for k, m in enumerate("RLRRLL")])),
    }
    for k in rud:
        rud[k]["fn"] = frase(juntas, rud[k]["notas"], 6)
    pasos = [
        P(1, "La campana de 6/8", "Campana del ride (7 golpes) con bombo en 1 y 4 y pie en 3 y 6... del pulso",
          ["La derecha toca la campana del ride: 7 golpes cada 12 corcheas.", "El bombo marca el 1 de cada grupo de 6.",
           "El pie cierra el hi-hat en el 4 de cada grupo."], [(60, 12), (70, 12), (80, 12)], campana),
        P(2, "La clave de 6/8 en el aro", "La izquierda en el aro: 5 golpes cada 12 corcheas",
          ["La clave de 6/8 sale de la misma campana: le faltan 2 golpes.", "Mismos pies que en el paso 1.",
           "Cuenta 1 2 3 4 5 6, 1 2 3 4 5 6."], [(60, 12), (70, 12), (80, 12)], clave),
        P(3, "Campana y clave juntas", "La derecha en la campana y la izquierda en el aro con la clave",
          ["Las dos manos coinciden en los golpes de la clave.", "La derecha agrega los 2 golpes que faltan.",
           "Es el bembé en la batería."], [(60, 12), (70, 12), (80, 12), (90, 12)], juntas),
        P(4, "Rudimentos en 6/8", "3 compases de bembé + relleno en la segunda mitad del compás",
          ["Cada 4 compases, la segunda mitad es un relleno de 6 corcheas.", "Al volver, crash y bombo en el 1.",
           "El tempo sube de 10 en 10, de 60 a 110."],
          [(b, 12, r) for r in ("ppdd", "doble", "simple") for b in (60, 70, 80, 90, 100, 110)]),
        P(5, "El relleno por la batería", "Paradiddle-diddle: R en el tom 1, L en la caja",
          ["La derecha en el tom 1, la izquierda en la caja.", "R L R R L L encaja justo en medio compás de 6/8.",
           "Cierra en el 1 con crash y bombo."], [(60, 12, "toms"), (75, 12, "toms"), (90, 12, "toms")]),
        P(6, "Ahora tú, sin batería", "Solo bajo y piano: toca el bembé y tus rellenos",
          ["La batería no suena: la tocas tú.", "Campana, clave y un relleno cada 4 compases.", "La partitura es solo una guía."],
          [(70, 24), (90, 24)], juntas, mudo=True),
    ]
    pasos[0]["sub"] = "Campana del ride (7 golpes), bombo en el 1 y pie en el 4 de cada grupo de 6"
    info = dict(tag="ESTUDIO DE JAZZ  ·  UNIDAD 6: AFROCUBANO 6/8", titulo="Afrocubano en 6/8: el bembé",
                bajada="La campana de 6/8, la clave, las dos juntas y rudimentos que caben en 6 corcheas.",
                musica="Video privado de estudio  ·  bajo y piano: vamp menor en Do, en 6/8", estilo="afro68",
                leyenda="Rombo = campana del ride  ·  x en la línea de la caja = aro  ·  1 a 6 = corcheas de 6/8",
                fin=["Repite el paso donde más te equivocaste, no el video completo.",
                     "Meta de la unidad: campana y clave juntas y los 3 rellenos a 110 sin errores.",
                     "Anota en tu guía hasta qué tempo te salió limpio."])
    guia = dict(
        titulo="Unidad 6 · Afrocubano en 6/8 (bembé)", sub="Desde los 40, el jazz se mezcla con los ritmos afrocubanos.",
        intro="El 6/8 afrocubano (bembé) viene de la música religiosa de origen africano en Cuba. Su base es la <b>campana de "
              "6/8</b>: 7 golpes cada 12 corcheas; la <b>clave de 6/8</b> sale de la misma campana. Se puede pensar en 6/8 o en "
              "tresillos de 4/4. Aquí se escribe en <b>12/8</b> (dos compases de 6/8) y se cuenta 1 2 3 4 5 6. El tempo (BPM) "
              "es el de la negra con puntillo. La cáscara, el mambo y el songo quedan para la serie de ritmos latinos.",
        patrones=[("Paso 1 · La campana de 6/8 con bombo y pie", [campana(0)], None, None),
                  ("Paso 2 · La clave de 6/8 en el aro", [clave(0)], None, None),
                  ("Paso 3 · Campana y clave juntas", [juntas(0)], None, None)],
        rud=[("ppdd", None), ("doble", None), ("simple", None)],
        toms=("toms", "R en el tom 1, L en la caja; cierra en el 1 con crash y bombo."),
        sin="Suenan solo el bajo y el piano en 6/8. Toca campana y clave y un relleno cada 4 compases.",
        semana="día 1, paso 1 · día 2, paso 2 · día 3, paso 3 · día 4, paradiddle-diddle · día 5, golpe doble y simple · "
               "día 6, pasos 5 y 6 · día 7, escuchar “Manteca” de Dizzy Gillespie.",
        registro=["Paso 1 · campana", "Paso 2 · clave", "Paso 3 · campana y clave", "Paso 4 · paradiddle-diddle",
                  "Paso 4 · golpe doble", "Paso 4 · golpe simple", "Paso 5 · por la batería", "Paso 6 · un coro sin perderme"])
    return NS(n=6, G=3, LAB=LAB68, COMPAS="12/8", SWING=None, VOCES=ORDEN, NOMBRE=NOM, PASOS=pasos, RUD=rud,
              bloques=lambda: bloques_de(pasos, rud), INFO=info, GUIA=guia, BPMS=(60, 70, 80, 90, 100, 110))


# =========================================================================== 7 · FUSIÓN (semicorcheas)
def _u7():
    HH = lambda: ev(range(0, 16, 2), "hh", 0.6)
    def corcheas(i):
        return HH() + ev((4, 12), "snare", 0.85, "L") + ev((0, 8, 10), "kick", 0.7)
    def fantasmas(i):
        return corcheas(i) + ev((3, 11), "snare", 0.3, "L")
    def adelantado(i):
        return HH() + ev((3, 12), "snare", 0.9, "L") + ev((7,), "snare", 0.3, "L") + ev((0, 8, 10), "kick", 0.7)
    LIN = [(0, "kick", 0.7, None), (1, "hh", 0.6, "R"), (2, "snare", 0.3, "L"), (3, "hh", 0.6, "R"),
           (4, "snare", 0.9, "L"), (5, "hh", 0.6, "R"), (6, "kick", 0.7, None), (7, "hh", 0.6, "R"),
           (8, "kick", 0.7, None), (9, "hh", 0.6, "R"), (10, "snare", 0.3, "L"), (11, "hh", 0.6, "R"),
           (12, "snare", 0.9, "L"), (13, "hh", 0.6, "R"), (14, "kick", 0.7, None), (15, "hh", 0.6, "R")]
    lineal = lambda i: list(LIN)
    def seis(start):
        m = "RLLRRLRL"; acc = (0, 5)
        return [(start + k, "snare", 0.98 if k in acc else 0.6, c) for k, c in enumerate(m)]
    rud = {
        "ppd": dict(nombre="Paradiddle", mano="R L R R  L R L L", notas=notas([(8 + k, "snare", m) for k, m in enumerate("RLRRLRLL")])),
        "inv": dict(nombre="Paradiddle invertido", mano="R L L R  L R R L", notas=notas([(8 + k, "snare", m) for k, m in enumerate("RLLRLRRL")])),
        "seis": dict(nombre="Redoble de 6 + 2 golpes", mano="R L L R R L  R L", notas=seis(8)),
        "toms": dict(nombre="Paradiddle por la batería: R tom 1 y tom de piso, L caja", mano="R L R R  L R L L",
                     notas=notas([(8 + k, ("t1" if k < 4 else "t3") if m == "R" else "snare", m) for k, m in enumerate("RLRRLRLL")])),
    }
    for k in rud:
        rud[k]["fn"] = frase(fantasmas, rud[k]["notas"], 8)
    pasos = [
        P(1, "El groove de corcheas", "Hi-hat en corcheas, caja en 2 y 4, bombo en 1, 3 y la y del 3",
          ["Corcheas parejas: aquí no hay swing.", "Es la base, cerca de lo que ya tocas.", "Cuenta 1 e y a."],
          [(80, 12), (90, 12), (100, 12)], corcheas),
        P(2, "Las notas fantasma", "Fantasma en la a del 1 y del 3, justo antes del backbeat",
          ["La izquierda toca muy suave en la a del 1 y la a del 3.", "El 2 y el 4 siguen fuertes.",
           "Al principio puedes tocar la fantasma un poco más fuerte para ubicarla."], [(80, 12), (90, 12), (100, 12)], fantasmas),
        P(3, "El backbeat adelantado", "La idea de Chameleon: la caja se adelanta a la semicorchea antes del 2",
          ["El golpe fuerte de caja cae en la a del 1, no en el 2.", "El 4 se queda en su lugar.",
           "Da ese salto funky de la fusión de los 70."], [(80, 12), (90, 12), (100, 12)], adelantado),
        P(4, "Rudimentos dentro del groove", "3 compases de groove + relleno de semicorcheas en el 3 y el 4",
          ["Cada 4 compases, el 3 y el 4 son un relleno.", "Al volver, crash y bombo en el 1.", "El tempo sube de 10 en 10, de 70 a 120."],
          [(b, 12, r) for r in ("ppd", "inv", "seis") for b in T6()]),
        P(5, "Un groove lineal", "Ninguna pieza suena al mismo tiempo que otra",
          ["Bombo, hi-hat y caja se turnan: nunca dos juntos.", "La caja fuerte en el 2 y el 4; las otras, fantasma.",
           "Lento y parejo antes de subir."], [(70, 12), (80, 12), (90, 12)], lineal),
        P(6, "Ahora tú, sin batería", "Solo bajo y piano eléctrico: toca el groove y tus rellenos",
          ["La batería no suena: la tocas tú.", "Groove con fantasmas y un relleno cada 4 compases.", "La partitura es solo una guía."],
          [(90, 24), (100, 24)], fantasmas, mudo=True),
    ]
    info = dict(tag="ESTUDIO DE JAZZ  ·  UNIDAD 7: FUSIÓN", titulo="Fusión: jazz, funk y rock",
                bajada="Semicorcheas parejas, notas fantasma, el backbeat adelantado y un groove lineal.",
                musica="Video privado de estudio  ·  bajo eléctrico y piano eléctrico: vamp en Si bemol menor", estilo="fusion",
                leyenda="Dorado = golpe fuerte  ·  nota entre paréntesis = fantasma  ·  1 e y a = semicorcheas",
                fin=["Repite el paso donde más te equivocaste, no el video completo.",
                     "Meta de la unidad: los 3 rellenos a 120 y el groove lineal a 90 sin errores.",
                     "Anota en tu guía hasta qué tempo te salió limpio."])
    guia = dict(
        titulo="Unidad 7 · Fusión", sub="Los 70: el jazz se mezcla con el funk y el rock.",
        intro="La fusión usa <b>semicorcheas parejas</b>, notas fantasma y grooves lineales (ninguna pieza suena al mismo "
              "tiempo que otra). En “Chameleon” de Herbie Hancock, Harvey Mason <b>adelanta la caja a la semicorchea antes "
              "del 2</b>: eso le da el salto funky. El groove lineal del paso 5 es un ejercicio para trabajar esa idea.",
        patrones=[("Paso 1 · El groove de corcheas", [corcheas(0)], None, None),
                  ("Paso 2 · Notas fantasma antes del backbeat", [fantasmas(0)], None, None),
                  ("Paso 3 · El backbeat adelantado (idea de Chameleon)", [adelantado(0)], None, None),
                  ("Paso 5 · Groove lineal", [lineal(0)], None, "Bombo, hi-hat y caja se turnan: nunca suenan dos al mismo tiempo.")],
        rud=[("ppd", None), ("inv", None), ("seis", None)],
        toms=("toms", "R en el tom 1 y después en el tom de piso, L en la caja; cierra con crash y bombo."),
        sin="Suenan solo el bajo eléctrico y el piano eléctrico. Toca el groove con fantasmas y un relleno cada 4 compases.",
        semana="día 1, pasos 1 y 2 · día 2, paso 3 · día 3, paradiddle · día 4, paradiddle invertido · día 5, redoble de 6 · "
               "día 6, pasos 5 y 6 · día 7, escuchar “Chameleon”.",
        registro=["Paso 1 · groove de corcheas", "Paso 2 · fantasmas", "Paso 3 · backbeat adelantado", "Paso 4 · paradiddle",
                  "Paso 4 · paradiddle invertido", "Paso 4 · redoble de 6", "Paso 5 · groove lineal", "Paso 6 · un coro sin perderme"])
    return NS(n=7, G=4, LAB=LAB16, COMPAS="4/4", SWING=None, VOCES=ORDEN, NOMBRE=NOM, PASOS=pasos, RUD=rud,
              bloques=lambda: bloques_de(pasos, rud), INFO=info, GUIA=guia, BPMS=(70, 80, 90, 100, 110, 120))


# =========================================================================== 8 · BEBOP (tresillos, rápido)
def _u8():
    tiempo = lambda i=0: ev(J1.RIDE, "ride", 0.72) + ev((3, 9), "hhp", 0.7)
    def bombas(i):
        if i % 2 == 0:
            return tiempo() + ev((5,), "snare", 0.62, "L") + ev((11,), "kick", 1.0)
        return tiempo() + ev((2, 8), "snare", 0.62, "L") + ev((9,), "kick", 1.0)
    SOLO = [
        [(k, "snare", 0.98 if k % 3 == 0 else 0.62, "RL"[k % 2]) for k in range(12)],
        [(k, "t1" if k < 6 else "t3", 0.98 if k % 3 == 0 else 0.62, "RL"[k % 2]) for k in range(12)],
        [(0, "snare", 0.98, "L"), (3, "kick", 1.0, None), (5, "snare", 0.98, "L"), (6, "kick", 1.0, None),
         (8, "snare", 0.98, "L"), (11, "kick", 1.0, None)],
        [(k, "snare", 0.98 if k == 6 else 0.62, "RL"[k % 2]) for k in range(6, 12)],
    ]
    def cuatros(i):
        j = i % 8
        if j >= 4:
            return list(SOLO[j - 4])
        return con_crash(bombas(i)) if (j == 0 and i > 0) else bombas(i)
    rud = {
        "s4": dict(nombre="Golpe simple de 4", mano="R L R  L>", notas=[(6, "snare", 0.62, "R"), (7, "snare", 0.62, "L"),
                                                                       (8, "snare", 0.62, "R"), (9, "snare", 0.98, "L")]),
        "s7": dict(nombre="Golpe simple de 7", mano="R L R L R L  y el 1 con crash",
                   notas=[(6 + k, "snare", 0.62, "RL"[k % 2]) for k in range(6)]),
        "rata": dict(nombre="Ratamacue", mano="llR L R  L>", notas=[(6, "snare", 0.62, "llR", {"drag": "ll"}), (7, "snare", 0.62, "L"),
                                                                    (8, "snare", 0.62, "R"), (9, "snare", 0.98, "L")]),
        "toms": dict(nombre="Golpe simple de 7: R en el tom de piso, L en la caja", mano="R L R L R L",
                     notas=[(6 + k, "t3" if k % 2 == 0 else "snare", 0.62, "RL"[k % 2]) for k in range(6)]),
    }
    for k in rud:
        rud[k]["fn"] = frase(tiempo, rud[k]["notas"], 6)
    pasos = [
        P(1, "El ride rápido", "Ride liviano y pie en 2 y 4; el bombo deja de marcar",
          ["Ride liviano, con la muñeca: a este tempo no se puede tocar fuerte.", "El pie en el 2 y el 4 sostiene todo.",
           "El bombo descansa: ya no marca los 4 tiempos."], [(140, 12), (160, 12), (180, 12)], tiempo),
        P(2, "Las bombas", "Frase de 2 compases: caja y bombo fuerte sueltos",
          ["Compás 1: caja en la y del 2 y bomba en la y del 4.", "Compás 2: caja en la y del 1 y del 3, bomba en el 4.",
           "Las bombas de Kenny Clarke: acentos sueltos de bombo y caja."], [(140, 12), (160, 12), (180, 12)], bombas),
        P(3, "Cambios de 4", "4 compases de tiempo y 4 compases de solo, sin la banda",
          ["4 compases acompañas; en los otros 4 la banda calla y tú haces el solo.", "El solo: tresillos en la caja, en los toms,",
           "bombas y un golpe simple de 7 que cae en el 1 con crash."], [(140, 24), (160, 24)], cuatros,
          banda=lambda i: i % 8 < 4),
        P(4, "Rudimentos del bebop", "3 compases de tiempo + relleno en el 3 y el 4",
          ["Cada 4 compases, el 3 y el 4 son un relleno.", "Al volver, crash y bombo en el 1.",
           "El tempo sube de 20 en 20, de 120 a 220."],
          [(b, 12, r) for r in ("s4", "s7", "rata") for b in (120, 140, 160, 180, 200, 220)]),
        P(5, "El relleno por la batería", "Golpe simple de 7: R en el tom de piso, L en la caja",
          ["La derecha en el tom de piso, la izquierda en la caja.", "Las manos no se cruzan.", "Cierra en el 1 con crash y bombo."],
          [(140, 12, "toms"), (160, 12, "toms"), (180, 12, "toms")]),
        P(6, "Ahora tú, sin batería", "Solo bajo y piano: toca el tiempo, las bombas y tus rellenos",
          ["La batería no suena: la tocas tú.", "Ride rápido, bombas y un relleno cada 4 compases.", "La partitura es solo una guía."],
          [(160, 24), (200, 24)], bombas, mudo=True),
    ]
    info = dict(tag="ESTUDIO DE JAZZ  ·  UNIDAD 8: BEBOP", titulo="Bebop: velocidad y conversación",
                bajada="El ride rápido, las bombas de Kenny Clarke, los cambios de 4 y rudimentos de los 40.",
                musica="Video privado de estudio  ·  bajo y piano: blues en Si bemol", estilo="bebop",
                leyenda="Dorado = golpe fuerte (bomba)  ·  3 = tresillo  ·  nota chica = adorno",
                fin=["Repite el paso donde más te equivocaste, no el video completo.",
                     "Meta de la unidad: el ride limpio a 180 y los rellenos a 220 sin errores.",
                     "Anota en tu guía hasta qué tempo te salió limpio."])
    guia = dict(
        titulo="Unidad 8 · Bebop", sub="Los 40: tempos muy rápidos y una batería que conversa.",
        intro="En el bebop el ride lleva todo el tiempo y el bombo deja de marcar los 4 tiempos para <b>tirar bombas</b>: "
              "golpes fuertes sueltos en la caja o el bombo, la técnica de Kenny Clarke. En los <b>cambios de 4</b> la banda "
              "toca 4 compases y la batería hace 4 compases de solo. Las frases de bombas de este video son ejercicios, "
              "no transcripciones.",
        patrones=[("Paso 1 · El ride rápido (sin bombo)", [tiempo()], None, None),
                  ("Paso 2 · Las bombas (frase de 2 compases)", [bombas(0), bombas(1)], ["Compás 1", "Compás 2"], None),
                  ("Paso 3 · Cambios de 4: los 4 compases del solo", [SOLO[0], SOLO[1]], ["Solo 1", "Solo 2"], None),
                  ("Paso 3 · Cambios de 4: segunda mitad del solo", [SOLO[2], SOLO[3]], ["Solo 3", "Solo 4"],
                   "Después del solo 4, el 1 cae con crash y bombo.")],
        rud=[("s4", None), ("s7", None), ("rata", None)],
        toms=("toms", "R en el tom de piso, L en la caja; cierra en el 1 con crash y bombo."),
        sin="Suenan solo el bajo y el piano sobre un blues en Si bemol, rápido. Toca el ride, las bombas y un relleno cada 4 compases.",
        semana="día 1, paso 1 · día 2, paso 2 · día 3, paso 3 · día 4, golpe simple de 4 · día 5, golpe de 7 y ratamacue · "
               "día 6, pasos 5 y 6 · día 7, escuchar a Max Roach en “Ko-Ko”.",
        registro=["Paso 1 · ride rápido", "Paso 2 · bombas", "Paso 3 · cambios de 4", "Paso 4 · golpe simple de 4",
                  "Paso 4 · golpe simple de 7", "Paso 4 · ratamacue", "Paso 5 · por la batería", "Paso 6 · un coro sin perderme"])
    return NS(n=8, G=3, LAB=LAB12, COMPAS="4/4", SWING=None, VOCES=ORDEN, NOMBRE=NOM, PASOS=pasos, RUD=rud,
              bloques=lambda: bloques_de(pasos, rud), INFO=info, GUIA=guia, BPMS=(120, 140, 160, 180, 200, 220))


# =========================================================================== 9 · MODAL (tresillos)
def _u9():
    RIDE_E = (0, 3, 5, 6, 9, 10, 11)
    base = lambda i=0: ev(RIDE_E, "ride", 0.7) + ev((3, 9), "hhp", 0.7) + ev((0, 3, 6, 9), "kick", 0.32)
    repartidos = lambda i: base() + ev((4, 10), "snare", 0.62, "L") + ev((5, 11), "kick", 0.75)
    tres_cuatro = lambda i: base() + ev((0, 4, 8), "snare", 0.95, "L")
    def frases3(i):
        out = []
        for beat in range(4):
            p = (i * 4 + beat) % 3; s0 = beat * 3
            if p == 0:
                out += [(s0, "ride", 0.98, "R"), (s0, "kick", 0.9, None)]
            else:
                tam = "t1" if p == 1 else "t3"
                out += [(s0, tam, 0.8, "R"), (s0 + 1, "snare", 0.55, "L"), (s0 + 2, "snare", 0.55, "L")]
        return out + ev((3, 9), "hhp", 0.7)
    rud = {
        "rll": dict(nombre="Tresillos R L L", mano="R L L  R L L", notas=notas([(6 + k, "snare", m) for k, m in enumerate("RLLRLL")])),
        "rrl": dict(nombre="Tresillos R R L", mano="R R L  R R L", notas=notas([(6 + k, "snare", m) for k, m in enumerate("RRLRRL")])),
        "seis": dict(nombre="Redoble de 6 en tresillos", mano="R L L R R L",
                     notas=[(6 + k, "snare", 0.98 if k in (0, 5) else 0.6, m) for k, m in enumerate("RLLRRL")]),
    }
    for k in rud:
        rud[k]["fn"] = frase(base, rud[k]["notas"], 6)
    pasos = [
        P(1, "El ride que fluye", "Ride con el tresillo completo en el 4, pie en 2 y 4 y bombo pluma",
          ["El ride agrega la nota del medio en el 4: 4 · y.", "Esa nota del medio es la marca de Elvin Jones.",
           "Todo lo demás igual que en el swing."], [(100, 12), (120, 12), (140, 12)], base),
        P(2, "Tresillos repartidos", "Caja en la nota del medio y bombo en la y, en el 2 y el 4",
          ["La izquierda toca la nota del medio del tresillo.", "El bombo contesta en la y.",
           "Caja y bombo forman un tresillo con el ride."], [(100, 12), (120, 12), (140, 12)], repartidos),
        P(3, "3 contra 4", "La caja toca 3 golpes parejos por compás mientras el ride sigue en 4",
          ["Cada 4 notas del tresillo, un golpe de caja: 3 por compás.", "El ride y el pie siguen en 4.",
           "Escucha cómo los dos ritmos se cruzan."], [(100, 12), (120, 12), (140, 12)], tres_cuatro),
        P(4, "Rudimentos en tresillos", "3 compases de ritmo + relleno en el 3 y el 4",
          ["Cada 4 compases, el 3 y el 4 son un relleno.", "Al volver, crash y bombo en el 1.",
           "El tempo sube de 20 en 20, de 100 a 200."],
          [(b, 12, r) for r in ("rll", "rrl", "seis") for b in (100, 120, 140, 160, 180, 200)]),
        P(5, "Frases de 3 tiempos", "Una frase de 3 tiempos que se repite y cruza la barra de compás",
          ["Tiempo 1 de la frase: ride y bombo. Tiempo 2: tom 1, R L L. Tiempo 3: tom de piso, R L L.",
           "Como dura 3 tiempos, cada compás empieza en otra parte de la frase.", "Vuelve a coincidir cada 3 compases."],
          [(100, 12), (120, 12), (140, 12)], frases3),
        P(6, "Ahora tú, sin batería", "Solo bajo y piano: toca el ride que fluye y tus rellenos",
          ["La batería no suena: la tocas tú.", "Ride, tresillos repartidos y un relleno cada 4 compases.", "La partitura es solo una guía."],
          [(120, 24), (160, 24)], repartidos, mudo=True),
    ]
    info = dict(tag="ESTUDIO DE JAZZ  ·  UNIDAD 9: MODAL", titulo="Modal: el tresillo que flota",
                bajada="La nota del medio del tresillo, 3 contra 4 y frases de 3 tiempos, al estilo de Elvin Jones.",
                musica="Video privado de estudio  ·  bajo y piano: vamp modal en Re dórico", estilo="modal",
                leyenda="1 · y = las 3 notas del tresillo  ·  dorado = golpe fuerte",
                fin=["Repite el paso donde más te equivocaste, no el video completo.",
                     "Meta de la unidad: 3 contra 4 y las frases de 3 tiempos a 140 sin perderte.",
                     "Anota en tu guía hasta qué tempo te salió limpio."])
    guia = dict(
        titulo="Unidad 9 · Modal (Elvin Jones)", sub="1959-65: menos acordes, más espacio para el ritmo.",
        intro="En el jazz modal la armonía se queda mucho tiempo en un mismo acorde, y la batería se mueve más. Elvin Jones "
              "llenaba el tresillo usando también la <b>nota del medio</b> y tocaba <b>frases de 3 tiempos encima del 4/4</b>. "
              "Aquí practicas esas ideas por separado: el ride con la nota del medio, caja y bombo repartiendo el tresillo, "
              "3 contra 4 y una frase de 3 tiempos que cruza la barra de compás.",
        patrones=[("Paso 1 · El ride que fluye (tresillo completo en el 4)", [base()], None, None),
                  ("Paso 2 · Tresillos repartidos entre caja y bombo", [repartidos(0)], None, None),
                  ("Paso 3 · 3 contra 4", [tres_cuatro(0)], None, "3 golpes parejos de caja por compás contra los 4 tiempos."),
                  ("Paso 5 · Frases de 3 tiempos (3 compases hasta que vuelve a coincidir)", [frases3(0), frases3(1), frases3(2)],
                   ["Comp. 1", "Comp. 2", "Comp. 3"], None)],
        rud=[("rll", None), ("rrl", None), ("seis", None)],
        toms=None,
        sin="Suenan solo el bajo y el piano sobre un vamp en Re dórico. Toca el ride que fluye y un relleno cada 4 compases.",
        semana="día 1, paso 1 · día 2, paso 2 · día 3, paso 3 · día 4, R L L y R R L · día 5, redoble de 6 · "
               "día 6, pasos 5 y 6 · día 7, escuchar “Impressions” de Coltrane con Elvin Jones.",
        registro=["Paso 1 · ride que fluye", "Paso 2 · tresillos repartidos", "Paso 3 · 3 contra 4", "Paso 4 · R L L",
                  "Paso 4 · R R L", "Paso 4 · redoble de 6", "Paso 5 · frases de 3 tiempos", "Paso 6 · un coro sin perderme"])
    return NS(n=9, G=3, LAB=LAB12, COMPAS="4/4", SWING=None, VOCES=ORDEN, NOMBRE=NOM, PASOS=pasos, RUD=rud,
              bloques=lambda: bloques_de(pasos, rud), INFO=info, GUIA=guia, BPMS=(100, 120, 140, 160, 180, 200))


# =========================================================================== 10 · FREE (semicorcheas)
def _u10():
    DIN = [0.3, 0.55, 0.85, 0.55]
    def buzz(i):
        g = DIN[i % 4]
        return [(b * 4, "snare", g, "RL"[b % 2], {"z": True, "largo": 4}) for b in range(4)]
    def colores(i):
        j = i % 4
        if j == 3:
            return [(0, "crash", 1.0, "R"), (0, "kick", 1.0, None)]
        voz = ("snare", "t1", "t3")[j]
        return [(k, voz, (0.3, 0.55, 0.8)[j], "RL"[k % 2]) for k in range(16)]
    RESP = [[(0, "t3", 0.8, "R"), (2, "snare", 0.6, "L"), (4, "t3", 0.8, "R"), (6, "snare", 0.6, "L"),
             (8, "t1", 0.8, "R"), (10, "snare", 0.6, "L"), (12, "t1", 0.8, "R"), (14, "snare", 0.6, "L")],
            [(0, "crash", 1.0, "R"), (0, "kick", 1.0, None)]]
    respuesta = lambda i: list(RESP[i % 4 - 2]) if i % 4 >= 2 else []
    def doble(i):
        g = DIN[i % 4]
        return [(k, "snare", g, "RRLL"[k % 4]) for k in range(16)]
    def flams(i):
        vs = ("snare", "t1", "t3", "snare")
        return [(k, vs[(k // 2) % 4], 0.75, "lR", {"flam": "l"}) for k in range(0, 16, 2)]
    ACC = (0, 3, 6, 10, 13)
    sueltos = lambda i: [(k, "t1" if k in ACC else "snare", 0.95 if k in ACC else 0.3, "RL"[k % 2]) for k in range(16)]
    rud = {
        "doble": dict(nombre="Redoble doble abierto con matices", mano="R R L L  (suave, medio, fuerte, medio)", fn=doble),
        "flams": dict(nombre="Flams por la batería", mano="lR en caja, tom 1, tom de piso", fn=flams),
        "sueltos": dict(nombre="Golpe simple con acentos sueltos", mano="R L R L  (acentos en el tom 1)", fn=sueltos),
    }
    nada = lambda i: []
    pasos = [
        P(1, "El redoble presionado con matices", "Redoble presionado de un tiempo, alternando manos, que crece y baja",
          ["Cada tiempo es un redoble presionado: R, L, R, L.", "Compás 1 suave, 2 medio, 3 fuerte, 4 medio.",
           "No hay ritmo que llevar: solo sonido y volumen."], [(60, 12), (70, 12), (80, 12)], buzz),
        P(2, "Colores", "Golpe simple en la caja, el tom 1 y el tom de piso, y un silencio",
          ["Compás 1 en la caja, 2 en el tom 1, 3 en el tom de piso, cada vez más fuerte.",
           "Compás 4: un golpe de crash y bombo, y silencio.", "El silencio también es parte de la música."],
          [(60, 12), (70, 12), (80, 12)], colores),
        P(3, "Pregunta y respuesta", "El piano pregunta 2 compases y la batería responde 2",
          ["Escucha la frase del piano sin tocar.", "Responde en los 2 compases siguientes.",
           "Aquí la batería te muestra una respuesta posible."], [(70, 12), (80, 12), (90, 12)], respuesta, llamada=True),
        P(4, "Rudimentos como texturas", "Ejercicios de un compás completo, sin relleno",
          ["Aquí el rudimento es el sonido, no un relleno.", "Cuida los matices: suave, medio, fuerte.",
           "El tempo sube de 10 en 10, de 60 a 110."],
          [(b, 12, r) for r in ("doble", "flams", "sueltos") for b in (60, 70, 80, 90, 100, 110)]),
        P(5, "Pregunta y respuesta: respondes tú", "El piano pregunta y tú respondes",
          ["La batería no suena: la respuesta es tuya.", "Usa lo que aprendiste: colores, flams, silencios.",
           "No hay respuesta correcta: escucha y contesta."], [(70, 12), (80, 12), (90, 12)], respuesta, llamada=True, mudo=True),
        P(6, "Toca libre", "Sin tempo fijo: una nota pedal y tú",
          ["No hay compás que seguir.", "Toca texturas, silencios y matices; escucha la nota del bajo.",
           "Termina cuando la música termine."], [(60, 16), (60, 16)], nada, mudo=True, libre=True),
    ]
    info = dict(tag="ESTUDIO DE JAZZ  ·  UNIDAD 10: FREE JAZZ", titulo="Free jazz: escuchar y responder",
                bajada="Matices, colores, silencio, pregunta y respuesta y tocar libre sobre una nota pedal.",
                musica="Video privado de estudio  ·  bajo y piano: nota pedal en Re", estilo="free",
                leyenda="z = redoble presionado  ·  dorado = fuerte  ·  punto chico = suave",
                fin=["En el free no hay errores de tempo, pero sí de escucha.",
                     "Meta de la unidad: responder al piano sin repetir siempre lo mismo.",
                     "Vuelve a cualquier unidad y aplica lo que aprendiste aquí."])
    guia = dict(
        titulo="Unidad 10 · Free jazz", sub="Los 60: sin tempo fijo ni forma; la batería escucha y responde.",
        intro="En el free jazz la batería no lleva el tiempo: crea <b>texturas, matices y colores</b> y conversa con los demás. "
              "Este video te prepara con ejercicios de volumen, colores de la batería, silencio y pregunta y respuesta, y "
              "termina con un tramo para tocar libre sobre una nota pedal del bajo.",
        patrones=[("Paso 1 · Redoble presionado de un tiempo (compás 1 suave y compás 3 fuerte)", [buzz(0), buzz(2)],
                   ["Suave", "Fuerte"], None),
                  ("Paso 2 · Colores: caja, tom 1, tom de piso y silencio", [colores(0), colores(3)], ["Compás 1", "Compás 4"], None),
                  ("Paso 3 · Una respuesta posible (compases 3 y 4)", [RESP[0], RESP[1]], ["Comp. 3", "Comp. 4"],
                   "En los compases 1 y 2 el piano pregunta y la batería escucha.")],
        rud=[("doble", None), ("flams", None), ("sueltos", None)], rud_compas=True,
        toms=None,
        sin="El paso 5 repite la pregunta y respuesta, pero ahora respondes tú. El paso 6 es libre: solo una nota pedal.",
        semana="día 1, paso 1 · día 2, paso 2 · día 3, paso 3 · día 4 y 5, los 3 rudimentos · día 6, pasos 5 y 6 · "
               "día 7, escuchar “Free Jazz” de Ornette Coleman.",
        registro=["Paso 1 · redoble con matices", "Paso 2 · colores", "Paso 3 · pregunta y respuesta", "Paso 4 · redoble doble",
                  "Paso 4 · flams", "Paso 4 · acentos sueltos", "Paso 5 · respondo yo", "Paso 6 · toqué libre"])
    return NS(n=10, G=4, LAB=LAB16, COMPAS="4/4", SWING=None, VOCES=ORDEN, NOMBRE=NOM, PASOS=pasos, RUD=rud,
              bloques=lambda: bloques_de(pasos, rud), INFO=info, GUIA=guia, BPMS=(60, 70, 80, 90, 100, 110))


UNIDADES = {u.n: u for u in (_u4(), _u5(), _u6(), _u7(), _u8(), _u9(), _u10())}
