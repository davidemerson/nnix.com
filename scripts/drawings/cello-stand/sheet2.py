import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
OUT = HERE.parents[2] / "static" / "images" / HERE.name
OUT.mkdir(parents=True, exist_ok=True)
from cad import *
from cad import mm
from geom import *
import cairosvg
def save(sh, name):
    cairosvg.svg2png(bytestring=sh.svg().encode(), write_to=str(OUT / f"{name}.png"), output_width=sh.w*2)

# ---- view 3: normal to slab back, true size ----
S = 29
sh = Sheet(820, 700)
v = sh.view(410, 520, S)
T = lambda s: s - S_SLAB0          # height above slab bottom
v.rect(-10.5, 0, 10.5, 14)
for sc in STRIPS:
    v.rect(-5, T(sc)-.5, 5, T(sc)+.5)
seam = T(0.5*t10)
v.rect(-0.5, seam, 0.5, T(S_TOP))
v.line((-0.5, T(S_TOP)-CAP), (0.5, T(S_TOP)-CAP), "thin")
v.poly([(-0.5, seam), (-0.5, -2.6)], "objn", close=False)
v.poly([(0.5, seam), (0.5, -2.6)], "objn", close=False)
breakline(v, -0.9, -2.6, 0.9, h=0.2)
for sc in STRIPS:
    for x in (-4, 4):
        v.circle((x, T(sc)), 0.207)
        v.circle((x, T(sc)), 0.118, "thin")
v.line((0, -3.2), (0, 14.8), "cl")
for sc in STRIPS:
    v.line((-5.6, T(sc)), (5.6, T(sc)), "cl")
v.dimH((-10.5, 14), (10.5, 14), 15.3, mm(21), side=1)
v.dimV((10.5, 0), (10.5, 14), 12.0, mm(14), side=1)
v.dimH((-5, T(9)), (5, T(9)), 12.4, mm(10) + ' strip', side=1)
v.dimH((-4, 2), (4, 2), -1.0, mm(8) + ' c-c', side=-1, tx=-2.0)
v.dimV((4, 2), (4, 10), 7.2, mm(8), side=1)
v.dimV((-10.5, 0), (-4, 2), -8.4, mm(2), side=-1)
v.dimV((-10.5, 0), (-4, 10), -9.6, mm(10), side=-1)
v.dimH((-10.5, 6), (-4, 6), 6, mm(6.5), side=1)
v.dimH((4, 4), (10.5, 4), 4, mm(6.5), side=1)
v.dimV((0.5, 0), (0.5, 11), 2.0, mm(11) + ' to column top', side=1)
v.leader((4.15, 1.85), (6.6, -1.1), "M6 bolt + insert ×4", size=14)
v.leader((0.5, -1.5), (2.0, -2.2), "column bends 20° toward you here", size=14)
sh.title((40, 645), 3, "Back of desk, true size", "looking straight at the back of the desk; mm", width=420)
save(sh, "03-back")

# ---- view 4: base plan ----
S = 22
sh = Sheet(760, 660)
v = sh.view(380, 300, S)    # model y up = away from player
dirs = {"rear": (0, 1), "fl": (-s60, -c60), "fr": (s60, -c60)}
for d in dirs.values():
    p = (-d[1], d[0])
    pts = [(0, 0), (PT*d[0]+.5*p[0], PT*d[1]+.5*p[1]), (LEG_R*d[0]+.5*p[0], LEG_R*d[1]+.5*p[1]),
           (LEG_R*d[0]-.5*p[0], LEG_R*d[1]-.5*p[1]), (PT*d[0]-.5*p[0], PT*d[1]-.5*p[1])]
    v.poly(pts)
    a = LEG_TUBE
    v.line((a*d[0]+.5*p[0], a*d[1]+.5*p[1]), (a*d[0]-.5*p[0], a*d[1]-.5*p[1]), "thin")
    c = (11.5*d[0], 11.5*d[1])
    v.poly([(c[0]+.5*(d[0]+p[0]), c[1]+.5*(d[1]+p[1])), (c[0]+.5*(d[0]-p[0]), c[1]+.5*(d[1]-p[1])),
            (c[0]-.5*(d[0]+p[0]), c[1]-.5*(d[1]+p[1])), (c[0]-.5*(d[0]-p[0]), c[1]-.5*(d[1]-p[1]))], "hid")
    v.line((-0.8*d[0], -0.8*d[1]), (13*d[0], 13*d[1]), "cl")
v.rect(-0.5, -0.5, 0.5, 0.5)
v.line((-0.5, -0.5), (0.5, 0.5), "thin"); v.line((-0.5, 0.5), (0.5, -0.5), "thin")
v.dim((0, 0), (0, 12), -150, '305 hub to tip, typ.', tpos=0.62)
v.angle((0, 0), 4.0, 90, 210, "120°", toff=18)
v.angle((0, 0), 4.0, 210, 330, "120°", toff=18)
v.angle((0, 0), 4.0, -30, 90, "120°", toff=18)
z = FRONT_TIP_Z
v.dimH((-z, -FRONT_TIP_X), (z, -FRONT_TIP_X), -8.6, mm(2*z), side=-1)
v.dimV((z, -FRONT_TIP_X), (0.5, 12), 13.2, mm(LEG_R + FRONT_TIP_X), side=1)
v.leader((-0.35, 0.35), (-4.0, 6.0), "column, centered on hub", size=14, anchor="end")
sh.note(v.P((0, -10.4)), "player ↓", size=15, anchor="middle")
sh.title((40, 610), 4, "Base plan", "dashed: felt pad under each tip; 1\" sq. tube laid flat", width=400)
save(sh, "04-base")
