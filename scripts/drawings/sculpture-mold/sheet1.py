from geom import *
from cad import Sheet, save
sh = Sheet(727, 690)
v = sh.view(130, 500, 3.0)
x, y = WALL, WALL
v.rect(-T, -T, BOX_L+T, BOX_W+T)
v.rect(0, 0, BOX_L, BOX_W, "hatch")
v.poly([(a+x, b+y) for a, b in PLAN])
v.poly([(a+x, b+y) for a, b in SEAM], "hid", close=False)
v.dimH((0, 0), (BOX_L, 0), -T-9, f"{BOX_L} mm", side=-1)
v.dimV((0, 0), (0, BOX_W), -T-9, f"{BOX_W} mm", side=-1)
top = max(PLAN, key=lambda p: p[1]); toe = max(PLAN, key=lambda p: p[0]); back = min(PLAN, key=lambda p: p[0])
v.dimH((back[0]+x, back[1]+y), (toe[0]+x, toe[1]+y), BOX_W+T+8, f"{L} mm", side=1)
v.leader((SEAM[-1][0]+x, SEAM[-1][1]+y), (BOX_L+T+6, 70), "seam cut ends", size=14)
v.leader((BOX_L-7, 100), (BOX_L+T+6, 112), "silicone", size=14)
v.leader((BOX_L+T/2, 20), (BOX_L+T+6, 8), "box", size=14)
sh.title((30, 646), 1, "Plan", f"piece {L} mm × {W} mm, {WALL} mm rubber all round; outline traced from a photo", width=600)
save(sh, OUT, "01-plan")
