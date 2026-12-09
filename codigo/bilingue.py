"""Agrega a las descripciones un bloque en inglés internacional, después del español (México)."""
import re

GUIA = "https://drive.google.com/file/d/1t8sIDXStLzZWBQjdaUPORjTc5MmYwaYb/view"
SEP = "— English —"

ESTILO = {"rock básico": "basic rock", "rock con ride": "rock-on-the-ride", "hip-hop boom bap": "boom bap hip-hop",
          "hip-hop": "hip-hop", "hi-hat en negras": "quarter-note hi-hat", "rock a medio tiempo": "half-time rock",
          "pop con bombo en negras": "four-on-the-floor pop", "disco": "disco", "rock con bombo extra": "rock with an extra kick"}
FIG = {"cuartina": "four sixteenth notes", "galopa inversa": "two sixteenths + an eighth note",
       "galopa": "an eighth note + two sixteenths", "saltillo inverso": "a sixteenth + a dotted eighth",
       "saltillo": "a dotted eighth + a sixteenth", "síncopa": "sixteenth + eighth + sixteenth (syncopation)"}
FIGN = {"cuartina": "four sixteenths", "galopa inversa": "reverse gallop", "galopa": "gallop",
        "saltillo inverso": "reverse dotted rhythm", "saltillo": "dotted rhythm", "síncopa": "syncopation"}
DRUM = {"tom de piso": "floor tom", "tom 1": "tom 1", "tom 2": "tom 2", "caja": "snare"}
RUD = {"paradiddle invertido": "inverted paradiddle", "paradiddle": "paradiddle", "golpe doble": "double strokes",
       "acentos": "accents", "acentos que suben por los toms": "accents moving up the toms"}
POS = {"1": "1", "e": "e", "y": "&", "a": "a"}

FIJAS = {
 "Toca con las manos en las rodillas (o en la mesa). La rodilla izquierda es la mano L y la derecha la mano R. Los golpes fuertes están en dorado y los puntos chicos van suaves.":
 "Play with your hands on your knees (or on a table). Left knee = L hand, right knee = R hand. Gold notes are accents; small dots are soft.",
 "Reto: 3 vueltas seguidas sin equivocarte, siguiendo el clic del video. Cuando te salga limpio, practica más tiempo con la rutina completa del canal (el tempo sube solo, tú solo la sigues): https://youtu.be/y2CwrWyQ_Y0":
 "Challenge: 3 rounds in a row with no mistakes, following the click in the video. Once it's clean, practice longer with the full routine on my channel (the tempo goes up by itself, you just follow along): https://youtu.be/y2CwrWyQ_Y0",
 "Un ejercicio nuevo cada día. Más ejercicios sin batería: https://www.youtube.com/playlist?list=PLT19iIAfvwvU":
 "A new exercise every day. More exercises without a drum kit: https://www.youtube.com/playlist?list=PLT19iIAfvwvU",
 "Listas: https://www.youtube.com/@priscillaubillasoriano/playlists": "Playlists: https://www.youtube.com/@priscillaubillasoriano/playlists",
 "Toca junto con el video y después sigue con la rutina completa del canal: https://youtu.be/y2CwrWyQ_Y0": "Play along with the video, then keep going with the full routine on my channel: https://youtu.be/y2CwrWyQ_Y0",
 "Practica más tiempo con los videos largos (rutinas guiadas de manos): https://www.youtube.com/@priscillaubillasoriano/videos":
 "Practice longer with the full-length videos (guided hand routines): https://www.youtube.com/@priscillaubillasoriano/videos",
 "Las manos no se cruzan.": "Your hands never cross.",
 "Las manos van mano a mano: la mano de la casilla vacía no toca, y no se cruzan.":
 "Hands alternate the whole time: the hand on an empty box doesn't play, and your hands never cross.",
 "Reto: tócala 3 vueltas seguidas sin equivocarte. Después, practica más tiempo con la rutina completa del canal: https://youtu.be/y2CwrWyQ_Y0": "Challenge: play it 3 rounds in a row with no mistakes. Then practice longer with the full routine on my channel: https://youtu.be/y2CwrWyQ_Y0",
 "La derecha toca los acentos en los toms y la izquierda toca suave en la caja.": "The right hand plays the accents on the toms; the left plays soft on the snare.",
 "Los golpes fuertes van en dorado con el signo de acento.": "Accents are in gold with the accent mark.",
 "Los golpes fuertes van en dorado con el signo de acento. Las manos no se cruzan.": "Accents are in gold with the accent mark. Your hands never cross.",
 "Cómo practicar: siéntate, golpea tus rodillas o un pad (R = mano derecha, L = mano izquierda) y sigue la pantalla hasta el final. Las notas en dorado van fuertes. Debajo de cada tiempo ves escritas las 4 semicorcheas que estás tocando: 1 e y a, 2 e y a, 3 e y a, 4 e y a.":
 "How to practice: sit down, play on your knees or a practice pad (R = right hand, L = left hand) and follow the screen to the end. Gold notes are accents. Under each beat you see the 4 sixteenth notes you are playing, written out: 1 e & a, 2 e & a, 3 e & a, 4 e & a.",
 "Hazla todos los días y cuéntame en los comentarios hasta qué tempo llegaste.": "Do it every day and tell me in the comments how far you got.",
 "Rutina guiada para practicar técnica de manos sin batería: golpe simple, golpe doble y acentos, subiendo de 60 a 80 BPM. Ideal para hacerla todos los días.":
 "Guided routine to practice hand technique without a drum kit: single strokes, double strokes and accents, going from 60 to 80 BPM. Made to do every day.",
 "Rutina guiada para practicar el paradiddle sin batería: calentamiento con golpe simple, paradiddle, paradiddle con acento y golpe doble, subiendo de 60 a 80 BPM.":
 "Guided routine to practice the paradiddle without a drum kit: single-stroke warm-up, paradiddle, accented paradiddle and double strokes, going from 60 to 80 BPM.",
}
CAP = {"Golpe simple": "Single strokes", "Golpe doble": "Double strokes", "Acento en el 1": "Accent on 1",
       "Acento en el 1 empezando con la izquierda": "Accent on 1, left hand lead", "Calentamiento: golpe simple": "Warm-up: single strokes",
       "Paradiddle simple": "Single paradiddle", "Paradiddle con acento en el 1": "Paradiddle with accent on 1"}


