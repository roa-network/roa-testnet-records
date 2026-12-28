#!/usr/bin/env python3
"""Runs roa.marketing1-check/1 against vectors.json. Offline, standard library only.

  python3 run_vectors.py                 check every vector (exit 0 = all pass)
  python3 run_vectors.py --write-pins F  also write the report hash of every vector to F
  python3 run_vectors.py --pins F        also compare the report hashes with F (bit-for-bit check
                                         across machines or Python versions)

Each vector is checked twice; both runs must produce the exact same report_sha256.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import marketing1_check as P  # noqa: E402


def build_bytes(spec: dict) -> bytes:
    if "hex" in spec:
        return bytes.fromhex(spec["hex"])
    if "raw" in spec:
        return spec["raw"].encode("utf-8")
    if "repeat" in spec:
        item = spec["repeat"]
        return (item["prefix"] + item["fill"] * item["count"] + item["suffix"]).encode("utf-8")
    if "json" in spec:
        return P.canonical(spec["json"])
    raise ValueError("unknown bytes spec")


def build_schema(vector: dict, base_schema: dict) -> bytes:
    schema = vector["schema"]
    if schema == "base":
        return P.canonical(base_schema)
    if isinstance(schema, dict) and set(schema) == {"raw"}:
        return schema["raw"].encode("utf-8")
    return P.canonical(schema)


def run(vectors_path: str) -> tuple[list[str], dict[str, str]]:
    with open(vectors_path, "r", encoding="utf-8") as handle:
        doc = json.load(handle)
    if doc["program"] != P.PROGRAM_ID:
        raise SystemExit("these vectors are for another program")
    base_brief_bytes = doc["base_brief"].encode("utf-8")
    base_schema = dict(doc["base_schema"])
    if base_schema.get("brief_sha256") == "match_base":
        base_schema["brief_sha256"] = P.sha256_hex(base_brief_bytes)

    failures: list[str] = []
    pins: dict[str, str] = {}
    for vector in doc["vectors"]:
        schema_bytes = build_schema(vector, base_schema)
        wanted_hash = P.sha256_hex(schema_bytes) if vector["schema_sha256"] == "match" else vector["schema_sha256"]
        delivery_bytes = build_bytes(vector["delivery"])
        brief_spec = vector.get("brief", "omit")
        if brief_spec == "omit":
            brief_bytes = None
        elif brief_spec == "base":
            brief_bytes = base_brief_bytes
        else:
            brief_bytes = build_bytes(brief_spec)

        first = P.check(schema_bytes, wanted_hash, delivery_bytes, brief_bytes)
        second = P.check(schema_bytes, wanted_hash, delivery_bytes, brief_bytes)
        digest = P.report_sha256(first)
        pins[vector["id"]] = digest
        if P.report_sha256(second) != digest:
            failures.append(f"{vector['id']}: two runs gave different report hashes")
        for name, expected in vector["expect"].items():
            if first.get(name) != expected:
                failures.append(f"{vector['id']}: {name} is {first.get(name)!r}, expected {expected!r}")
        if first["result"] == "refused" and not first["refused_by"]:
            failures.append(f"{vector['id']}: refused report has empty refused_by")
        if first["result"] == "accepted" and first["refused_by"]:
            failures.append(f"{vector['id']}: accepted report has non-empty refused_by")
        ok = not any(f.startswith(vector["id"] + ":") for f in failures)
        print(
            f"{'PASS' if ok else 'FAIL'} {vector['id']} "
            f"{first['result']} {','.join(first['refused_by']) or '-'} "
            f"items={first['items_delivered']}/{first['items_required']} "
            f"plan={first['plan_steps']} | {vector['about']}"
        )
    return failures, pins


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--vectors", default=os.path.join(HERE, "vectors.json"))
    parser.add_argument("--write-pins")
    parser.add_argument("--pins")
    args = parser.parse_args()
    failures, pins = run(args.vectors)
    if args.pins:
        with open(args.pins, "r", encoding="utf-8") as handle:
            known = json.load(handle)["report_sha256"]
        for vid, digest in pins.items():
            if known.get(vid) != digest:
                failures.append(f"{vid}: report hash differs from pinned value")
        if set(known) != set(pins):
            failures.append("pin file and vectors.json name different vector IDs")
    if args.write_pins:
        with open(args.write_pins, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(
                {"schema": "roa.marketing1-vector-pins/1", "program": P.PROGRAM_ID, "report_sha256": pins},
                handle,
                sort_keys=True,
                indent=1,
            )
            handle.write("\n")
    print(f"python {sys.version.split()[0]} | vectors {len(pins)} | failures {len(failures)}")
    for line in failures:
        print("FAILURE", line)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
