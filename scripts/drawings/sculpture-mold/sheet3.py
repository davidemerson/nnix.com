from geom import *
from cad import Sheet, save
sh = Sheet(727, 590)
v = sh.view(90, 95, 3.3)
f = lambda pts: [(a+WALL, -b) for a, b in pts]
v.rect(-T, 0, 0, -BOX_H); v.rect(BOX_L, 0, BOX_L+T, -BOX_H)
v.rect(0, 0, BOX_L, -LEVEL, "hatch")
v.poly(f(SIDE), "steel")
c = f(list(hollow().exterior.coords)[:-1])
v.poly(c)
v.line((min(p[0] for p in c if p[1] > -.01), 0), (max(p[0] for p in c if p[1] > -.01), 0), "obj")
back = min(SIDE)
inn = min(p[0] for p in c)
v.dimH((back[0]+WALL, -back[1]), (inn, -back[1]), 12, f"{WAX} mm", side=1, arrows_out=True)
v.leader((52, -2), (60, 14), "open base", size=14)
v.leader((max(p[0] for p in f(SIDE))-4, -3), (BOX_L+T+5, -30), "toe solid", size=14)
v.leader((BOX_L-6, -70), (BOX_L+T+5, -78), "silicone", size=14)
sh.title((30, 546), 3, "Wax", "section, mold inverted in its box; cavity shape is approximate", width=520)
save(sh, OUT, "03-wax")
