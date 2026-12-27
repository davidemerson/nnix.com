"""Sculpture mold. Design units are millimeters.
Outlines are traced from photos with a cm tape in frame, then scaled to the overall sizes below.
They are good to several mm. Box, rubber level and wax wall are design values."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shapely.geometry import Polygon

OUT = Path(__file__).resolve().parents[3] / "static/images/sculpture-mold"
OUT.mkdir(parents=True, exist_ok=True)

L, W, H = 110, 90, 80              # piece: toe to back, width, height
WALL = 15                          # rubber between piece and box
BOX_L, BOX_W = L + 2*WALL, W + 2*WALL
BOX_H = 120                        # box wall height
LEVEL = H + 15                     # rubber level above the board
T = 12                             # box wall and board, drawn thickness only
WAX = 5                            # wax wall

_side = [(1775,1350),(1765,1400),(1700,1430),(1600,1430),(1400,1430),(1040,1430),(715,1430),(510,1430),(400,1430),
 (340,1350),(290,1290),(165,1150),(150,1040),(95,920),(75,690),(90,560),(170,400),(320,285),(430,280),(540,262),
 (720,215),(890,190),(1060,225),(1180,290),(1235,420),(1210,500),(1160,545),(1215,700),(1225,840),(1270,920),
 (1420,1090),(1560,1185),(1700,1240)]
_plan = [(1545,849),(1500,760),(1431,742),(1380,746),(1285,790),(1200,785),(1105,765),(1070,590),(1066,443),(1055,400),
 (1028,355),(1036,305),(1029,264),(1002,208),(902,128),(873,122),(711,144),(649,184),(579,255),(449,299),(218,441),
 (151,522),(131,582),(129,623),(108,664),(67,802),(89,974),(129,1110),(214,1226),(306,1294),(351,1305),(477,1292),
 (567,1308),(616,1303),(706,1248),(794,1231),(816,1214),(1006,1195),(1039,1166),(1073,1099),(1142,1111),(1236,1086),
 (1294,1060),(1345,1008),(1423,981),(1525,896)]
_seam = [(67,802),(180,785),(300,790),(480,815),(620,805),(780,825),(930,880),(1060,930)]

def _fit(pts, a, b, ref=None):
    r = ref or pts
    x0, x1 = min(p[0] for p in r), max(p[0] for p in r)
    y0, y1 = min(p[1] for p in r), max(p[1] for p in r)
    return [((x-x0)/(x1-x0)*a, (y1-y)/(y1-y0)*b) for x, y in pts]

SIDE = _fit(_side, L, H)                  # x from back to toe, z from board
PLAN = _fit(_plan, L, W)
SEAM = _fit(_seam, L, W, _plan)

def hollow():
    """cavity left inside a wax with a WAX mm wall, open at the base. Thin parts stay solid."""
    p = Polygon(SIDE).buffer(0)
    # extend below the base so the offset leaves the whole footprint open
    b = [x for x, z in SIDE if z < 0.01]
    ext = p.union(Polygon([(min(b), 0), (max(b), 0), (max(b), -20), (min(b), -20)]))
    c = ext.buffer(-WAX).buffer(-6).buffer(6)     # wax rounds off tight pockets
    c = c.intersection(Polygon([(-5, 0), (200, 0), (200, 200), (-5, 200)]))
    return max(getattr(c, "geoms", [c]), key=lambda g: g.area)
