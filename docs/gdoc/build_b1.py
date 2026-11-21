import json, sys
from paper_blocks import BLOCKS
end, rev = int(sys.argv[1]), sys.argv[2]
lines = []
for role, text in BLOCKS:
    lines.append(("\t" if role == "h2" else "") + text)
txt = "\n".join(lines)
assert all(ord(c) < 0x10000 for c in txt)
# bullet range: first h1 .. last h1 before References
starts, pos = [], 1
for (role, _), l in zip(BLOCKS, lines):
    starts.append((role, pos, pos + len(l) + 1)); pos += len(l) + 1
num = [s for s in starts if s[0] in ("h1", "h2")]
first, last = num[0][1], num[-1][2]
reqs = [
    {"deleteContentRange": {"range": {"startIndex": 1, "endIndex": end - 1}}},
    {"insertText": {"location": {"index": 1}, "text": txt}},
    {"createParagraphBullets": {"range": {"startIndex": first, "endIndex": last - 1},
                                "bulletPreset": "NUMBERED_UPPERROMAN_UPPERALPHA_DECIMAL"}},
]
json.dump({"requests": reqs, "writeControl": {"requiredRevisionId": rev}}, open("b1.json", "w", encoding="utf-8"), ensure_ascii=False)
print(len(txt), first, last)
