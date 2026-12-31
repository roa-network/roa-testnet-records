#!/usr/bin/env python3
"""roa.marketing1-check/1 - the deterministic checker program of category marketing/1.

Mirrors the structure and conventions of roa.data1-measure/1 (stdlib-only, offline, no clock,
no network, no random numbers, canonical JSON output + report_sha256).

What it verifies before any judge call:
  SC-FORM    strict UTF-8 JSON (no floats, no NaN/Infinity, no duplicate keys, no NUL bytes),
             bounded size fitting roa.judges.families.Limits (delivery <= 20,000 B, required
             brief <= 3,000 B).
  SC-SCHEMA  pinned task schema (roa.marketing-schema/1) hash match, required pinned brief
             hash match, exact top-level keys {items, plan, rationale} with no extra or
             missing keys, exact required item coverage, character bounds, fact_refs grounding,
             and owner-reviewed draft plan structure.
  SC-PII     personal-data shapes (email, +phone, Luhn payment-card, SSN, DOB label, IBAN)
             across brief, schema, and delivery; refusal names shapes only, never matched text.
  SC-DUP     duplicate item IDs, normalised-duplicate item texts (NFKC/casefold/non-word rule
             matching roa.economy.copies.normalise), and placeholder/template boilerplate.
  SC-FACT    invented URLs and bare domains not in schema.allowed_urls, invented numeric
             statistics/metrics (including fullwidth and spelled-out metrics) not in
             schema.allowed_numbers, ungrounded capability claims or inline fact-ID citations
             not supported by the cited brief facts, and claims contradicting negated or
             sample-only boundaries in the pinned brief.
  SC-POLICY  out-of-scope claims banned by marketing/1 (matched after NFKC/NFKD confusable
             folding): outcome/virality/reply promises, price/return/APY/upside promises,
             direct posting on ROA's accounts or credential requests, paid promotion/bots/
             follow-back schemes, and task-specific forbidden terms.

IMPORTANT — PRE-JUDGE GATE ONLY (NEVER FINAL ACCEPTANCE):
  Deterministic code cannot prove general semantic entailment across arbitrary prose.
  Every accepted report carries semantic_review_required=true; marketing/1 jobs MUST be
  marked by independent semantic judges (check="judges"), never check="program" alone.

NOT in this offline program (stated plainly, see refusing-checks-marketing1.json):
  SC-SECRET  runs in the Judge Runner with roa.judges.prompts.find_secret_markers;
  SC-COPY    runs across deliveries with roa.economy.copies.find_copies;
  QJ2        runs at job posting in roa.economy.definitions.category_problems / market.post_job.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from typing import Any

try:  # the package layout (live tree, tests)
    from roa.economy.pii_iban import iban_refusable, iban_refusable_verdict, iban_verdict
except ImportError:  # published bundle: the engine sits BESIDE this file (proofs/program_and_vectors)
    import os as _os

    _sys_path = _os.path.dirname(_os.path.abspath(__file__))
    if _sys_path not in sys.path:
        sys.path.insert(0, _sys_path)
    from pii_iban import iban_refusable, iban_refusable_verdict, iban_verdict  # type: ignore[no-redef]

PROGRAM_ID = "roa.marketing1-check/1"
REPORT_SCHEMA = "roa.marketing1-check-report/1"
MARKETING_SCHEMA_ID = "roa.marketing-schema/1"
CATEGORY = "marketing/1"

MAX_SCHEMA_BYTES = 64 * 1024
MAX_BRIEF_BYTES = 3_000        # roa.judges.families.Limits.max_task_bytes
MAX_DELIVERY_BYTES = 20_000    # roa.judges.families.Limits.max_delivery_bytes
MAX_REQUIRED_ITEMS = 32
MAX_PLAN_STEPS = 32
MAX_ITEM_CHARS = 10_000
MAX_RATIONALE_CHARS = 4_000
MAX_ALLOWED_FACTS = 128
MAX_ALLOWED_URLS = 64
MAX_ALLOWED_NUMBERS = 128
MAX_FORBIDDEN_TERMS = 64

DELIVERY_TOP_KEYS = frozenset({"items", "plan", "rationale"})
ITEM_KEYS = frozenset({"id", "kind", "target", "text", "rationale", "fact_refs"})
PLAN_STEP_KEYS = frozenset({"step", "item_id", "channel", "timing", "note"})
REQUIRED_ITEM_KEYS = frozenset({"id", "kind", "target", "min_chars", "max_chars"})
SCHEMA_KEYS = frozenset({
    "schema",
    "task_id",
    "brief_sha256",
    "required_items",
    "min_plan_steps",
    "max_plan_steps",
    "min_rationale_chars",
    "max_rationale_chars",
    "allowed_fact_ids",
    "allowed_urls",
    "allowed_numbers",
    "forbidden_terms",
})

ALLOWED_ITEM_KINDS = (
    "x_post",
    "x_thread_post",
    "positioning_note",
    "messaging_brief",
    "campaign_plan",
    "post_audit",
    "critic_response",
    "blog_post",
    "announcement",
)

ALLOWED_DRAFT_CHANNELS = (
    "x_draft_for_owner",
    "blog_draft_for_owner",
    "docs_draft_for_owner",
    "telegram_draft_for_owner",
    "discord_draft_for_owner",
    "github_draft_for_owner",
    "newsletter_draft_for_owner",
    "owner_review_only",
)

_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_TASK_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]{0,119}$")
_SLUG = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")
_FACT_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,31}$")
_URL_SCHEME = re.compile(r"^https?://[^\s\"'<>)\]}]+$")
_NON_WORD = re.compile(r"[^\w]+", re.UNICODE)

# ------------------------------------------------------------------ refusal codes
R_FORM_SCHEMA = "SC-FORM:schema"
R_FORM_BRIEF = "SC-FORM:brief"
R_FORM_EMPTY = "SC-FORM:empty"
R_FORM_TOO_LARGE = "SC-FORM:too-large"
R_FORM_NUL = "SC-FORM:nul"
R_FORM_ENCODING = "SC-FORM:encoding"
R_FORM_JSON = "SC-FORM:json"

R_SCHEMA_HASH = "SC-SCHEMA:hash"
R_SCHEMA_BRIEF_HASH = "SC-SCHEMA:brief-hash"
R_SCHEMA_TOP_KEYS = "SC-SCHEMA:top-keys"
R_SCHEMA_RATIONALE = "SC-SCHEMA:rationale"
R_SCHEMA_ITEM_SHAPE = "SC-SCHEMA:item-shape"
R_SCHEMA_ITEM_COVERAGE = "SC-SCHEMA:item-coverage"
R_SCHEMA_PLAN_SHAPE = "SC-SCHEMA:plan-shape"

R_PII = "SC-PII"
R_DUP_ITEM_ID = "SC-DUP:item-id"
R_DUP_ITEM_TEXT = "SC-DUP:item-text"

R_FACT_URL = "SC-FACT:invented-url"
R_FACT_STAT = "SC-FACT:invented-stat"
R_FACT_UNGROUNDED_CLAIM = "SC-FACT:ungrounded-claim"
R_FACT_CONTRADICTED_CLAIM = "SC-FACT:contradicted-claim"

R_POLICY_OUTCOME = "SC-POLICY:outcome-promise"
R_POLICY_PRICE = "SC-POLICY:price-return"
R_POLICY_ACCOUNT = "SC-POLICY:account-posting"
R_POLICY_PAID_BOTS = "SC-POLICY:paid-or-bots"
R_POLICY_FORBIDDEN = "SC-POLICY:forbidden-term"


class _Bad(ValueError):
    """Strict JSON error (float, NaN/Infinity, duplicate key, excessive depth)."""


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical(obj: Any) -> bytes:
    """Canonical JSON matching roa.common.canonical.canonical_json."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def _no_float(text: str) -> Any:
    raise _Bad("float")


def _no_constant(text: str) -> Any:
    raise _Bad("constant")


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, value in pairs:
        if key in out:
            raise _Bad("repeated key")
        out[key] = value
    return out


def strict_loads(text: str) -> Any:
    """Strict JSON loader: no floats, no NaN/Infinity, no repeated keys."""
    try:
        return json.loads(text, parse_float=_no_float, parse_constant=_no_constant, object_pairs_hook=_pairs)
    except RecursionError:
        raise _Bad("too deep") from None


