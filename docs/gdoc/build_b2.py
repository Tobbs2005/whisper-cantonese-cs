import json, sys
from paper_blocks import BLOCKS
d = json.load(open(sys.argv[1], encoding="utf-8")); d = d.get("content", d)
rev = d["revisionId"]; body = d["tabs"][0]["documentTab"]["body"]["content"]
paras = []
for el in body:
    if "paragraph" in el:
        t = "".join(e.get("textRun", {}).get("content", "") for e in el["paragraph"]["elements"])
        paras.append((el["startIndex"], el["endIndex"], t, "bullet" in el["paragraph"]))
assert len(paras) == len(BLOCKS), (len(paras), len(BLOCKS))
for (s, e, t, b), (role, txt) in zip(paras, BLOCKS):
    assert t.rstrip("\n") == txt.lstrip("\t"), (t[:40], txt[:40])
END = paras[-1][1]
PT = lambda x: {"magnitude": x, "unit": "PT"}
BLACK = {"color": {"rgbColor": {"red": 0, "green": 0, "blue": 0}}}
GREY = {"color": {"rgbColor": {"red": 0.42, "green": 0.42, "blue": 0.42}}}
R = []
R.append({"updateDocumentStyle": {"documentStyle": {"marginTop": PT(54), "marginBottom": PT(54), "marginLeft": PT(54), "marginRight": PT(54)},
                                  "fields": "marginTop,marginBottom,marginLeft,marginRight"}})
# 1. remove bullets from everything except numbered headings
for (s, e, t, b), (role, _) in zip(paras, BLOCKS):
    if b and role not in ("h1", "h2"):
        R.append({"deleteParagraphBullets": {"range": {"startIndex": s, "endIndex": e - 1 if e - 1 > s else e}}})
# 2. base text style for everything
R.append({"updateTextStyle": {"range": {"startIndex": 1, "endIndex": END - 1},
    "textStyle": {"weightedFontFamily": {"fontFamily": "Times New Roman"}, "fontSize": PT(10), "bold": False, "italic": False,
                  "smallCaps": False, "foregroundColor": BLACK},
    "fields": "weightedFontFamily,fontSize,bold,italic,smallCaps,foregroundColor"}})
def ps(s, e, style, fields=None): R.append({"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e}, "paragraphStyle": dict(style), "fields": style.fields}})
def ts(s, e, style, fields): R.append({"updateTextStyle": {"range": {"startIndex": s, "endIndex": e}, "textStyle": style, "fields": fields}})
PF = "namedStyleType,alignment,indentStart,indentFirstLine,spaceAbove,spaceBelow,lineSpacing,keepWithNext"
BASE = dict(named="NORMAL_TEXT", align="JUSTIFIED", ind=0, first=10, above=0, below=0, kwn=False)
NAMES = dict(named="namedStyleType", align="alignment", ind="indentStart", first="indentFirstLine", above="spaceAbove", below="spaceBelow", kwn="keepWithNext")
class P(dict):
    def __init__(self, named="NORMAL_TEXT", align="JUSTIFIED", ind=0, first=0, above=0, below=0, kwn=False, full=False):
        v = dict(named=named, align=align, ind=ind, first=first, above=above, below=below, kwn=kwn)
        keep = [k for k in v if full or v[k] != BASE[k] or (k in ("ind", "first") and named.startswith("HEADING"))]
        super().__init__({NAMES[k]: (PT(v[k]) if k in ("ind", "first", "above", "below") else v[k]) for k in keep})
        if full: self["lineSpacing"] = 100
        self.fields = ",".join(self)
ps(1, END, P(first=10, full=True))
abs_s = idx_s = None
for (s, e, t, b), (role, _) in zip(paras, BLOCKS):
    te = e - 1
    if role == "title":
        ps(s, e, P("TITLE", "CENTER", below=12), PF); ts(s, te, {"fontSize": PT(22)}, "fontSize")
    elif role == "author":
        ps(s, e, P(align="CENTER", below=2), PF); ts(s, te, {"fontSize": PT(11)}, "fontSize")
    elif role == "affil":
        ps(s, e, P(align="CENTER", below=18), PF); ts(s, te, {"italic": True}, "italic")
    elif role in ("abstract", "index"):
        ps(s, e, P(first=10, below=6 if role == "abstract" else 10), PF); ts(s, te, {"bold": True, "fontSize": PT(9)}, "bold,fontSize")
        if role == "abstract": abs_s = s
        else: idx_s = s
    elif role in ("h1", "h1u"):
        ps(s, e, P("HEADING_1", "CENTER", above=10, below=4, kwn=True), PF); ts(s, te, {"smallCaps": True}, "smallCaps")
    elif role == "h2":
        ps(s, e, P("HEADING_2", "START", above=6, below=2, kwn=True), PF); ts(s, te, {"italic": True}, "italic")
    elif role == "body":
        pass
    elif role == "ph":
        ts(s, te, {"italic": True, "fontSize": PT(9), "foregroundColor": GREY}, "italic,fontSize,foregroundColor")
    elif role == "cap":
        ps(s, e, P(align="CENTER", above=8, below=4, kwn=True), PF); ts(s, te, {"smallCaps": True, "fontSize": PT(8)}, "smallCaps,fontSize")
    elif role == "ref":
        ps(s, e, P(ind=14, first=0, below=2), PF); ts(s, te, {"fontSize": PT(8)}, "fontSize")
# 3. prefixes, bottom first, then style them
R.append({"insertText": {"location": {"index": idx_s}, "text": "Index Terms\u2014"}})
R.append({"insertText": {"location": {"index": abs_s}, "text": "Abstract\u2014"}})
la = len("Abstract\u2014"); li = len("Index Terms\u2014")
ts(abs_s, abs_s + la, {"italic": True, "bold": True}, "italic,bold")
ts(idx_s + la, idx_s + la + li, {"italic": True, "bold": True}, "italic,bold")
json.dump({"requests": R, "writeControl": {"requiredRevisionId": rev}}, open("b2.json", "w", encoding="utf-8"), ensure_ascii=False)
print(len(R), rev[:12], END)
