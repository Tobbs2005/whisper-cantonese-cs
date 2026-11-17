"""Text normalization and tokenization for mixed error rate (MER).

MER tokens: every CJK character is one token, every English word (or number) is one token.
The MCE transcripts mix Traditional and Simplified characters (some speakers' CSVs are
Simplified), so references and hypotheses are both converted to one script before scoring.
"""
import re
import unicodedata

try:
    from opencc import OpenCC  # opencc-python-reimplemented

    _CONVERTERS = {"s": OpenCC("t2s"), "hk": OpenCC("s2hk")}
except Exception:  # pragma: no cover
    _CONVERTERS = {}

_CJK = r"㐀-䶿一-鿿豈-﫿\U00020000-\U0002ffff"
_TOKEN_RE = re.compile(rf"[{_CJK}]|[a-z0-9]+(?:'[a-z0-9]+)*")


def to_script(text: str, script: str = "s") -> str:
    """Convert Chinese characters to one script: 's' (Simplified), 'hk' (Traditional, HK), or 'none'."""
    if script == "none":
        return text
    if script not in _CONVERTERS:
        raise RuntimeError("opencc not installed: pip install opencc-python-reimplemented")
    return _CONVERTERS[script].convert(text)


def normalize(text: str, script: str = "s") -> str:
    """Full-width to half-width, lowercase, one Chinese script, punctuation removed."""
    text = unicodedata.normalize("NFKC", text)
    text = text.strip().strip('"').lower()
    text = to_script(text, script)
    # keep CJK, latin letters, digits, apostrophes inside words; everything else becomes a space
    text = re.sub(rf"[^{_CJK}a-z0-9']+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


_PAPER_RE = re.compile(rf"[{_CJK}]|[A-Za-z0-9]+(?:'[A-Za-z0-9]+)*|[^\s{_CJK}A-Za-z0-9]")


def tokenize(text: str, script: str = "s") -> list[str]:
    """Clean MER tokens: one script, lowercase, no punctuation."""
    return _TOKEN_RE.findall(normalize(text, script))


def tokenize_paper(text: str) -> list[str]:
    """Paper-style MER tokens: text as written. Case-sensitive, mixed scripts kept, and each punctuation
    mark counts as a token. On a 120-clip check this put zero-shot Small at 47.8% (paper: 49.4%),
    versus 38.3% with the clean tokenizer, so the paper most likely scored raw text."""
    return _PAPER_RE.findall(text.strip().strip('"'))
