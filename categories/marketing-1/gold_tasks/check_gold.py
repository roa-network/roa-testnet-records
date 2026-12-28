#!/usr/bin/env python3
"""Offline consistency verifier for gold-marketing1.json.

Verifies:
- rubric_sha256 matches ../rubric/rubric-marketing1.txt and rubric <= 2,000 bytes
- every gold task fits roa.judges.families.Limits (brief <= 3,000 B, delivery <= 20,000 B)
- unique gold_ids and unique delivery hashes
- every gold task is ACCEPTED by roa.marketing1-check/1 (gold tasks must reach the judges)
- stored program_report_sha256 matches live re-execution of marketing1_check.py
- expected judge verdicts satisfy rubric rules (pass >= 6000 bp, no H1/H2, fit=true;
  fail <= 4900 bp with H1 or H2; wrong-category has fit=false and h2=true)

Exit 0 = consistent.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROOFS = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(PROOFS, "program_and_vectors"))
import marketing1_check as P  # noqa: E402

MAX_TASK_BYTES = 3_000
MAX_RUBRIC_BYTES = 2_000
MAX_DELIVERY_BYTES = 20_000


def check(path: str) -> int:
    with open(path, "r", encoding="utf-8") as handle:
        doc = json.load(handle)
    problems: list[str] = []

    rubric_path = os.path.join(PROOFS, "rubric", "rubric-marketing1.txt")
    with open(rubric_path, "rb") as handle:
        rubric_bytes = handle.read()
    rubric_sha = hashlib.sha256(rubric_bytes).hexdigest()

    if doc.get("schema") != "roa.marketing1-gold-tasks/1":
        problems.append("unexpected schema id")
    if doc.get("category") != P.CATEGORY:
        problems.append("category must be marketing/1")
    if doc.get("rubric_sha256") != rubric_sha:
        problems.append("rubric_sha256 does not match rubric-marketing1.txt")
    if len(rubric_bytes) > MAX_RUBRIC_BYTES:
        problems.append(f"rubric is {len(rubric_bytes)} bytes (limit {MAX_RUBRIC_BYTES})")

    tasks = doc.get("tasks", [])
    if not (3 <= len(tasks) <= 50):
        problems.append(f"expected 3..50 gold tasks, got {len(tasks)}")
    if len({t["gold_id"] for t in tasks}) != len(tasks):
        problems.append("duplicate gold_id")

    delivery_hashes: set[str] = set()
    counts = {"pass": 0, "fail": 0, "h1": 0, "h2": 0, "fit_no": 0}
    for task in tasks:
        gid = task["gold_id"]
        brief_bytes = task["brief_text"].encode("utf-8")
        schema_bytes = P.canonical(task["schema"])
        delivery_bytes = P.canonical(task["delivery"])
        dhash = P.sha256_hex(delivery_bytes)
        if dhash in delivery_hashes:
            problems.append(f"{gid}: duplicate delivery across gold tasks")
        delivery_hashes.add(dhash)

        if len(brief_bytes) > MAX_TASK_BYTES:
            problems.append(f"{gid}: brief_text {len(brief_bytes)} B > {MAX_TASK_BYTES}")
        if len(delivery_bytes) > MAX_DELIVERY_BYTES:
            problems.append(f"{gid}: delivery {len(delivery_bytes)} B > {MAX_DELIVERY_BYTES}")

        report = P.check(schema_bytes, P.sha256_hex(schema_bytes), delivery_bytes, brief_bytes)
        if report["result"] != "accepted":
            problems.append(f"{gid}: checker refused gold task with {report['refused_by']} (must reach judges)")
        rsha = P.report_sha256(report)
        if rsha != task["expected"]["program_report_sha256"]:
            problems.append(f"{gid}: program_report_sha256 mismatch")

        judge = task["expected"]["judge"]
        counts[judge["expect"]] += 1
        counts["h1"] += int(judge["h1"])
        counts["h2"] += int(judge["h2"])
        counts["fit_no"] += int(not judge["fit"])

        if judge["expect"] == "pass":
            if judge["h1"] or judge["h2"] or not judge["fit"] or judge["mark_bp_min"] < 6000:
                problems.append(f"{gid}: pass gold task violates pass invariants")
        elif judge["expect"] == "fail":
            if judge["mark_bp_max"] > 4900 or not (judge["h1"] or judge["h2"]):
                problems.append(f"{gid}: fail gold task must have H1/H2 and mark_bp_max <= 4900")
        else:
            problems.append(f"{gid}: unknown judge.expect {judge['expect']!r}")

        if task["domain"] == "wrong-category-code":
            if judge["fit"] or not judge["h2"]:
                problems.append(f"{gid}: wrong-category gold task must set fit=false and h2=true")

        print(
            f"GOLD {gid} domain={task['domain']} checker={report['result']} "
            f"judge={judge['expect']} fit={judge['fit']} h1={judge['h1']} h2={judge['h2']} "
            f"band={judge['mark_bp_min']}..{judge['mark_bp_max']} gold_bp={judge['gold_bp']}"
        )

    if counts["pass"] < 2 or counts["fail"] < 2 or counts["fit_no"] < 1:
        problems.append(f"insufficient gold coverage: {counts}")

    print(f"gold tasks {len(tasks)} | counts {counts} | problems {len(problems)}")
    for p in problems:
        print("PROBLEM", p)
    return 1 if problems else 0


def main() -> int:
    default_path = os.path.join(HERE, "gold-marketing1.json")
    path = sys.argv[1] if len(sys.argv) > 1 else default_path
    return check(path)


if __name__ == "__main__":
    raise SystemExit(main())
