#!/usr/bin/env python3
"""roa.data1-measure/1 - the measuring program of category data/1 (DRAFT for audit, testnet 615).

What it does (design section 3.1, 3.2; FINAL-RECOMMENDATIONS item 23.6 and item 25):

  unit of work      = 100 valid records
  verified units    = records in the delivery that pass the schema, duplicates removed,
                      divided by 100, rounded down
  refusing checks   = SC-FORM, SC-SCHEMA, SC-SIZE and SC-PII for data/1, run before any judge
                      call. A refusal names the check; it never prints the text that matched.

Inputs:  the schema file (roa.data-schema/1, JSON), the schema hash fixed in the job
         specification, the declared size in units, the delivery (JSON Lines, UTF-8, one record
         per line) and, optionally, the specification text (scanned for personal-data shapes).
Output:  one report (plain JSON, sorted keys, no floats) and its sha256, so that two people who
         run this file on the same inputs get the same hash.

Standard library only. No network, no clock, no random numbers, no file is written unless
--out is given. Python 3.10 or later.

NOT in this program (said plainly, see refusing-checks-data1.json):
  SC-SECRET  runs in the Judge Runner with roa.judges.prompts.find_secret_markers;
  SC-COPY    runs across deliveries with roa.economy.copies.find_copies;
  near-duplicate records (shingles) are NOT removed here: only records that are the same after
  normalising, and records with the same key, are removed.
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
    from roa.economy.pii_iban import iban_refusable_verdict
    from roa.economy.pii_iban import iban_verdict as _pii_advisory_verdict
    from roa.economy.pii_iban import iban_refusable as _pii_refusable
except ImportError:  # published bundle: the engine sits BESIDE this file (proofs/program_and_vectors)
    import os as _os

    _sys_path = _os.path.dirname(_os.path.abspath(__file__))
    if _sys_path not in sys.path:
        sys.path.insert(0, _sys_path)
    from pii_iban import iban_refusable_verdict  # type: ignore[no-redef]
    from pii_iban import iban_verdict as _pii_advisory_verdict  # type: ignore[no-redef]
    from pii_iban import iban_refusable as _pii_refusable  # type: ignore[no-redef]

PROGRAM_ID = "roa.data1-measure/1"
REPORT_SCHEMA = "roa.data1-measure-report/1"
DATA_SCHEMA_ID = "roa.data-schema/1"
CATEGORY = "data/1"

UNIT_RECORDS = 100          # design 3.1: one unit = 100 valid records
MIN_UNITS = 1               # design 3.2: size limits 1 to 5,000 units [proposed]
MAX_UNITS = 5000
FULL_COUNT_BP = 9000        # SC-SIZE: at 90% or more of the declared size the job counts in full
SHORTFALL_BP = 5000         # SC-SIZE: below 50% the judges are told (H1 input)
BP = 10000

MAX_FIELDS = 64
MAX_NAME_CHARS = 64
MAX_ENUM = 256
MAX_STRING_CHARS = 4096
MAX_LINE_BYTES = 65536
MAX_LINES = 600_000         # 5,000 units x 100 records, plus room for rejected lines
MAX_DELIVERY_BYTES = 256 * 1024 * 1024
MAX_SCHEMA_BYTES = 64 * 1024
MAX_SPEC_BYTES = 256 * 1024
INT_LIMIT = 2 ** 63         # whole numbers stay inside a signed 64-bit range

FIELD_TYPES = ("string", "integer", "boolean", "decimal")
_NAME = re.compile(r"^[a-z][a-z0-9_]{0,63}$")
_DECIMAL = re.compile(r"^-?[0-9]{1,30}(?:\.[0-9]{1,18})?$")
_NON_WORD = re.compile(r"[^\w]+", re.UNICODE)

# ------------------------------------------------------------------ refusal codes
R_FORM_SCHEMA = "SC-FORM:schema"
R_FORM_EMPTY = "SC-FORM:empty"
R_FORM_TOO_LARGE = "SC-FORM:too-large"
R_FORM_ENCODING = "SC-FORM:encoding"
R_FORM_NUL = "SC-FORM:nul"
R_FORM_LINE = "SC-FORM:line-too-long"
R_FORM_LINES = "SC-FORM:too-many-lines"
R_FORM_NO_RECORDS = "SC-FORM:no-records"
R_SCHEMA_HASH = "SC-SCHEMA:hash"
R_SIZE_DECLARED = "SC-SIZE:declared"
R_SIZE_ZERO = "SC-SIZE:zero-units"
R_PII = "SC-PII"            # followed by ":" and the names of the shapes found


class _Bad(ValueError):
    """A JSON text this program does not accept (a float, a repeated key, NaN)."""


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical(obj: Any) -> bytes:
    """Same rule as roa.common.canonical.canonical_json: UTF-8, sorted keys, no spaces."""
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
    """JSON with no floats, no NaN/Infinity and no repeated key."""
    try:
        return json.loads(text, parse_float=_no_float, parse_constant=_no_constant, object_pairs_hook=_pairs)
    except RecursionError:
        raise _Bad("too deep") from None


# ------------------------------------------------------------------ schema

def schema_problems(schema: Any) -> list[str]:
    """Problems of a roa.data-schema/1 object (empty list = valid)."""
    if not isinstance(schema, dict):
        return ["the schema is an object"]
    if set(schema) - {"schema", "fields", "key"} or not {"schema", "fields"} <= set(schema):
        return ["the schema has the fields schema, fields and (optional) key"]
    if schema["schema"] != DATA_SCHEMA_ID:
        return [f"the schema id is {DATA_SCHEMA_ID}"]
    fields = schema["fields"]
    if not isinstance(fields, list) or not 1 <= len(fields) <= MAX_FIELDS:
        return [f"fields is a list of 1 to {MAX_FIELDS} fields"]
    problems: list[str] = []
    names: list[str] = []
    for index, field in enumerate(fields):
        where = f"field {index}"
        if not isinstance(field, dict) or not {"name", "type"} <= set(field):
            problems.append(f"{where}: a field has a name and a type")
            continue
        name, kind = field["name"], field["type"]
        if not isinstance(name, str) or not _NAME.match(name):
            problems.append(f"{where}: a name is lower-case letters, digits and _ (1 to {MAX_NAME_CHARS})")
            continue
        if name in names:
            problems.append(f"{where}: the name is used twice")
        names.append(name)
        if kind not in FIELD_TYPES:
            problems.append(f"{where}: the type is one of {', '.join(FIELD_TYPES)}")
            continue
        allowed = {"name", "type", "required", "nullable"}
        if kind == "string":
            allowed |= {"min_len", "max_len", "enum"}
        elif kind == "integer":
            allowed |= {"min", "max", "enum"}
        if set(field) - allowed:
            problems.append(f"{where}: unknown rule for type {kind}")
            continue
        for flag in ("required", "nullable"):
            if flag in field and not isinstance(field[flag], bool):
                problems.append(f"{where}: {flag} is true or false")
        for bound in ("min_len", "max_len"):
            if bound in field and not (_is_int(field[bound]) and 0 <= field[bound] <= MAX_STRING_CHARS):
                problems.append(f"{where}: {bound} is a whole number from 0 to {MAX_STRING_CHARS}")
        for bound in ("min", "max"):
            if bound in field and not (_is_int(field[bound]) and -INT_LIMIT <= field[bound] < INT_LIMIT):
                problems.append(f"{where}: {bound} is a whole number")
        if "enum" in field:
            values = field["enum"]
            ok = isinstance(values, list) and 1 <= len(values) <= MAX_ENUM
            if ok and kind == "string":
                ok = all(isinstance(v, str) and len(v) <= MAX_STRING_CHARS for v in values)
            elif ok:
                ok = all(_is_int(v) and -INT_LIMIT <= v < INT_LIMIT for v in values)
            if ok:
                ok = len(set(values)) == len(values)
            if not ok:
                problems.append(f"{where}: enum is a list of 1 to {MAX_ENUM} different values of the field's type")
    if "key" in schema and not problems:
        key = schema["key"]
        by_name = {f["name"]: f for f in fields}
        if not isinstance(key, list) or not key or len(set(map(str, key))) != len(key) \
                or not all(isinstance(k, str) and k in by_name for k in key):
            problems.append("key is a list of different field names")
        elif any(by_name[k].get("required", True) is not True or by_name[k].get("nullable", False) for k in key):
            problems.append("a key field is required and not nullable")
    return problems


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def record_ok(record: Any, schema: dict[str, Any]) -> bool:
    """True when one record passes the schema (SC-SCHEMA)."""
    if not isinstance(record, dict):
        return False
    fields = schema["fields"]
    known = {f["name"] for f in fields}
    if set(record) - known:
        return False                                   # an unknown field fails the record
    for field in fields:
        name, kind = field["name"], field["type"]
        if name not in record:
            if field.get("required", True):
                return False
            continue
        value = record[name]
        if value is None:
            if not field.get("nullable", False):
                return False
            continue
        if kind == "string":
            if not isinstance(value, str) or len(value) > MAX_STRING_CHARS:
                return False
            if len(value) < field.get("min_len", 0) or len(value) > field.get("max_len", MAX_STRING_CHARS):
                return False
        elif kind == "integer":
            if not _is_int(value) or not -INT_LIMIT <= value < INT_LIMIT:
                return False
            if "min" in field and value < field["min"]:
                return False
            if "max" in field and value > field["max"]:
                return False
        elif kind == "boolean":
            if not isinstance(value, bool):
                return False
        elif kind == "decimal":
            if not isinstance(value, str) or not _DECIMAL.match(value):
                return False
        if "enum" in field and value not in field["enum"]:
            return False
    return True


# ------------------------------------------------------------------ duplicates (SC-DUP)

def normalise(text: str) -> str:
    """Same normalisation as roa.economy.copies.normalise (NFKC, case-folded, _ and every
    run of non-word characters become one space)."""
    folded = unicodedata.normalize("NFKC", text).casefold().replace("_", " ")
    return _NON_WORD.sub(" ", folded).strip()


def _norm_value(value: Any) -> Any:
    return normalise(value) if isinstance(value, str) else value


def record_fingerprint(record: dict[str, Any], names: list[str]) -> bytes:
    """Hash of the record's values (named fields, schema order) after normalising the text."""
    return hashlib.sha256(canonical([[name, _norm_value(record.get(name))] for name in names])).digest()


