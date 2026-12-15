"""Video PRIVADO de rudimentos de jazz (15 dic 2026), pedido por Priscilla.

Parte 1 (unidad 11, semicorcheas): cómo se leen los símbolos (mano, acento, fantasma, barras en la plica, la ligadura del
redoble de 5, la z del redoble presionado, flam y drag) y los rudimentos en semicorcheas.
Parte 2 (unidad 12, tresillos): los rudimentos en tresillos que usa el swing.
Cada rudimento: tarjeta con cómo se toca, 4 compases por tempo y el tempo sube de a poco. Solo metrónomo (sin banda);
el pie cierra el hi-hat en el 2 y el 4. Las dos partes se juntan en un solo video.
"""
from types import SimpleNamespace as NS
import jazz_unidades as JU

NOM = dict(JU.NOM)
VOCES = ["snare", "hhp"]


def pie(G):
    return [(G, "hhp", 0.6, None), (3 * G, "hhp", 0.6, None)]


def golpes(G, manos, acentos=(), base=0.62, fuerte=0.98, x=None):
    out = []
    for k, m in enumerate(manos):
        if m == " ":
            continue
        g = fuerte if k in acentos else base
        out.append((k, "snare", g, m, dict(x)) if x else (k, "snare", g, m))
    return out


def P(n, titulo, sub, texto, fn, bpms, card=9.0, bars=4):
    return dict(n=n, titulo=titulo, sub=sub, texto=texto, card=card,
                bloques=[(b, bars, None) for b in bpms], fn=fn)


def bloques_de(pasos):
    out = []
    for p in pasos:
        for b in p["bloques"]:
            out.append(dict(paso=p, bpm=b[0], bars=b[1], fn=p["fn"], etiqueta=p["sub"], mudo=False, clave=None,
                            feel=lambda i: 4, banda=lambda i: True, llamada=False, libre=False))
    return out


T5 = [60, 70, 80, 90, 100]