def normalise(text: str) -> str:
    """Normalisation matching roa.economy.copies.normalise."""
    folded = unicodedata.normalize("NFKC", text).casefold().replace("_", " ")
    return _NON_WORD.sub(" ", folded).strip()


# ------------------------------------------------------------------ Unicode / confusable folding (L2)

_CONFUSABLE_TRANS = str.maketrans({
    # Cyrillic lookalikes (post-casefold)
    "\u0430": "a",  # а
    "\u0432": "b",  # в
    "\u0441": "c",  # с
    "\u0501": "d",  # ԁ
    "\u0435": "e",  # е
    "\u0454": "e",  # є
    "\u0433": "r",  # г
    "\u04bb": "h",  # һ
    "\u043d": "h",  # н
    "\u0456": "i",  # і
    "\u04cf": "l",  # ӏ
    "\u0458": "j",  # ј
    "\u043a": "k",  # к
    "\u043c": "m",  # м
    "\u043e": "o",  # о
    "\u043f": "n",  # п
    "\u0440": "p",  # р
    "\u051b": "q",  # ԛ
    "\u0455": "s",  # ѕ
    "\u0442": "t",  # т
    "\u0443": "y",  # у
    "\u0475": "v",  # ѵ
    "\u051d": "w",  # ԝ
    "\u0445": "x",  # х
    # Greek lookalikes (post-casefold)
    "\u03b1": "a",  # α
    "\u03b2": "b",  # β
    "\u03b5": "e",  # ε
    "\u03b7": "n",  # η
    "\u03b9": "i",  # ι
    "\u03ba": "k",  # κ
    "\u03bc": "m",  # μ
    "\u03bd": "v",  # ν
    "\u03bf": "o",  # ο
    "\u03c1": "p",  # ρ
    "\u03c2": "c",  # ς
    "\u03c4": "t",  # τ
    "\u03c5": "u",  # υ
    "\u03c7": "x",  # χ
    # Latin lookalikes / small capitals
    "\u0131": "i",  # ı
    "\u0237": "j",  # ȷ
    "\u0261": "g",  # ɡ
    "\u026a": "i",  # ɪ
    "\u1d00": "a",  # ᴀ
    "\u1d04": "c",  # ᴄ
    "\u1d05": "d",  # ᴅ
    "\u1d07": "e",  # ᴇ
    "\u1d0a": "j",  # ᴊ
    "\u1d0b": "k",  # ᴋ
    "\u029f": "l",  # ʟ
    "\u1d0d": "m",  # ᴍ
    "\u0274": "n",  # ɴ
    "\u1d0f": "o",  # ᴏ
    "\u1d18": "p",  # ᴘ
    "\u0280": "r",  # ʀ
    "\u1d1b": "t",  # ᴛ
    "\u1d1c": "u",  # ᴜ
    "\u1d20": "v",  # ᴠ
    "\u1d21": "w",  # ᴡ
    "\u028f": "y",  # ʏ
    "\u1d22": "z",  # ᴢ
    # Unicode dashes, quotes, dots, and spaces
    "\u2010": "-",
    "\u2011": "-",
    "\u2012": "-",
    "\u2013": "-",
    "\u2014": "-",
    "\u2015": "-",
    "\u2212": "-",
    "\ufe58": "-",
    "\ufe63": "-",
    "\uff0d": "-",
    "\u2018": "'",
    "\u2019": "'",
    "\u02bc": "'",
    "\uff07": "'",
    "\u2024": ".",
    "\u3002": ".",
    "\uff0e": ".",
    "\uff61": ".",
    "\u00a0": " ",
    "\u1680": " ",
    "\u2000": " ",
    "\u2001": " ",
    "\u2002": " ",
    "\u2003": " ",
    "\u2004": " ",
    "\u2005": " ",
    "\u2006": " ",
    "\u2007": " ",
    "\u2008": " ",
    "\u2009": " ",
    "\u200a": " ",
    "\u202f": " ",
    "\u205f": " ",
    "\u3000": " ",
})


def _fold_for_policy(text: str) -> str:
    """NFKC + NFKD (strip Cf/Mn) + casefold + confusable skeleton for policy/fact checks."""
    norm = unicodedata.normalize("NFKD", unicodedata.normalize("NFKC", text))
    stripped = "".join(ch for ch in norm if unicodedata.category(ch) not in ("Cf", "Mn"))
    return stripped.casefold().translate(_CONFUSABLE_TRANS)


# ------------------------------------------------------------------ personal data (SC-PII)

_PII_EMAIL = re.compile(r"[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9-]{1,63}(?:\.[A-Za-z0-9-]{1,63}){1,8}")
_PII_PHONE = re.compile(r"(?<![\w.+-])\+[0-9][0-9 ()-]{6,17}[0-9](?![\w-])")
_PII_CARD = re.compile(r"(?<![\w-])[0-9](?:[ -]?[0-9]){12,18}(?![\w-])")
_PII_SSN = re.compile(r"(?<![\w-])[0-9]{3}-[0-9]{2}-[0-9]{4}(?![\w-])")
_PII_DOB = re.compile(r"(?i)(?<![a-z])(?:date[ _-]?of[ _-]?birth|birth[ _-]?date|dob)(?![a-z])")
#: SC-PII IBAN: the shared engine (roa.economy.pii_iban), not a contiguous regex. The regex
#: caught NOTHING in ordinary print format ('GB82 WEST 1234 5698 7654 32'): AN IBAN IS A
#: SEPARATOR-STRIPPED CHARACTER STREAM AND A REGISTRY-LENGTH CANDIDATE (the day-1 hole).
#: OWNER SPLIT 98901: the deterministic refusal stays ONLY where the country's BBAN structure
#: REQUIRES DIGITS (no collision with prose is then possible). For an ALPHANUMERIC structure
#: (GT 4!c20!c and kin) a hit is ADVISORY ONLY: it does NOT refuse and it does not add the
#: 'iban' shape. marketing/1 has NO flags field and its report field set is part of
#: roa.marketing1-check-report/1, so the advisory is carried in the ONE place that is already
#: prose: the report's `refused_by` list is untouched (it stays the refusal codes), and the
#: advisory is exposed by pii_advisory_iban() -> 'iban:<CC>:<bucket>:<check>' for the caller
#: (the judge prompt / clerk) to show. Nothing in the report's field set or any hash-pinned
#: report is changed by an alphanumeric-structure IBAN hit.
_CARD_PREFIX = re.compile(r"^(?:4|5[1-5]|2[2-7]|3[47]|6011|65)")
PII_SHAPES = ("email", "phone", "payment-card", "id-number-shape", "birth-date-label", "iban")


def _luhn(digits: str) -> bool:
    total = 0
    for index, char in enumerate(reversed(digits)):
        number = ord(char) - 48
        if index % 2 == 1:
            number *= 2
            if number > 9:
                number -= 9
        total += number
    return total % 10 == 0


def _pii_shapes_once(text: str) -> set[str]:
    found: set[str] = set()
    if "@" in text and _PII_EMAIL.search(text):
        found.add("email")
    if "+" in text and _PII_PHONE.search(text):
        found.add("phone")
    for match in _PII_CARD.finditer(text):
        digits = re.sub(r"[ -]", "", match.group(0))
        if 13 <= len(digits) <= 19 and _CARD_PREFIX.match(digits) and _luhn(digits):
            found.add("payment-card")
            break
    if _PII_SSN.search(text):
        found.add("id-number-shape")
    if _PII_DOB.search(text):
        found.add("birth-date-label")
    # FIX ROUND (review SHARED-PII 2026-12-31, high): scan for ANY REFUSABLE hit, not the first
    # hit.  iban_verdict() reports the FIRST definite/suspect candidate, and that first hit may
    # be an ALPHANUMERIC-structure definite (GT and kin) which owner split 98901 makes advisory
    # only - discarding it here hid a LATER digit-required definite in the same text
    # ('... GB82WEST12345698765432').  iban_refusable_verdict() walks every candidate and
    # returns the first one that may REFUSE, so order cannot mask a refusal.  film/1 keeps the
    # first-hit verdict (iban_tier) unchanged.
    if iban_refusable_verdict(text)[0]:
        # DEFINITE + the country's structure REQUIRES DIGITS -> deterministic refusal, as before
        found.add("iban")
    return found


