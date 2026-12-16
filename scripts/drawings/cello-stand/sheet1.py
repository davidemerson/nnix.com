import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
OUT = HERE.parents[2] / "static" / "images" / HERE.name
OUT.mkdir(parents=True, exist_ok=True)
from cad import *
from cad import mm
from geom import *

def side_view(sh, ox, oy, S):
    v = sh.view(ox, oy, S)
    v.line((-13.8, 0), (8.2, 0), "floor")
    # pads
    v.rect(-12, 0, -11, PAD); v.rect(5.07, 0, 6.43, PAD)
    # base
    v.rect(-12, LEG_BOT, FRONT_TIP_X, LEG_TOP)
    v.line((FRONT_TIP_X - s60*1.0, LEG_BOT), (FRONT_TIP_X - s60*1.0, LEG_TOP), "thin")
    v.line((-11.875, LEG_BOT), (-11.875, LEG_TOP), "thin")
    # lower column
    v.poly([(-0.5, LEG_TOP), (0.5, LEG_TOP), (0.5, By + 0.5*t10), (-0.5, By - 0.5*t10)])
    # upper column
    v.poly([Q(0.5, -0.5*t10), Q(0.5, S_TOP), Q(-0.5, S_TOP), Q(-0.5, 0.5*t10)])
    v.line(Q(-0.5, S_TOP-CAP), Q(0.5, S_TOP-CAP), "thin")
    for sc in STRIPS:
        v.poly([Q(O_STRIP0, sc-.5), Q(O_STRIP1, sc-.5), Q(O_STRIP1, sc+.5), Q(O_STRIP0, sc+.5)])
    v.poly([Q(O_SLAB0, S_SLAB0), Q(O_SLAB1, S_SLAB0), Q(O_SLAB1, S_SLAB1), Q(O_SLAB0, S_SLAB1)])
    v.poly([Q(O_SLAB1, S_SLAB0), Q(O_LIP1, S_SLAB0), Q(O_LIP1, S_LIPTOP), Q(O_SLAB1, S_LIPTOP)])
    # centerlines
    v.line((0, -0.6), (0, By + 10.5), "cl"); v.line(Q(0, 0), Q(0, S_TOP+1.2), "cl")
    # dims
    v.dimV((-12, 0), (Q(O_SLAB1, S_SLAB1)), -17.8, mm(TOP_OF_SLAB) + " top of desk", side=-1)
    v.dimV((-12, 0), B, -15.0, mm(By) + " to bend CL", side=-1)
    v.dimV((6.43, 0), Q(O_LIP1, S_LIPTOP), 9.4, mm(LIP_TOP_H) + ' to top of lip', side=1)
    v.dimV((6.43, 0), (6.43, LEG_TOP), 7.4, "", side=1, arrows_out=True)
    sh.text(v.P((7.0, LEG_TOP + 1.0)), mm(LEG_TOP), size=14, anchor="end")
    v.dimH((-12, 0), (0, 0), -3.4, mm(LEG_R), side=-1)
    v.dimH((0, 0), (FRONT_TIP_X, 0), -3.4, mm(FRONT_TIP_X), side=-1)
    v.angle(B, 9.0, 90, 110, "20°", toff=16, tang=96)
    v.leader(Q(0.5, 4.5), Q(5.5, 6.5), "1/8\" strip ×2", size=14)
    v.leader(Q(O_LIP1, -0.6), (10.6, 32.5), "walnut lip", size=14)
    v.leader((-0.5, 20), (-4.5, 22), '1" sq. tube', size=14, anchor="end")
    v.leader((-6, LEG_TOP), (-8.0, 4.5), "leg ×3", size=14, anchor="end")
    v.leader((-11.5, PAD*0.5), (-10.2, -1.7), "felt pad ~3 thick ×3", size=13)
    sh.note(v.P((7.8, -3.9)), "player →", size=15)
    return v

def front_view(sh, ox, oy, S):
    v = sh.view(ox, oy, S)
    z = FRONT_TIP_Z
    v.line((-z-1.5, 0), (z+1.5, 0), "floor")
    for sgn in (-1, 1):
        a, b = sorted((sgn*9.28, sgn*10.64))
        v.rect(a, 0, b, PAD)
    v.rect(-z, LEG_BOT, z, LEG_TOP)
    for sgn in (-1, 1):
        v.line((sgn*(z-0.5), LEG_BOT), (sgn*(z-0.5), LEG_TOP), "thin")
    lo = Q(O_SLAB0, S_SLAB0)[1]
    v.rect(-0.5, LEG_TOP, 0.5, lo)
    lipb = Q(O_LIP1, S_SLAB0)[1]
    v.rect(-10.5, lo, 10.5, lipb)
    v.rect(-10.5, lipb, 10.5, LIP_TOP_H)
    v.rect(-10.5, LIP_TOP_H, 10.5, TOP_OF_SLAB)
    v.line((0, -0.6), (0, TOP_OF_SLAB + 1.0), "cl")
    v.dimH((-10.5, TOP_OF_SLAB), (10.5, TOP_OF_SLAB), TOP_OF_SLAB + 2.0, mm(21), side=1)
    v.dimH((-z, 0), (z, 0), -2.4, mm(2*z) + " over legs", side=-1)
    v.dimH((-0.5, 18), (0.5, 18), 18, '1"', side=1, arrows_out=True, tx=2.2)
    v.leader((-5, (LIP_TOP_H + lipb)/2), (-8.5, 30.5), "lip", size=14, anchor="end")
    return v

import cairosvg
def save(sh, name):
    cairosvg.svg2png(bytestring=sh.svg().encode(), write_to=str(OUT / f"{name}.png"), output_width=sh.w*2)
S = 12.5
sh = Sheet(640, 830)
side_view(sh, 330, 660, S)
sh.title((40, 785), 1, "Side elevation", "mm, nearest 0.5; stock sizes in inches (\"); desk 20° back", width=330)
save(sh, "01-side")
sh = Sheet(520, 830)
front_view(sh, 260, 660, S)
sh.title((30, 785), 2, "Front elevation", "player's view: walnut only", width=300)
save(sh, "02-front")
