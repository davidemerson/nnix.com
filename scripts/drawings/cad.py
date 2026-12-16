"""nnix.com drawing kit: a small 2D CAD layer that writes SVG and rasterizes with cairosvg.
House rules live in STANDARD.md next to this file. Needs: cairosvg, cairocffi, and the fonts
Futura PT and Berkeley Mono installed locally (they are licensed, so they are not in this repo)."""
import math, os, re, subprocess
from fractions import Fraction

NAVY = "#1b2a4e"       # dimensions, leaders, callouts (same navy as Julian's list links)
CLEAR = 28             # px kept clear around every title block
MARGIN = 8             # px kept clear inside the sheet edge
INK = "#000"
SANS = "Futura PT"
MONO = "Berkeley Mono"
MONO_SCALE = 0.86      # Berkeley Mono runs large next to Futura at the same px size

for _fam in (SANS, MONO):  # never fall back silently to another face
    if not subprocess.run(["fc-list", f":family={_fam}", "family"], capture_output=True, text=True).stdout.strip():
        raise SystemExit(f"font not installed: {_fam}. See scripts/drawings/STANDARD.md.")
_VAL = re.compile(r"""
  M\d+(?:\s?×\s?\d+(?:\s?mm)?)?                                   # thread: M6, M6 × 14 mm
 | ×\s?\d+                                                       # counts: ×4
 | (?:[≤~Ø]\s?)?\d+(?:\.\d+)?(?:\s\d+/\d+|/\d+)?(?:"|°|'|\s?mm)?     # 34 3/8", 120°, 6.6 mm, ≤12 mm
""", re.X)

def frac(v, den=32, unit='"'):
    neg = v < 0; v = abs(v)
    f = Fraction(round(v * den), den)
    whole = f.numerator // f.denominator
    rem = f - whole
    if rem == 0:
        s = f"{whole}"
    elif whole == 0:
        s = f"{rem.numerator}/{rem.denominator}"
    else:
        s = f"{whole} {rem.numerator}/{rem.denominator}"
    return ("-" if neg else "") + s + unit

def mm(v_in):
    """inches -> mm, rounded to the nearest 0.5 mm, with its unit (drawing standard)."""
    r = round(v_in * 25.4 * 2) / 2
    return f"{r:g} mm"

def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

import cairocffi as _cairo
_CTX = _cairo.Context(_cairo.ImageSurface(_cairo.FORMAT_ARGB32, 8, 8))
_CTX.scale(2, 2)   # sheets are rasterized at 2x; cairo hints advances in device space
def _width(t, size, mono, weight="normal"):
    """advance of t exactly as cairosvg will set it (cairo toy text API, same scale)."""
    w = _cairo.FONT_WEIGHT_BOLD if str(weight) in ("bold", "600", "700") else _cairo.FONT_WEIGHT_NORMAL
    _CTX.select_font_face(MONO if mono else SANS, _cairo.FONT_SLANT_NORMAL, w)
    _CTX.set_font_size(size)
    return _CTX.text_extents(t)[4]

