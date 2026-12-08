"""Same flight-check rules as MRNEWSLETTER. No network, no model call."""

from __future__ import annotations

import re

CLIP_BYTES = 102_400
SUBJECT_LIMIT = 40
WEIGHT = {"high": 15, "medium": 8, "low": 4}
TRIGGERS = [
    ("100% free", "high"),
    ("act now", "high"),
    ("apply now", "medium"),
    ("as seen on", "low"),
    ("bonus", "low"),
    ("buy direct", "medium"),
    ("cancel at any time", "medium"),
    ("cash bonus", "high"),
    ("click here", "medium"),
    ("click below", "medium"),
    ("congratulations", "medium"),
    ("double your income", "high"),
    ("earn extra cash", "high"),
    ("earn $", "high"),
    ("eliminate debt", "high"),
    ("fast cash", "high"),
    ("for only $", "medium"),
    ("free access", "low"),
    ("free gift", "medium"),
    ("free money", "high"),
    ("get paid", "medium"),
    ("great offer", "low"),
    ("guaranteed", "medium"),
    ("increase sales", "low"),
    ("limited time", "medium"),
    ("lowest price", "medium"),
    ("no catch", "medium"),
    ("no cost", "low"),
    ("no fees", "low"),
    ("no hidden costs", "medium"),
    ("no obligation", "medium"),
    ("no purchase necessary", "medium"),
    ("not spam", "high"),
    ("offer expires", "medium"),
    ("once in a lifetime", "medium"),
    ("order now", "high"),
    ("please read", "low"),
    ("risk-free", "medium"),
    ("satisfaction guaranteed", "medium"),
    ("save big money", "high"),
    ("special promotion", "low"),
    ("urgent", "medium"),
    ("winner", "medium"),
    ("you have been selected", "high"),
    ("dear friend", "medium"),
    ("call now", "medium"),
    ("work from home", "medium"),
    ("extra income", "medium"),
    ("viagra", "high"),
    ("weight loss", "medium"),
    ("no credit check", "high"),
    ("unsubscribe", "low"),
]


def _strip_html(raw: str) -> str:
    text = re.sub(r"<style[^>]*>[\s\S]*?</style>", " ", raw, flags=re.I)
    text = re.sub(r"<script[^>]*>[\s\S]*?</script>", " ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = text.replace("&nbsp;", " ")
    return re.sub(r"\s+", " ", text)


def _field(text: str) -> dict:
    return {
        "text": text,
        "length": len(text),
        "isTruncated": len(text) > SUBJECT_LIMIT,
        "visibleText": text[:SUBJECT_LIMIT],
    }


def flight_check(html: str, subject: str = "", preview: str = "") -> dict:
    size = len(html.encode())
    plain = _strip_html(html)
    hits = []
    score = 0
    for phrase, severity in TRIGGERS:
        if re.search(re.escape(phrase), plain, re.I):
            hits.append({"phrase": phrase, "severity": severity})
            score += WEIGHT[severity]
    score = min(100, score)
    clipped = size > CLIP_BYTES
    status = "fail" if clipped or score >= 50 else "pass"
    return {
        "status": status,
        "clipping": {
            "sizeBytes": size,
            "sizeKb": round(size / 1024, 1),
            "limitBytes": CLIP_BYTES,
            "isClipped": clipped,
        },
        "spam": {"spamScore": score, "triggeredWords": hits},
        "truncation": {
            "subject": _field(subject),
            "preview": _field(preview),
            "charLimit": SUBJECT_LIMIT,
        },
    }