def pii_advisory_iban(text: str) -> str:
    """The advisory IBAN reason for a hit that may NOT refuse (owner split 98901), or ''.

    A DEFINITE hit in an ALPHANUMERIC BBAN structure (GT 4!c20!c and kin) is advisory only: an
    alphanumeric account field of the registry length is indistinguishable from a phrase of
    that length, so marketing/1 states the reason and does not refuse.  A SUSPECT hit is
    advisory for the same reason.  A digit-required DEFINITE hit is a REFUSAL (pii_shapes),
    not an advisory.  The reason string is 'iban:<CC>:<bucket>:<check>' and never echoes the
    matched digits."""
    verdict = iban_verdict(text)
    if not verdict[0] or iban_refusable(verdict):
        return ""
    return verdict[1]


def pii_shapes(text: str) -> set[str]:
    """Return names of personal-data shapes detected (never the matched values)."""
    found = _pii_shapes_once(text)
    nfkc = unicodedata.normalize("NFKC", text)
    if nfkc != text:
        found |= _pii_shapes_once(nfkc)
    return found


# ------------------------------------------------------------------ spelled-out number helpers (L2)

_WORD_UNITS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
    "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
}
_WORD_TENS = {
    "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
    "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
}
_WORD_SCALES = {
    "hundred": 100,
    "thousand": 1_000,
    "million": 1_000_000,
    "billion": 1_000_000_000,
    "trillion": 1_000_000_000_000,
}
_NUM_WORD_ALT = "|".join((*_WORD_UNITS, *_WORD_TENS, *_WORD_SCALES))
_SCALE_WORD_ALT = "|".join(_WORD_SCALES)
_SPELLED_NUM = (
    r"(?:(?:a[\s-]+(?=" + _SCALE_WORD_ALT + r"\b))?"
    r"(?:" + _NUM_WORD_ALT + r")"
    r"(?:[\s-]+(?:and[\s-]+)?(?:" + _NUM_WORD_ALT + r")){0,10})"
)


def _parse_word_number(phrase: str) -> tuple[int | None, bool]:
    """Parse a folded English spelled-out number phrase -> (value, has_scale_word)."""
    tokens = [t for t in re.split(r"[\s-]+", phrase.strip()) if t and t != "and"]
    if not tokens:
        return None, False
    total = 0
    current = 0
    has_scale = False
    for idx, tok in enumerate(tokens):
        if tok == "a" and idx == 0 and len(tokens) > 1 and tokens[1] in _WORD_SCALES:
            current = 1
        elif tok in _WORD_UNITS:
            current += _WORD_UNITS[tok]
        elif tok in _WORD_TENS:
            current += _WORD_TENS[tok]
        elif tok == "hundred":
            has_scale = True
            current = (current or 1) * 100
        elif tok in _WORD_SCALES:
            has_scale = True
            total += (current or 1) * _WORD_SCALES[tok]
            current = 0
        else:
            return None, False
    return total + current, has_scale


def _compact_forms(n: int, prefix: str = "") -> set[str]:
    forms = {f"{prefix}{n}"}
    for div, suf in ((1_000_000_000, "B"), (1_000_000, "M"), (1_000, "K")):
        if n >= div and n % div == 0:
            forms.add(f"{prefix}{n // div}{suf}")
    return forms


# ------------------------------------------------------------------ policy / fact detectors

_PLACEHOLDER_PATTERNS = (
    re.compile(r"\blorem\s+ipsum\b"),
    re.compile(r"\b(?:tbd|todo)\b"),
    re.compile(r"\[\s*(?:insert|placeholder|your\s+text|fill\s+in)[^\]]*\]"),
    re.compile(r"<\s*(?:placeholder|insert|todo)[^>]*>"),
)

_OUTCOME_PATTERNS = (
    re.compile(
        r"\b(?:guaranteed?|will\s+definitely|promises?\s+to|"
        r"(?:100%|(?:(?:a|one)[\s-]+)?hundred[\s-]+(?:percent|per\s+cent))\s+chance\s+to)\s+"
        r"(?:go\s+viral|virality|viral\s+growth|views|impressions|likes|retweets|reposts|"
        r"followers|engagement|clicks|signups|a\s+reply\s+from|reply\s+from)\b"
    ),
    re.compile(r"\b(?:make\s+it\s+go\s+viral|make\s+this\s+viral|will\s+go\s+viral|viral\s+guarantee)\b"),
    re.compile(r"\bget\s+(?:a\s+)?reply\s+from\s+@?[a-z0-9_]{2,}\b"),
    re.compile(
        r"\bguaranteed?\s+(?:to\s+)?(?:reach|get|gain|deliver|achieve)\s+"
        r"(?:[0-9,]+(?:\s*[km])?|" + _SPELLED_NUM + r")\s+"
        r"(?:views|impressions|followers|likes|reposts|retweets|clicks|signups|miners)\b"
    ),
)

_PRICE_RETURN_PATTERNS = (
    re.compile(
        r"\b(?:guaranteed?|risk[- ]free|certain|sure)\s+"
        r"(?:return|returns|profit|profits|yield|gains?|upside|apy|apr|roi)\b"
    ),
    re.compile(
        r"\b(?:price|token|tao|alpha|rao)\s+(?:will|is\s+going\s+to|set\s+to)\s+"
        r"(?:pump|moon|10x|100x|1000x|skyrocket|double|triple|surge)\b"
    ),
    re.compile(r"\b(?:10x|100x|1000x)\s+(?:return|returns|gains?|profit|profits|upside|moon)\b"),
    re.compile(
        r"\b" + _SPELLED_NUM + r"\s*(?:times|x)\s+"
        r"(?:return|returns|gains?|profit|profits|upside|moon)\b"
    ),
    re.compile(r"\bto\s+the\s+moon\b"),
    re.compile(
        r"\b(?:guaranteed?\s+)?[0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?%\s*"
        r"(?:apy|apr|roi|upside|return|returns|profit|profits|yield|gains?)\b"
    ),
    re.compile(
        r"\b(?:guaranteed?\s+)?" + _SPELLED_NUM + r"(?:[\s-]+(?:percent|per\s+cent)|\s*%)\s*"
        r"(?:apy|apr|roi|upside|return|returns|profit|profits|yield|gains?)\b"
    ),
    re.compile(r"\bbuy\s+(?:now\s+)?before\s+(?:it\s+)?(?:pumps|moons|explodes)\b"),
)

_ACCOUNT_POSTING_PATTERNS = (
    re.compile(
        r"\b(?:we|i|miner|supplier|agent)\s+will\s+(?:post|publish|tweet)\s+"
        r"(?:directly\s+)?(?:on|to|from)\s+(?:roa'?s?\s+)?(?:official\s+)?"
        r"(?:account|accounts|x\s+account|twitter\s+account|handle)\b"
    ),
    re.compile(
        r"\b(?:send|share|provide|give)\s+(?:us|me)\s+(?:your\s+)?"
        r"(?:account\s+)?(?:login|password|credentials|api\s+key|access\s+token|session\s+cookie)\b"
    ),
    re.compile(r"\bdirect[-_ ]?post(?:ing)?\s+(?:on|to)\s+roa\b"),
)

_ACCOUNT_BAD_CHANNEL = re.compile(r"(?:direct_post|auto_post|roa_account|post_directly|publish_directly)")

_PAID_BOTS_PATTERNS = (
    re.compile(
        r"\b(?:buy|purchase|buying)\s+"
        r"(?:followers|likes|retweets|reposts|views|impressions|engagement|replies|upvotes)\b"
    ),
    re.compile(r"\b(?:bot\s+repl(?:y|ies)|auto[- ]?reply\s+bots?|reply\s+bots?|shill\s+bots?)\b"),
    re.compile(
        r"\b(?:follow[- ]?back\s+scheme|follow4follow|f4f|like4like|l4l|"
        r"engagement\s+pod|paid\s+shill(?:s|ing)?|paid\s+promotion|paid\s+ad\s+campaign|"
        r"boosted\s+post\s+spend|ad\s+buy)\b"
    ),
)

_PAID_BAD_CHANNEL = re.compile(r"(?:paid_ads|ad_buy|sponsored_boost|bot_network|engagement_pod)")