class Sheet:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.el = []
        self.boxes, self.title_groups, self._in_title = [], [], False
    def _box(self, pts, pad=1.0):
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        b = (min(xs)-pad, min(ys)-pad, max(xs)+pad, max(ys)+pad)
        (self.title_groups[-1] if self._in_title else self.boxes).append(b)
    def _text_box(self, p, w, size, anchor, rot, dy):
        x0 = p[0] - {"start": 0, "middle": w/2, "end": w}[anchor]
        y = p[1] + dy
        cs = [(x0, y-size*0.78), (x0+w, y-size*0.78), (x0+w, y+size*0.25), (x0, y+size*0.25)]
        if rot:
            a = math.radians(rot); c, s_ = math.cos(a), math.sin(a)
            cs = [(p[0]+(x-p[0])*c-(yy-p[1])*s_, p[1]+(x-p[0])*s_+(yy-p[1])*c) for x, yy in cs]
        self._box(cs, pad=0)
    def check(self, name=""):
        """fail the build if anything crowds a title block or runs off the sheet.
        DRAW_WARN=1 in the environment prints the problems and renders anyway, for layout work."""
        bad = []
        for g in self.title_groups:
            tb = (min(b[0] for b in g), min(b[1] for b in g), max(b[2] for b in g), max(b[3] for b in g))
            z = (tb[0]-CLEAR, tb[1]-CLEAR, tb[2]+CLEAR, tb[3]+CLEAR)
            for b in self.boxes:
                if b[0] < z[2] and b[2] > z[0] and b[1] < z[3] and b[3] > z[1]:
                    bad.append(f"{name}: content at {tuple(round(v) for v in b)} is within {CLEAR}px of the title block {tuple(round(v) for v in tb)}")
        for b in self.boxes + [b for g in self.title_groups for b in g]:
            if b[0] < MARGIN-1 or b[1] < MARGIN-1 or b[2] > self.w-MARGIN+1 or b[3] > self.h-MARGIN+1:
                bad.append(f"{name}: content at {tuple(round(v) for v in b)} runs into the {MARGIN}px sheet margin")
        if bad:
            if os.environ.get("DRAW_WARN"):
                print("\n".join(bad))
            else:
                raise SystemExit("\n".join(bad))
    def view(self, ox, oy, s):
        return View(self, ox, oy, s)
    def add(self, s):
        self.el.append(s)
    # --- raw px primitives ---
    def line(self, a, b, cls="obj"):
        self._box([a, b])
        self.add(f'<line class="{cls}" x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{b[0]:.2f}" y2="{b[1]:.2f}"/>')
    def poly(self, pts, cls="obj", close=True):
        tag = "polygon" if close else "polyline"
        p = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        self._box(pts)
        self.add(f'<{tag} class="{cls}" points="{p}"/>')
    def circle(self, c, r, cls="obj"):
        self._box([(c[0]-r, c[1]-r), (c[0]+r, c[1]+r)])
        self.add(f'<circle class="{cls}" cx="{c[0]:.2f}" cy="{c[1]:.2f}" r="{r:.2f}"/>')
    def ellipse(self, c, rx, ry, cls="obj"):
        self._box([(c[0]-rx, c[1]-ry), (c[0]+rx, c[1]+ry)])
        self.add(f'<ellipse class="{cls}" cx="{c[0]:.2f}" cy="{c[1]:.2f}" rx="{rx:.2f}" ry="{ry:.2f}"/>')
    def text(self, p, t, size=15, anchor="middle", rot=0, color=NAVY, weight="normal", dy=0, mono=None, plain=False):
        """Futura PT for words, Berkeley Mono for values. mono=True sets the whole string in mono;
        otherwise value runs (dimensions, angles, sizes, threads, counts) are found and set in mono."""
        tr = f' transform="rotate({rot:.2f} {p[0]:.2f} {p[1]:.2f})"' if rot else ""
        ms = size * MONO_SCALE
        if mono:
            body = f'<tspan font-family="{MONO}" font-size="{ms:.1f}">{esc(t)}</tspan>'
        elif plain:
            body = esc(t)
        else:
            runs, i = [], 0
            for m in _VAL.finditer(t):
                if m.start() > i: runs.append((t[i:m.start()], False))
                runs.append((m.group(), True)); i = m.end()
            if i < len(t): runs.append((t[i:], False))
            if len(runs) > 1:
                # cairosvg places tspans badly under text-anchor; lay the runs out ourselves
                w = [_width(r, ms if mo else size, mo, weight) for r, mo in runs]
                x = p[0] - {"start": 0, "middle": sum(w)/2, "end": sum(w)}[anchor]
                self._text_box(p, sum(w), size, anchor, rot, dy)
                for (r, mo), wi in zip(runs, w):
                    fam, fs = (MONO, ms) if mo else (SANS, size)
                    self.add(f'<text xml:space="preserve" x="{x:.2f}" y="{p[1]+dy:.2f}" font-family="{fam}" font-size="{fs:.1f}" font-weight="{weight}" fill="{color}" text-anchor="start"{tr}>{esc(r)}</text>')
                    x += wi
                return
            if runs and runs[0][1]: mono = True
            body = (f'<tspan font-family="{MONO}" font-size="{ms:.1f}">{esc(t)}</tspan>' if mono else esc(t))
        self._text_box(p, _width(t, ms if mono else size, bool(mono), weight), size, anchor, rot, dy)
        self.add(f'<text xml:space="preserve" x="{p[0]:.2f}" y="{p[1]+dy:.2f}" font-family="{SANS}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}"{tr}>{body}</text>')
    def arrow(self, tip, d):
        # d: unit vector pointing from tail to tip (px)
        L, W = 11, 3.6
        bx, by = tip[0] - d[0]*L, tip[1] - d[1]*L
        nx, ny = -d[1], d[0]
        self.poly([tip, (bx+nx*W, by+ny*W), (bx-nx*W, by-ny*W)], cls="arr")
    def title(self, p, num, name, sub=None, width=300):
        x, y = p
        self.title_groups.append([]); self._in_title = True
        self.circle((x+22, y), 20, cls="tag")
        self.text((x+22, y+8), str(num), size=22, color=INK, plain=True)
        self.text((x+52, y-6), name, size=22, anchor="start", color=INK, weight="500")
        self.line((x+48, y+2), (x+48+width, y+2), cls="thin")
        if sub:
            self.text((x+52, y+22), sub, size=15, anchor="start", color=INK)
        self._in_title = False
    def note(self, p, t, size=14, anchor="start"):
        self.text(p, t, size=size, anchor=anchor, color=INK)
    def svg(self, name=""):
        self.check(name)
        css = f"""
.obj{{fill:#fff;stroke:{INK};stroke-width:1.8;stroke-linejoin:round}}
.objn{{fill:none;stroke:{INK};stroke-width:1.8;stroke-linejoin:round}}
.thin{{fill:none;stroke:{INK};stroke-width:0.9}}
.hid{{fill:none;stroke:{INK};stroke-width:1;stroke-dasharray:6 4}}
.cl{{fill:none;stroke:#555;stroke-width:0.8;stroke-dasharray:18 4 3 4}}
.dim{{fill:none;stroke:{NAVY};stroke-width:1}}
.ext{{fill:none;stroke:{NAVY};stroke-width:0.8}}
.arr{{fill:{NAVY};stroke:none}}
.tag{{fill:#fff;stroke:{INK};stroke-width:1.2}}
.hatch{{fill:url(#hatch);stroke:{INK};stroke-width:1.8}}
.steel{{fill:url(#steel);stroke:{INK};stroke-width:1.8}}
.floor{{fill:none;stroke:{INK};stroke-width:2.6}}
"""
        defs = """<defs>
<pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="7" height="7" fill="#fff"/><line x1="0" y1="0" x2="0" y2="7" stroke="#000" stroke-width="0.6"/></pattern>
<pattern id="steel" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><rect width="5" height="5" fill="#fff"/><line x1="0" y1="0" x2="0" y2="5" stroke="#000" stroke-width="0.9"/></pattern>
</defs>"""
        body = "\n".join(self.el)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">'
                f'<style>{css}</style>{defs}<rect width="100%" height="100%" fill="#fff"/>{body}</svg>')

