import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8")); d = d.get("content", d)
rev = d["revisionId"]; body = d["tabs"][0]["documentTab"]["body"]["content"]
PT = lambda x: {"magnitude": x, "unit": "PT"}
BLACK = {"color": {"rgbColor": {"red": 0, "green": 0, "blue": 0}}}
def border(w): return {"color": BLACK, "width": PT(w), "dashStyle": "SOLID"}
R = []
BOLD = [[12], [1], []]
tables = [el for el in body if "table" in el]
for ti, el in enumerate(tables):
    t = el["table"]; s, e = el["startIndex"], el["endIndex"]; nr, nc = t["rows"], t["columns"]
    loc = {"tableStartLocation": {"index": s}}
    R.append({"updateTextStyle": {"range": {"startIndex": s + 1, "endIndex": e - 1}, "textStyle": {"smallCaps": False, "italic": False, "fontSize": PT(8)}, "fields": "smallCaps,italic,fontSize"}})
    R.append({"updateParagraphStyle": {"range": {"startIndex": s + 1, "endIndex": e - 1}, "paragraphStyle": {"alignment": "START", "indentFirstLine": PT(0), "indentStart": PT(0), "spaceAbove": PT(0), "spaceBelow": PT(0), "keepWithNext": False}, "fields": "alignment,indentFirstLine,indentStart,spaceAbove,spaceBelow,keepWithNext"}})
    for r, row in enumerate(t["tableRows"]):
        for c, cell in enumerate(row["tableCells"]):
            if c >= 1:
                R.append({"updateParagraphStyle": {"range": {"startIndex": cell["startIndex"] + 1, "endIndex": cell["endIndex"] - 1}, "paragraphStyle": {"alignment": "CENTER"}, "fields": "alignment"}})
        if r in BOLD[ti]:
            R.append({"updateTextStyle": {"range": {"startIndex": row["tableCells"][0]["startIndex"] + 1, "endIndex": row["tableCells"][-1]["endIndex"] - 1}, "textStyle": {"bold": True}, "fields": "bold"}})
    # borders: none everywhere, then top rule, header rule, bottom rule
    R.append({"updateTableCellStyle": {"tableRange": {"tableCellLocation": {**loc, "rowIndex": 0, "columnIndex": 0}, "rowSpan": nr, "columnSpan": nc},
        "tableCellStyle": {"borderTop": border(0), "borderBottom": border(0), "borderLeft": border(0), "borderRight": border(0),
                           "paddingTop": PT(1), "paddingBottom": PT(1), "paddingLeft": PT(3), "paddingRight": PT(3)},
        "fields": "borderTop,borderBottom,borderLeft,borderRight,paddingTop,paddingBottom,paddingLeft,paddingRight"}})
    R.append({"updateTableCellStyle": {"tableRange": {"tableCellLocation": {**loc, "rowIndex": 0, "columnIndex": 0}, "rowSpan": 1, "columnSpan": nc},
        "tableCellStyle": {"borderTop": border(1), "borderBottom": border(0.5)}, "fields": "borderTop,borderBottom"}})
    R.append({"updateTableCellStyle": {"tableRange": {"tableCellLocation": {**loc, "rowIndex": nr - 1, "columnIndex": 0}, "rowSpan": 1, "columnSpan": nc},
        "tableCellStyle": {"borderBottom": border(1)}, "fields": "borderBottom"}})
    if ti == 0:  # Table I: rules after the zero-shot block and before the reported row
        for rr in (5, 13):
            R.append({"updateTableCellStyle": {"tableRange": {"tableCellLocation": {**loc, "rowIndex": rr, "columnIndex": 0}, "rowSpan": 1, "columnSpan": nc},
                "tableCellStyle": {"borderBottom": border(0.5)}, "fields": "borderBottom"}})
print(len(R), rev[:10], [(el["startIndex"], el["table"]["rows"]) for el in tables])
json.dump({"requests": R, "writeControl": {"requiredRevisionId": rev}}, open("tstyle.json", "w", encoding="utf-8"), ensure_ascii=False)
s = json.dumps(R, ensure_ascii=False, separators=(",", ":")); open("tstyle_req.txt", "w", encoding="utf-8").write(s); print(len(s))