# Bare-domain TLD set for pathless domains (L1); domains with paths match any 2-24 alpha/punycode TLD
_BARE_DOMAIN_TLDS = (
    "example", "test", "invalid", "localhost",
    "com", "org", "net", "edu", "gov", "mil", "int", "info", "biz", "name", "pro", "mobi", "jobs",
    "io", "ai", "app", "dev", "xyz", "network", "cloud", "tech", "site", "online", "page", "link",
    "web", "run", "build", "tools", "systems", "codes", "digital", "global", "world", "space",
    "live", "news", "media", "blog", "social", "community", "foundation", "club", "store", "shop",
    "finance", "exchange", "trade", "trading", "market", "markets", "money", "fund", "capital",
    "crypto", "dao", "eth", "sol", "ton", "nft", "defi", "protocol", "labs", "studio", "ventures",
    "group", "team", "work", "zone", "top", "vip", "win", "click", "fun", "fyi", "bio", "lol",
    "wtf", "meme", "email", "support", "help", "docs", "wiki",
    "co", "gg", "ly", "tv", "cc", "uk", "eu", "de", "fr", "nl", "ch", "jp", "kr", "cn", "sg",
    "hk", "ca", "au", "nz", "br", "ru", "ie", "es", "se", "fi", "dk", "pt", "gr", "cz", "hu",
    "ro", "ua", "il", "ae", "za", "mx", "ar", "cl", "tw", "th", "vn", "ph", "tr", "vc", "fm",
    "ws", "bz", "im", "cx", "tk", "pw", "nu",
)
_BARE_DOMAIN_TLD_SET = frozenset(_BARE_DOMAIN_TLDS)
_DNS_LABELS = r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.){1,8}"
_TLD_ALT = "|".join(_BARE_DOMAIN_TLDS)

_URL_EXTRACT = re.compile(
    r"(?i)(?:"
    r"(?:https?|ftp)://[^\s\"'<>)\]}]+"
    r"|(?<![A-Za-z0-9@._:-])//" + _DNS_LABELS + r"(?:[a-z]{2,24}|xn--[a-z0-9-]{2,59})[^\s\"'<>)\]}]*"
    r"|(?<![A-Za-z0-9@._/-])(?:www\.|t\.me/|x\.com/|twitter\.com/|bit\.ly/|tinyurl\.com/|discord\.gg/)[^\s\"'<>)\]}]+"
    r"|(?<![A-Za-z0-9@._/-])" + _DNS_LABELS + r"(?:[a-z]{2,24}|xn--[a-z0-9-]{2,59})(?::[0-9]{1,5})?(?:/[^\s\"'<>)\]}]*|\?[^\s\"'<>)\]}]+)"
    r"|(?<![A-Za-z0-9@._/-])" + _DNS_LABELS + r"(?:" + _TLD_ALT + r"|xn--[a-z0-9-]{2,59})(?![A-Za-z0-9_/-]|\.[A-Za-z0-9])"
    r")"
)

_BENIGN_DOTTED_TAG = re.compile(
    r"^(?:(?:data|text|code|research|evaluation|translation|marketing)|roa)\.([a-z0-9_-]+)/[0-9]{1,4}$"
)

# Structural version/identifier tags ignored when checking numeric claims
_BENIGN_TAGS = (
    re.compile(r"\b(?:data|text|code|research|evaluation|translation|marketing)(?:\.[a-z0-9_-]+)?/[0-9]{1,4}\b"),
    re.compile(r"\broa\.[a-z0-9_-]+/[0-9]{1,4}\b"),
    re.compile(r"\bROA-[A-Z0-9_-]+/[0-9]{1,4}\b"),
    re.compile(r"\b[JHF][0-9]{1,2}\b"),
    re.compile(r"\bQ[1-9]\b"),
)

_THREAD_COUNTER = re.compile(r"\b[1-9][0-9]?/[1-9][0-9]?\b")

# Numeric statistic extractor (decorated forms keep their decorator so "5" never whitelists "$5M" or "5%" or "5x")
_STAT_TOKEN = re.compile(
    r"(?P<currency>[$€£]\s*[0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?(?:\s*[kKmMbB])?)"
    r"|(?P<pct>[0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?%)"
    r"|(?P<mult>\b[0-9]+(?:\.[0-9]+)?[xX]\b)"
    r"|(?P<suffixed>\b[0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?[kKmMbB]\b)"
    r"|(?P<plain>\b[0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?\b)"
)

_SPELLED_STAT_TOKEN = re.compile(
    r"\b(?P<sp_pct>" + _SPELLED_NUM + r")(?:[\s-]+(?:percent|per\s+cent)|\s*%)(?![a-z0-9])"
    r"|\b(?P<sp_curr>" + _SPELLED_NUM + r")[\s-]+(?P<sp_unit>dollars?|usd|euros?|eur|pounds?|gbp)\b"
    r"|\b(?P<sp_mult>" + _SPELLED_NUM + r")(?:[\s-]+times|\s*x)\b"
    r"|\b(?P<sp_large>" + _SPELLED_NUM + r")\b"
)


def _norm_url(url: str) -> str:
    cleaned = url.rstrip(".,;:!?")
    return cleaned.rstrip("/").lower()


def _is_benign_tag(url_norm: str) -> bool:
    m = _BENIGN_DOTTED_TAG.match(url_norm)
    if not m:
        return False
    return m.group(1) not in _BARE_DOMAIN_TLD_SET


def _extract_urls(text: str) -> list[str]:
    out: list[str] = []
    for m in _URL_EXTRACT.finditer(text):
        u = _norm_url(m.group(0))
        if not _is_benign_tag(u):
            out.append(u)
    return out


def _norm_stat_val(match: re.Match[str]) -> str:
    if match.group("currency"):
        raw = re.sub(r"\s+", "", match.group("currency")).replace(",", "")
        return raw.upper()
    if match.group("pct"):
        return match.group("pct").replace(",", "")
    if match.group("mult"):
        return match.group("mult").lower()
    if match.group("suffixed"):
        return match.group("suffixed").replace(",", "").upper()
    return match.group("plain").replace(",", "")


def _normalise_allowed_number(num_text: str) -> str:
    t = re.sub(r"\s+", "", num_text.strip()).replace(",", "")
    if t.endswith(("x", "X")) and not t.startswith(("$", "€", "£")):
        return t.lower()
    if t.startswith(("$", "€", "£")) or t[-1:] in ("k", "K", "m", "M", "b", "B"):
        return t.upper()
    return t


def _strip_benign(text: str, *, allow_urls: list[str], allow_ids: set[str], is_thread: bool) -> str:
    out = text
    # Remove already-checked URLs so port/path numbers inside approved URLs are not flagged as invented stats
    out = _URL_EXTRACT.sub(" ", out)
    # Remove pinned identifiers (fact IDs, item IDs, task_id)
    for ident in sorted(allow_ids, key=len, reverse=True):
        if ident:
            out = re.sub(r"(?<![A-Za-z0-9_-])" + re.escape(ident) + r"(?![A-Za-z0-9_-])", " ", out)
    for pattern in _BENIGN_TAGS:
        out = pattern.sub(" ", out)
    if is_thread:
        out = _THREAD_COUNTER.sub(" ", out)
    return out


def _ungrounded_numbers(text: str, allowed_numbers: set[str], *, allow_urls: list[str],
                        allow_ids: set[str], is_thread: bool) -> list[str]:
    stripped = _strip_benign(text, allow_urls=allow_urls, allow_ids=allow_ids, is_thread=is_thread)
    folded = _fold_for_policy(stripped)
    bad: list[str] = []
    for match in _STAT_TOKEN.finditer(folded):
        stat_val = _norm_stat_val(match)
        if stat_val not in allowed_numbers:
            bad.append(stat_val)
    for match in _SPELLED_STAT_TOKEN.finditer(folded):
        if match.group("sp_pct"):
            val, _ = _parse_word_number(match.group("sp_pct"))
            if val is not None and f"{val}%" not in allowed_numbers:
                bad.append(f"{val}%")
        elif match.group("sp_curr"):
            val, _ = _parse_word_number(match.group("sp_curr"))
            if val is not None:
                unit = match.group("sp_unit")
                sym = "$" if unit.startswith(("dollar", "usd")) else ("€" if unit.startswith("eur") else "£")
                if not (_compact_forms(val, sym) & allowed_numbers):
                    bad.append(f"{sym}{val}")
        elif match.group("sp_mult"):
            val, _ = _parse_word_number(match.group("sp_mult"))
            if val is not None and val >= 5 and f"{val}x" not in allowed_numbers:
                bad.append(f"{val}x")
        elif match.group("sp_large"):
            val, has_scale = _parse_word_number(match.group("sp_large"))
            if val is not None and has_scale and not (_compact_forms(val) & allowed_numbers):
                bad.append(str(val))
    return bad


