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
t = math.tan(D(10))

# ---- 7: lower column ----
S = 34
sh = Sheet(680, 380)
v = sh.view(70, 170, S)
LF, LR = LOWER_FRONT, LOWER_REAR
K = LF - 11.0                    # real -> drawn shift for the right piece
X = lambda x: x if x <= 5.5 else x - K
v.poly([(0, -0.5), (0, 0.5), (5, 0.5), (5, -0.5)], close=False)
v.line((0, -0.5), (5, -0.5)); v.line((0, 0.5), (5, 0.5))
v.line((X(LR), -0.5), (X(LF), 0.5))
v.line((6, 0.5), (X(LF), 0.5)); v.line((6, -0.5), (X(LR), -0.5))
for xb in (5, 6):
    v.poly([(xb, 0.75), (xb, 0.12), (xb-0.12, 0.0), (xb+0.12, -0.06), (xb, -0.12), (xb, -0.75)], "thin", close=False)
v.line((-0.4, 0), (X(LF)+0.6, 0), "cl")
v.text((2.6, 0.12), "FRONT face, toward player", size=12, anchor="middle", color=INK)
v.dimH((0, 0.5), (X(LF), 0.5), 2.4, mm(LF) + " front face", side=1)
v.dimH((0, -0.5), (X(LR), -0.5), -1.8, mm(LR) + " rear face", side=-1)
v.line((X(LR), -0.5), (X(LR), 1.6), "thin")
v.angle((X(LR), -0.5), 1.9, 80, 90, "")
v.text((X(LF)+0.45, 1.25), "10°", size=15, anchor="start")
v.leader((0.05, -0.25), (0.7, -3.0), "square, sits on hub", size=14)
v.leader((X(LR)+0.08, -0.3), (X(LF)-1.5, -3.0), "10° miter", size=14, anchor="end")
vs = sh.view(590, 175, 44)
vs.rect(-0.5, -0.5, 0.5, 0.5, "steel")
vs.rect(-0.375, -0.375, 0.375, 0.375, "obj")
vs.dimH((-0.5, 0.5), (0.5, 0.5), 1.0, '1"', side=1)
vs.dimV((0.5, -0.5), (0.5, 0.5), 1.0, '1"', side=1)
vs.leader((-0.44, -0.2), (-1.4, -1.25), '1/8" wall', size=14, anchor="end")
sh.text(vs.P((0, -2.2)), "section, all tube", size=13, color=INK)
sh.title((30, 320), 7, "Lower column ×1", "1\" sq. tube, 1/8\" wall; mm; break shortens the drawing only", width=440)
save(sh, "07-lower-column")

# ---- 8: upper column ----
S = 46
sh = Sheet(680, 380)
v = sh.view(110, 170, S)
UF, UR = UPPER_FRONT, UPPER_REAR
d = UF - UR
v.poly([(0, 0.5), (UF, 0.5), (UF, -0.5), (d, -0.5)])
v.rect(UF, -0.5, UF+CAP, 0.5, "obj")
v.line((-0.4, 0), (UF+0.6, 0), "cl")
v.text((UF/2, 0.12), "FRONT face, toward player", size=12, anchor="middle", color=INK)
v.dimH((0, 0.5), (UF, 0.5), 1.6, mm(UF) + " front face", side=1)
v.dimH((d, -0.5), (UF, -0.5), -1.5, mm(UR) + " rear face", side=-1)
v.line((d, -0.5), (d, 1.3), "thin")
v.angle((d, -0.5), 1.5, 90, 100, "")
v.text((-0.35, 0.95), "10°", size=15, anchor="end")
v.leader((UF+CAP/2, 0.5), (UF-1.6, 1.15), "1/8\" cap, not in length", size=14, anchor="end")
v.leader((d/2+0.05, 0.0), (1.2, -2.6), "10° miter, welds to lower column", size=14)
sh.title((30, 320), 8, "Upper column ×1", "square top; mm; cap welded on, ground flush", width=440)
save(sh, "08-upper-column")

