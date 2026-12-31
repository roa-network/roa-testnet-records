#!/usr/bin/env python3
"""Writes vectors.json: the test vectors of roa.data1-measure/1 (DRAFT for audit).

Every expected value below is written by hand from the rule in the design (section 3.1, 3.2),
NOT taken from the program's output. run_vectors.py then checks the program against them.
No random numbers, no clock: running this file twice gives the same bytes.

A delivery is described, not stored, so the file stays small:
  {"lines": [...]}                                   the lines as written
  {"template": t, "count": n, "start": s, "mod": m}   n lines; @I@ = the number, @M@ = number % m
  {"long_line": {"prefix": p, "fill": c, "fill_count": n, "suffix": s}}
  "eol" (default "\n"), "prefix_hex" (bytes put in front), "hex" (the whole delivery as hex).
The personal-data examples are the public documentation examples (example.com, the 555 range,
the test card number, the specimen IBAN); none belongs to a person.
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

BASE = {
    "schema": "roa.data-schema/1",
    "fields": [
        {"name": "sku", "type": "string", "min_len": 1, "max_len": 40},
        {"name": "name", "type": "string", "min_len": 1, "max_len": 120},
        {"name": "category", "type": "string", "enum": ["tools", "garden", "kitchen"]},
        {"name": "price_cents", "type": "integer", "min": 0, "max": 10000000},
        {"name": "in_stock", "type": "boolean"},
        {"name": "weight_kg", "type": "decimal", "required": False, "nullable": True},
    ],
    "key": ["sku"],
}
NOKEY = {"schema": BASE["schema"], "fields": BASE["fields"]}
T = '{"sku":"sku-@I@","name":"Widget number @I@","category":"tools","price_cents":@I@,"in_stock":true}'


def good(count, start=0):
    return {"template": T, "count": count, "start": start}


def rec(sku, name="Widget", category="tools", price=1, extra=""):
    return '{"sku":"%s","name":"%s","category":"%s","price_cents":%s,"in_stock":true%s}' % (sku, name, category, price, extra)


def measured(units, bp, valid, shortfall=False, dup=0, failed=0, notjson=0, blank=0):
    return {"result": "measured", "refused_by": [], "verified_units": units, "counted_bp": bp,
            "h1_size_shortfall": shortfall, "valid_unique_records": valid, "duplicates_removed": dup,
            "failed_schema": failed, "not_json_object": notjson, "blank_lines": blank}


def refused(code, **counts):
    out = {"result": "refused", "refused_by": [code]}
    out.update(counts)
    return out


V = []


def add(vid, about, expect, parts=None, declared=1, schema="base", schema_sha256="match", spec_text="", **delivery):
    body = dict(delivery)
    if parts is not None:
        body["parts"] = parts
    V.append({"id": vid, "about": about, "schema": schema, "schema_sha256": schema_sha256,
              "declared_units": declared, "spec_text": spec_text, "delivery": body, "expect": expect})


# ---------------------------------------------------------------- the unit and rounding down
add("U01", "exactly 100 valid records = 1 unit", measured(1, 10000, 100), [good(100)])
add("U02", "99 valid records = 0 units: refused, no judge call", refused("SC-SIZE:zero-units", valid_unique_records=99), [good(99)])
add("U03", "199 valid records = 1 unit (rounded down)", measured(1, 10000, 199), [good(199)])
add("U04", "200 valid records = 2 units", measured(2, 10000, 200), [good(200)], declared=2)
# ---------------------------------------------------------------- duplicates (SC-DUP)
add("D01", "250 lines, 50 of them exact repeats: 200 count", measured(2, 10000, 200, dup=50), [good(200), good(50)], declared=2)
add("D02", "repeats that differ only in case, spacing, punctuation, _ or full-width letters are removed (no key in the schema)",
    measured(1, 10000, 100, dup=4),
    [good(100), {"lines": [
        rec("SKU-0", "WIDGET NUMBER 0", price=0),
        rec("sku_1", "Widget   number 1", price=1),
        rec("sku-2", "Widget, number: 2!", price=2),
        rec("\uff53\uff4b\uff55-3", "Widget number 3", price=3),
    ]}], schema=NOKEY)
add("D03", "same text but another price is NOT a duplicate when the schema has no key", measured(1, 10000, 101),
    [good(100), {"lines": [rec("sku-0", "Widget number 0", price=999)]}], schema=NOKEY)
add("D04", "same key (sku), other values: the first is kept, the later ones are removed",
    measured(1, 10000, 100, dup=3),
    [good(100), {"lines": [rec("sku-0", "Another name", price=5), rec("SKU-1", "Third name", "garden", 6), rec("sku-99", "x", price=7)]}])
add("D05", "300 lines all with one key: 1 record, 0 units", refused("SC-SIZE:zero-units", valid_unique_records=1, duplicates_removed=299),
    [{"template": '{"sku":"same","name":"Row @I@","category":"tools","price_cents":@I@,"in_stock":true}', "count": 300}], declared=3)
# ---------------------------------------------------------------- size against the declared size (SC-SIZE)
add("S01", "declared 10, verified 10: full", measured(10, 10000, 1000), [good(1000)], declared=10)
add("S02", "declared 10, verified 9 (90%): full", measured(9, 10000, 900), [good(900)], declared=10)
add("S03", "declared 100, verified 89 (below 90%): cut to 8900", measured(89, 8900, 8900), [good(8900)], declared=100)
add("S04", "declared 10, verified 4 (below 50%): 4000 and the judges are told", measured(4, 4000, 400, shortfall=True), [good(400)], declared=10)
add("S05", "declared 10, verified 5 (exactly 50%): 5000, no shortfall flag", measured(5, 5000, 500), [good(500)], declared=10)
add("S06", "declared 1, verified 3: full, never more than 10000", measured(3, 10000, 300), [good(300)], declared=1)
add("S07", "declared 3, verified 2 (66%): 6666 rounded down", measured(2, 6666, 200), [good(200)], declared=3)
add("S08", "declared 0: refused", refused("SC-SIZE:declared"), [good(100)], declared=0)
add("S09", "declared 5001 (above the limit): refused", refused("SC-SIZE:declared"), [good(100)], declared=5001)
add("S10", "declared size is not a whole number: refused", refused("SC-SIZE:declared"), [good(100)], declared="1")
# ---------------------------------------------------------------- records against the schema (SC-SCHEMA)
add("R01", "100 good lines and 11 bad ones (4 not JSON objects in strict form, 7 failing the schema), 2 good with the optional field",
    measured(1, 10000, 102, failed=7, notjson=4),
    [good(100), {"lines": [
        "not json at all",
        "[1,2,3]",
        '{"sku":"f-1","name":"a","category":"tools","price_cents":1.5,"in_stock":true}',
        '{"sku":"f-2","sku":"f-2","name":"a","category":"tools","price_cents":1,"in_stock":true}',
        rec("b-1", extra=',"colour":"red"'),
        '{"sku":"b-2","category":"tools","price_cents":1,"in_stock":true}',
        '{"sku":"b-3","name":"a","category":"tools","price_cents":true,"in_stock":true}',
        rec("b-4", price=-1),
        rec("b-5", category="toys"),
        rec("b-6", name=""),
        rec("b-7", extra=',"weight_kg":1'),
        rec("g-1", extra=',"weight_kg":"1.50"'),
        rec("g-2", extra=',"weight_kg":null'),
    ]}])
add("R02", "a required field given as null fails; price above the maximum fails; in_stock as text fails",
    measured(1, 10000, 100, failed=3),
    [good(100), {"lines": [
        '{"sku":"n-1","name":null,"category":"tools","price_cents":1,"in_stock":true}',
        rec("n-2", price=10000001),
        '{"sku":"n-3","name":"a","category":"tools","price_cents":1,"in_stock":"yes"}',
    ]}])
add("R03", "blank lines are ignored and Windows line ends are accepted", measured(1, 10000, 100, blank=2),
    [good(50), {"lines": ["", "   "]}, good(50, 50)], eol="\r\n")
add("R04", "a byte-order mark at the start is ignored", measured(1, 10000, 100), [good(100)], prefix_hex="efbbbf")
add("R05", "no final line end: the last record still counts", measured(1, 10000, 100), [good(100)], no_final_newline=True)
# ---------------------------------------------------------------- the schema file and its hash
add("H01", "the schema is not the one fixed in the specification: refused", refused("SC-SCHEMA:hash"), [good(100)], schema_sha256="00" * 32)
add("H02", "the schema hash in the specification is not a hash: refused", refused("SC-SCHEMA:hash"), [good(100)], schema_sha256="none")
add("F01", "unknown field type in the schema: refused", refused("SC-FORM:schema"), [good(100)],
    schema={"schema": "roa.data-schema/1", "fields": [{"name": "sku", "type": "text"}]})
add("F02", "unknown top-level entry in the schema: refused", refused("SC-FORM:schema"), [good(100)],
    schema=dict(NOKEY, pattern=".*"))
add("F03", "a key field that may be missing: refused", refused("SC-FORM:schema"), [good(100)],
    schema=dict(NOKEY, key=["weight_kg"]))
add("F04", "the schema file is not JSON: refused", refused("SC-FORM:schema"), [good(100)], schema={"raw": "{not json"})
add("F05", "another schema id: refused", refused("SC-FORM:schema"), [good(100)], schema=dict(NOKEY, schema="roa.data-schema/2"))
add("F06", "a field name used twice: refused", refused("SC-FORM:schema"), [good(100)],
    schema={"schema": "roa.data-schema/1", "fields": [{"name": "a", "type": "string"}, {"name": "a", "type": "integer"}]})
# ---------------------------------------------------------------- the form of the delivery (SC-FORM)
add("F10", "empty delivery: refused", refused("SC-FORM:empty"), [])
add("F11", "not UTF-8: refused", refused("SC-FORM:encoding"), hex="fffe7b7d0a")
add("F12", "a NUL byte: refused", refused("SC-FORM:nul"), [good(100), {"lines": ['{"sku":"z\u0000"}']}])
add("F13", "a line longer than 65,536 bytes: refused", refused("SC-FORM:line-too-long"),
    [good(100), {"long_line": {"prefix": '{"sku":"L","name":"', "fill": "a", "fill_count": 70000, "suffix": '","category":"tools","price_cents":1,"in_stock":true}'}}])
add("F14", "more than 600,000 lines: refused", refused("SC-FORM:too-many-lines"), [{"template": "x", "count": 600001}])
add("F15", "no line is a record (plain text): refused", refused("SC-FORM:no-records", not_json_object=3),
    [{"lines": ["This is a report, not a data set.", "It has no records.", "End."]}])
add("F16", "only blank lines: refused", refused("SC-FORM:no-records", blank_lines=3), [{"lines": ["", " ", ""]}])
# ---------------------------------------------------------------- personal-data shapes (SC-PII)
add("P01", "an e-mail address in a record: refused", refused("SC-PII:email"),
    [good(100), {"lines": [rec("p-1", "write to someone@example.com")]}])
add("P02", "a phone number in international form: refused", refused("SC-PII:phone"),
    [good(100), {"lines": [rec("p-2", "call +1 202 555 0143")]}])
add("P03", "a payment card number (passes the card check): refused", refused("SC-PII:payment-card"),
    [good(100), {"lines": [rec("p-3", "card 4111 1111 1111 1111")]}])
add("P04", "16 digits that do not pass the card check: not refused", measured(1, 10000, 101),
    [good(100), {"lines": [rec("p-4", "ref 4111 1111 1111 1112")]}])
add("P05", "an id number in the 3-2-4 form: refused", refused("SC-PII:id-number-shape"),
    [good(100), {"lines": [rec("p-5", "number 078-05-1120")]}])
add("P06", "a bank account number (IBAN, passes its check): refused", refused("SC-PII:iban"),
    [good(100), {"lines": [rec("p-6", "pay to GB82WEST12345698765432")]}])
add("P07", "a field named as a birth date in the schema: refused", refused("SC-PII:birth-date-label"), [good(100)],
    schema={"schema": "roa.data-schema/1", "fields": [{"name": "sku", "type": "string"}, {"name": "date_of_birth", "type": "string"}]})
add("P08", "personal data in the specification text only: refused", refused("SC-PII:email"), [good(100)],
    spec_text="Send questions to buyer@example.com before the deadline.")
add("P09", "two shapes: both are named, in alphabetical order", refused("SC-PII:email,phone"),
    [good(100), {"lines": [rec("p-9", "someone@example.com or +44 20 7946 0958")]}])
add("P10", "a long whole number as a JSON number (16 digits, card check passes) is refused as a card shape: KNOWN LIMIT, stated in the proof",
    refused("SC-PII:payment-card"),
    [good(100), {"lines": [rec("p-10", price="4111111111111111")]}],
    schema={"schema": "roa.data-schema/1", "fields": [dict(f, max=10 ** 17) if f["name"] == "price_cents" else f for f in BASE["fields"]], "key": ["sku"]})
add("P11", "an id with a letter prefix joined by a hyphen is not read as a card", measured(1, 10000, 101),
    [good(100), {"lines": [rec("id-4111111111111111", "plain")]}])
add("P12", "an IBAN in ordinary print format (spaced groups): refused by the shared engine", refused("SC-PII:iban"),
    [good(100), {"lines": [rec("p-12", "pay to GB82 WEST 1234 5698 7654 32")]}])

doc = {"schema": "roa.data1-vectors/1", "program": "roa.data1-measure/1", "category": "data/1",
       "base_schema": BASE, "vectors": V}
ids = [v["id"] for v in V]
assert len(ids) == len(set(ids))
with open(os.path.join(HERE, "vectors.json"), "w", encoding="utf-8", newline="\n") as handle:
    json.dump(doc, handle, sort_keys=True, indent=1, ensure_ascii=True)
    handle.write("\n")
print("vectors", len(V))
