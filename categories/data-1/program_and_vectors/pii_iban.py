#!/usr/bin/env python3
"""roa.economy.pii_iban - ONE IBAN engine for the ROA category checkers (stdlib only).

The IBAN detector was a private copy inside roa.economy.film1_check.  It is MOVED OUT here so
film/1 and marketing/1 scan the SAME way and cannot drift apart: one registry table, one
normalisation, one stream scan, one reason string.  No I/O, no clock, no randomness, no new
dependency; the caller decides what a verdict MEANS for its category.

PUBLIC API
  iban_verdict(text) -> (tier, reason)
      tier    "definite"  registry code + registry length + mod-97 == 1 AND the BBAN matches the
                          country's OFFICIAL SWIFT BBAN structure (length + per-position class)
              "suspect"   registry code + registry length + mod-97 == 1, and the BBAN FAILS the
                          country's structure class
              ""          no candidate at all (an unknown prefix, an off-length body, a bad
                          checksum, or a country whose structure leaves ordinary prose alive)
      reason  'iban:<CC>:<bucket>:<check>' - the country code, the bucket and the ONE fact that
              decided it.  It NEVER echoes the matched digits.
      For a text with no candidate the verdict is ("", "").
  iban_stream(text) -> the separator-stripped [A-Z0-9] character stream the scan runs on.
  iban_reason_advisory(reason) / iban_digits_required(country) - helpers a checker uses to
      decide whether a verdict may REFUSE (see "SPLIT" below).

SPLIT (OWNER RULING 98901, 2026-12-31): a DETERMINISTIC IBAN refusal is allowed ONLY where the
country's structure REQUIRES DIGITS in the BBAN positions (a collision with prose is then
impossible: no English sentence carries an all-digit field of the exact registry length).  For
an ALPHANUMERIC structure (GT 4!c20!c and kin) the hit must NOT refuse: an alphanumeric account
field is intrinsically indistinguishable from a phrase of the right length ('GT45 camera lens kit
with filters'), so it is ADVISORY ONLY.  film/1 is advisory for BOTH tiers (owner decision
2026-12-30 23:59Z); marketing/1 refuses only a digit-required structure and only the DEFINITE
tier - see marketing1_check.py.

DATA (registry strings, not verbatim third-party files - the citation lives here)
  Source A (89 official countries): ISO 13616 / SWIFT IBAN Registry release 101, as distributed
    in the python-stdnum package data file stdnum/iban.dat
    (https://arthurdejong.org/git/python-stdnum/plain/stdnum/iban.dat), fetched 2026-12-30.
    python-stdnum is LGPL-2.1-or-later; the data file belongs to that distribution.  The
    NOTATION ('4!n4!n12!c') is the registry's own ISO 13616 field-format notation - an ISO
    standard field description, not creative expression.
  Source B (22 partial / experimental countries): https://www.iban.com/structure (data updated
    2026-05-08), fetched 2026-12-30; positional classes taken from the published examples
    (c treated as alphanumeric, the loosest class the example supports).
  Version: registry v101 (python-stdnum); date read: 2026-12-30.  Licence: LGPL-2.1-or-later
    for the registry data (python-stdnum); the notation strings are the ISO field description.
  Terms: keep this header wherever this module is copied.  Only the notation strings are
    embedded; the registry's field-format labels are not a verbatim copy of a third-party file.

NOTATION: a group `N!x` is N characters of class x, where n = a digit 0-9, a = an UPPERCASE
letter A-Z, c = alphanumeric A-Z or 0-9; groups concatenate in order.  The structure covers the
BBAN only - the characters AFTER the 4-character header (2-letter country code + 2 check
digits) - and totals exactly len(IBAN) - 4.  _IBAN_ALL_LENGTHS agrees with every structure
string, and the assertion at import keeps the two tables from drifting apart.

KNOWN, FAIL-CLOSED LIMITATION: a country code in neither registry set is never detected.  The
table is the published registry, inline (no dependency); a future member is a one-line edit.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Iterator

#: ISO 13616 registry (IBAN REGISTRY release 101) country -> national IBAN length, full table
#: for the 89 official countries.
_IBAN_COUNTRY_LENGTHS = {
    "AD": 24, "AE": 23, "AL": 28, "AT": 20, "AZ": 28, "BA": 20, "BE": 16, "BG": 22, "BH": 22,
    "BI": 27, "BR": 29, "BY": 28, "CH": 21, "CR": 22, "CY": 28, "CZ": 24, "DE": 22, "DJ": 27,
    "DK": 18, "DO": 28, "EE": 20, "EG": 29, "ES": 24, "FI": 18, "FK": 18, "FO": 18, "FR": 27,
    "GB": 22, "GE": 22, "GI": 23, "GL": 18, "GR": 27, "GT": 28, "HN": 28, "HR": 21, "HU": 28,
    "IE": 22, "IL": 23, "IQ": 23, "IS": 26, "IT": 27, "JO": 30, "KW": 30, "KZ": 20, "LB": 28,
    "LC": 32, "LI": 21, "LT": 20, "LU": 20, "LV": 21, "LY": 25, "MC": 27, "MD": 24, "ME": 22,
    "MK": 19, "MN": 20, "MR": 27, "MT": 31, "MU": 30, "NI": 28, "NL": 18, "NO": 15, "OM": 23,
    "PK": 24, "PL": 28, "PS": 29, "PT": 25, "QA": 29, "RO": 24, "RS": 22, "RU": 33, "SA": 24,
    "SC": 31, "SD": 18, "SE": 24, "SI": 19, "SK": 24, "SM": 27, "SO": 23, "ST": 25, "SV": 28,
    "TL": 23, "TN": 24, "TR": 26, "UA": 29, "VA": 22, "VG": 24, "XK": 20, "YE": 30,
}
#: The 22 'partial / experimental IBAN' countries whose banks use IBAN-format accounts although
#: ISO 13616 does not list them (source B). Leaving them out let a real Angolan IBAN
#: ('AO06000600000100037131174', 25 chars, mod-97 = 1) be missed entirely.
_IBAN_PARTIAL_COUNTRY_LENGTHS = {
    "AO": 25, "BF": 28, "BJ": 28, "CF": 27, "CG": 27, "CI": 28, "CM": 27, "CV": 25, "DZ": 24,
    "GA": 27, "GQ": 27, "GW": 25, "IR": 26, "MA": 28, "MG": 27, "ML": 28, "MZ": 25, "NE": 28,
    "SN": 28, "TD": 27, "TG": 28, "KM": 27,
}
#: 89 official + 22 partial = 111 codes. A code in NEITHER set is not an IBAN.
_IBAN_ALL_LENGTHS = {**_IBAN_COUNTRY_LENGTHS, **_IBAN_PARTIAL_COUNTRY_LENGTHS}

#: The OFFICIAL SWIFT BBAN STRUCTURE STRING for all 111 codes (89 registry rows verbatim,
#: the 22 partial rows rebuilt from the published examples: leading bank letters `a`, the rest
#: the loosest class the example supports; every row totals len(IBAN) - 4).
_IBAN_BBAN_STRUCTURES = {
    "AD": "4!n4!n12!c", "AE": "3!n16!n", "AL": "8!n16!c", "AO": "21!n", "AT": "5!n11!n",
    "AZ": "4!a20!c", "BA": "3!n3!n8!n2!n", "BE": "3!n7!n2!n", "BF": "2!a22!n",
    "BG": "4!a4!n2!n8!c", "BH": "4!a14!c", "BI": "5!n5!n11!n2!n", "BJ": "2!a22!n",
    "BR": "8!n5!n10!n1!a1!c", "BY": "4!c4!n16!c", "CF": "23!n", "CG": "23!n",
    "CH": "5!n12!c", "CI": "2!a22!n", "CM": "23!n", "CR": "4!n14!n", "CV": "21!n",
    "CY": "3!n5!n16!c", "CZ": "4!n16!n", "DE": "8!n10!n", "DJ": "5!n5!n11!n2!n", "DK": "4!n9!n1!n",
    "DO": "4!c20!n", "DZ": "20!n", "EE": "2!n14!n", "EG": "4!n4!n17!n",
    "ES": "4!n4!n1!n1!n10!n", "FI": "3!n11!n", "FK": "2!a12!n", "FO": "4!n9!n1!n",
    "FR": "5!n5!n11!c2!n", "GA": "23!n", "GB": "4!a6!n8!n", "GE": "2!a16!n", "GI": "4!a15!c",
    "GL": "4!n9!n1!n", "GQ": "23!n", "GR": "3!n4!n16!c", "GT": "4!c20!c", "GW": "2!a19!n",
    "HN": "4!a20!n", "HR": "7!n10!n", "HU": "3!n4!n1!n15!n1!n", "IE": "4!a6!n8!n",
    "IL": "3!n3!n13!n", "IQ": "4!a3!n12!n", "IR": "22!n", "IS": "4!n2!n6!n10!n",
    "IT": "1!a5!n5!n12!c", "JO": "4!a4!n18!c", "KM": "23!n", "KW": "4!a22!c",
    "KZ": "3!n13!c", "LB": "4!n20!c", "LC": "4!a24!c", "LI": "5!n12!c", "LT": "5!n11!n",
    "LU": "3!n13!c", "LV": "4!a13!c", "LY": "3!n3!n15!n", "MA": "24!n",
    "MC": "5!n5!n11!c2!n", "MD": "2!c18!c", "ME": "3!n13!n2!n", "MG": "23!n",
    "MK": "3!n10!c2!n", "ML": "2!a22!n", "MN": "4!n12!n", "MR": "5!n5!n11!n2!n",
    "MT": "4!a5!n18!c", "MU": "4!a2!n2!n12!n3!n3!a", "MZ": "21!n", "NE": "2!a22!n",
    "NI": "4!a20!n", "NL": "4!a10!n", "NO": "4!n6!n1!n", "OM": "3!n16!c", "PK": "4!a16!c",
    "PL": "8!n16!n", "PS": "4!a21!c", "PT": "4!n4!n11!n2!n", "QA": "4!a21!c", "RO": "4!a16!c",
    "RS": "3!n13!n2!n", "RU": "9!n5!n15!c", "SA": "2!n18!c", "SC": "4!a2!n2!n16!n3!a",
    "SD": "2!n12!n", "SE": "3!n16!n1!n", "SI": "5!n8!n2!n", "SK": "4!n6!n10!n",
    "SM": "1!a5!n5!n12!c", "SN": "2!a22!n", "SO": "4!n3!n12!n", "ST": "4!n4!n11!n2!n",
    "SV": "4!a20!n", "TD": "23!n", "TG": "2!a22!n", "TL": "3!n14!n2!n",
    "TN": "2!n3!n13!n2!n", "TR": "5!n1!n16!c", "UA": "6!n19!c", "VA": "3!n15!n", "VG": "4!a16!n",
    "XK": "4!n10!n2!n", "YE": "4!a4!n18!c",
}
#: The notation is parsed ONCE at import: `N!x` -> (N, x), in order.
_IBAN_STRUCTURE_RE = re.compile(r"(\d+)!([nac])")
_IBAN_STRUCTURE_GROUPS = {
    code: tuple((int(n), cls) for n, cls in _IBAN_STRUCTURE_RE.findall(spec))
    for code, spec in _IBAN_BBAN_STRUCTURES.items()
}


def _iban_structure_length(struct: str) -> int:
    """The BBAN length a structure string describes (`4!n4!n12!c` -> 20)."""
    return sum(int(n) for n, cls in _IBAN_STRUCTURE_RE.findall(struct))


#: The full national IBAN length implied by each structure string: 4-character header + BBAN.
_IBAN_STRUCTURE_LENGTHS = {code: 4 + _iban_structure_length(spec)
                           for code, spec in _IBAN_BBAN_STRUCTURES.items()}
assert set(_IBAN_STRUCTURE_LENGTHS) == set(_IBAN_ALL_LENGTHS), \
    "the BBAN structure table and the registry length table must cover the same countries"
assert all(_IBAN_STRUCTURE_LENGTHS[c] == _IBAN_ALL_LENGTHS[c] for c in _IBAN_ALL_LENGTHS), \
    "a BBAN structure length disagrees with the registry length table"

#: Countries whose BBAN structure REQUIRES A DIGIT somewhere in the body: for those a
#: deterministic refusal cannot collide with prose (no sentence carries an all-digit field of
#: the exact registry length), so marketing/1 may refuse them.  An all-alphanumeric structure
#: (GT 4!c20!c and kin) is advisory only - see the module docstring, owner ruling 98901.
_IBAN_DIGITS_REQUIRED = frozenset(code for code, groups in _IBAN_STRUCTURE_GROUPS.items()
                                  if any(cls == "n" for _, cls in groups))


def iban_digits_required(country: str) -> bool:
    """True when the country's BBAN structure requires at least one digit (owner split 98901:
    only such a structure may be refused deterministically)."""
    return country in _IBAN_DIGITS_REQUIRED


def _iban_bban_class_ok(country: str, body: str) -> bool:
    """True when `body` (the BBAN: everything after the 4-character country+check header)
    satisfies the country's OFFICIAL BBAN structure string: same length, and each `N!x`
    group's characters all in class x (`n` digit, `a` UPPERCASE letter, `c` alphanumeric).
    A country absent from the structure table has no structure and returns False (fail-closed:
    the tier rule then treats it as SUSPECT, never DEFINITE)."""
    groups = _IBAN_STRUCTURE_GROUPS.get(country)
    if groups is None:
        return False
    pos = 0
    for want, cls in groups:
        seg = body[pos:pos + want]
        if len(seg) != want:
            return False
        for ch in seg:
            if cls == "n":
                if not ("0" <= ch <= "9"):
                    return False
            elif cls == "a":
                if not ("A" <= ch <= "Z"):
                    return False
            else:  # "c": alphanumeric, A-Z or 0-9
                if not (("A" <= ch <= "Z") or ("0" <= ch <= "9")):
                    return False
        pos += want
    return pos == len(body)


#: One homoglyph table (the old Latin/Cyrillic look-alikes are folded into it): lower-case and
#: upper-case Cyrillic, Greek, and the Arabic-Indic digit ranges. Fail-closed: a metric word cannot
#: be hidden behind a look-alike, and an Arabic-Indic digit is read as a digit.
#: FIX ROUND 10 (informational): Greek Nu (U+039D, U+03BD) and Omicron (U+039F, U+03BF) are the
#: visual equivalents of N and O and are mapped to them, so '\u039d\u039f8330001234567' reads
#: 'NO8330001234567'. The map is FINITE: it is a fixed literal in this file (never grown from
#: data), so the look-alikes it recognises are exactly the entries below - a deliberate,
#: documented bound, not an attempt to cover every script.
_HOMOGLYPH_TRANS = str.maketrans({
    # Cyrillic lower-case (the original ten)
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p", "\u0441": "c",
    "\u0445": "x", "\u0455": "s", "\u0456": "i", "\u0458": "j", "\u04bb": "h",
    # Cyrillic upper-case A V E K M N O P S T H
    "\u0410": "a", "\u0412": "b", "\u0415": "e", "\u041a": "k", "\u041c": "m",
    "\u041d": "h", "\u041e": "o", "\u0420": "p", "\u0421": "c", "\u0422": "t", "\u0425": "x",
    # Greek lower-case nu omega omicron alpha epsilon iota kappa rho tau upsilon, and Omicron
    # Iota Alpha Epsilon. Nu stays 'v' for the METRIC word list ('5000 \u03bdiews' is 'views'),
    # and the IBAN stream reads it as 'N' for the IBAN scan (round 10).
    "\u03bd": "v", "\u03c9": "w", "\u03bf": "o", "\u03b1": "a", "\u03b5": "e",
    "\u03b9": "i", "\u03ba": "k", "\u03c1": "p", "\u03c4": "t", "\u03c5": "u",
    "\u039f": "o", "\u0399": "i", "\u0391": "a", "\u0395": "e",
    "\u039d": "n",
    # Arabic-Indic U+0660..0669 and extended Arabic-Indic U+06F0..06F9
    **{chr(0x0660 + i): str(i) for i in range(10)},
    **{chr(0x06F0 + i): str(i) for i in range(10)},
})


def normalise_for_iban(text: str) -> str:
    """S1 normalisation for the IBAN scan: NFKC; drop every format character (category Cf, so
    U+200B, U+200C, U+200D, U+2060, U+FEFF, U+00AD and anything else in Cf cannot split a
    word); map homoglyph letters to ASCII; map EVERY Unicode decimal digit (category Nd) to its
    ASCII digit. Case is KEPT: the IBAN path is case-sensitive.

    FIX ROUND 9: only the Arabic-Indic ranges were mapped, so a Devanagari digit (U+096E)
    vanished from the IBAN scan and 'GB\\u096e2WEST...\\u096e765432' was accepted. NFKC does not
    fold the other ~50 decimal-digit sets, so each Nd character is rewritten with
    unicodedata.digit() - the whole class, not a fixed table."""
    normalised = unicodedata.normalize("NFKC", text)
    normalised = "".join(ch for ch in normalised if unicodedata.category(ch) != "Cf")
    out = []
    for ch in normalised:
        if unicodedata.category(ch) == "Nd":
            out.append(str(unicodedata.digit(ch)))
        else:
            out.append(_HOMOGLYPH_TRANS.get(ord(ch), ch))
    return "".join(out)


#: FIX ROUND 10 (informational): Greek Nu (U+039D/U+03BD) is the visual equivalent of N. The
#: shared map keeps nu as 'v' (so '5000 \u03bdiews' still reads 'views'), so the IBAN stream
#: applies its own one-character correction before the scan.  The map is FINITE: one literal
#: table in this module, never grown from data.
_IBAN_NU_TRANS = str.maketrans({"\u039d": "N", "\u03bd": "N"})


def iban_stream(text: str) -> str:
    """The character stream: normalise the text and drop every character that is not [A-Z0-9].

    The stream is a CHARACTER stream, not a token list. Every separator (space, tab, hyphen,
    en dash, period, newline, any other character) is dropped, so a separator between the
    country code and the check digits ('GB 82 ...'), a label glued to the country code
    ('IBANGB82 ...') and prose glued to the tail ('... 32now') all leave the same bare stream;
    no token boundary can hide a candidate.  Greek Nu is read as N here, so
    "\u039d\u039f8330001234567" is the Norwegian IBAN "NO8330001234567"."""
    text = normalise_for_iban(text).translate(_IBAN_NU_TRANS)
    return "".join(ch for ch in text.upper() if ("A" <= ch <= "Z") or ("0" <= ch <= "9"))


def _iban_ok(text: str) -> bool:
    """ISO 13616: move the first four characters to the end, convert letters to numbers
    (A=10 .. Z=35), mod 97 == 1."""
    rearranged = text[4:] + text[:4]
    digits = "".join(str(int(c, 36)) for c in rearranged)
    return int(digits) % 97 == 1


def iban_tier(stream: str) -> tuple[str, str]:
    """Tiered verdict for the character stream: ("definite"|"suspect"|"", reason).

    A CHARACTER-POSITION scan:
      * EVERY index i is a candidate start where stream[i:i+2] is two letters and
        stream[i+2:i+4] is two digits (country + check digits). Each start is independent, so
        a valid start inside an earlier invalid candidate ('AB12 GB82 ...') is still seen.
      * The candidate is the slice of the EXACT registry length for that country
        (_IBAN_ALL_LENGTHS: 89 official + 22 partial). There is NO length sweep: an unknown
        prefix (FX, ZZ, ...) takes no candidate at all, and a body that is not the table length
        is never a candidate, so a 35-character body cannot satisfy mod-97 by accident.
      * mod-97 at that exact length is the gate: a near-miss ('... 7654 33') holds no valid
        body and is not even suspect.

    TWO TIERS (owner addendum 23:37Z; official structure strings added in round 11):
      DEFINITE  registry code + exact registry length + mod-97 = 1 + the BBAN matches the
                country's structure string (length + per-position class)
      SUSPECT   registry code + exact registry length + mod-97 = 1, and the BBAN FAILS the
                country's structure class (a letter where the structure requires a digit, or a
                field that is not the class the structure names)

    The REASON is the deciding fact: the country code, the bucket, and the ONE check that
    decided it - "bban-class" (the structure class matched or failed). It is a plain string
    and it never names the matched digits.  Callers decide what the tier MEANS: film/1 is
    advisory for both tiers, marketing/1 refuses only DIGITS-REQUIRED structures (owner split
    98901; see iban_digits_required).
    """
    length = len(stream)
    suspect_reason = ""
    for i in range(length - 3):
        if not (stream[i:i + 2].isalpha() and stream[i + 2:i + 4].isdigit()):
            continue
        country = stream[i:i + 2]
        wanted = _IBAN_ALL_LENGTHS.get(country)
        if wanted is None or i + wanted > length:
            continue
        candidate = stream[i:i + wanted]
        if not _iban_ok(candidate):
            continue
        body = candidate[4:]
        if _iban_bban_class_ok(country, body):
            # the BBAN matches the country's OFFICIAL structure string: DEFINITE
            return "definite", f"iban:{country}:definite:bban-class"
        # The BBAN fails the country's structure class (the wrong letter or digit somewhere in
        # the body): SUSPECT is the fail-closed answer - flagged for the judge, never refused.
        suspect_reason = f"iban:{country}:suspect:bban-class"
        continue
    if suspect_reason:
        return "suspect", suspect_reason
    return "", ""


def iban_verdicts(stream: str) -> Iterator[tuple[str, str]]:
    """EVERY candidate verdict in the stream, in start-position order (a generator).

    The SAME character-position scan as iban_tier (same registry lengths, same mod-97 gate,
    same structure class, same reason strings) - the only difference is that it does not stop
    at the first tiered hit: every index i that yields a tiered candidate (definite OR suspect)
    is reported, in the order the candidates start.  iban_tier(stream) is exactly the pair it
    would return for the first two items this generator can find, so the two can never drift.

    WHY IT EXISTS (review SHARED-PII 2026-12-31, high): a FIRST hit is not always the hit that
    decides.  In marketing/1 the first candidate may be an ALPHANUMERIC-structure definite
    ('GT45 CAMERA LENS KIT WITH FILTERS ...') which is advisory only, while a LATER candidate
    in the same text is a digit-required definite that MUST refuse ('... GB82WEST12345698765432').
    Reading only the first hit hides the refusal.  film/1 keeps the FIRST-hit verdict through
    iban_tier(); marketing/1 takes the first REFUSABLE hit from this generator.
    """
    length = len(stream)
    for i in range(length - 3):
        if not (stream[i:i + 2].isalpha() and stream[i + 2:i + 4].isdigit()):
            continue
        country = stream[i:i + 2]
        wanted = _IBAN_ALL_LENGTHS.get(country)
        if wanted is None or i + wanted > length:
            continue
        candidate = stream[i:i + wanted]
        if not _iban_ok(candidate):
            continue
        body = candidate[4:]
        if _iban_bban_class_ok(country, body):
            yield "definite", f"iban:{country}:definite:bban-class"
        else:
            yield "suspect", f"iban:{country}:suspect:bban-class"


def iban_in_stream(stream: str) -> str:
    """The tier alone for a character stream: "definite", "suspect" or "".

    Kept as the name the film/1 tests and callers read the verdict through; the deciding
    reason is available from iban_tier()."""
    return iban_tier(stream)[0]


def iban_verdict(text: str) -> tuple[str, str]:
    """The public API: (tier, reason) for a text, or ('', '') when no candidate is found.

    tier is "definite", "suspect" or ""; reason is 'iban:<CC>:<bucket>:<check>' and never
    echoes the matched digits.
    """
    return iban_tier(iban_stream(text))


def iban_reason_country(reason: str) -> str:
    """The country code a reason string names ('iban:GB:definite:bban-class' -> 'GB'), or ''."""
    parts = reason.split(":")
    return parts[1] if len(parts) == 4 and parts[0] == "iban" else ""


def iban_refusable(verdict: tuple[str, str]) -> bool:
    """Owner split 98901: a verdict may REFUSE deterministically only when it is DEFINITE and
    the country's BBAN structure requires at least one digit (no collision with prose is then
    possible).  An alphanumeric structure (GT and kin) and a SUSPECT tier are advisory only."""
    tier, reason = verdict
    return tier == "definite" and iban_digits_required(iban_reason_country(reason))


def iban_refusable_verdict(text: str) -> tuple[str, str]:
    """The FIRST REFUSABLE hit in a text, or ('', '') when there is none.

    Scans EVERY candidate of iban_stream(text) via iban_verdicts() and returns the first one
    iban_refusable() accepts - so a non-refusable earlier hit (an alphanumeric-structure
    definite such as GT, or a suspect) can never mask a later refusal (review SHARED-PII
    2026-12-31, high).  This is the marketing/1 question; film/1 asks the different
    first-hit question and uses iban_tier()/iban_verdict() unchanged."""
    for verdict in iban_verdicts(iban_stream(text)):
        if iban_refusable(verdict):
            return verdict
    return "", ""