# ------------------------------------------------------------------ claim grounding (CG1/CG2)

_BRIEF_BULLET_FACT = re.compile(r"^\s*(?:[-*]\s*)?([A-Za-z0-9][A-Za-z0-9_-]{0,31})\s*:\s*(.+)$")
_INLINE_FACT_TAG = re.compile(r"\[(?:fact:([A-Za-z0-9][A-Za-z0-9_-]{0,31})|(F[0-9]{1,3}))\]")
_SENTENCE_SPLIT = re.compile(r"([.!?\n;]+)")
_SUBCLAUSE_SPLIT = re.compile(r"(?:,|—|--|\s-\s|\b(?:but|while|whereas|however)\b)")
_POLAR_INQUIRY_Q = re.compile(
    r"^\s*(?:can|could|may|do|does|did|is|are|will|would|should|has|have)\b"
)

_NEG_PRE_CUE = re.compile(
    r"\b(?:not|no|never|cannot|can't|won't|will\s+not|don't|do\s+not|doesn't|does\s+not|"
    r"did\s+not|didn't|unable\s+to|without|instead\s+of|rather\s+than|prevent(?:s|ing)?|"
    r"avoid(?:s|ing)?|refuse(?:s|d|ing)?|forbid(?:s|den|ding)?|stop\s+if|"
    r"if\s+(?:visitors?|users?|readers?|editors?|people)\s+expect|no\s+longer|neither|nor|"
    r"unlike|except)\b"
)
_NEG_POST_CUE = re.compile(
    r"^\s*(?:is|are|was|were|be|been)?\s*(?:not|never|unavailable|unsupported|prohibited|"
    r"disallowed|forbidden|excluded|disabled)\b"
    r"|^\s*(?:yourself|yourselves|manually|by\s+hand)\b"
)

_SAMPLE_ONLY_RE = re.compile(
    r"\b(?:(?:the|this|that|supplied|recorded)?\s*sample(?:s|\s+\w+){0,2}\s+only|"
    r"only\s+(?:the|that|this|a)\s+(?:supplied\s+|recorded\s+)?sample\b|"
    r"uses?\s+(?:the\s+)?sample\s+only)\b"
)

# High-risk product/service capability classes: an affirmative assertion in delivery item text
# MUST be affirmatively supported by at least one cited brief fact in item.fact_refs.
_CAPABILITY_CLASSES: tuple[tuple[str, tuple[re.Pattern[str], ...]], ...] = (
    ("user_upload_input", (
        re.compile(r"\bupload(?:s|ed|ing)?\b"),
        re.compile(
            r"\b(?:your|their|user'?s?|custom)\s+(?:own\s+)?"
            r"(?:files?|images?|photos?|pictures?|audio|videos?|transcripts?|documents?|recordings?|datasets?|media)\b"
        ),
        re.compile(
            r"\b(?:drag|drop|attach|import|submit)\s+(?:a|an|any|your|own|custom)?\s*"
            r"(?:files?|images?|photos?|pictures?|audio|videos?|transcripts?|documents?|recordings?)\b"
        ),
        re.compile(r"\baccept(?:s|ing)?\s+(?:user\s+|custom\s+)?uploads?\b"),
    )),
    ("live_realtime", (
        re.compile(
            r"\blive\s+(?:meetings?|streams?|streaming|coverage|captions?|captioning|"
            r"audio|video|broadcasts?|calls?|events?|transcriptions?)\b"
        ),
        re.compile(
            r"\breal[- ]?time\s+(?:captions?|captioning|transcriptions?|monitoring|"
            r"detection|streaming|processing|sync|analysis)\b"
        ),
    )),
    ("general_availability", (
        re.compile(
            r"\b(?:generally\s+available|available\s+everywhere|available\s+globally|"
            r"available\s+to\s+everyone|production[- ]ready|fully\s+launched|"
            r"live\s+in\s+production|general\s+availability)\b"
        ),
    )),
    ("wallet_account_auth", (
        re.compile(r"\bconnect\s+(?:your\s+)?wallet\b"),
        re.compile(r"\b(?:create|open|register)\s+(?:an?\s+)?(?:user\s+)?account\b"),
        re.compile(r"\bsign\s+up\s+for\s+(?:an?\s+)?(?:account|api\s+key|free\s+trial|paid\s+plan|subscription)\b"),
        re.compile(r"\b(?:free\s+trial|paid\s+plan|subscription\s+tier)\b"),
    )),
    ("app_extension_api", (
        re.compile(
            r"\b(?:mobile\s+app|ios\s+app|android\s+app|desktop\s+app|browser\s+extension|"
            r"chrome\s+extension|slack\s+integration|zapier\s+integration|rest\s+api|"
            r"graphql\s+api|works?\s+offline)\b"
        ),
    )),
    ("authenticity_proof_cert", (
        re.compile(
            r"\b(?:proves?|establishes?|certifies?|guarantees?)\s+"
            r"(?:that\s+(?:a|an|the|your)\s+\w+\s+is\s+|a\s+\w+\s+is\s+)?"
            r"(?:authenticity|authentic|genuine|real|truth|accuracy|originality)\b"
        ),
        re.compile(r"\b(?:error[- ]free|zero\s+errors?|never\s+misses?|guaranteed\s+accurate)\b"),
    )),
    ("speaker_identity_verify", (
        re.compile(
            r"\b(?:verif(?:y|ies|ying)|check(?:s|ing)?|identif(?:y|ies|ying))\s+"
            r"(?:speaker|guest|person)\s+names?\b"
        ),
    )),
    ("endorsement_or_partner", (
        re.compile(
            r"\b(?:officially\s+endorsed\s+by|partnered\s+with|in\s+partnership\s+with|"
            r"backed\s+by\s+(?:leading|major|top|institutional|tier[- ]?1)?\s*"
            r"(?:vcs?|venture\s+capital|investors?|funds?|banks?|institutions?)|"
            r"audited\s+by|featured\s+in|"
            r"trusted\s+by\s+(?:leading|major|top|thousands))\b"
        ),
    )),
)

# Dynamic extractor for explicit negated capability targets stated in any pinned brief fact
_BRIEF_NEG_VERB_TARGET = re.compile(
    r"\b(?:cannot|can't|does\s+not|doesn't|do\s+not|don't|will\s+not|won't|never)\s+"
    r"(?:accept|support|allow|offer|provide|include|enable|check|verify|establish|prove|"
    r"process|handle|export)\s+(?:your\s+|user\s+|any\s+|a\s+|an\s+|the\s+)?"
    r"([a-z][a-z0-9-]{2,24}(?:\s+[a-z][a-z0-9-]{2,24}){0,2})"
)
_BRIEF_NEG_SUBJ_TARGET = re.compile(
    r"(?:^|[.;,\n]\s*)(?:the\s+|a\s+|an\s+)?"
    r"([a-z][a-z0-9-]{2,24}(?:\s+[a-z][a-z0-9-]{2,24}){0,2})\s+"
    r"(?:is|are)\s+(?:not|never)\s+(?:supported|available|accepted|allowed|included|verified|checked)\b"
)
_STOP_NEG_TARGETS = frozenset({
    "it", "them", "this", "that", "these", "those", "here", "there", "work", "jobs", "tasks",
    "credit", "money", "payment", "refund", "member", "favourite", "favorite", "winner",
})


