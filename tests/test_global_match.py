"""RestoreAllUVN says, per patch, what it could NOT bring back and why (before: only 'N refused').
A step that would spoil another seam (or fold a CV net) is not written - a good seam is never made worse.
    python tests/test_global_match.py"""
import io, os, sys, uuid, types, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fakerhino as fr
ns, sc = fr.load_script(os.path.join(fr.REPO, "dist", "rhino", "msh2classA.py"))
fails = []
def chk(name, ok, info=""):
    print("  [%s] %s %s" % ("ok" if ok else "FAIL", name, info))
    if not ok: fails.append(name)

ids = [uuid.uuid4() for _ in range(3)]          # 0 ok, 1 refused for good, 2 refused in round 1, ok in round 2
names = {ids[0]: "front L", ids[1]: "bumper", ids[2]: "grille"}
for i in ids:
    o = types.SimpleNamespace(Attributes=types.SimpleNamespace(Name=names[i], LayerIndex=0))
    sc.doc.Objects.items[i] = o
broken = set(ids); tries = {i: 0 for i in ids}


class P(object):
    def __init__(self, key): self.key = key; self.want = {0: 2}
ns["match_seams"] = lambda A, allp, loose: ([], [(("k", A.key), {"X": A, "k": 0, "l": 2}, P("nb"), 0, 2)] if A.key in broken else [])
ns["seam_measure"] = lambda sm, tol: 0
ns["match_step"] = lambda A, allp, want, loose, fr_, mir, x: ([A], {A.key: []}, "")
ns["show_busy"] = lambda t: None; ns["hide_busy"] = lambda b: None


class S(ns["SmoothMixin"]):
    def __init__(self):
        self.smooth_undo = []; self.flashes = []
        self.surfs = [(i, None, None, True) for i in ids]
    def load_patches(self, oid, tag): return (P(oid), {}, {}, (0, 0, 0), 0.1)
    def mirror_spec(self, ox): return None
    def s_tol(self): return 0.1
    def refresh(self): pass
    def flash(self, t, oid, s): self.flashes.append((t, oid))
    def write_cvs(self, moved, new, sp, ox, want, quiet=False):
        k = moved[0].key; tries[k] += 1
        if k == ids[1] or (k == ids[2] and tries[k] == 1):
            self.write_why = "a neighbour: a CV would jump over the next one"; return 0.0
        broken.discard(k); return 1.0
s = S(); out = io.StringIO()
with contextlib.redirect_stdout(out): s.global_match()
txt = out.getvalue(); print(txt.strip())
chk("the patch it could not do is named, with the reason", "not matched: 'bumper'" in txt and "CV would jump" in txt)
chk("... and that nothing there was changed", "Nothing there was changed" in txt)
chk("a patch refused in round 1 but done in round 2 is not reported", "'grille'" not in txt and ids[2] not in broken)
chk("the done one is not reported", "'front L'" not in txt and ids[0] not in broken)
chk("the flash points at the patch left", s.flashes and s.flashes[-1][1] == ids[1] and "1 patch(es) left" in s.flashes[-1][0],
    str(s.flashes[-1:]))
print("ALL OK" if not fails else "%d FAILED" % len(fails))
sys.exit(1 if fails else 0)
