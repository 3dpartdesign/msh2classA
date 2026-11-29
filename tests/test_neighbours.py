"""PullN / FairN next to another patch (e.g. at the border between the front and the rear setup): the
NEIGHBOUR is never fitted to the scan/mesh - it moves only its continuity rows at the seam (G1: 2 rows,
G2: 3), the rest of it stays exactly; the seam keeps its level. Only the clicked patch is pulled.
Plus: patches of another setup are not held by the scan/mesh leash, not measured, not told to 'pull it too'.
    python tests/test_neighbours.py"""
import math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from core.smoothing import SPatch, adjust_step, scan_target, normal_only, fair_target, find_seams, seam_level
fails = []
def chk(name, ok, info=""):
    print("  [%s] %s %s" % ("ok" if ok else "FAIL", name, info))
    if not ok: fails.append(name)


def split_u(P, n=6):
    """One degree-5 patch cut in two at u = 0.5 (de Casteljau): two patches with a TRUE G2 (C-inf) seam."""
    L = [None] * (n * n); R = [None] * (n * n)
    for j in range(n):
        pts = [P[i * n + j] for i in range(n)]; left = []; right = []
        cur = pts
        while cur:
            left.append(cur[0]); right.append(cur[-1])
            cur = [tuple(0.5 * (a[c] + b[c]) for c in range(3)) for a, b in zip(cur, cur[1:])]
        right.reverse()
        for i in range(n): L[i * n + j] = left[i]; R[i * n + j] = right[i]
    return L, R


n = 6
big = [(200.0 * i / 5.0, 100.0 * j / 5.0, [0.0, 10.0, 25.0, 30.0, 22.0, 5.0][i] + 3.0 * j) for i in range(n) for j in range(n)]
PA, PB = split_u(big)
for lv_name, want in (("G2", 2), ("G1", 1)):
    A = SPatch("A", 5, 5, PA); B = SPatch("B", 5, 5, list(PB))
    if want == 1:                                          # G1 only: B changed from its 3rd row on
        B.P = [(p[0], p[1], p[2] + (6.0 if k // n >= 2 else 0.0)) for k, p in enumerate(B.P)]
    B0 = list(B.P)
    lv0 = seam_level(find_seams([A, B], 1e-3)[0], 1e-3)
    chk("(the seam is %s before)" % lv_name, lv0 == want, "level %d" % lv0)
    # the 'scan/mesh' of A lies 15 mm lower (another setup / a pull far away)
    from core.evaluate import srf_point
    from core.bspline import BDir
    D5 = BDir(5, 1)
    data = [(u, v, (lambda p: (p[0], p[1], p[2] - 15.0))(srf_point(D5, D5, PA, u, v)))
            for u in [k / 8.0 for k in range(9)] for v in [k / 8.0 for k in range(9)]]
    moving, used, new = adjust_step(A, [B], normal_only(scan_target(data, 1.0)), 1e-3)
    Bn = new.get("B", B0)
    moved_rows = sorted(set(k // n for k in range(n * n) if math.dist(Bn[k], B0[k]) > 1e-9))
    chk("PullN on A, %s seam: the neighbour moves only its rows at the seam (0..%d)" % (lv_name, want),
        moved_rows and max(moved_rows) <= want, "rows moved: %s" % moved_rows)
    rest = max(math.dist(Bn[k], B0[k]) for k in range(n * n) if k // n > want)
    chk("... the rest of the neighbour stays exactly", rest < 1e-9, "%.1e" % rest)
    A.P = new["A"]; B.P = Bn
    lv1 = seam_level(find_seams([A, B], 1e-3)[0], 1e-3)
    chk("... the seam keeps %s" % lv_name, lv1 >= want, "level %d" % lv1)
    zA = (sum(p[2] for p in new["A"]) - sum(p[2] for p in PA)) / 36.0
    chk("... A itself was pulled to its scan/mesh", zA < -2.0, "A down %.1f mm on average" % -zA)

# FairN on A next to B (G2): the same - B only gives way at the seam
A = SPatch("A", 5, 5, [(p[0], p[1], p[2] + (4.0 if k in (14, 15, 20) else 0.0)) for k, p in enumerate(PA)])
B = SPatch("B", 5, 5, list(PB)); B0 = list(B.P)
moving, used, new = adjust_step(A, [B], fair_target(0.5), 1e-3)
Bn = new.get("B", B0)
rows = sorted(set(k // n for k in range(n * n) if math.dist(Bn[k], B0[k]) > 1e-9))
chk("FairN on A (bumped), G2 seam: the neighbour moves only rows 0..2, nothing else",
    (not rows or max(rows) <= 2) and max(math.dist(Bn[k], B0[k]) for k in range(n * n) if k // n > 2) < 1e-9,
    "rows moved: %s" % rows)

# the plugin side: one test (scan_here) for the leash, the printed deviations and the questions
src = open(os.path.join(ROOT, "dist", "rhino", "msh2classA.py")).read()
chk("the leash leaves patches of another setup free", "free_keys.update(p.key for p in moving if not self.scan_here(p.key))" in src)
chk("their deviation is not printed / no 'pull it too' for them", "if p in away: continue" in src
    and "scan/mesh deviation not measured" in src)
chk("PullN / ToDevUV ask by the same test", "        if self.scan_here(oid):\n            return True" in src)
print("ALL OK" if not fails else "%d FAILED" % len(fails))
sys.exit(1 if fails else 0)