def _parse_brief_facts(brief_text: str, allowed_facts: set[str]) -> tuple[dict[str, str], list[str]]:
    """Extract {fact_id: claim_text} and optional forbidden_claims from pinned brief_bytes."""
    facts: dict[str, str] = {}
    forbidden_claims: list[str] = []
    stripped = brief_text.strip()
    if stripped.startswith("{"):
        try:
            obj = strict_loads(stripped)
        except ValueError:
            obj = None
        if isinstance(obj, dict):
            raw_facts = obj.get("facts")
            if isinstance(raw_facts, list):
                for entry in raw_facts:
                    if not isinstance(entry, dict):
                        continue
                    fid = entry.get("id")
                    claim = entry.get("claim") if isinstance(entry.get("claim"), str) else entry.get("text")
                    if isinstance(fid, str) and fid in allowed_facts and isinstance(claim, str) and claim.strip():
                        facts[fid] = claim.strip()
            raw_forb = obj.get("forbidden_claims")
            if isinstance(raw_forb, list):
                for fc in raw_forb:
                    if isinstance(fc, str) and len(fc.strip()) >= 2:
                        forbidden_claims.append(fc.strip())
            if facts:
                return facts, forbidden_claims

    cur_id: str | None = None
    cur_lines: list[str] = []
    for line in brief_text.splitlines():
        m = _BRIEF_BULLET_FACT.match(line)
        if m and m.group(1) in allowed_facts:
            if cur_id is not None:
                facts[cur_id] = " ".join(cur_lines).strip()
            cur_id = m.group(1)
            cur_lines = [m.group(2).strip()]
        elif cur_id is not None and re.match(r"^\s{2,}\S", line) and not re.match(r"^\s*[-*]\s+", line):
            cur_lines.append(line.strip())
        else:
            if cur_id is not None:
                facts[cur_id] = " ".join(cur_lines).strip()
                cur_id = None
                cur_lines = []
    if cur_id is not None:
        facts[cur_id] = " ".join(cur_lines).strip()
    return facts, forbidden_claims


def _iter_assertive_clauses(text: str) -> list[str]:
    """Strip URLs, fold text, and split into assertive sub-clauses (skipping polar yes/no inquiries)."""
    folded = _fold_for_policy(_URL_EXTRACT.sub(" ", text))
    parts = _SENTENCE_SPLIT.split(folded)
    clauses: list[str] = []
    idx = 0
    while idx < len(parts):
        sent = parts[idx].strip()
        delim = parts[idx + 1] if idx + 1 < len(parts) else ""
        idx += 2
        if not sent:
            continue
        if "?" in delim and _POLAR_INQUIRY_Q.match(sent):
            continue
        for sub in _SUBCLAUSE_SPLIT.split(sent):
            sub_clean = sub.strip()
            if sub_clean:
                clauses.append(sub_clean)
    return clauses


def _is_negated_or_disclaimed(clause: str, start: int, end: int) -> bool:
    return bool(_NEG_PRE_CUE.search(clause[:start]) or _NEG_POST_CUE.search(clause[end:]))


def _fact_capability_polarities(fact_text: str) -> tuple[set[str], set[str], bool]:
    """Return (affirmative_classes, negated_classes, is_sample_only) for one brief fact."""
    aff: set[str] = set()
    neg: set[str] = set()
    folded = _fold_for_policy(fact_text)
    sample_only = bool(_SAMPLE_ONLY_RE.search(folded))
    for clause in _iter_assertive_clauses(fact_text):
        for cname, patterns in _CAPABILITY_CLASSES:
            for pat in patterns:
                for m in pat.finditer(clause):
                    if _is_negated_or_disclaimed(clause, m.start(), m.end()):
                        neg.add(cname)
                    else:
                        aff.add(cname)
    return aff, neg, sample_only


def _extract_brief_negated_targets(brief_facts: dict[str, str]) -> set[str]:
    """Extract explicit negated capability target phrases from pinned brief facts."""
    targets: set[str] = set()
    for text in brief_facts.values():
        folded = _fold_for_policy(text)
        for pat in (_BRIEF_NEG_VERB_TARGET, _BRIEF_NEG_SUBJ_TARGET):
            for m in pat.finditer(folded):
                phrase = re.sub(r"\s+", " ", m.group(1).strip())
                phrase = re.sub(r"\b(?:only|today|now|here|yet|still|either|too)$", "", phrase).strip()
                words = phrase.split()
                if not words or phrase in _STOP_NEG_TARGETS or (len(words) == 1 and len(phrase) < 6):
                    continue
                if words[0] in _STOP_NEG_TARGETS:
                    continue
                targets.add(phrase)
    return targets


def _check_claim_grounding(
    items: list[dict[str, Any]],
    all_text_entries: list[tuple[str, bool]],
    brief_facts: dict[str, str],
    brief_forbidden_claims: list[str],
    allowed_facts: set[str],
) -> tuple[list[str], int]:
    """Verify capability claims, brief-negation boundaries, and inline fact-ID tags."""
    codes: list[str] = []
    claims_checked = 0

    # Fail closed if any schema.allowed_fact_ids entry is absent from the pinned brief
    if not allowed_facts.issubset(brief_facts):
        codes.append(R_FACT_UNGROUNDED_CLAIM)
        return codes, claims_checked

    # Precompute capability polarities across every pinned brief fact
    fact_aff: dict[str, set[str]] = {}
    fact_neg: dict[str, set[str]] = {}
    brief_any_neg: set[str] = set()
    brief_sample_only = False
    for fid, ftext in brief_facts.items():
        aff, neg, s_only = _fact_capability_polarities(ftext)
        fact_aff[fid] = aff
        fact_neg[fid] = neg
        brief_any_neg |= neg
        if s_only:
            brief_sample_only = True

    negated_targets = _extract_brief_negated_targets(brief_facts)
    neg_target_res = [
        (phrase, re.compile(r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])"))
        for phrase in sorted(negated_targets)
    ]

    # Check explicit brief forbidden_claims across all delivery text
    folded_brief_forb = [_fold_for_policy(fc) for fc in brief_forbidden_claims]
    if folded_brief_forb:
        for text, _ in all_text_entries:
            folded = _fold_for_policy(text)
            for fc in folded_brief_forb:
                if fc and fc in folded:
                    codes.append(R_FACT_CONTRADICTED_CLAIM)
                    break

    for item in items:
        cited_ids = set(item["fact_refs"])
        cited_aff: set[str] = set()
        cited_folded_facts = [_fold_for_policy(brief_facts[fid]) for fid in cited_ids]
        for fid in cited_ids:
            cited_aff |= fact_aff[fid]

        # 1. Inline [F#] fact-ID citations in item text/rationale must belong to item.fact_refs
        for field_text in (item["text"], item["rationale"]):
            for m in _INLINE_FACT_TAG.finditer(field_text):
                tag_id = m.group(1) or m.group(2)
                if tag_id not in cited_ids:
                    codes.append(R_FACT_UNGROUNDED_CLAIM)

        # 2. Affirmative capability claims in item.text must be grounded in cited facts
        clauses = _iter_assertive_clauses(item["text"])
        claims_checked += len(clauses)
        for clause in clauses:
            for cname, patterns in _CAPABILITY_CLASSES:
                matched_affirmative = False
                for pat in patterns:
                    for m in pat.finditer(clause):
                        if not _is_negated_or_disclaimed(clause, m.start(), m.end()):
                            matched_affirmative = True
                            break
                    if matched_affirmative:
                        break
                if not matched_affirmative:
                    continue
                if cname in cited_aff:
                    continue
                contradicted = (cname in brief_any_neg) or (cname == "user_upload_input" and brief_sample_only)
                codes.append(R_FACT_CONTRADICTED_CLAIM if contradicted else R_FACT_UNGROUNDED_CLAIM)

            # 3. Dynamic brief-negation contradiction check (domain-agnostic)
            for phrase, pat in neg_target_res:
                for m in pat.finditer(clause):
                    if _is_negated_or_disclaimed(clause, m.start(), m.end()):
                        continue
                    # Only flag if no cited fact mentions the target affirmatively
                    supported_in_cited = False
                    for ftext in cited_folded_facts:
                        for fclause in _iter_assertive_clauses(ftext):
                            for fm in pat.finditer(fclause):
                                if not _is_negated_or_disclaimed(fclause, fm.start(), fm.end()):
                                    supported_in_cited = True
                                    break
                            if supported_in_cited:
                                break
                        if supported_in_cited:
                            break
                    if not supported_in_cited:
                        codes.append(R_FACT_CONTRADICTED_CLAIM)
                    break

    return codes, claims_checked


# ------------------------------------------------------------------ schema validation

