"""Mixed error rate with substitution / deletion / insertion counts."""
from dataclasses import dataclass, field

from .textnorm import tokenize, tokenize_paper


@dataclass
class ErrorCounts:
    sub: int = 0
    dele: int = 0
    ins: int = 0
    ref_len: int = 0
    n_utts: int = 0
    per_utt: list = field(default_factory=list)

    @property
    def errors(self) -> int:
        return self.sub + self.dele + self.ins

    @property
    def mer(self) -> float:
        return self.errors / max(self.ref_len, 1)

    def summary(self) -> dict:
        n = max(self.ref_len, 1)
        return {
            "mer": round(100 * self.mer, 2),
            "sub_rate": round(100 * self.sub / n, 2),
            "del_rate": round(100 * self.dele / n, 2),
            "ins_rate": round(100 * self.ins / n, 2),
            "ref_tokens": self.ref_len,
            "utterances": self.n_utts,
        }


def align_counts(ref: list[str], hyp: list[str]) -> tuple[int, int, int]:
    """Levenshtein alignment; returns (substitutions, deletions, insertions)."""
    n, m = len(ref), len(hyp)
    # dp[i][j] = (cost, sub, del, ins)
    prev = [(j, 0, 0, j) for j in range(m + 1)]
    for i in range(1, n + 1):
        cur = [(i, 0, i, 0)] + [None] * m
        for j in range(1, m + 1):
            if ref[i - 1] == hyp[j - 1]:
                cur[j] = prev[j - 1]
                continue
            s, d, ins = prev[j - 1], prev[j], cur[j - 1]
            cur[j] = min(
                (s[0] + 1, s[1] + 1, s[2], s[3]),
                (d[0] + 1, d[1], d[2] + 1, d[3]),
                (ins[0] + 1, ins[1], ins[2], ins[3] + 1),
            )
        prev = cur
    _, sub, dele, ins = prev[m]
    return sub, dele, ins


def score(refs: list[str], hyps: list[str], script: str = "s", paper: bool = False) -> ErrorCounts:
    """paper=False: clean MER (one script, lowercase, no punctuation). paper=True: raw text, as the paper scored."""
    c = ErrorCounts()
    for r, h in zip(refs, hyps):
        if paper:
            rt, ht = tokenize_paper(r), tokenize_paper(h)
        else:
            rt, ht = tokenize(r, script), tokenize(h, script)
        s, d, i = align_counts(rt, ht)
        c.sub += s
        c.dele += d
        c.ins += i
        c.ref_len += len(rt)
        c.n_utts += 1
        c.per_utt.append({"errors": s + d + i, "ref_tokens": len(rt), "sub": s, "del": d, "ins": i})
    return c
