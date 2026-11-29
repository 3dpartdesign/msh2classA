"""EdgContUV - how the outline goes on across a neighbour's corner IN THE SURFACE (G0 may kink, G1 same
direction, G2 same bend; N is the seam's G). Replaces CornerFlow KinkOK / Smooth.
  core   : a real build next to a neighbour (core.builder, the Blender / FreeCAD one) - kink and bend measured;
           per-corner choice; never above the seam's G; old corner_flow=True = G2UV; flow_levels
  Rhino  : the corners that get a UV bubble, its text / tip / click cycle (clamped by the seam), the click area,
           undo, the option (an old CornerFlow=Smooth counts as G2), the build goes through flow_levels
    python tests/test_corner_uv.py"""
import math, os, sys, types
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
from core.meshgrid import TriMesh
from core.builder import PatchBuilder, Patch
from core.bspline import BDir
from core.evaluate import srf_derivs
from core.patch_fit import flow_levels
fails = []
def chk(name, ok, info=""):
    print("  [%s] %s %s" % ("ok" if ok else "FAIL", name, info))
    if not ok: fails.append(name)

# ---------------------------------------------------------------- core: a real build
f = lambda x, y: 0.0012 * (x - 80) ** 2 - 0.0008 * (y - 40) ** 2 + 0.05 * x
V = []; Tr = []; nx, ny = 61, 53
for i in range(nx):
    for j in range(ny):
        x = -50 + 300.0 * i / (nx - 1); y = -100 + 260.0 * j / (ny - 1); V.append((x, y, f(x, y)))
for i in range(nx - 1):
    for j in range(ny - 1):
        a = i * ny + j; Tr += [(a, a + ny, a + ny + 1), (a, a + ny + 1, a + 1)]
mesh = TriMesh(V, Tr)
P3 = lambda x, y: (x, y, f(x, y))
rB = PatchBuilder(mesh, [], cont=2, log=None).build([P3(0, 0), P3(100, 0), P3(100, 100), P3(0, 100)])
B = Patch(rB["pu"], rB["pv"], rB["P"], rB["levels"], "B")
CA = [P3(100, 0), P3(200, -35), P3(205, 135), P3(100, 100)]     # A leaves B's corners at an angle (top view)


def outline(p, pt):
    """At corner pt of patch p: [(unit tangent leaving the corner, curvature vector)] of its 2 boundary curves."""
    du, dv = BDir(p.pu, 1), BDir(p.pv, 1)
    u, v = min(((u, v) for u in (0, 1) for v in (0, 1)), key=lambda uv: math.dist(srf_derivs(du, dv, p.P, uv[0], uv[1], 0)[(0, 0)], pt))
    D = srf_derivs(du, dv, p.P, u, v, 2); out = []
    for (k1, k2, sg) in (((1, 0), (2, 0), 1 if u == 0 else -1), ((0, 1), (0, 2), 1 if v == 0 else -1)):
        r1 = tuple(sg * c for c in D[k1]); L = math.sqrt(sum(c * c for c in r1)); t = tuple(c / L for c in r1)
        dt = sum(a * b for a, b in zip(D[k2], t))
        out.append((t, tuple((a - dt * b) / (L * L) for a, b in zip(D[k2], t))))
    return out


def corner_measure(A, pt):
    """(outline kink in deg, curvature difference) across corner pt between A and B (their outline edges)."""
    eA = outline(A, pt); eB = outline(B, pt)
    oA = max(eA, key=lambda e: abs(e[0][0])); oB = max(eB, key=lambda e: abs(e[0][0]))   # along x: the outline
    c = max(-1.0, min(1.0, -sum(a * b for a, b in zip(oA[0], oB[0]))))
    return math.degrees(math.acos(c)), math.dist(oA[1], oB[1])


def build(**kw):
    r = PatchBuilder(mesh, [B], cont=kw.pop("cont", 2), log=None, **kw).build(CA)
    return Patch(r["pu"], r["pv"], r["P"], r["levels"], "A")
kB = math.sqrt(sum(c * c for c in max(outline(B, CA[0]), key=lambda e: abs(e[0][0]))[1]))
res = {}
for w in (0, 1, 2):
    res[w] = corner_measure(build(corner_uv=w), CA[0])
chk("G0UV: the outline may kink at B's corner", res[0][0] > 5.0, "%.1f deg" % res[0][0])
chk("G1UV: no kink (same direction)", res[1][0] < 0.05, "%.3f deg" % res[1][0])
chk("... but it bends its own way", res[1][1] > 3 * kB, "curvature diff %.1e (B's %.1e)" % (res[1][1], kB))
chk("G2UV: no kink and the same bend", res[2][0] < 0.05 and res[2][1] < 0.01 * kB, "%.3f deg, diff %.1e" % res[2])
r_d = corner_measure(build(corner_uv={0: 2}), CA[0]); r_d3 = corner_measure(build(corner_uv={0: 2}), CA[3])
chk("per corner: G2UV at corner 1 only, corner 4 still free",
    r_d[0] < 0.05 and r_d[1] < 0.01 * kB and corner_measure(build(corner_uv=0), CA[3])[0] > 1.0 and r_d3[0] > 1.0,
    "corner 4: %.1f deg" % r_d3[0])
r_g1 = corner_measure(build(corner_uv=2, cont=1), CA[0])
chk("G2UV wanted on a G1 seam: G1UV (never above the seam's G)", r_g1[0] < 0.05 and r_g1[1] > 3 * kB,
    "%.3f deg, diff %.1e" % r_g1)
