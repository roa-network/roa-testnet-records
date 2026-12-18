#!/usr/bin/env python3
"""Runs roa.data1-measure/1 against vectors.json. Offline, standard library only.

  python3 run_vectors.py                 check every vector (exit 0 = all pass)
  python3 run_vectors.py --write-pins F  also write the report hash of every vector to F
  python3 run_vectors.py --pins F        also compare the report hashes with F (bit-for-bit check
                                         for a second machine or a second Python version)
Each vector is measured twice; the two reports must have the same hash.
"""

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import data1_measure as P  # noqa: E402


def build_delivery(spec: dict) -> bytes:
    if "hex" in spec:
        return bytes.fromhex(spec["hex"])
    eol = spec.get("eol", "\n")
    lines: list[str] = []
    for part in spec.get("parts", []):
        if "lines" in part:
            lines.extend(part["lines"])
        elif "template" in part:
            start, mod = part.get("start", 0), part.get("mod")
            for number in range(start, start + part["count"]):
                line = part["template"].replace("@I@", str(number))
                if mod:
                    line = line.replace("@M@", str(number % mod))
                lines.append(line)
        elif "long_line" in part:
            item = part["long_line"]
            lines.append(item["prefix"] + item["fill"] * item["fill_count"] + item["suffix"])
        else:
            raise ValueError("unknown delivery part")
    text = eol.join(lines)
    if lines and not spec.get("no_final_newline"):
        text += eol
    return bytes.fromhex(spec.get("prefix_hex", "")) + text.encode("utf-8")


def build_schema(vector: dict, base: dict) -> bytes:
    schema = vector["schema"]
    if schema == "base":
        return P.canonical(base)
    if isinstance(schema, dict) and set(schema) == {"raw"}:
        return schema["raw"].encode("utf-8")
    return P.canonical(schema)


def run(vectors_path: str) -> tuple[list[str], dict[str, str]]:
    with open(vectors_path, "r", encoding="utf-8") as handle:
        doc = json.load(handle)
    if doc["program"] != P.PROGRAM_ID:
        raise SystemExit("these vectors are for another program")
    failures: list[str] = []
    pins: dict[str, str] = {}
    for vector in doc["vectors"]:
        schema_bytes = build_schema(vector, doc["base_schema"])
        wanted_hash = P.sha256_hex(schema_bytes) if vector["schema_sha256"] == "match" else vector["schema_sha256"]
        delivery = build_delivery(vector["delivery"])
        first = P.measure(schema_bytes, wanted_hash, vector["declared_units"], delivery, vector.get("spec_text", ""))
        second = P.measure(schema_bytes, wanted_hash, vector["declared_units"], delivery, vector.get("spec_text", ""))
        pins[vector["id"]] = P.report_sha256(first)
        if P.report_sha256(second) != pins[vector["id"]]:
            failures.append(f"{vector['id']}: two runs gave two reports")
        for name, value in vector["expect"].items():
            if first.get(name) != value:
                failures.append(f"{vector['id']}: {name} is {first.get(name)!r}, expected {value!r}")
        if first["result"] == "refused" and (first["verified_units"] and first["refused_by"] != [P.R_SIZE_ZERO] or first["counted_bp"] != 0):
            failures.append(f"{vector['id']}: a refused delivery carries a counted size")
        print(f"{'PASS' if not any(f.startswith(vector['id'] + ':') for f in failures) else 'FAIL'} {vector['id']} "
              f"{first['result']} {','.join(first['refused_by']) or '-'} units={first['verified_units']} "
              f"bp={first['counted_bp']} | {vector['about']}")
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
                failures.append(f"{vid}: report hash differs from the pinned one")
        if set(known) != set(pins):
            failures.append("the pin file and the vectors name different vectors")
    if args.write_pins:
        with open(args.write_pins, "w", encoding="utf-8", newline="\n") as handle:
            json.dump({"schema": "roa.data1-vector-pins/1", "program": P.PROGRAM_ID, "report_sha256": pins},
                      handle, sort_keys=True, indent=1)
            handle.write("\n")
    print(f"python {sys.version.split()[0]} | vectors {len(pins)} | failures {len(failures)}")
    for line in failures:
        print("FAILURE", line)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
