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
def L(P):   # world -> local (o, s)
    d = (P[0]-B[0], P[1]-B[1])
    return (d[0]*n[0]+d[1]*n[1], d[0]*u[0]+d[1]*u[1])

# ---- view 5: head, side, drawn upright ----
S = 34
sh = Sheet(640, 860)
v = sh.view(250, 560, S)
lowbot = By - 4.3
lc = [L((0.5, By+0.5*t10)), L((-0.5, By-0.5*t10)), L((-0.5, lowbot)), L((0.5, lowbot))]
v.poly(lc[:1] + lc[3:] + lc[2:3] + lc[1:2])
# break on lower column end
a, b = L((-0.7, lowbot)), L((0.7, lowbot))
m = ((a[0]+b[0])/2, (a[1]+b[1])/2); dd = ((b[0]-a[0])/1.4, (b[1]-a[1])/1.4); pp = (-dd[1], dd[0])
v.poly([a, (m[0]-.15*dd[0], m[1]-.15*dd[1]), (m[0]-.05*dd[0]+.15*pp[0], m[1]-.05*dd[1]+.15*pp[1]),
        (m[0]+.05*dd[0]-.15*pp[0], m[1]+.05*dd[1]-.15*pp[1]), (m[0]+.15*dd[0], m[1]+.15*dd[1]), b], "thin", close=False)
v.poly([(0.5, -0.5*t10), (0.5, S_TOP), (-0.5, S_TOP), (-0.5, 0.5*t10)])
v.line((-0.5, S_TOP-CAP), (0.5, S_TOP-CAP), "thin")
for sc in STRIPS:
    v.rect(O_STRIP0, sc-.5, O_STRIP1, sc+.5)
v.rect(O_SLAB0, S_SLAB0, O_SLAB1, S_SLAB1)
v.rect(O_SLAB1, S_SLAB0, O_LIP1, S_LIPTOP)
for sc in STRIPS:
    v.rect(O_SLAB0, sc-0.197, O_SLAB0+12/25.4, sc+0.197, "hid")
# centerlines
v.line((0, -1.6), (0, S_TOP+0.8), "cl")
v.line((-sa*4.6, -ca*4.6), (sa*3.2, ca*3.2), "cl")
for sc in STRIPS:
    v.line((-0.8, sc), (O_LIP1+0.3, sc), "cl")
# miter line extended to the rear, and square reference
v.line((-0.5, 0.5*t10), (-0.5-1.9*math.cos(D(10)), 0.5*t10+1.9*math.sin(D(10))), "thin")
v.line((-0.5, 0), (-2.4, 0), "thin")
v.angle((0, 0), 2.3, 170, 180, "10°", toff=30, tang=175)
v.angle((0, 0), 3.2, 70, 90, "20°", toff=14)
# dims, s direction
v.dimV((O_LIP1, S_SLAB0), (O_LIP1, S_LIPTOP), 3.0, "", side=1, arrows_out=True)
sh.text(v.P((3.2, -0.75)), mm(0.75), size=14, anchor="start")
v.dimV((O_SLAB1, S_SLAB0), (O_STRIP1, 1), 4.7, mm(2), side=1)
v.dimV((O_SLAB1, S_SLAB0), (O_STRIP1, 9), 5.5, mm(10), side=1)
v.dimV((O_SLAB1, S_SLAB0), (O_SLAB1, S_SLAB1), 6.3, mm(14), side=1)
v.dimV((O_SLAB0, S_SLAB0), (0, 0), -1.8, "", side=-1, arrows_out=True)
sh.text(v.P((-2.05, -0.75)), mm(1), size=14, anchor="end")
v.dimV((0, 0), (0, S_TOP), -1.8, mm(10) + ' on CL', side=-1)
v.dimV((0, S_TOP), (O_SLAB0, S_SLAB1), -1.8, mm(3), side=-1)
# dims, o direction
v.dimH((O_SLAB0, S_SLAB1), (O_SLAB1, S_SLAB1), S_SLAB1+0.9, "", side=1, arrows_out=True)
sh.text(v.P((1.0, S_SLAB1+1.35)), mm(0.75), size=14)
v.dimH((O_SLAB1, S_SLAB0), (O_LIP1, S_SLAB0), S_SLAB0-1.0, "", side=-1, arrows_out=True)
sh.text(v.P((3.15, S_SLAB0-1.15)), mm(1), size=14, anchor="start")
v.dimH((O_STRIP0, 9.5), (O_STRIP1, 9.5), 11.7, "", side=1, arrows_out=True)
sh.text(v.P((0.0, 12.0)), '1/8" strip', size=14, anchor="end")
v.leader((O_SLAB0+0.1, 8.95), (-2.6, 8.2), "insert ≤12 mm", size=14, anchor="end")
v.leader((-0.5, 5.0), (-2.6, 6.2), "upper column", size=14, anchor="end")
v.leader(L((-0.5, By-3.0)), (-3.0, -4.4), "lower column", size=14, anchor="end")
v.leader((0.0, S_TOP-0.06), (-2.3, S_TOP+0.9), "1/8\" cap", size=14, anchor="end")
v.leader((1.9, -0.6), (3.4, -3.3), "walnut lip, glued", size=14)
v.leader((-0.45, 0.02), (-2.6, -2.7), "weld; check 20°", size=14, anchor="end")
v.leader((O_STRIP0-0.02, 1.4), (-2.6, 3.0), "stitch weld", size=14, anchor="end")
sh.title((30, 805), 5, "Head, side, drawn upright", "installed tilted 20° back; mm", width=420)
save(sh, "05-head")