# ------------------------------------------------------------------ personal data (SC-PII)

_PII_EMAIL = re.compile(r"[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9-]{1,63}(?:\.[A-Za-z0-9-]{1,63}){1,8}")
_PII_PHONE = re.compile(r"(?<![\w.+-])\+[0-9][0-9 ()-]{6,17}[0-9](?![\w-])")
_PII_CARD = re.compile(r"(?<![\w-])[0-9](?:[ -]?[0-9]){12,18}(?![\w-])")
_PII_SSN = re.compile(r"(?<![\w-])[0-9]{3}-[0-9]{2}-[0-9]{4}(?![\w-])")
_PII_DOB = re.compile(r"(?i)(?<![a-z])(?:date[ _-]?of[ _-]?birth|birth[ _-]?date|dob)(?![a-z])")
#: SC-PII IBAN: the shared engine (roa.economy.pii_iban), not a contiguous regex.  The contiguous
#: regex caught NOTHING in ordinary print format ('GB82 WEST 1234 5698 7654 32'): AN IBAN IS A
#: SEPARATOR-STRIPPED CHARACTER STREAM AND A REGISTRY-LENGTH CANDIDATE (the day-1 hole).
#: OWNER SPLIT 98901: the deterministic refusal stays ONLY where the country's BBAN structure
#: REQUIRES DIGITS (no collision with prose is then possible). For an ALPHANUMERIC structure
#: (GT 4!c20!c and kin) a hit is ADVISORY ONLY and does NOT refuse.  iban_refusable_verdict()
#: walks EVERY candidate, so a non-refusable earlier hit (an alphanumeric-structure definite)
#: can never mask a later digit-required definite in the same text.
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


