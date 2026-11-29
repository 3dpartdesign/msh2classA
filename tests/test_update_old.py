"""Patches from an older msh2classA (no data stamp): the start of a run says how many and what to do and asks ONCE;
Yes writes the missing data from what they are NOW (the G their seams have - only sides with none stored -, the active setup, the
stamp) and never changes their shape. New patches (build, Fillet, NPatch) are stamped.
    python tests/test_update_old.py"""
import io, os, sys, uuid, types, contextlib, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fakerhino as fr
ns, sc = fr.load_script(os.path.join(fr.REPO, "dist", "rhino", "msh2classA.py"))
fails = []
def chk(name, ok, info=""):
    print("  [%s] %s %s" % ("ok" if ok else "FAIL", name, info))
    if not ok: fails.append(name)

ut = {}
ns["rs"].GetUserText = lambda oid, k=None: ut.get((oid, k))
ns["rs"].SetUserText = lambda oid, k, v: ut.__setitem__((oid, k), v)
old1, old2, new1, foreign = [uuid.uuid4() for _ in range(4)]
for o in (old1, old2, new1): ut[(o, "msh2classA_fit")] = "Mesh"
ut[(old2, ns["SIDE_G_KEY"])] = json.dumps({"1": 2})                  # old2 has G on side 2 already
ns["stamp_patch"](new1); ns["set_side_level"](new1, 0, 2)
sc.doc.Strings.SetString(ns["SETUP_ACTIVE_KEY"], "front")
# their seams now: old1 side 0 G1, side 2 G2; old2 side 1 G0 (stored G2 must stay), side 3 G2
NOW = {old1: [(0, 1), (2, 2)], old2: [(1, 0), (3, 2)]}
ns["match_seams"] = lambda A, allp, loose: ([], [(("k", A.key, k), {"lv": lv}, None, k, lv) for (k, lv) in NOW.get(A.key, [])])
ns["seam_measure"] = lambda sm, tol: sm["lv"]


class P(object):
    def __init__(self, key): self.key = key


class S(ns["SmoothMixin"]):
    def __init__(self):
        self.surfs = [(i, None, None, True) for i in (old1, old2, new1, foreign)]
        self.flashes = []; self.written = []
    def load_patches(self, oid, tag): return (P(oid), {}, {}, (0, 0, 0), 0.1)
    def s_tol(self): return 0.1
    def refresh(self): pass
    def flash(self, t, oid, s): self.flashes.append(t)
    def write_cvs(self, *a, **k): self.written.append(a); return 1.0
s = S()
old = s.old_patches()
chk("the two old patches are found (not the stamped one, not the foreign one)",
    sorted(o for (o, _, _) in old) == sorted([old1, old2]))
chk("... old1 has no stored G, both have no setup", dict((o, (g, st)) for (o, g, st) in old) == {old1: (True, True), old2: (False, True)})


asked = []
ns["rs"].MessageBox = lambda msg, *a: (asked.append(msg), 7)[1]
out = io.StringIO()
with contextlib.redirect_stdout(out): s.update_old()
txt = out.getvalue(); print(txt.strip())
chk("start of a run: how many, what is missing, that nothing is broken (no need to delete them)",
    "2 patch(es) from an OLDER msh2classA" in txt and "1 without a stored G" in txt and "2 without a setup" in txt
    and "Nothing is broken" in txt and "no need to delete them" in txt)
chk("... ONE question: bring them up to date? (shape not changed)", len(asked) == 1 and "up to date now" in asked[0]
    and "SHAPE is not changed" in asked[0])
chk("No: nothing written, asked again next time", ut.get((old1, ns["SIDE_G_KEY"])) is None
    and ns["patch_data_format"](old1) == 0 and "asked again at the next run" in txt)
ns["rs"].MessageBox = lambda *a: 6
out = io.StringIO()
with contextlib.redirect_stdout(out): s.update_old()
print(out.getvalue().strip())
chk("Yes: old1 gets the G its seams have now", ns["side_levels"](old1) == {0: 1, 2: 2}, str(ns["side_levels"](old1)))
chk("... old2 keeps its stored G2 on side 2, gets side 4 (G0 side 2 not stored over)",
    ns["side_levels"](old2) == {1: 2, 3: 2}, str(ns["side_levels"](old2)))
chk("... both get the active setup and the stamp", all(ns["patch_setup"](o) == "front" and
    ns["patch_data_format"](o) == ns["DATA_FORMAT"] for o in (old1, old2)))
chk("... no shape changed (no CVs written)", s.written == [])
chk("... the foreign surface untouched", not any(k[0] == foreign for k in ut))
chk("after it: nothing old any more", s.old_patches() == [])
src = open(os.path.join(fr.REPO, "dist", "rhino", "msh2classA.py")).read()
chk("new patches are stamped: build, Fillet, NPatch", "tag_new_patch(oid_)" in src and "tag_new_patch(fid, setup=False)" in src
    and "tag_new_patch(nid, setup=False)" in src)
asked.clear(); s.update_old()
chk("nothing old: no question at all", asked == [])
chk("no UpdateOld button: the start asks (main calls it after the report)", "UpdateOld" not in str(ns["SURFACE_TOOLS"])
    and "session.surface_report()\n        session.update_old()" in src)
print("ALL OK" if not fails else "%d FAILED" % len(fails))
sys.exit(1 if fails else 0)
