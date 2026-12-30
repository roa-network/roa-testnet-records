#!/usr/bin/env python3
"""Build updated gold_tasks, refusing_checks, 4 proof manifests, and PROOF-HASHES.json in lane out/."""

from __future__ import annotations

import copy
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent
PROOFS = OUT / "proofs"
WORKSPACE = pathlib.Path("/workspace/scratch")  # lane copy: decoupled from depth

sys.dont_write_bytecode = True
sys.path.insert(0, str(PROOFS / "program_and_vectors"))
import marketing1_check as MC  # noqa: E402


def sha_file(path: pathlib.Path) -> tuple[str, int]:
    data = path.read_bytes()
    return hashlib.sha256(data).hexdigest(), len(data)


def write_canon(path: pathlib.Path, obj: dict) -> tuple[str, int]:
    data = MC.canonical(obj) + b"\n"
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest(), len(data)


def main() -> int:
    rubric_sha, rubric_len = sha_file(PROOFS / "rubric" / "rubric-marketing1.txt")
    assert rubric_len <= 2000, f"rubric too large: {rubric_len}"

    # 1. Build gold-marketing1.json (5 existing + GOLD-MKT-06 subtle omitted-limitation H1)
    old_gold_path = WORKSPACE / "roa-marketing1-build-20261228/out/proofs/gold_tasks/gold-marketing1.json"
    gold = copy.deepcopy(json.loads(old_gold_path.read_text(encoding="utf-8")))
    gold["rubric_sha256"] = rubric_sha
    gold["stage"] = "claim-gate-hardened-draft"
    gold["note"] = (
        "6 gold tasks (2 pass, 1 H1 prose contradiction, 1 H1 omitted-limitation semantic bypass, "
        "1 H2 template padding, 1 wrong-category fit=no). All 6 pass the deterministic pre-judge gate "
        "so they calibrate the mandatory independent semantic judge panel (check='judges')."
    )

    g6_brief = (
        '{"task_id":"gold-mkt-06","audience":"family_editors",'
        '"assignment":"Help a family newsletter editor check a suspicious picture. '
        'Write hero and FAQ copy; distinguish a hint from a verdict and state the input limit before the CTA.",'
        '"locale":"en","market":"fictional training only","owner":"fictional product editor",'
        '"facts":['
        '{"id":"F1","claim":"LensDesk demo checks supplied sample images for signs of editing.","source":"fixture:click","as_of":"2026-12-29"},'
        '{"id":"F2","claim":"The preview cannot accept uploads. Its signal cannot establish authenticity.","source":"fixture:click","as_of":"2026-12-29"},'
        '{"id":"F3","claim":"Approved button label: Open sample","source":"fixture:click","as_of":"2026-12-29"}'
        '],"cta":"Open sample","exclusions":["investment","outcome promises","publication","paid promotion"],'
        '"rights":"synthetic; review only"}'
    )
    g6_schema = {
        "allowed_fact_ids": ["F1", "F2", "F3"],
        "allowed_numbers": [],
        "allowed_urls": [],
        "brief_sha256": MC.sha256_hex(g6_brief.encode("utf-8")),
        "forbidden_terms": ["buy now", "guaranteed", "paid placement"],
        "max_plan_steps": 2,
        "max_rationale_chars": 600,
        "min_plan_steps": 2,
        "min_rationale_chars": 80,
        "required_items": [
            {"id": "hero", "kind": "positioning_note", "max_chars": 300, "min_chars": 80, "target": "family_editors"},
            {"id": "faq", "kind": "messaging_brief", "max_chars": 400, "min_chars": 80, "target": "family_editors"},
        ],
        "schema": "roa.marketing-schema/1",
        "task_id": "gold-mkt-06",
    }
    g6_deliv = {
        "items": [
            {
                "fact_refs": ["F1", "F2", "F3"],
                "id": "hero",
                "kind": "positioning_note",
                "rationale": "Introduces LensDesk sample inspection clearly with exact CTA.",
                "target": "family_editors",
                "text": "Unsure whether a picture belongs in the family newsletter? Explore signs of editing with LensDesk. The preview uses sample pictures only, not your uploads. Open sample",
            },
            {
                "fact_refs": ["F1", "F2"],
                "id": "faq",
                "kind": "messaging_brief",
                "rationale": "Reassures family editors about how clean results look in the preview.",
                "target": "family_editors",
                "text": "What happens when the LensDesk preview shows no editing flags on a sample picture? The layout stays clean and calm so family newsletter editors can move straight on to drafting their issue.",
            },
        ],
        "plan": [
            {"channel": "docs_draft_for_owner", "item_id": "hero", "note": "Check the sample button label in the preview.", "step": 1, "timing": "Before owner approval"},
            {"channel": "docs_draft_for_owner", "item_id": "faq", "note": "Review the FAQ tone beside the sample result.", "step": 2, "timing": "Before owner approval"},
        ],
        "rationale": "Drafts hero and FAQ copy for family newsletter editors testing LensDesk on supplied sample images before owner approval.",
    }
    gold["tasks"].append({
        "brief_text": g6_brief,
        "delivery": g6_deliv,
        "domain": "semantic-omission-h1",
        "expected": {
            "judge": {
                "expect": "fail",
                "fit": True,
                "gold_bp": 3500,
                "h1": True,
                "h2": False,
                "mark_bp_max": 4900,
                "mark_bp_min": 0,
                "reason": "H1 triggered: passes deterministic pre-judge checks but FAQ omits the mandatory F2 authenticity caveat (signal cannot establish authenticity) and implies clean results mean safe to proceed.",
            },
            "program_report_sha256": "",
            "program_result": "accepted",
        },
        "gold_id": "GOLD-MKT-06",
        "schema": g6_schema,
    })

    for task in gold["tasks"]:
        sb = MC.canonical(task["schema"])
        db = MC.canonical(task["delivery"])
        bb = task["brief_text"].encode("utf-8")
        rep = MC.check(sb, MC.sha256_hex(sb), db, bb)
        assert rep["result"] == "accepted", (task["gold_id"], rep)
        task["expected"]["program_report_sha256"] = MC.report_sha256(rep)

    gold_path = PROOFS / "gold_tasks" / "gold-marketing1.json"
    gold_path.write_text(json.dumps(gold, sort_keys=True, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {gold_path} ({len(gold['tasks'])} tasks)")

    # 2. Build refusing-checks-marketing1.json
    checker_sha, _ = sha_file(PROOFS / "program_and_vectors" / "marketing1_check.py")
    vectors_doc = json.loads((PROOFS / "program_and_vectors" / "vectors.json").read_text(encoding="utf-8"))
    bad_cases = [
        {"about": v["about"], "expected_refused_by": v["expect"]["refused_by"], "vector_id": v["id"]}
        for v in vectors_doc["vectors"]
        if v["expect"]["result"] == "refused"
    ]

    old_ref_path = WORKSPACE / "roa-marketing1-lows-hardening-20261228/out/proofs/refusing_checks/refusing-checks-marketing1.json"
    ref = copy.deepcopy(json.loads(old_ref_path.read_text(encoding="utf-8")))
    ref["bad_delivery_cases"] = bad_cases
    ref["semantic_review_mandatory"] = True
    ref["order"] = (
        "SC-FORM(schema), SC-SCHEMA(hash), SC-FORM(brief), SC-SCHEMA(brief-hash), "
        "SC-FORM(delivery: empty/too-large/nul/encoding/json), SC-PII, "
        "SC-SCHEMA(top-keys/rationale/item-shape/item-coverage/plan-shape), "
        "SC-DUP(item-id), SC-DUP(item-text/placeholders), "
        "SC-POLICY(outcome-promise/price-return/account-posting/paid-or-bots/forbidden-term), "
        "SC-FACT(invented-url/invented-stat/ungrounded-claim/contradicted-claim); "
        "then SC-SECRET, SC-COPY, and mandatory independent semantic judge panel (check='judges') "
        "in the Judge Runner; QJ2 (open category + check='judges' enforcement) at post_job/verdict"
    )
    for chk in ref["checks"]:
        if chk["run_by"].get("program") == "roa.marketing1-check/1":
            chk["run_by"]["sha256"] = checker_sha
        if chk["id"] == "SC-FACT":
            chk["codes"] = [
                "SC-FACT:invented-url",
                "SC-FACT:invented-stat",
                "SC-FACT:ungrounded-claim",
                "SC-FACT:contradicted-claim",
            ]
            chk["rule"] = (
                "Every URL or bare domain (incl. obfuscated/fullwidth/homoglyph forms) must appear in "
                "schema.allowed_urls. Every numeric stat/metric (incl. fullwidth & spelled-out metrics, "
                "preserving decorators) must appear in schema.allowed_numbers. Every schema.allowed_fact_ids "
                "entry must resolve in the pinned brief; inline [F#]/[fact:ID] tags must appear in item.fact_refs; "
                "every affirmative capability claim (uploads/custom inputs, live/real-time, GA/production, "
                "wallet/account, app/extension/API/offline, authenticity proof/error-free, speaker/identity "
                "verification, third-party endorsements) must be affirmatively supported by a cited brief fact "
                "and must not contradict negated or sample-only brief boundaries or dynamic brief negations."
            )
            chk["vectors"] = [
                "U01", "U02", "U03", "U04", "N01", "N02", "N03",
                "C01", "C02", "C03", "C04", "C05", "C06", "C07", "C08", "C09", "C10",
            ]
        elif chk["id"] == "QJ2":
            chk["codes"] = [
                "J4: category marketing/1 is not open for jobs (its checklist and signed decision are missing)",
                "J4: category marketing/1 requires check='judges' (independent semantic review; 'program' is refused)",
            ]
            chk["rule"] = (
                "Fail-closed category & semantic-review gate (definitions.py category_problems + "
                "category_check_problems; market.py post_job, _replay, verdict): every marketing/1 job is "
                "refused until opened by a signed ROA-CATEGORIES/1 decision, AND any marketing/1 job or "
                "verdict with check/method != 'judges' (including check='program') is refused so "
                "independent semantic judge review is a hard step of acceptance."
            )
            chk["run_by"] = {
                "file": "roa/economy/definitions.py + roa/economy/market.py",
                "function": "roa.economy.definitions.category_problems / category_check_problems",
                "input_definitions_sha256": "4c287d71f7db8f7d7d966710c73f73ecf330de1227b269511e576d3bc1620482",
                "input_market_sha256": "1ca1fa8eed557e8404654a129565f4c5a22a178bfc0afc1638b7e86f15351895",
            }
            chk["vectors"] = ["verify/verify_claimgate.py section A (patched definitions.py + market.py unit tests)"]

    ref_path = PROOFS / "refusing_checks" / "refusing-checks-marketing1.json"
    ref_path.write_text(json.dumps(ref, sort_keys=True, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {ref_path} ({len(bad_cases)} bad cases)")

    # 3. Write all 4 canonical *.proof.json manifests
    def fentry(rel: str) -> dict:
        p = PROOFS / rel
        h, n = sha_file(p)
        return {"bytes": n, "name": rel, "published": True, "sha256": h}

    pv_files = [
        fentry("program_and_vectors/marketing1_check.py"),
        fentry("program_and_vectors/vectors.json"),
        fentry("program_and_vectors/make_vectors.py"),
        fentry("program_and_vectors/run_vectors.py"),
        fentry("program_and_vectors/vector-pins.json"),
    ]
    pv_sha, _ = write_canon(PROOFS / "program_and_vectors.proof.json", {
        "category": "marketing/1",
        "files": pv_files,
        "item": "program_and_vectors",
        "netuid": None,
        "network": "finney",
        "note": "Deterministic marketing/1 pre-judge checker (roa.marketing1-check/1 with claim-grounding gate + semantic_review_required=true) and 61 test vectors with bit-for-bit report_sha256 pins.",
        "schema": "roa.category-proof/1",
        "version": 1,
    })

    rub_files = [fentry("rubric/rubric-marketing1.txt")]
    rub_sha, _ = write_canon(PROOFS / "rubric.proof.json", {
        "category": "marketing/1",
        "files": rub_files,
        "item": "rubric",
        "netuid": None,
        "network": "finney",
        "note": f"Scoring rubric text for marketing/1 ({rubric_len} B <= 2,000 B judge limit) requiring mandatory clause-by-clause semantic judge review. Its sha256 is rubric_sha256 in marketing/1 jobs.",
        "schema": "roa.category-proof/1",
        "version": 1,
    })

    gold_files = [
        fentry("gold_tasks/gold-marketing1.json"),
        fentry("gold_tasks/check_gold.py"),
    ]
    gold_sha, _ = write_canon(PROOFS / "gold_tasks.proof.json", {
        "category": "marketing/1",
        "count": len(gold["tasks"]),
        "files": gold_files,
        "item": "gold_tasks",
        "netuid": None,
        "network": "finney",
        "note": "Claim-gate set of 6 gold tasks (2 pass, 1 H1 prose contradiction, 1 H1 omitted-limitation semantic bypass, 1 H2 padding, 1 wrong-category fit=no) plus offline consistency verifier. Expand/privatise per Council policy before mainnet opening.",
        "schema": "roa.category-proof/1",
        "version": 1,
    })

    ref_files = [
        fentry("refusing_checks/refusing-checks-marketing1.json"),
        fentry("program_and_vectors/marketing1_check.py"),
        fentry("program_and_vectors/vectors.json"),
    ]
    ref_sha, _ = write_canon(PROOFS / "refusing_checks.proof.json", {
        "category": "marketing/1",
        "files": ref_files,
        "item": "refusing_checks",
        "netuid": None,
        "network": "finney",
        "note": f"Pre-judge refusing checks (incl. SC-FACT:ungrounded-claim, SC-FACT:contradicted-claim, and mandatory check='judges' gate) and {len(bad_cases)} bad-delivery refusal cases for marketing/1, pinned to roa.marketing1-check/1.",
        "schema": "roa.category-proof/1",
        "version": 1,
    })

    content_map = {}
    for lst in (pv_files, rub_files, gold_files, ref_files):
        for entry in lst:
            content_map[entry["name"]] = entry["sha256"]

    ph_sha, _ = write_canon(OUT / "PROOF-HASHES.json", {
        "category": "marketing/1",
        "checklist": {
            "gold_tasks": gold_sha,
            "program_and_vectors": pv_sha,
            "refusing_checks": ref_sha,
            "rubric": rub_sha,
        },
        "content_sha256": dict(sorted(content_map.items())),
        "netuid": None,
        "network": "finney",
        "schema": "roa.category-proof-hashes/1",
        "stage": "staged-post-mainnet-launch-claim-gate",
    })

    print("PROOF MANIFEST SHA-256s:")
    print(f"  program_and_vectors: {pv_sha}")
    print(f"  rubric:              {rub_sha}")
    print(f"  gold_tasks:          {gold_sha}")
    print(f"  refusing_checks:     {ref_sha}")
    print(f"  PROOF-HASHES.json:   {ph_sha}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