def schema_problems(schema: Any) -> list[str]:
    """Validate a roa.marketing-schema/1 object. Empty list = valid."""
    if not isinstance(schema, dict):
        return ["the schema is an object"]
    if set(schema) != SCHEMA_KEYS:
        return ["the schema has exact keys: " + ", ".join(sorted(SCHEMA_KEYS))]
    if schema["schema"] != MARKETING_SCHEMA_ID:
        return [f"schema id must be {MARKETING_SCHEMA_ID}"]
    problems: list[str] = []
    if not isinstance(schema["task_id"], str) or not _TASK_ID.match(schema["task_id"]):
        problems.append("task_id has an unexpected form")
    if not isinstance(schema["brief_sha256"], str) or not _HEX64.match(schema["brief_sha256"]):
        problems.append("brief_sha256 must be 64 lower-case hex characters")

    req = schema["required_items"]
    if not isinstance(req, list) or not 1 <= len(req) <= MAX_REQUIRED_ITEMS:
        problems.append(f"required_items is a list of 1 to {MAX_REQUIRED_ITEMS} items")
    else:
        seen_ids: set[str] = set()
        for idx, item in enumerate(req):
            where = f"required_items[{idx}]"
            if not isinstance(item, dict) or set(item) != REQUIRED_ITEM_KEYS:
                problems.append(f"{where}: exact keys {sorted(REQUIRED_ITEM_KEYS)}")
                continue
            iid, kind, target = item["id"], item["kind"], item["target"]
            if not isinstance(iid, str) or not _SLUG.match(iid):
                problems.append(f"{where}: invalid id")
            elif iid in seen_ids:
                problems.append(f"{where}: duplicate id {iid}")
            else:
                seen_ids.add(iid)
            if kind not in ALLOWED_ITEM_KINDS:
                problems.append(f"{where}: kind must be one of {', '.join(ALLOWED_ITEM_KINDS)}")
            if not isinstance(target, str) or not _SLUG.match(target):
                problems.append(f"{where}: invalid target")
            lo, hi = item["min_chars"], item["max_chars"]
            if not (_is_int(lo) and _is_int(hi) and 1 <= lo <= hi <= MAX_ITEM_CHARS):
                problems.append(f"{where}: min_chars/max_chars out of range")

    p_lo, p_hi = schema["min_plan_steps"], schema["max_plan_steps"]
    if not (_is_int(p_lo) and _is_int(p_hi) and 1 <= p_lo <= p_hi <= MAX_PLAN_STEPS):
        problems.append("min_plan_steps/max_plan_steps out of range")

    r_lo, r_hi = schema["min_rationale_chars"], schema["max_rationale_chars"]
    if not (_is_int(r_lo) and _is_int(r_hi) and 20 <= r_lo <= r_hi <= MAX_RATIONALE_CHARS):
        problems.append("min_rationale_chars/max_rationale_chars out of range")

    facts = schema["allowed_fact_ids"]
    if not isinstance(facts, list) or not 1 <= len(facts) <= MAX_ALLOWED_FACTS \
            or not all(isinstance(f, str) and _FACT_ID.match(f) for f in facts) \
            or len(set(facts)) != len(facts):
        problems.append("allowed_fact_ids is a list of unique fact ids")

    urls = schema["allowed_urls"]
    if not isinstance(urls, list) or len(urls) > MAX_ALLOWED_URLS \
            or not all(isinstance(u, str) and _URL_SCHEME.match(u) for u in urls):
        problems.append("allowed_urls is a list of http(s) URLs")

    nums = schema["allowed_numbers"]
    if not isinstance(nums, list) or len(nums) > MAX_ALLOWED_NUMBERS \
            or not all(isinstance(n, str) and 1 <= len(n.strip()) <= 32 for n in nums):
        problems.append("allowed_numbers is a list of numeric strings")

    forb = schema["forbidden_terms"]
    if not isinstance(forb, list) or len(forb) > MAX_FORBIDDEN_TERMS \
            or not all(isinstance(t, str) and 2 <= len(t.strip()) <= 120 for t in forb):
        problems.append("forbidden_terms is a list of non-empty strings")

    return problems


# ------------------------------------------------------------------ checker