r_old = corner_measure(build(corner_flow=True), CA[0])
chk("old corner_flow=True (Blender / FreeCAD, CornerFlow=Smooth) = G2UV as before", r_old[0] < 0.05 and r_old[1] < 0.01 * kB)
chk("flow_levels: only at an end of the neighbour's edge, clamped by the seam",
    flow_levels((True, False), 2, 2) == [2, 0] and flow_levels((True, True), 1, (2, 0)) == [1, 0]
    and flow_levels((False, False), 2, 2) == [0, 0])

# ---------------------------------------------------------------- Rhino: bubbles and option
import fakerhino as fr
ns, sc = fr.load_script(os.path.join(ROOT, "dist", "rhino", "msh2classA.py"))
ns["init_colors"]()


class Dom(object):
    def __init__(self, a, b): self.T0 = a; self.T1 = b; self.Length = b - a
class Cand(object):
    def __init__(self, a, b): self.kind = "edge"; self.ncv = 6; self.crv = types.SimpleNamespace(Domain=Dom(a, b))


class S(ns["PolygonMixin"], ns["DrawMixin"], ns["SettingsMixin"]):
    def __init__(self):
        self.reset_polygon(); self.cands = [Cand(0.0, 10.0), Cand(0.0, 10.0)]
    def s_mirror(self): return "Off"
    def s_cont(self): return "G2"
    def s_mtol(self): return 1.0
s = S()
c = lambda x, y, on: {"pt": fr.Point3d(x, y, 0), "on": on}
# side 1 (corners 1-2) lies on B's edge (cand 0) from its END (t=0) to its other END (t=10); the rest is scan/mesh;
# corner 4 lies on another edge (cand 1) but in its middle
s.corners = [c(0, 0, [(0, 0.0)]), c(100, 0, [(0, 10.0)]), c(100, 100, []), c(0, 100, [(1, 5.0)])]
sp = s.corner_uv_spots()
chk("UV bubbles exactly at corners 1 and 2 (the ends of B's edge)", sorted(sp) == [0, 1], str(sorted(sp)))
ns["sc"].sticky.clear()
chk("start: the option EdgContUV (G0), the corner's number in the bubble", s.corner_text(0, sp) == u"1 EdgCont G0 ▼")
ns["sc"].sticky["M2CA_flow"] = "Smooth"
chk("an older CornerFlow=Smooth counts as G2", s.s_corneruv() == 2 and s.corner_text(0) == u"1 EdgCont G2 ▼")
ns["sc"].sticky.clear()
import io, contextlib
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    s.cycle_corner(0); a1 = s.corner_uv_level(0); s.cycle_corner(0); a2 = s.corner_uv_level(0); s.cycle_corner(0); a3 = s.corner_uv_level(0)
chk("click: G0 -> G1 -> G2 -> G0 (seam G2)", (a1, a2, a3) == (1, 2, 0), str((a1, a2, a3)))
chk("... corner 2 untouched", s.corner_uv_level(1) == 0)
s.side_g[0] = 1                                                    # side 1 now G1 to B
with contextlib.redirect_stdout(buf):
    s.cycle_corner(0); b1 = s.corner_uv_level(0); s.cycle_corner(0); b2 = s.corner_uv_level(0)
chk("seam G1: G0 -> G1 -> G0 (no G2UV)", (b1, b2) == (1, 0) and "needs a G2 seam" in buf.getvalue())
s.corner_uv[0] = 2
chk("... a wanted G2 shows G1 (clamped)", s.corner_text(0) == u"1 EdgCont G1 ▼" and "up to G1" in s.corner_tip(0))
s.side_g[0] = 3
chk("side 1 G2>G0 (the seam is G0): no UV bubbles", s.corner_uv_spots() == {})
s.side_g.clear()
s.picks = [("corner", 3, [], None)]
s.corner_uv[3] = 2; s.corner_uv[1] = 1
s.undo()
chk("undo of corner 4: its choice is dropped, the others kept", 3 not in s.corner_uv and s.corner_uv.get(1) == 1)
# drawn and clicked by one dot function
s.corners.append(c(0, 100, [(1, 5.0)]))
dots = []
d = types.SimpleNamespace(DrawDot=lambda *a: dots.append(a))
ns["to_screen"] = lambda m, p: (p[0], p[1]); s.hover_bubble = None
s.draw_corner_bubbles(d)
keys = sorted(k for k in s.bubbles)
chk("drawn: corner bubbles registered with their text", keys == [("c", 0), ("c", 1)] and
    all(isinstance(v, tuple) and len(v) == 2 for v in s.bubbles.values()))
(pt, txt) = s.bubbles[("c", 1)]
w = ns["dot_half_width"](txt)
chk("click area = the dot (its text width)", s.bubble_at(None, pt.X + w, pt.Y) and s.bubble_at(None, pt.X + w, pt.Y)[0] == ("c", 1)
    and s.bubble_at(None, pt.X + w + 20, pt.Y) is None)
chk("the corner bubble sits ON the corner (it replaces the corner's point there)", pt.X == 100 and pt.Y == 0)
src = open(os.path.join(ROOT, "dist", "rhino", "msh2classA.py")).read()
chk("a click on it goes to cycle_corner (same path as the side bubbles)",
    "if isinstance(bh[0], tuple): self.cycle_corner(bh[0][1])" in src)
chk("the build: flow_levels with the corner's choice; CornerFlow gone",
    "cn.flow = flow_levels(s.at_end, levels[k], [self.corner_uv_want((k + e_) % 4) for e_ in (0, 1)])" in src
    and "s_flow()" not in src and '"CornerFlow"' not in src)
print("ALL OK" if not fails else "%d FAILED" % len(fails))
sys.exit(1 if fails else 0)