# ---- view 6: section at a bolt ----
S = 120
sh = Sheet(760, 760)
v = sh.view(270, 400, S)
hole = 6.6/25.4/2
v.rect(-0.5, -0.55, 0.5, 2.65, "thin")
sh.text(v.P((0, 2.75)), "column beyond", size=13, color=INK)
v.rect(O_STRIP0, 0.5, O_STRIP1, 1-hole, "steel"); v.rect(O_STRIP0, 1+hole, O_STRIP1, 1.5, "steel")
top = 2.55
v.poly([(O_SLAB0, S_SLAB0), (O_LIP1, S_SLAB0), (O_LIP1, S_LIPTOP), (O_SLAB1, S_LIPTOP), (O_SLAB1, top), (O_SLAB0, top)], "hatch")
v.line((O_SLAB1, S_SLAB0), (O_SLAB1, S_LIPTOP), "objn")
breakline(v, O_SLAB0-0.15, top, O_SLAB1+0.15, h=0.08)
ins_d = 12/25.4; ins_r = 0.197
v.rect(O_SLAB0, 1-ins_r, O_SLAB0+ins_d, 1+ins_r)
v.line((O_SLAB0, 1-0.118), (O_SLAB0+ins_d, 1-0.118), "hid"); v.line((O_SLAB0, 1+0.118), (O_SLAB0+ins_d, 1+0.118), "hid")
blen = 14/25.4
v.rect(O_STRIP0, 1-0.118, O_STRIP0+blen, 1+0.118)
hh, hr = 3.3/25.4, 10.5/25.4/2
dome = [(O_STRIP0, 1+hr)] + [(O_STRIP0-hh*math.sin(math.radians(a)), 1+hr*math.cos(math.radians(a))) for a in range(20, 161, 10)] + [(O_STRIP0, 1-hr)]
v.poly(dome)
v.line((0.15, 1), (O_LIP1+0.25, 1), "cl")
v.dimH((O_SLAB0, S_SLAB0), (O_SLAB1, S_SLAB0), -1.45, mm(0.75), side=-1)
v.dimH((O_SLAB0, 1+ins_r), (O_SLAB0+ins_d, 1+ins_r), 1.62, "", side=1, arrows_out=True)
sh.text(v.P((O_SLAB0+ins_d+0.3, 1.72)), "≤12 mm", size=14, anchor="start")
v.dimH((O_STRIP0, 1-0.118), (O_STRIP0+blen, 1-0.118), 0.25, "14 mm", side=-1, tx=O_STRIP0+blen/2+0.05)
v.leader((O_STRIP0-hh*0.6, 1-hr*0.6), (-0.7, -0.35), "M6 × 14 button head", size=14, anchor="end")
v.leader((O_SLAB0+ins_d-0.05, 1-ins_r+0.04), (1.9, 0.45), "M6 brass insert", size=14)
v.leader((O_STRIP1-0.06, 1+hole), (1.75, 2.3), "hole Ø6.6 mm", size=14)
v.leader((1.2, 0.2), (2.6, -0.45), "walnut slab and lip", size=14)
sh.title((30, 700), 6, "Section through a bolt", "4 places; inserts set square, not overtightened", width=420)
save(sh, "06-bolt")