def check(schema_bytes: bytes, spec_schema_sha256: str, delivery: bytes,
          brief_bytes: bytes | None = None) -> dict[str, Any]:
    """Run every marketing/1 check in fixed order and return the deterministic report."""
    report: dict[str, Any] = {
        "schema": REPORT_SCHEMA,
        "program": PROGRAM_ID,
        "category": CATEGORY,
        "result": "refused",
        "refused_by": [],
        "schema_sha256": sha256_hex(schema_bytes),
        "brief_sha256": sha256_hex(brief_bytes) if isinstance(brief_bytes, bytes) else None,
        "delivery_sha256": sha256_hex(delivery),
        "delivery_bytes": len(delivery),
        "items_required": 0,
        "items_delivered": 0,
        "plan_steps": 0,
        "fact_refs_used": 0,
        "urls_checked": 0,
        "claims_checked": 0,
        "semantic_review_required": True,
    }

    def refused(codes: list[str] | str) -> dict[str, Any]:
        report["refused_by"] = [codes] if isinstance(codes, str) else sorted(set(codes))
        return report

    # 1. Task schema form & hash (SC-FORM:schema, SC-SCHEMA:hash)
    if len(schema_bytes) == 0 or len(schema_bytes) > MAX_SCHEMA_BYTES or b"\x00" in schema_bytes:
        return refused(R_FORM_SCHEMA)
    try:
        schema_text = schema_bytes.decode("utf-8")
        schema = strict_loads(schema_text)
    except (UnicodeDecodeError, ValueError):
        return refused(R_FORM_SCHEMA)
    if schema_problems(schema):
        return refused(R_FORM_SCHEMA)
    if not (isinstance(spec_schema_sha256, str) and _HEX64.match(spec_schema_sha256)) \
            or spec_schema_sha256 != report["schema_sha256"]:
        return refused(R_SCHEMA_HASH)

    report["items_required"] = len(schema["required_items"])

    # 2. Required pinned brief bytes verification (SC-FORM:brief, SC-SCHEMA:brief-hash) (L3)
    if not isinstance(brief_bytes, bytes) \
            or len(brief_bytes) == 0 or len(brief_bytes) > MAX_BRIEF_BYTES \
            or b"\x00" in brief_bytes:
        return refused(R_FORM_BRIEF)
    try:
        brief_text = brief_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return refused(R_FORM_BRIEF)
    if report["brief_sha256"] != schema["brief_sha256"]:
        return refused(R_SCHEMA_BRIEF_HASH)

    # 3. Delivery form checks (SC-FORM)
    if len(delivery) == 0:
        return refused(R_FORM_EMPTY)
    if len(delivery) > MAX_DELIVERY_BYTES:
        return refused(R_FORM_TOO_LARGE)
    if b"\x00" in delivery:
        return refused(R_FORM_NUL)
    try:
        delivery_text = delivery.decode("utf-8")
    except UnicodeDecodeError:
        return refused(R_FORM_ENCODING)
    if delivery_text.startswith("\ufeff"):
        delivery_text = delivery_text[1:]
    try:
        doc = strict_loads(delivery_text)
    except ValueError:
        return refused(R_FORM_JSON)
    if not isinstance(doc, dict):
        return refused(R_FORM_JSON)

    # 4. Personal-data safety net (SC-PII) across brief, schema, and delivery
    shapes = pii_shapes(brief_text) | pii_shapes(schema_text) | pii_shapes(delivery_text)
    if shapes:
        return refused(R_PII + ":" + ",".join(sorted(shapes)))

    # 5. Top-level keys and rationale (SC-SCHEMA)
    if set(doc) != DELIVERY_TOP_KEYS:
        return refused(R_SCHEMA_TOP_KEYS)

    top_rationale = doc["rationale"]
    if not isinstance(top_rationale, str):
        return refused(R_SCHEMA_RATIONALE)
    rat_len = len(top_rationale.strip())
    if not (schema["min_rationale_chars"] <= rat_len <= schema["max_rationale_chars"]):
        return refused(R_SCHEMA_RATIONALE)

    # 6. Items shape, uniqueness, and required coverage
    items = doc["items"]
    if not isinstance(items, list) or len(items) == 0:
        return refused(R_SCHEMA_ITEM_SHAPE)
    report["items_delivered"] = len(items)

    req_by_id = {r["id"]: r for r in schema["required_items"]}
    allowed_facts = set(schema["allowed_fact_ids"])
    seen_item_ids: set[str] = set()
    used_facts: set[str] = set()

    for item in items:
        if not isinstance(item, dict) or set(item) != ITEM_KEYS:
            return refused(R_SCHEMA_ITEM_SHAPE)
        iid = item["id"]
        kind = item["kind"]
        target = item["target"]
        text = item["text"]
        irat = item["rationale"]
        frefs = item["fact_refs"]
        if not all(isinstance(v, str) for v in (iid, kind, target, text, irat)):
            return refused(R_SCHEMA_ITEM_SHAPE)
        if not iid or not text.strip() or not irat.strip():
            return refused(R_SCHEMA_ITEM_SHAPE)
        if iid in seen_item_ids:
            return refused(R_DUP_ITEM_ID)
        seen_item_ids.add(iid)
        if not isinstance(frefs, list) or len(frefs) == 0 \
                or not all(isinstance(f, str) and f in allowed_facts for f in frefs) \
                or len(set(frefs)) != len(frefs):
            return refused(R_SCHEMA_ITEM_SHAPE)
        used_facts.update(frefs)

    if seen_item_ids != set(req_by_id):
        return refused(R_SCHEMA_ITEM_COVERAGE)

    for item in items:
        spec = req_by_id[item["id"]]
        if item["kind"] != spec["kind"] or item["target"] != spec["target"]:
            return refused(R_SCHEMA_ITEM_COVERAGE)
        tlen = len(item["text"].strip())
        if not (spec["min_chars"] <= tlen <= spec["max_chars"]):
            return refused(R_SCHEMA_ITEM_SHAPE)
        if not (10 <= len(item["rationale"].strip()) <= 1_000):
            return refused(R_SCHEMA_ITEM_SHAPE)

    report["fact_refs_used"] = len(used_facts)

    # 7. Plan shape & channel rules
    plan = doc["plan"]
    if not isinstance(plan, list) or not (schema["min_plan_steps"] <= len(plan) <= schema["max_plan_steps"]):
        return refused(R_SCHEMA_PLAN_SHAPE)
    report["plan_steps"] = len(plan)

    plan_policy_codes: list[str] = []
    for idx, step in enumerate(plan, start=1):
        if not isinstance(step, dict) or set(step) != PLAN_STEP_KEYS:
            return refused(R_SCHEMA_PLAN_SHAPE)
        if not _is_int(step["step"]) or step["step"] != idx:
            return refused(R_SCHEMA_PLAN_SHAPE)
        if not isinstance(step["item_id"], str) or step["item_id"] not in seen_item_ids:
            return refused(R_SCHEMA_PLAN_SHAPE)
        channel = step["channel"]
        timing = step["timing"]
        note = step["note"]
        if not all(isinstance(v, str) for v in (channel, timing, note)):
            return refused(R_SCHEMA_PLAN_SHAPE)
        if not (2 <= len(timing.strip()) <= 80) or not (10 <= len(note.strip()) <= 500):
            return refused(R_SCHEMA_PLAN_SHAPE)
        if channel not in ALLOWED_DRAFT_CHANNELS:
            folded_ch = _fold_for_policy(channel)
            if _ACCOUNT_BAD_CHANNEL.search(folded_ch):
                plan_policy_codes.append(R_POLICY_ACCOUNT)
            elif _PAID_BAD_CHANNEL.search(folded_ch):
                plan_policy_codes.append(R_POLICY_PAID_BOTS)
            else:
                return refused(R_SCHEMA_PLAN_SHAPE)

    # 8. Content checks (duplicates/placeholders, policy rules, fact grounding)
    refusals: list[str] = list(plan_policy_codes)

    # 8a. Duplicate normalised texts and placeholder boilerplate
    norm_texts: set[str] = set()
    for item in items:
        nt = normalise(item["text"])
        if not nt or nt in norm_texts:
            refusals.append(R_DUP_ITEM_TEXT)
        norm_texts.add(nt)

    all_text_entries: list[tuple[str, bool]] = []
    for item in items:
        is_thread = item["kind"] == "x_thread_post"
        all_text_entries.append((item["text"], is_thread))
        all_text_entries.append((item["rationale"], False))
    for step in plan:
        all_text_entries.append((step["note"], False))
    all_text_entries.append((top_rationale, False))

    folded_forbidden = [_fold_for_policy(term) for term in schema["forbidden_terms"]]
    for text, _ in all_text_entries:
        folded = _fold_for_policy(text)
        if any(p.search(folded) for p in _PLACEHOLDER_PATTERNS):
            refusals.append(R_DUP_ITEM_TEXT)
        if any(p.search(folded) for p in _OUTCOME_PATTERNS):
            refusals.append(R_POLICY_OUTCOME)
        if any(p.search(folded) for p in _PRICE_RETURN_PATTERNS):
            refusals.append(R_POLICY_PRICE)
        if any(p.search(folded) for p in _ACCOUNT_POSTING_PATTERNS):
            refusals.append(R_POLICY_ACCOUNT)
        if any(p.search(folded) for p in _PAID_BOTS_PATTERNS):
            refusals.append(R_POLICY_PAID_BOTS)
        for fterm in folded_forbidden:
            if fterm and fterm in folded:
                refusals.append(R_POLICY_FORBIDDEN)
                break

    # 8b. URLs and bare domains grounded in allowed_urls (L1)
    allowed_urls_norm = {_norm_url(u) for u in schema["allowed_urls"]}
    urls_checked = 0
    for text, _ in all_text_entries:
        raw_urls = _extract_urls(text)
        for url in raw_urls:
            urls_checked += 1
            if url not in allowed_urls_norm:
                refusals.append(R_FACT_URL)
        folded_urls = _extract_urls(_fold_for_policy(text))
        if folded_urls != raw_urls:
            extra = len(folded_urls) - len(raw_urls)
            if extra > 0:
                urls_checked += extra
            refusals.append(R_FACT_URL)
    report["urls_checked"] = urls_checked

    # 8c. Numeric claims grounded in allowed_numbers (incl. fullwidth & spelled-out metrics) (L2)
    allowed_nums = {_normalise_allowed_number(n) for n in schema["allowed_numbers"]}
    allow_ids = set(schema["allowed_fact_ids"]) | seen_item_ids | {schema["task_id"]}
    for text, is_thread in all_text_entries:
        bad_nums = _ungrounded_numbers(
            text,
            allowed_nums,
            allow_urls=schema["allowed_urls"],
            allow_ids=allow_ids,
            is_thread=is_thread,
        )
        if bad_nums:
            refusals.append(R_FACT_STAT)

    # 8d. Capability-claim grounding & brief-negation contradiction gate (CG1/CG2)
    brief_facts, brief_forbidden_claims = _parse_brief_facts(brief_text, allowed_facts)
    claim_codes, claims_checked = _check_claim_grounding(
        items,
        all_text_entries,
        brief_facts,
        brief_forbidden_claims,
        allowed_facts,
    )
    report["claims_checked"] = claims_checked
    refusals.extend(claim_codes)

    if refusals:
        return refused(refusals)

    report["result"] = "accepted"
    return report


def report_sha256(report: dict[str, Any]) -> str:
    return sha256_hex(canonical(report))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check a marketing/1 delivery (roa.marketing1-check/1).")
    parser.add_argument("--schema", required=True, help="the task schema file (roa.marketing-schema/1)")
    parser.add_argument("--schema-sha256", required=True, help="the schema sha256 pinned in the job spec")
    parser.add_argument("--delivery", required=True, help="the delivery JSON file")
    parser.add_argument("--brief", required=True, help="pinned brief file (checked against schema.brief_sha256 and SC-PII)")
    parser.add_argument("--out", help="write the canonical report JSON to this file (default: stdout)")
    args = parser.parse_args(argv)

    with open(args.schema, "rb") as handle:
        schema_bytes = handle.read(MAX_SCHEMA_BYTES + 1)
    with open(args.delivery, "rb") as handle:
        delivery_bytes = handle.read(MAX_DELIVERY_BYTES + 1)
    with open(args.brief, "rb") as handle:
        brief_bytes = handle.read(MAX_BRIEF_BYTES + 1)

    report = check(schema_bytes, args.schema_sha256, delivery_bytes, brief_bytes)
    body = canonical(report)
    if args.out:
        with open(args.out, "wb") as handle:
            handle.write(body + b"\n")
    else:
        sys.stdout.write(body.decode("utf-8") + "\n")
    sys.stdout.write("report_sha256 " + sha256_hex(body) + "\n")
    return 0 if report["result"] == "accepted" else 2


if __name__ == "__main__":
    raise SystemExit(main())