# =========================================================================== PARTE 1 · semicorcheas
def _parte1():
    G = 4
    lectura = lambda i: [(k, "snare", 0.98 if k % 4 == 0 else 0.3, "RL"[k % 2]) for k in range(16)] + pie(G)

    def barras(i):
        out = []
        for b in range(4):
            d = b % 2 == 0
            out += [(4 * b, "snare", 0.62, "RRLL" if d else "LLRR", {"r": True, "suelta": True, "hasta": 2}),
                    (4 * b + 2, "snare", 0.62, "R" if d else "L")]
        return out + pie(G)

    def cinco(i):
        out = []
        for b in range(4):
            d = b % 2 == 0
            out += [(4 * b, "snare", 0.62, "RRLL" if d else "LLRR", {"r": True, "hasta": 2}),
                    (4 * b + 2, "snare", 0.98, "R" if d else "L", {"lig": True})]
        return out + pie(G)

    def presionado(i):
        return [(0, "snare", 0.75, "R"), (4, "snare", 0.72, "L", {"z": True, "hasta": 2}), (6, "snare", 0.5, "L", {"lig": True}),
                (8, "snare", 0.75, "R"), (12, "snare", 0.72, "L", {"z": True, "hasta": 2}), (14, "snare", 0.5, "L", {"lig": True})] + pie(G)

    def adornos(i):
        return [(0, "snare", 0.85, "lR", {"flam": "l"}), (4, "snare", 0.85, "rL", {"flam": "r"}),
                (8, "snare", 0.98, "llR", {"drag": "ll"}), (12, "snare", 0.98, "rrL", {"drag": "rr"})] + pie(G)

    simple = lambda i: golpes(G, "RL" * 8, acentos=(0, 4, 8, 12)) + pie(G)
    doble = lambda i: [(k, "snare", 0.75 if k % 4 == 0 else 0.62, "RRLL"[k % 4]) for k in range(16)] + pie(G)
    ppd = lambda i: golpes(G, "RLRRLRLL" * 2, acentos=(0, 4, 8, 12)) + pie(G)
    inv = lambda i: golpes(G, "RLLRLRRL" * 2, acentos=(0, 4, 8, 12)) + pie(G)
    seis = lambda i: golpes(G, "RLLRRLRL" * 2, acentos=(0, 5, 8, 13)) + pie(G)
    cerrado = lambda i: [(k, "snare", 0.55, "RL"[k % 2], {"z": True, "largo": 1}) for k in range(16)] + pie(G)

    pasos = [
        P(1, "Cómo se lee: mano, acento y fantasma", "R = derecha · L = izquierda · > = acento · ( ) = nota fantasma",
          ["La letra bajo cada nota es la mano: R derecha, L izquierda.",
           "El > encima de la nota es un acento: ese golpe va más fuerte.",
           "La nota entre paréntesis es fantasma: se toca, pero casi no suena.",
           "Aquí: acento en cada tiempo y tres fantasmas entre medio."], lectura, [50, 60], card=15),
        P(2, "Las barras en la plica: golpes dobles", "2 barras en una corchea = 4 golpes rápidos: R R L L",
          ["Las barras cruzadas en la plica dividen la nota en golpes más rápidos.",
           "2 barras en una corchea = 4 golpes en el espacio de esa corchea.",
           "En jazz se tocan como dobles: R R L L (cada mano rebota 2 veces).",
           "Escucha: 4 golpes rápidos y después una corchea normal."], barras, [50, 60], card=15),
        P(3, "Redoble de 5: tu primera foto", "Corchea con 2 barras ligada a una corchea con acento: R R L L  R>",
          ["Las 2 barras: R R L L rápidos (dos golpes dobles).",
           "El arco (ligadura) une el redoble con la nota donde termina.",
           "Esa nota final SÍ se toca, y con acento: es el golpe número 5.",
           "R R L L R> y después empieza con la otra mano: L L R R L>."], cinco, [50, 60, 70, 80, 90, 100], card=16),
        P(4, "Redoble presionado: tu segunda foto", "La z en la plica = presionar la baqueta para que rebote sola: bzzz",
          ["La z = redoble presionado: aprietas la baqueta contra el parche y rebota muchas veces.",
           "El arco (ligadura) dice hasta dónde dura: el bzzz llega a la nota siguiente.",
           "Esa nota de llegada se toca suave: ahí se suelta el redoble.",
           "Es el shimmy de Nueva Orleans (unidad 2): bzzz en el 2 y en el 4."], presionado, [50, 60, 70, 80], card=16),
        P(5, "Flam y drag: las notas chicas", "Nota chica = adorno con la otra mano, justo antes de la principal",
          ["Flam: una nota chica justo antes de la grande, con la otra mano (lR).",
           "La chica va baja y suave; la grande, alta y fuerte. Casi suenan juntas.",
           "Drag: dos notas chicas rebotadas antes de la principal (llR).",
           "Letra chica (l, r) = adorno. Letra grande (R, L) = golpe principal."], adornos, [50, 60, 70, 80], card=15),
        P(6, "Golpe simple", "R L R L en semicorcheas, acento en cada tiempo",
          ["Manos alternadas y parejas: el acento te ayuda a no perder el tiempo.",
           "Baqueta baja en los golpes suaves y alta en el acento.",
           "Lo usaste en la bossa (unidad 4)."], simple, T5),
        P(7, "Golpe doble", "R R L L: cada mano da dos golpes",
          ["El segundo golpe de cada mano sale del rebote: que suene igual al primero.",
           "Lento, los dos con la muñeca; rápido, el segundo con los dedos.",
           "Es la base del redoble de 5 y del redoble de 6."], doble, T5),
        P(8, "Paradiddle", "R L R R  L R L L: dos simples y un doble",
          ["El acento va en el primer golpe de cada grupo de 4.",
           "Cada grupo empieza con otra mano: derecha, izquierda.",
           "Lo usaste en la bossa y en la fusión (unidades 4 y 7)."], ppd, T5),
        P(9, "Paradiddle invertido", "R L L R  L R R L: el doble queda en el medio",
          ["Acento en el primer golpe de cada grupo.",
           "El doble del medio va suave y parejo.",
           "En la fusión (unidad 7) suena muy funky."], inv, T5),
        P(10, "Redoble de 6 + 2", "R L L R R L  R L: acentos en el golpe 1 y en el 6",
           ["Los dos golpes dobles del medio van suaves.",
            "Acento al principio y al final del redoble de 6.",
            "Termina con R L para volver a empezar con la derecha."], seis, T5),
        P(11, "Redoble presionado continuo", "Semicorcheas presionadas, R L R L: un bzzz sin cortes",
          ["Cada golpe es un bzzz: aprietas la baqueta y rebota sola.",
           "Alterna las manos para que los bzzz se peguen y no se oigan cortes.",
           "Es el redoble de las unidades 2, 5 y 10."], cerrado, [50, 60, 70, 80]),
    ]
    info = dict(tag="ESTUDIO DE JAZZ  ·  RUDIMENTOS  ·  PARTE 1",
                titulo="Rudimentos de jazz: cómo se leen y cómo se practican",
                bajada="Primero los símbolos (barras, z, ligadura, notas chicas) y después cada rudimento, subiendo el tempo.",
                musica="Video privado de estudio  ·  solo metrónomo; el pie cierra el hi-hat en el 2 y el 4",
                estilo="metronomo",
                leyenda="Dorado = acento  ·  ( ) = fantasma  ·  2 barras = golpes dobles  ·  z = redoble presionado",
                fin=[])
    return NS(n=11, G=G, LAB=JU.LAB16, COMPAS="4/4", SWING=None, VOCES=VOCES, NOMBRE=NOM, PASOS=pasos, RUD={},
              bloques=lambda: bloques_de(pasos), INFO=info, EXTRA=dict(sin_fin=True, pasos_total=21))