def pii_shapes(text: str) -> set[str]:
    """Names of the personal-data shapes found in one text (never the matched text).
    A safety net for a few common shapes; it is not a promise that none is present."""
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
    # The shared engine (owner split 98901): refuse only a DEFINITE hit whose country BBAN
    # structure REQUIRES DIGITS. iban_refusable_verdict() walks EVERY candidate, so an
    # alphanumeric-structure definite (GT and kin) is advisory only and cannot mask a later
    # digit-required definite in the same text.
    if iban_refusable_verdict(text)[0]:
        found.add("iban")
    return found


def pii_advisory_iban(text: str) -> str:
    """The advisory IBAN reason for a hit that may NOT refuse (owner split 98901), or ''.

    A DEFINITE hit in an ALPHANUMERIC BBAN structure (GT 4!c20!c and kin) is advisory only: an
    alphanumeric account field of the registry length is indistinguishable from a phrase of
    that length, so data/1 states the reason and does not refuse.  A SUSPECT hit is advisory
    for the same reason.  A digit-required DEFINITE hit is a REFUSAL (pii_shapes), not an
    advisory.  The reason string is 'iban:<CC>:<bucket>:<check>' and never echoes the matched
    digits."""
    verdict = _pii_advisory_verdict(text)
    if not verdict[0] or _pii_refusable(verdict):
        return ""
    return verdict[1]


