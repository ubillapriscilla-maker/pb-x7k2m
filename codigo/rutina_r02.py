import sys; sys.path.insert(0,'/home/claude/pb-x7k2m/codigo')
import rutina as R, mesa as M
mk=M.mk
B=[dict(corto="Golpe simple", en="Warm-up: single strokes, all even", nombre="Calentamiento: golpe simple", sub="Manos alternadas, todos los golpes iguales", notas=mk("RL"*8,"0"*16), bpms=[60,70]),
   dict(corto="Paradiddle", en="Single paradiddle: RLRR LRLL, no rushing", nombre="Paradiddle simple", sub="RLRR LRLL, sin apurarte", notas=mk("RLRRLRLL"*2,"0"*16), bpms=[60,70,80]),
   dict(corto="Paradiddle con acento", en="Paradiddle with the accent on 1", nombre="Paradiddle con acento en el 1", sub="El primer golpe de cada grupo, fuerte", notas=mk("RLRRLRLL"*2,"1ggg"*4), bpms=[60,70,80]),
   dict(corto="Golpe doble", en="Double strokes: two per hand, even", nombre="Golpe doble", sub="Dos golpes con cada mano, parejos", notas=mk("RRLL"*4,"0"*16), bpms=[70,80])]
out,t=R.render("Rutina 2", B, "/home/claude/work/demo_rutina/rutina02b.mp4", seg_etapa=48)
print(out, round(t,1))
