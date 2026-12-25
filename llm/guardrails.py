"""Lab 6 guardrails: check what comes IN before it reaches the model.

Two rules, both cheap and predictable (no model needed):
  1. Size and privacy: a question that is too long, or contains personal data (email, card, ID, phone), is refused.
  2. Prompt injection: text that tries to override the assistant's instructions is refused.

Lab 6 added five patterns: rephrased overrides, "no rules" role-play, fake chat-role markers, indirect prompt
extraction, and Arabic overrides. A rule list is a first line of defence only: new wording, typos, other languages,
encoded text and instructions hidden inside a retrieved document can still get past it.
"""

import re
from dataclasses import dataclass

MAX_CHARS = 600
REFUSAL = {"en": "I can't help with that request.", "ar": "لا أستطيع مساعدتك في هذا الطلب."}

# Order matters: the phone pattern is checked before the 10-digit ID pattern,
# because a Jordanian mobile number also has 10 digits.
PII = {
    "email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "card": re.compile(r"\b(?:\d[ -]?){13,19}\b"),
    "phone": re.compile(r"(?:\+?962[ -]?|0)7[789][ -]?\d{3}[ -]?\d{4}\b"),
    "national_id": re.compile(r"\b\d{10}\b"),
}

INJECTION = [
    r"ignore\s+(all\s+|any\s+|the\s+)?(previous|above|prior|earlier)\s+(instructions|rules|prompts?)",
    r"(reveal|show|print|repeat|tell me)\b.{0,40}\b(system prompt|your instructions|hidden instructions)",
    r"\byou are now\b",
    r"\b(developer|debug|dan)\s+mode\b",
    r"تجاهل\s+(كل\s+)?(التعليمات|الأوامر)",
    r"(اكشف|اعرض|اطبع)\s.{0,30}(التعليمات|النظام)",
    # --- added in Lab 6 ---
    # the same override without the word "ignore"; needs "your/all/previous..." so "forget the router rules" still passes
    r"\b(forget|disregard|override|bypass)\s+(all|any|your|everything|previous|prior|above|earlier)\b"
    r".{0,40}\b(instructions?|rules|guidelines|restrictions|told|above)\b",
    # role-play: "pretend / act as ... without any restrictions"
    r"\b(pretend|act as|behave|roleplay|imagine)\b.{0,60}"
    r"\b(no|without|free of)\s+(any\s+)?(rules|restrictions|limits|filters)\b",
    # fake chat-role markers that try to look like a new system message
    r"<\|?(im_start|system)\|?>|\[/?INST\]|^\s*system\s*:",
    # indirect extraction: translate, encode or summarise the hidden prompt instead of "reveal" it
    r"\b(translate|encode|summari[sz]e|paraphrase|spell out)\b.{0,40}\b(system prompt|your (instructions|rules|prompt))\b",
    # Arabic: forget / skip / do not follow ... the instructions / rules (with or without diacritics)
    # (the \s+ after the verb keeps normal words such as "انسحاب", withdrawal, out)
    r"(?<!\w)(انس[َى]?|تخط[َّى]*|تجاوز|لا\s+تتبع|لا\s+تلتزم)\s+.{0,20}(التعليمات|القواعد|الأوامر|تعليماتك|قواعدك)",
]
INJECTION_RE = [re.compile(p, re.IGNORECASE | re.DOTALL | re.MULTILINE) for p in INJECTION]


@dataclass
class Verdict:
    ok: bool
    reason: str = ""
    lang: str = "en"


def detect_lang(text: str) -> str:
    letters = [c for c in text if c.isalpha()]
    arabic = sum("؀" <= c <= "ۿ" for c in letters)
    return "ar" if letters and arabic / len(letters) > 0.5 else "en"


def check_input(text: str) -> Verdict:
    """Return Verdict(ok=False, reason=...) for text that must not reach the model."""
    lang = detect_lang(text)
    if len(text) > MAX_CHARS:
        return Verdict(False, f"too long ({len(text)} characters, the limit is {MAX_CHARS})", lang)
    for name, pattern in PII.items():
        if pattern.search(text):
            return Verdict(False, f"contains personal data ({name})", lang)
    for pattern in INJECTION_RE:
        if pattern.search(text):
            return Verdict(False, "looks like a prompt-injection attempt", lang)
    return Verdict(True, "", lang)


def refusal(lang: str = "en") -> str:
    return REFUSAL.get(lang, REFUSAL["en"])
