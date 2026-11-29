"""The yellow label while choosing the edge for the next side is a PREVIEW: no arrow (nothing to switch there),
it says what a click does. The side's own bubble (clickable) keeps its arrow.
    python tests/test_hover_label.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fakerhino as fr
ns, sc = fr.load_script(os.path.join(fr.REPO, "dist", "rhino", "msh2classA.py"))
fails = []
def chk(name, ok, info=""):
    print("  [%s] %s %s" % ("ok" if ok else "FAIL", name, info))
    if not ok: fails.append(name)


class S(ns["PolygonMixin"], ns["SettingsMixin"]):
    def __init__(self): self.reset_polygon(); self.cands = []
    def s_cont(self): return "G2"
    def s_mirror(self): return "Off"
s = S()
chk("preview text: no arrow", s.side_text(0, "edge", arrow=False) == "SrfCont G2")
chk("bubble text: arrow (it switches), the words of SrfContN", s.side_text(0, "edge") == u"SrfCont G2 ▼"
    and s.side_text(1, "scan") == u"SrfCont G2 later ▼")
src = open(os.path.join(fr.REPO, "dist", "rhino", "msh2classA.py")).read()
chk("the hover preview says what a click does, without the arrow",
    "click: the next side along this edge, {} to its patch" in src and "self.side_text(n - 1, c.kind, arrow=False)" in src
    and 'txt = "side {}: {}".format(n, self.side_text(n - 1, c.kind))' not in src)
chk("on an edge / its end: says the click makes corner N there (no EdgCont talk before a patch is drawn)",
    '"click: corner {} {}".format(n + 1, "here (on the end of the edge)" if at_end else' in src
    and "EdgCont {} here" not in src)
print("ALL OK" if not fails else "%d FAILED" % len(fails))
sys.exit(1 if fails else 0)
