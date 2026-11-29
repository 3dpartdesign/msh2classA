"""Patches and the scan/mesh setups (front / rear centre):
  - MeshSetup moves only the scan/meshes - the patches stay (one model, one mirror plane)
  - the active setup is kept IN THE .3dm (also after a restart of Rhino)
  - a new patch remembers the setup it was made in
  - PullN / ToDevUV (they fit TO the scan/mesh) ask on a patch of another setup: No = nothing done,
    Yes = done, the patch belongs to the active setup then
  - MatchUVN, RestoreAllUVN, Rebuild, EvenUV, FairN ... (only the patches) never ask
  - the start of a run says how many patches come from which setup
    python tests/test_setup_patches.py"""
import io, os, sys, uuid, contextlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = sys.argv[:1]
import test_scan_tools as T
import fakerhino as fr
fails = []
def chk(name, ok, info=""):
    print("  [%s] %s %s" % ("ok" if ok else "FAIL", name, info))
    if not ok: fails.append(name)

# --- setups: front / rear, a patch-like object on the front -------------------------------
b = T.Bench(); ns = b.ns; sc = b.sc
b.run("scan_align", T.align_pairs("A", "B", T.AB) + [("enter",)])
b.run("scan_center", T.CENTER + [("enter",), ("string", "front")])
chk("Center saved as 'front': the active setup", ns["active_setup"]() == "front")
patch = sc.doc.Objects.AddCurve(fr.Curve([fr.Point3d(0, 800, -500), fr.Point3d(400, 800, -500)]))     # stands for a patch on the front
P0 = [tuple((p.X, p.Y, p.Z)) for p in sc.doc.Objects.FindId(patch).Geometry.P]
ut = {}
rs = ns["rs"]
rs.GetUserText = lambda oid, k=None: ut.get((oid, k))
rs.SetUserText = lambda oid, k, v: ut.__setitem__((oid, k), v)
ns["tag_patch_setup"](patch)
chk("a new patch made now remembers 'front'", ns["patch_setup"](patch) == "front")
rng = np.random.RandomState(9)
rear = [(a, n, (x + rng.uniform(-6, 6), y)) for (a, n, (x, y)) in T.CENTER]
b.run("scan_center", rear + [("enter",), ("string", "rear")])
chk("rear Center saved as 'rear': the active setup", ns["active_setup"]() == "rear")
snapR = b.snapshot()
b.run("scan_setup", [("list", "front")])
chk("MeshSetup 'front': active 'front'", ns["active_setup"]() == "front")
chk("... the scan/meshes moved", b.same_as(snapR) > 0.01)
P1 = [tuple((p.X, p.Y, p.Z)) for p in sc.doc.Objects.FindId(patch).Geometry.P]
chk("... the patch did NOT move (one model, one mirror plane)", P1 == P0)
b.run("scan_setup", [("list", "rear")])
sc.sticky.clear()                                              # Rhino restarted: sticky gone, .3dm kept
chk("after a restart of Rhino the active setup is still known (kept in the .3dm)", ns["active_setup"]() == "rear")

# --- the check before PullN / ToDevUV ------------------------------------------------------
asked = []; answer = [7]
rs.MessageBox = lambda msg, *a: (asked.append(msg), answer[0])[1]
called = []


class S(ns["SmoothMixin"]):
    def __init__(self): self.refs = []; self.smooth_undo = []
    def load_patches(self, oid, tag): called.append(tag); return None
    def enter_match(self, oid): called.append("match")
    def rebuild_one(self, oid): called.append("rebuild")
    def delete_patch(self, oid): called.append("del")
    def reset_patch(self, oid): called.append("reset")
    def enter_edge(self, oid): called.append("edge")
s = S()
out = io.StringIO()
with contextlib.redirect_stdout(out): s.adjust_patch(patch, "pull")
chk("PullN on a 'front' patch in 'rear': it asks", len(asked) == 1 and "'front'" in asked[0] and "'rear'" in asked[0])
chk("... No: nothing done, the patch still 'front'", called == [] and ns["patch_setup"](patch) == "front"
    and "switch to the setup 'front' first" in out.getvalue())
answer[0] = 6; asked.clear()
s.adjust_patch(patch, "pull")
chk("... Yes: PullN done, the patch belongs to 'rear' now", called == ["[PullN]"] and ns["patch_setup"](patch) == "rear")
asked.clear(); called.clear()
s.adjust_patch(patch, "pull")
chk("PullN on a 'rear' patch in 'rear': no question", not asked and called == ["[PullN]"])
ut[(patch, ns["PATCH_SETUP_KEY"])] = "front"; asked.clear(); called.clear(); answer[0] = 7
s.adjust_patch(patch, "todev")
chk("ToDevUV asks too (it lays the CVs by the scan/mesh)", len(asked) == 1 and called == [])
asked.clear(); called.clear()
for m in ("match", "rebuild", "even", "straight", "relax", "fair", "smooth", "del", "reset", "edge"):
    s.adjust_patch(patch, m)
chk("MatchUVN, Rebuild, EvenUV, StrUV, RelaxUV, FairN, SmthUVN, Del, RstN, FreeEdgeEdt: never ask",
    not asked and len(called) == 10, "%d asked" % len(asked))
ut.pop((patch, ns["PATCH_SETUP_KEY"])); asked.clear()
s.adjust_patch(patch, "pull")
chk("a patch from before (no setup remembered): no question", not asked)
src = open(T.SCRIPT).read()
chk("only PullN and ToDevUV call the check (RestoreAllUVN / RebuildAll do not)", src.count("self.setup_check(") == 2)
chk("every new patch of a build is tagged", "tag_new_patch(oid_)" in src)

# --- the report at the start --------------------------------------------------------------
ut[(patch, ns["PATCH_SETUP_KEY"])] = "front"
p2 = uuid.uuid4(); ut[(p2, ns["PATCH_SETUP_KEY"])] = "rear"; ut[(p2, "msh2classA_fit")] = "Mesh"
ut[(patch, "msh2classA_fit")] = "Mesh"


class R(object):
    surface_report = ns["Session"].surface_report
    old_patches = ns["SmoothMixin"].old_patches
r = R(); r.surfs = [(patch, None, None, True), (p2, None, None, True)]
out = io.StringIO()
with contextlib.redirect_stdout(out): r.surface_report()
txt = out.getvalue(); print(txt.strip())
chk("start: the active setup and the patches per setup", "setup now: 'rear'" in txt and "'front' 1" in txt and "'rear' 1" in txt
    and "1 made in another setup" in txt)
print("ALL OK" if not fails else "%d FAILED" % len(fails))
sys.exit(1 if fails else 0)