# ---- 9: leg ----
S = 46
sh = Sheet(700, 400)
v = sh.view(90, 175, S)
LT, LFc = LEG_TUBE, LEG_FACE
v.poly([(0, 0), (PT, 0.5), (LT, 0.5), (LT, -0.5), (PT, -0.5)])
v.rect(LT, -0.5, LT+CAP, 0.5)
v.line((-0.4, 0), (LT+0.6, 0), "cl")
v.dimH((0, 0), (LT, -0.5), -1.6, mm(LT) + " point to end", side=-1)
v.dimH((PT, 0.5), (LT, 0.5), 2.0, mm(LFc) + " each side face", side=1)
v.line((PT, 0.5), (PT, 1.35), "thin"); v.line((PT, -0.5), (PT, -0.95), "thin")
v.line((PT, 0.5), (PT+math.cos(D(60))*1.1, 0.5+math.sin(D(60))*1.1), "thin")
v.angle((PT, 0.5), 0.9, 60, 90, "")
v.text((PT+0.75, 1.35), "30°", size=15, anchor="start")
for a in (120, 240):
    v.line((0, 0), (math.cos(D(a))*1.0, math.sin(D(a))*1.0), "thin")
v.angle((0, 0), 0.75, 120, 240, "")
v.text((-0.95, -0.1), "120°", size=15, anchor="end")
v.leader((LT+CAP/2, 0.5), (LT-1.4, 1.15), "1/8\" cap", size=14, anchor="end")
v.leader((PT*0.5, -0.25), (1.6, -2.8), "two 30° miters, point on centerline", size=14)
sh.title((30, 340), 9, "Leg ×3", "point welds to the hub; tip square, capped; mm", width=440)
save(sh, "09-leg")

# ---- 10: strip, 11: cap ----
S = 52
sh = Sheet(760, 660)
v = sh.view(80, 150, S)
v.rect(0, 0, 10, 1)
hr = 6.6/25.4/2
for x in (1, 9):
    v.circle((x, 0.5), hr)
    v.line((x-0.35, 0.5), (x+0.35, 0.5), "cl"); v.line((x, 0.15), (x, 0.85), "cl")
v.dimH((0, 1), (10, 1), 1.9, mm(10), side=1)
v.dimH((0, 1), (1, 0.5), 1.2, "", side=1, arrows_out=True)
sh.text(v.P((-0.2, 1.45)), mm(1), size=15, anchor="end")
v.dimH((1, 0.5), (9, 0.5), 1.2, mm(8) + ' c-c', side=1)
v.dimV((10, 0), (10, 1), 11.5, '1"', side=1)
v.dimV((9, 0.5), (10, 0), 10.4, "", side=1, arrows_out=True)
sh.text(v.P((10.55, 0.18)), 'on CL', size=14, anchor="start")
v.leader((9+hr*0.7, 0.5-hr*0.7), (7.0, -0.9), "Ø6.6 mm ×2, thru", size=14, anchor="end")
# edge view
v.rect(0, -1.9, 10, -1.9+0.125)
v.dimV((10, -1.9), (10, -1.775), 10.6, "", side=1, arrows_out=True)
sh.text(v.P((10.85, -1.95)), '1/8"', size=14, anchor="start")
sh.text(v.P((5, -2.45)), "edge view", size=13, anchor="middle", color=INK)
sh.title((30, 300), 10, "Strip ×2", "1/8\" × 1\" flat bar; mm; stitch welded across the upper column front", width=440)
# cap
v2 = sh.view(110, 510, 60)
v2.rect(0, 0, 1, 1)
v2.rect(1.7, 0, 1.7+0.125, 1)
v2.dimH((0, 1), (1, 1), 1.45, '1"', side=1)
v2.dimV((1.7+0.125, 0), (1.7+0.125, 1), 2.45, '1"', side=1)
v2.dimH((1.7, 0), (1.825, 0), -0.45, "", side=-1, arrows_out=True)
sh.text(v2.P((2.35, -0.63)), '1/8"', size=14, anchor="start")
sh.title((30, 600), 11, "Cap ×4", "1/8\" plate; legs ×3, column top ×1", width=400)
save(sh, "10-strip-cap")