def _pos(txt):
    """'el 1, la y y la a' -> '1, & and a'"""
    partes = re.split(r",\s*|\s+y\s+(?=(?:el|la)\b)", txt)
    xs = [POS[p.split()[-1]] for p in partes if p.strip()]
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def _ruta(txt):
    return " → ".join(DRUM[x.strip()] for x in txt.split("→"))


def linea(l):
    if l in FIJAS: return FIJAS[l]
    if l.startswith("NUEVA guía actualizada"):
        return "NEW updated guide (December 2026) with hand exercises, accents and rhythmic figures. Get it FREE, even if you downloaded the old one: " + GUIA
    if l.startswith("Descarga GRATIS"): return f"FREE PDF guide (in Spanish, easy to follow) with hand exercises, accents and rhythmic figures: {GUIA}"
    m = re.match(r"(\d+:\d\d) (.+) \((\d+) a (\d+) BPM\)$", l)
    if m: return f"- {CAP[m[2]]} ({m[3]} to {m[4]} BPM)"  # sin minutos: los capítulos de YouTube los toma del español
    m = re.match(r"Ejercicio de batería sin batería: el acento (\w) del sistema de acentos, a (\d+) BPM\.$", l)
    if m: return f"Drum exercise without a drum kit: accent pattern {m[1]} from the accent system, at {m[2]} BPM."
    m = re.match(r"Ejercicio de batería sin batería: (.+), a (\d+) BPM\.$", l)
    if m:
        t = {"paradiddle con el acento corrido": "paradiddle with a displaced accent", "golpe simple con el acento en la e": "single strokes with the accent on the e",
             "triple paradiddle con acentos": "accented triple paradiddle", "golpe doble con acento en el segundo": "double strokes accenting the second note"}[m[1]]
        return f"Drum exercise without a drum kit: {t}, at {m[2]} BPM."
    m = re.match(r"Manos: (\w+)\. Manos alternadas\. El golpe fuerte va en (.+) de cada tiempo\.$", l)
    if m: return f"Sticking: {m[1]}, alternating hands. The accent falls on the {_pos(m[2])} of every beat."
    m = re.match(r"Manos: (\w+)\. La derecha toca solo los acentos y la izquierda toca suave todo lo demás\. El golpe fuerte va en (.+) de cada tiempo\.$", l)
    if m: return f"Sticking: {m[1]}. The right hand plays only the accents; the left plays everything else soft. The accent falls on the {_pos(m[2])} of every beat."
    fijo = {"Manos alternadas (RLRL): tres golpes fuertes y uno suave en cada tiempo.": "Alternating hands (RLRL): three accents and one soft note on every beat.",
            "Manos: RRLR. La derecha toca los acentos (1, e y a) y la izquierda la nota suave (y).": "Sticking: RRLR. The right hand plays the accents (1, e and a) and the left plays the soft note (&).",
            "Manos: RLRR LRLL. El golpe fuerte va en la segunda nota de cada grupo.": "Sticking: RLRR LRLL. The accent is on the second note of each group.",
            "Manos alternadas (RLRL). El golpe fuerte cae entre los tiempos, siempre con la izquierda.": "Alternating hands (RLRL). The accent lands between the beats, always with the left hand.",
            "Manos: RLRLRLRR. El golpe fuerte va en la primera nota de cada grupo.": "Sticking: RLRLRLRR. The accent is on the first note of each group.",
            "Manos: RRLLRRLL. El segundo golpe de cada par va fuerte.": "Sticking: RRLLRRLL. The second stroke of each pair is accented."}
    if l in fijo: return fijo[l]
    m = re.match(r"Primero lento para aprenderlo \(60 BPM\) y después dentro de un ritmo de (.+?)(?: a (\d+) BPM)?\.$", l)
    if m: return f"First slow to learn it (60 BPM), then inside a {ESTILO[m[1]]} groove".replace("rock-on-the-ride groove", "rock groove on the ride") + (f" at {m[2]} BPM." if m[2] else ".")
    m = re.match(r"Redoble: (.+?) \(([RL ]+)\), (.+)\.$", l)
    if m: return f"Fill: {RUD[m[1]]} ({m[2]}), {_ruta(m[3])}."
    if l.startswith("Redoble: acentos que suben por los toms"):
        return "Fill: accents moving up the toms (RLLL RLRL). The right hand accents on the floor tom, tom 2 and tom 1; the left plays soft on the snare."
    m = re.match(r"Figura rítmica de un tiempo: (.+?) \(", l)
    if m: return f"One-beat rhythmic figure: {FIGN[m[1]]} ({FIG[m[1]]})."
    m = re.match(r"En la tablatura ocupa estas casillas del tiempo \(1 e y a\): (.+)\.$", l)
    if m: return f"In the tab it fills these boxes of the beat (1 e & a): {m[1]}."
    if l.startswith("Para contarla:"): return None
    m = re.match(r"Primero la ves escrita y la escuchas sola en la caja a 60 BPM\. Después, un redoble hecho con (.+?) dentro de un ritmo de (.+?) a (\d+) BPM \(caja en el 3, (.+) en el 4\)\.$", l)
    if m: return (f"First you see it written and hear it alone on the snare at 60 BPM. Then a fill built with the {FIGN[m[1]]} inside a "
                  f"{ESTILO[m[2]]} groove".replace("rock-on-the-ride groove", "rock groove on the ride") + f" at {m[3]} BPM (snare on 3, {'toms' if m[4] == 'toms' else DRUM[m[4]]} on 4).")
    m = re.match(r"Redoble \(fill\) con (.+?) en los tiempos 3 y 4, repetido en cada compás a 100 BPM: ponlo en bucle y toca junto con el video\.$", l)
    if m: return f"Fill with the {FIGN[m[1]]} on beats 3 and 4, repeated every bar at 100 BPM: loop it and play along."
    raise ValueError("Sin traducción: " + l)


HASH_EN = {"ejerciciosdemanos": "#drums #drumrudiments #practicepad", "redobles": "#drums #drumfills #drumlessons",
           "rutinadebatería": "#drums #drumroutine #practicepad"}


def bilingue(desc):
    if SEP in desc: return desc
    desc = desc.replace("de cada tiempo de cada tiempo", "de cada tiempo")
    desc = desc.replace("Practica más tiempo con los videos largos (play along y canciones para tocar encima):",
                        "Practica más tiempo con los videos largos (rutinas guiadas de manos):")
    bloques = desc.rstrip().split("\n")
    tags = bloques[-1] if bloques[-1].startswith("#") else ""
    cuerpo = bloques[:-1] if tags else bloques
    while cuerpo and not cuerpo[-1].strip(): cuerpo.pop()
    en = []
    for l in cuerpo:
        if not l.strip(): en.append(""); continue
        t = linea(l)
        if t is not None: en.append(t)
    extra = next((v for k, v in HASH_EN.items() if k in tags), "#drums #drumlessons")
    out = "\n".join(cuerpo) + f"\n\n{SEP}\n" + "\n".join(en)
    if tags: out += "\n\n" + tags + " " + extra
    return out