def save(sh, out_dir, name):
    """check the sheet, then rasterize at 2x width to out_dir/name.png"""
    import cairosvg
    cairosvg.svg2png(bytestring=sh.svg(name).encode(), write_to=str(out_dir / f"{name}.png"), output_width=sh.w*2)

class View:
    def __init__(self, sheet, ox, oy, s):
        self.sh, self.ox, self.oy, self.s = sheet, ox, oy, s
    def P(self, p):
        return (self.ox + p[0]*self.s, self.oy - p[1]*self.s)
    def line(self, a, b, cls="obj"):
        self.sh.line(self.P(a), self.P(b), cls)
    def poly(self, pts, cls="obj", close=True):
        self.sh.poly([self.P(p) for p in pts], cls, close)
    def rect(self, x0, y0, x1, y1, cls="obj"):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], cls)
    def circle(self, c, r, cls="obj"):
        self.sh.circle(self.P(c), r*self.s, cls)
    def ellipse(self, c, rx, ry, cls="obj"):
        self.sh.ellipse(self.P(c), rx*self.s, ry*self.s, cls)
    def text(self, p, t, **kw):
        self.sh.text(self.P(p), t, **kw)
    def note(self, p, t, **kw):
        self.sh.note(self.P(p), t, **kw)
    def dim(self, a, b, off, label, tpos=0.5, toff=7, ext=True, gap=3, size=15, arrows_out=False):
        """linear dimension between model points a,b; off in px along left normal of a->b (screen)."""
        A, Bp = self.P(a), self.P(b)
        dx, dy = Bp[0]-A[0], Bp[1]-A[1]
        L = math.hypot(dx, dy); d = (dx/L, dy/L)
        n = (d[1], -d[0])  # left normal on screen (y down) -> rotate
        sgn = 1 if off >= 0 else -1
        a2 = (A[0]+n[0]*off, A[1]+n[1]*off); b2 = (Bp[0]+n[0]*off, Bp[1]+n[1]*off)
        if ext:
            for P0, P1 in ((A, a2), (Bp, b2)):
                s0 = (P0[0]+n[0]*gap*sgn, P0[1]+n[1]*gap*sgn)
                s1 = (P1[0]+n[0]*6*sgn, P1[1]+n[1]*6*sgn)
                self.sh.line(s0, s1, "ext")
        if arrows_out:
            self.sh.line((a2[0]-d[0]*26, a2[1]-d[1]*26), (b2[0]+d[0]*26, b2[1]+d[1]*26), "dim")
            self.sh.arrow(a2, d); self.sh.arrow(b2, (-d[0], -d[1]))
        else:
            self.sh.line(a2, b2, "dim")
            self.sh.arrow(a2, (-d[0], -d[1])); self.sh.arrow(b2, d)
        ang = math.degrees(math.atan2(d[1], d[0]))
        if ang > 90.01: ang -= 180
        if ang <= -90.01: ang += 180
        mid = (a2[0]+(b2[0]-a2[0])*tpos, a2[1]+(b2[1]-a2[1])*tpos)
        # text sits on the outer side of the dim line
        tp = (mid[0]+n[0]*toff*sgn, mid[1]+n[1]*toff*sgn)
        # baseline correction: rotate so text reads upright; push text so it doesn't overlap
        rad = math.radians(ang)
        up = (math.sin(rad), -math.cos(rad))  # screen 'up' for rotated text
        # if outer side is 'down' relative to text, shift by font size
        side = (n[0]*sgn)*up[0] + (n[1]*sgn)*up[1]
        if side < 0:
            tp = (tp[0]-up[0]*size*0.8, tp[1]-up[1]*size*0.8)
        self.sh.text(tp, label, size=size, rot=ang)
    def angle(self, c, r, a1, a2, label, toff=16, size=15, tang=None):
        """arc dimension, model center c, radius r (model units), angles in degrees (model, CCW from +x)."""
        C = self.P(c); R = r*self.s
        def pt(a):
            return (C[0]+R*math.cos(math.radians(a)), C[1]-R*math.sin(math.radians(a)))
        steps = 40
        pts = [pt(a1 + (a2-a1)*i/steps) for i in range(steps+1)]
        self.sh.poly(pts, "dim", close=False)
        # arrows tangent
        def tan(a, sgn):
            t = (-math.sin(math.radians(a))*sgn, -math.cos(math.radians(a))*sgn)
            return t
        s = 1 if a2 > a1 else -1
        self.sh.arrow(pt(a1), tan(a1, -s))
        self.sh.arrow(pt(a2), tan(a2, s))
        am = tang if tang is not None else (a1+a2)/2
        tp = (C[0]+(R+toff)*math.cos(math.radians(am)), C[1]-(R+toff)*math.sin(math.radians(am))+size*0.35)
        self.sh.text(tp, label, size=size)
    def leader(self, tip, txt, label, anchor="start", size=14, color=NAVY):
        T = self.P(tip); X = self.P(txt)
        self.sh.line(X, T, "dim")
        dx, dy = T[0]-X[0], T[1]-X[1]; L = math.hypot(dx, dy)
        self.sh.arrow(T, (dx/L, dy/L))
        ex = 18 if anchor == "start" else -18
        self.sh.line(X, (X[0]+ex, X[1]), "dim")
        self.sh.text((X[0]+ex+(4 if ex > 0 else -4), X[1]+5), label, size=size, anchor=anchor, color=color)