# ------------------------------------------------------------------ the measure

def size_result(declared: int, verified: int) -> tuple[int, bool]:
    """SC-SIZE: (counted_bp, h1_size_shortfall).
    verified >= 90% of declared: counted in full. Below 90%: cut in proportion, rounded down.
    Below 50%: the judges are told the shortfall (H1 input)."""
    if verified * BP >= declared * FULL_COUNT_BP:
        return BP, False
    return verified * BP // declared, verified * BP < declared * SHORTFALL_BP


def measure(schema_bytes: bytes, spec_schema_sha256: str, declared_units: Any, delivery: bytes,
            spec_text: str = "") -> dict[str, Any]:
    """Run every check of this program in a fixed order and return the report."""
    report: dict[str, Any] = {
        "schema": REPORT_SCHEMA,
        "program": PROGRAM_ID,
        "category": CATEGORY,
        "result": "refused",
        "refused_by": [],
        "schema_sha256": sha256_hex(schema_bytes),
        "delivery_sha256": sha256_hex(delivery),
        "delivery_bytes": len(delivery),
        "declared_units": declared_units if _is_int(declared_units) else None,
        "lines": 0,
        "blank_lines": 0,
        "not_json_object": 0,
        "failed_schema": 0,
        "duplicates_removed": 0,
        "valid_unique_records": 0,
        "verified_units": 0,
        "counted_bp": 0,
        "h1_size_shortfall": False,
    }

    def refused(code: str) -> dict[str, Any]:
        report["refused_by"] = [code]
        return report

    # 1 the schema itself (SC-FORM), then its hash against the specification (SC-SCHEMA)
    if len(schema_bytes) > MAX_SCHEMA_BYTES:
        return refused(R_FORM_SCHEMA)
    try:
        schema = strict_loads(schema_bytes.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return refused(R_FORM_SCHEMA)
    if schema_problems(schema):
        return refused(R_FORM_SCHEMA)
    if not (isinstance(spec_schema_sha256, str) and re.fullmatch(r"[0-9a-f]{64}", spec_schema_sha256)) \
            or spec_schema_sha256 != report["schema_sha256"]:
        return refused(R_SCHEMA_HASH)
    # 2 the declared size
    if not _is_int(declared_units) or not MIN_UNITS <= declared_units <= MAX_UNITS:
        return refused(R_SIZE_DECLARED)
    # 3 the form of the delivery
    if len(delivery) == 0:
        return refused(R_FORM_EMPTY)
    if len(delivery) > MAX_DELIVERY_BYTES:
        return refused(R_FORM_TOO_LARGE)
    if b"\x00" in delivery:
        return refused(R_FORM_NUL)
    try:
        text = delivery.decode("utf-8")
    except UnicodeDecodeError:
        return refused(R_FORM_ENCODING)
    if text.startswith("\ufeff"):
        text = text[1:]                                # one byte-order mark at the start is ignored
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if len(lines) > MAX_LINES:
        return refused(R_FORM_LINES)
    if any(len(line.encode("utf-8")) > MAX_LINE_BYTES for line in lines):
        return refused(R_FORM_LINE)
    report["lines"] = len(lines)
    # 4 personal-data shapes in the specification and in the delivery
    if len(spec_text.encode("utf-8")) > MAX_SPEC_BYTES:
        return refused(R_FORM_TOO_LARGE)
    shapes = pii_shapes(spec_text) | pii_shapes(schema_bytes.decode("utf-8"))
    for line in lines:
        shapes |= pii_shapes(line)
        if len(shapes) == len(PII_SHAPES):
            break
    if shapes:
        return refused(R_PII + ":" + ",".join(sorted(shapes)))
    # 5 record by record: JSON object, schema, duplicates
    names = [f["name"] for f in schema["fields"]]
    key_names = schema.get("key")
    seen: set[bytes] = set()
    seen_keys: set[bytes] = set()
    for line in lines:
        line = line.rstrip("\r")
        if not line.strip():
            report["blank_lines"] += 1
            continue
        try:
            record = strict_loads(line)
        except ValueError:
            report["not_json_object"] += 1
            continue
        if not isinstance(record, dict):
            report["not_json_object"] += 1
            continue
        if not record_ok(record, schema):
            report["failed_schema"] += 1
            continue
        mark = record_fingerprint(record, names)
        key_mark = record_fingerprint(record, key_names) if key_names else None
        if mark in seen or (key_mark is not None and key_mark in seen_keys):
            report["duplicates_removed"] += 1
            continue
        seen.add(mark)
        if key_mark is not None:
            seen_keys.add(key_mark)
        report["valid_unique_records"] += 1
    if report["valid_unique_records"] + report["failed_schema"] + report["duplicates_removed"] == 0:
        return refused(R_FORM_NO_RECORDS)
    # 6 the size (SC-SIZE)
    verified = report["valid_unique_records"] // UNIT_RECORDS
    report["verified_units"] = verified
    if verified == 0:
        return refused(R_SIZE_ZERO)
    report["counted_bp"], report["h1_size_shortfall"] = size_result(declared_units, verified)
    report["result"] = "measured"
    return report


def report_sha256(report: dict[str, Any]) -> str:
    return sha256_hex(canonical(report))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Measure a data/1 delivery (roa.data1-measure/1).")
    parser.add_argument("--schema", required=True, help="the schema file (roa.data-schema/1)")
    parser.add_argument("--schema-sha256", required=True, help="the schema hash fixed in the job specification")
    parser.add_argument("--declared-units", required=True, type=int, help="the size declared in the job (units of 100 records)")
    parser.add_argument("--delivery", required=True, help="the delivery file (JSON Lines)")
    parser.add_argument("--spec", help="the specification text (scanned for personal-data shapes)")
    parser.add_argument("--out", help="write the report to this file (default: print it)")
    args = parser.parse_args(argv)
    with open(args.schema, "rb") as handle:
        schema_bytes = handle.read(MAX_SCHEMA_BYTES + 1)
    with open(args.delivery, "rb") as handle:
        delivery = handle.read(MAX_DELIVERY_BYTES + 1)
    spec_text = ""
    if args.spec:
        with open(args.spec, "rb") as handle:
            spec_text = handle.read(MAX_SPEC_BYTES + 1).decode("utf-8", errors="replace")
    report = measure(schema_bytes, args.schema_sha256, args.declared_units, delivery, spec_text)
    body = canonical(report)
    if args.out:
        with open(args.out, "wb") as handle:
            handle.write(body + b"\n")
    else:
        sys.stdout.write(body.decode("utf-8") + "\n")
    sys.stdout.write("report_sha256 " + sha256_hex(body) + "\n")
    return 0 if report["result"] == "measured" else 2


if __name__ == "__main__":
    raise SystemExit(main())
