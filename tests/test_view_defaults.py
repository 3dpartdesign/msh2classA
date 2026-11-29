"""View buttons (Legend, CV pts, Labels): what is drawn at the start = what the button says, one click = the
other state (Legend was drawn at the start while its button said off - two clicks to hide it).
    python tests/test_view_defaults.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fakerhino as fr
ns, sc = fr.load_script(os.path.join(fr.REPO, "dist", "rhino", "msh2classA.py"))
fails = []
def chk(name, ok, info=""):
    print("  [%s] %s %s" % ("ok" if ok else "FAIL", name, info))
    if not ok: fails.append(name)


class S(ns["SettingsMixin"], ns["ViewMixin"]):
    pass
s = S()
for key, draw in (("legend", s.s_legend), ("showcv", s.s_showcv), ("labels", s.s_labels)):
    sc.sticky.clear()
    a = draw(); b = s.view_on(key)
    chk("%s: drawn at the start = its button" % key, a == b == ns["view_default"](key), "drawn %s, button %s" % (a, b))
    ns["opt_set"](key, not s.view_on(key))            # what the button does
    chk("%s: one click = the other state, drawn too" % key, draw() == s.view_on(key) == (not b))
sc.sticky.clear()
chk("Legend is off at the start", not s.s_legend())
print("ALL OK" if not fails else "%d FAILED" % len(fails))
sys.exit(1 if fails else 0)