# =========================================================================== PARTE 2 · tresillos
def _parte2():
    G = 3
    simple = lambda i: golpes(G, "RL" * 6, acentos=(0, 3, 6, 9)) + pie(G)

    def s4(i):
        return golpes(G, "RLRL  LRLR  ", acentos=(3, 9)) + pie(G)

    def s7(i):
        m = "RLRLRLR     " if i % 2 == 0 else "LRLRLRL     "
        return golpes(G, m, acentos=(6,)) + pie(G)

    ppdd = lambda i: golpes(G, "RLRRLL" * 2, acentos=(0, 6)) + pie(G)
    rll = lambda i: golpes(G, "RLL" * 4, acentos=(0, 3, 6, 9)) + pie(G)
    rrl = lambda i: golpes(G, "RRL" * 4, acentos=(0, 3, 6, 9)) + pie(G)

    def flamacc(i):
        out = []
        for b in (0, 6):
            out += [(b, "snare", 0.98, "lR", {"flam": "l"}), (b + 1, "snare", 0.6, "L"), (b + 2, "snare", 0.6, "R"),
                    (b + 3, "snare", 0.98, "rL", {"flam": "r"}), (b + 4, "snare", 0.6, "R"), (b + 5, "snare", 0.6, "L")]
        return out + pie(G)

    def swiss(i):
        out = []
        for b in (0, 3, 6, 9):
            out += [(b, "snare", 0.98, "lR", {"flam": "l"}), (b + 1, "snare", 0.6, "R"), (b + 2, "snare", 0.6, "L")]
        return out + pie(G)

    def rata(i):
        return [(0, "snare", 0.62, "llR", {"drag": "ll"}), (1, "snare", 0.62, "L"), (2, "snare", 0.62, "R"), (3, "snare", 0.98, "L"),
                (6, "snare", 0.62, "rrL", {"drag": "rr"}), (7, "snare", 0.62, "R"), (8, "snare", 0.62, "L"), (9, "snare", 0.98, "R")] + pie(G)

    seis = lambda i: golpes(G, "RLLRRL" * 2, acentos=(0, 5, 6, 11)) + pie(G)
    T4 = [60, 80, 100, 120]
    pasos = [
        P(12, "El 3 encima: el tresillo", "3 golpes parejos en un tiempo: se cuenta 1 · y",
          ["El 3 sobre un grupo de notas = tresillo: 3 golpes parejos en el espacio de un tiempo.",
           "Se cuenta 1 · y, 2 · y: el swing está hecho de tresillos.",
           "Con 3 golpes por tiempo y manos alternadas, cada tiempo empieza con otra mano.",
           "Esto es el golpe simple en tresillos, con acento en cada tiempo."], simple, T4, card=15),
        P(13, "Golpe simple de 4", "R L R  L>: un tresillo y el cuarto golpe con acento",
          ["Los 3 primeros son un tresillo suave.", "El cuarto cae en el tiempo siguiente, con acento.",
           "Lo usaste en el bebop (unidad 8)."], s4, T4),
        P(14, "Golpe simple de 7", "R L R L R L  R>: seis golpes y el séptimo con acento",
           ["Seis golpes de tresillo parejos y el séptimo fuerte en el 3.",
            "El compás siguiente empieza con la izquierda.", "Lo usaste en el bebop (unidad 8)."], s7, T4),
        P(15, "Paradiddle-diddle", "R L R R L L: seis golpes = dos tiempos de tresillo",
          ["Acento en el primer golpe de cada grupo de 6.", "Siempre empieza con la derecha: no cambia de mano.",
           "Lo usaste en el swing y en el 6/8 (unidades 1 y 6)."], ppdd, T4),
        P(16, "Tresillos R L L", "La derecha marca el tiempo y la izquierda hace un doble",
          ["Acento en la R; el doble de la izquierda, suave.", "Los dos golpes de la izquierda tienen que sonar iguales.",
           "Lo usaste en el modal (unidad 9)."], rll, T4),
        P(17, "Tresillos R R L", "La derecha hace el doble y la izquierda cierra",
          ["Acento en el primer golpe de cada tiempo.", "El rebote de la derecha, parejo con el primer golpe.",
           "Lo usaste en el modal (unidad 9)."], rrl, T4),
        P(18, "Flam accent", "lR L R  rL R L: flam con acento y dos golpes suaves",
          ["Flam fuerte y después dos golpes suaves.", "El flam cambia de mano en cada tiempo.",
           "Lo usaste en el hard bop (unidad 5)."], flamacc, T5),
        P(19, "Swiss army triplet", "lR R L: el flam siempre con la derecha",
          ["Como el flam accent, pero la derecha repite: R R L.", "El flam queda siempre en la misma mano.",
           "Lo usaste en el hard bop y el modal (unidades 5 y 9)."], swiss, T5),
        P(20, "Ratamacue", "llR L R  L>: un drag adelante y un acento al final",
          ["Empieza con un drag (dos notas chicas) y termina con un acento.",
           "Es como el golpe simple de 4 con un drag adelante.", "Lo usaste en el bebop (unidad 8)."], rata, T5),
        P(21, "Redoble de 6 en tresillos", "R L L R R L: acentos en el primer y el último golpe",
          ["Los dos dobles del medio van suaves.", "Acento al principio y al final del grupo.",
           "Lo usaste en el modal (unidad 9)."], seis, T4),
    ]
    info = dict(tag="ESTUDIO DE JAZZ  ·  RUDIMENTOS  ·  PARTE 2",
                titulo="Rudimentos en tresillos: el idioma del swing",
                bajada="Los rudimentos que usaste en las unidades de swing, bebop, hard bop y modal, del más simple al más difícil.",
                musica="Video privado de estudio  ·  solo metrónomo; el pie cierra el hi-hat en el 2 y el 4",
                estilo="metronomo",
                leyenda="Dorado = acento  ·  3 = tresillo  ·  nota chica = adorno (flam, drag)",
                fin=["Elige 3 rudimentos por día: no hace falta tocarlos todos.",
                     "Sube de tempo solo cuando el anterior te salga limpio 4 compases seguidos.",
                     "Anota en tu guía hasta qué tempo te salió cada uno."])
    return NS(n=12, G=G, LAB=JU.LAB12, COMPAS="4/4", SWING=None, VOCES=VOCES, NOMBRE=NOM, PASOS=pasos, RUD={},
              bloques=lambda: bloques_de(pasos), INFO=info,
              EXTRA=dict(pasos_total=21, intro_dur=10.0, fin_titulo="Fin del video de rudimentos", offset_de=11))


UNIDADES = {u.n: u for u in (_parte1(), _parte2())}
