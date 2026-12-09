import sys; sys.path.insert(0,'/home/claude/pb-x7k2m/codigo')
import rutina as R, mesa as M
mk=M.mk
B=[dict(corto="Golpe simple", nombre="Golpe simple", en="Single strokes: alternate hands, all even", sub="Manos alternadas, todos los golpes iguales", notas=mk("RL"*8,"0"*16), bpms=[60,70,80]),
   dict(corto="Golpe doble", en="Double strokes: two per hand, even", nombre="Golpe doble", sub="Dos golpes con cada mano, parejos", notas=mk("RRLL"*4,"0"*16), bpms=[60,70,80]),
   dict(corto="Acento en el 1", en="Accent on 1: first note of each beat loud", nombre="Acento en el 1", sub="El primer golpe de cada tiempo, fuerte", notas=mk("RL"*8,"1ggg"*4), bpms=[60,70,80]),
   dict(corto="Mano izquierda", en="Accent on 1, left hand lead", nombre="Acento en el 1, empezando con la izquierda", sub="Ahora el golpe fuerte lo da la izquierda", notas=mk("LR"*8,"1ggg"*4), bpms=[60,70])]
out,t=R.render("Rutina de 10 minutos: manos para practicar en casa", B, "/home/claude/work/demo_rutina/rutina01d.mp4", seg_etapa=48)
print(out, round(t,1))
