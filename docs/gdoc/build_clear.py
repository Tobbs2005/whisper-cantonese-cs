"""Remove prose from the paper Doc, keep structure (title block, headings, captions, tables, references)."""
import json, re, sys
d = json.load(open(sys.argv[1], encoding="utf-8")); d = d.get("content", d)
rev = d["revisionId"]; body = d["tabs"][0]["documentTab"]["body"]["content"]
PT = lambda x: {"magnitude": x, "unit": "PT"}
items = []  # (kind, start, end, text)
for el in body:
    if "paragraph" in el:
        p = el["paragraph"]; t = "".join(r.get("textRun", {}).get("content", "") for r in p["elements"])
        ns = p["paragraphStyle"].get("namedStyleType")
        s = t.rstrip("\n")
        if s.startswith("Abstract\u2014"): k = "abs"
        elif s.startswith("Index Terms\u2014"): k = "idx"
        elif ns != "NORMAL_TEXT" or not s or s.startswith("Table ") or re.match(r"^\[\d\] ", s) or el["startIndex"] < 140: k = "keep"
        else: k = "prose"
        items.append((k, el["startIndex"], el["endIndex"], s))
    else:
        items.append(("other", el.get("startIndex"), el["endIndex"], ""))
groups, cur = [], []
for it in items:
    if it[0] == "prose": cur.append(it)
    else:
        if cur: groups.append(cur); cur = []
if cur: groups.append(cur)
R = []
ops = [("grp", g[0][1], g) for g in groups] + [(it[0], it[1], it) for it in items if it[0] in ("abs", "idx")]
for kind, start, x in sorted(ops, key=lambda o: -o[1]):
    if kind == "grp":
        s, e = x[0][1], x[-1][2]
        R.append({"deleteContentRange": {"range": {"startIndex": s, "endIndex": e - 1}}})
        R.append({"updateTextStyle": {"range": {"startIndex": s, "endIndex": s + 1}, "textStyle": {"italic": False, "fontSize": PT(10), "foregroundColor": {"color": {"rgbColor": {"red": 0, "green": 0, "blue": 0}}}}, "fields": "italic,fontSize,foregroundColor"}})
    else:
        lab = len("Abstract\u2014") if kind == "abs" else len("Index Terms\u2014")
        R.append({"deleteContentRange": {"range": {"startIndex": x[1] + lab, "endIndex": x[2] - 1}}})
print(len(groups), "prose groups")
print(json.dumps({"requests": R, "rev": rev}, ensure_ascii=False, separators=(",", ":")))