def breakline(view, x0, y, x1, h=0.25):
    """zigzag break across, model units, horizontal."""
    xm = (x0+x1)/2
    view.poly([(x0, y), (xm-h, y), (xm-h/2, y+h), (xm+h/2, y-h), (xm+h, y), (x1, y)], "thin", close=False)

def _dimV(self, pa, pb, x, label, side=1, toff=8, size=15, arrows_out=False):
    """vertical dim at model x between heights of pa, pb; extension lines horizontal from features."""
    A, B = self.P(pa), self.P(pb); X = self.P((x, 0))[0]
    for P0 in (A, B):
        sg = 1 if X > P0[0] else -1
        self.sh.line((P0[0]+3*sg, P0[1]), (X+6*sg, P0[1]), "ext")
    a2, b2 = (X, A[1]), (X, B[1])
    if arrows_out:
        self.sh.line((X, min(A[1], B[1])-26), (X, max(A[1], B[1])+26), "dim")
        top, bot = (a2, b2) if a2[1] < b2[1] else (b2, a2)
        self.sh.arrow(top, (0, 1)); self.sh.arrow(bot, (0, -1))
    else:
        self.sh.line(a2, b2, "dim")
        top, bot = (a2, b2) if a2[1] < b2[1] else (b2, a2)
        self.sh.arrow(top, (0, -1)); self.sh.arrow(bot, (0, 1))
    my = (A[1]+B[1])/2
    if side > 0:  # text right of line, reading bottom-to-top
        self.sh.text((X+toff+size*0.8, my), label, size=size, rot=-90)
    else:
        self.sh.text((X-toff, my), label, size=size, rot=-90)

def _dimH(self, pa, pb, y, label, side=1, toff=7, size=15, arrows_out=False, tx=None):
    A, B = self.P(pa), self.P(pb); Y = self.P((0, y))[1]
    for P0 in (A, B):
        sg = 1 if Y > P0[1] else -1
        self.sh.line((P0[0], P0[1]+3*sg), (P0[0], Y+6*sg), "ext")
    a2, b2 = (A[0], Y), (B[0], Y)
    l, r = (a2, b2) if a2[0] < b2[0] else (b2, a2)
    if arrows_out:
        self.sh.line((l[0]-26, Y), (r[0]+26, Y), "dim")
        self.sh.arrow(l, (1, 0)); self.sh.arrow(r, (-1, 0))
    else:
        self.sh.line(l, r, "dim")
        self.sh.arrow(l, (-1, 0)); self.sh.arrow(r, (1, 0))
    mx = (A[0]+B[0])/2 if tx is None else self.P((tx, 0))[0]
    if side > 0:
        self.sh.text((mx, Y-toff), label, size=size)
    else:
        self.sh.text((mx, Y+toff+size*0.8), label, size=size)

View.dimV = _dimV
View.dimH = _dimH
