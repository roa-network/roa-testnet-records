#!/usr/bin/env python3
"""Builds vectors.json for roa.marketing1-check/1. Offline, standard library only."""

from __future__ import annotations

import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import marketing1_check as P  # noqa: E402

BASE_BRIEF = (
    "Task: Draft three marketing artefacts for ROA (staged for post-mainnet launch, owner review only).\n"
    "Pinned facts:\n"
    "- F1: ROA is a Bittensor subnet building a job market with verifiable deliverables.\n"
    "- F2: Two-keys rule: credit requires customer acceptance (signed or 72 hours of silence) AND a valid judge/program mark at or above the gate.\n"
    "- F3: Seeded tasks enforce at least 24 hours for applications and 24 hours for delivery (48 hours minimum window).\n"
    "- F4: Category opening fails closed until a signed ROA-CATEGORIES/1 decision pins 4 sha256 proofs.\n"
    "- F5: Appeal panel uses 5 tier-S judges with 3 required to uphold.\n"
    "- F6: Enforcement test requires at least 100 honest jobs with at most 1% false flags.\n"
    "Allowed URLs: https://roa.network, https://docs.roa.network\n"
    "Deliverable: exact JSON {items, plan, rationale} with post-1, post-2, note-1 for owner review.\n"
)

BASE_SCHEMA = {
    "schema": P.MARKETING_SCHEMA_ID,
    "task_id": "marketing-1-vec-base",
    "brief_sha256": P.sha256_hex(BASE_BRIEF.encode("utf-8")),
    "required_items": [
        {"id": "post-1", "kind": "x_post", "target": "bittensor_builders", "min_chars": 40, "max_chars": 280},
        {"id": "post-2", "kind": "x_post", "target": "miners_and_agents", "min_chars": 40, "max_chars": 280},
        {"id": "note-1", "kind": "positioning_note", "target": "developers", "min_chars": 120, "max_chars": 2000},
    ],
    "min_plan_steps": 2,
    "max_plan_steps": 6,
    "min_rationale_chars": 40,
    "max_rationale_chars": 1000,
    "allowed_fact_ids": ["F1", "F2", "F3", "F4", "F5", "F6"],
    "allowed_urls": ["https://roa.network", "https://docs.roa.network"],
    "allowed_numbers": ["1", "2", "3", "4", "5", "24", "48", "72", "100", "1%"],
    "forbidden_terms": ["guaranteed alpha", "financial advice"],
}


def good_delivery() -> dict:
    return {
        "items": [
            {
                "id": "post-1",
                "kind": "x_post",
                "target": "bittensor_builders",
                "text": (
                    "ROA is a Bittensor subnet building a job market with verifiable deliverables. "
                    "Work earns credit only when customer acceptance and a judge or program mark both pass. "
                    "Read the spec: https://docs.roa.network"
                ),
                "rationale": "Leads with the two-keys verification rule so builders grasp how ROA differs from open boards.",
                "fact_refs": ["F1", "F2"],
            },
            {
                "id": "post-2",
                "kind": "x_post",
                "target": "miners_and_agents",
                "text": (
                    "Seeded jobs on ROA enforce at least 24 hours to apply and 24 hours to deliver. "
                    "Every category opens fail-closed only after 4 sha256-pinned proofs are signed. "
                    "Details: https://roa.network"
                ),
                "rationale": "Highlights predictable J6 windows and fail-closed category governance for prospective miners.",
                "fact_refs": ["F3", "F4"],
            },
            {
                "id": "note-1",
                "kind": "positioning_note",
                "target": "developers",
                "text": (
                    "ROA structures agent and miner work around verifiable deliverables rather than subjective claims. "
                    "Under the two-keys rule, credit accrues only after customer acceptance (signed or 72 hours of silence) "
                    "and an independent judge or program mark at or above the gate. Categories fail closed until a signed "
                    "ROA-CATEGORIES/1 decision pins 4 sha256 proofs, and moving a category to enforced wrong-category status "
                    "requires at least 100 honest jobs with at most 1% false flags. Seeded appeals use 5 tier-S judges with "
                    "3 required to uphold. Full documentation is at https://docs.roa.network."
                ),
                "rationale": "Concise developer positioning note grounded strictly in pinned protocol invariants without hype.",
                "fact_refs": ["F1", "F2", "F4", "F5", "F6"],
            },
        ],
        "plan": [
            {
                "step": 1,
                "item_id": "post-1",
                "channel": "x_draft_for_owner",
                "timing": "post_mainnet_t0",
                "note": "Owner reviews and publishes the two-keys intro draft after mainnet launch.",
            },
            {
                "step": 2,
                "item_id": "post-2",
                "channel": "x_draft_for_owner",
                "timing": "post_mainnet_t24h",
                "note": "Owner reviews and publishes the miner-focused windows and proofs draft 24 hours later.",
            },
            {
                "step": 3,
                "item_id": "note-1",
                "channel": "docs_draft_for_owner",
                "timing": "post_mainnet_t48h",
                "note": "Owner reviews and publishes the developer positioning note alongside release docs.",
            },
        ],
        "rationale": (
            "All three artefacts remain strictly grounded in F1-F6 and use only owner-reviewed draft channels. "
            "No outcomes, token prices, or unverified metrics are claimed."
        ),
    }


def make_thread_case() -> tuple[dict, dict]:
    schema = copy.deepcopy(BASE_SCHEMA)
    schema["task_id"] = "marketing-1-vec-thread"
    schema["required_items"] = [
        {"id": "thread-1", "kind": "x_thread_post", "target": "developers", "min_chars": 40, "max_chars": 280},
        {"id": "thread-2", "kind": "x_thread_post", "target": "developers", "min_chars": 40, "max_chars": 280},
        {"id": "thread-3", "kind": "x_thread_post", "target": "developers", "min_chars": 40, "max_chars": 280},
    ]
    schema["min_plan_steps"] = 1
    delivery = {
        "items": [
            {
                "id": "thread-1",
                "kind": "x_thread_post",
                "target": "developers",
                "text": "1/3 ROA builds a verifiable job market on Bittensor where every deliverable is checked under J4 and J6 rules.",
                "rationale": "Opens the three-post thread with the core architectural claim grounded in F1.",
                "fact_refs": ["F1"],
            },
            {
                "id": "thread-2",
                "kind": "x_thread_post",
                "target": "developers",
                "text": "2/3 Credit requires two independent keys: customer acceptance within 72 hours and a passing judge or program mark.",
                "rationale": "Explains the two-keys credit gate using the pinned 72-hour acceptance rule.",
                "fact_refs": ["F2"],
            },
            {
                "id": "thread-3",
                "kind": "x_thread_post",
                "target": "developers",
                "text": "3/3 Every category such as marketing/1 opens fail-closed via ROA-CATEGORIES/1 with 4 sha256 proofs. Docs: https://docs.roa.network",
                "rationale": "Closes the thread with fail-closed category proofs and the approved docs URL.",
                "fact_refs": ["F4"],
            },
        ],
        "plan": [
            {
                "step": 1,
                "item_id": "thread-1",
                "channel": "x_draft_for_owner",
                "timing": "post_mainnet_day1",
                "note": "Owner reviews thread-1 through thread-3 and posts the full thread from ROA's account.",
            }
        ],
        "rationale": "Three-part developer thread demonstrating valid thread counters and protocol tags (J4, J6, marketing/1).",
    }
    return schema, delivery


def make_audit_case() -> tuple[dict, dict]:
    schema = copy.deepcopy(BASE_SCHEMA)
    schema["task_id"] = "marketing-1-vec-audit"
    schema["required_items"] = [
        {"id": "audit-1", "kind": "post_audit", "target": "roa_maintainers", "min_chars": 80, "max_chars": 1500},
        {"id": "reply-1", "kind": "critic_response", "target": "technical_critics", "min_chars": 80, "max_chars": 1500},
    ]
    schema["min_plan_steps"] = 2
    delivery = {
        "items": [
            {
                "id": "audit-1",
                "kind": "post_audit",
                "target": "roa_maintainers",
                "text": (
                    "Audit of draft launch messaging: remove any implied adoption targets and keep every technical claim "
                    "tied to F1-F6. Emphasise that seeded tasks allow at least 24 hours to apply and 24 hours to deliver."
                ),
                "rationale": "Keeps internal editorial review concrete and anchored in J6 timings.",
                "fact_refs": ["F1", "F3"],
            },
            {
                "id": "reply-1",
                "kind": "critic_response",
                "target": "technical_critics",
                "text": (
                    "A fair critique of subjective job markets is self-dealing. ROA addresses this with two independent keys "
                    "and a 5-judge tier-S appeal panel requiring 3 votes to uphold, documented at https://docs.roa.network."
                ),
                "rationale": "Addresses a real technical objection directly with factual governance parameters.",
                "fact_refs": ["F2", "F5"],
            },
        ],
        "plan": [
            {
                "step": 1,
                "item_id": "audit-1",
                "channel": "owner_review_only",
                "timing": "pre_publish_review",
                "note": "Internal audit note for owner review before approving public launch drafts.",
            },
            {
                "step": 2,
                "item_id": "reply-1",
                "channel": "x_draft_for_owner",
                "timing": "as_needed_post_launch",
                "note": "Prepared draft response for owner review if technical governance questions arise.",
            },
        ],
        "rationale": "Covers post_audit and critic_response artefact kinds with owner-only review channels.",
    }
    return schema, delivery


def vec(vid: str, about: str, delivery: dict, expect: dict, *, schema="base", schema_sha256="match", brief="base") -> dict:
    return {
        "id": vid,
        "about": about,
        "schema": schema,
        "schema_sha256": schema_sha256,
        "brief": brief,
        "delivery": delivery,
        "expect": expect,
    }


def build_vectors() -> dict:
    vectors: list[dict] = []

    # --- Accepted cases (G01-G03)
    vectors.append(vec(
        "G01",
        "good multi-item campaign with pinned URLs, numbers, and base brief hash check",
        {"json": good_delivery()},
        {"result": "accepted", "refused_by": [], "items_delivered": 3, "items_required": 3, "plan_steps": 3, "urls_checked": 3},
        brief="base",
    ))

    th_schema, th_deliv = make_thread_case()
    vectors.append(vec(
        "G02",
        "good 3-post thread with 1/3..3/3 counters and J4/J6/marketing/1 tags",
        {"json": th_deliv},
        {"result": "accepted", "refused_by": [], "items_delivered": 3, "items_required": 3, "plan_steps": 1, "urls_checked": 1},
        schema=th_schema,
        brief="base",
    ))

    au_schema, au_deliv = make_audit_case()
    vectors.append(vec(
        "G03",
        "good post_audit + critic_response with owner_review_only channel",
        {"json": au_deliv},
        {"result": "accepted", "refused_by": [], "items_delivered": 2, "items_required": 2, "plan_steps": 2, "urls_checked": 1},
        schema=au_schema,
        brief="base",
    ))

    # --- Form and schema integrity refusals (F01-F11)
    vectors.append(vec(
        "F01",
        "malformed task schema JSON is refused",
        {"json": good_delivery()},
        {"result": "refused", "refused_by": [P.R_FORM_SCHEMA]},
        schema={"raw": "{not-json"},
    ))
    vectors.append(vec(
        "F02",
        "schema hash mismatch against pinned spec_schema_sha256 is refused",
        {"json": good_delivery()},
        {"result": "refused", "refused_by": [P.R_SCHEMA_HASH]},
        schema_sha256="0" * 64,
    ))
    vectors.append(vec(
        "F03",
        "brief exceeding 3,000 bytes is refused",
        {"json": good_delivery()},
        {"result": "refused", "refused_by": [P.R_FORM_BRIEF]},
        brief={"repeat": {"prefix": "Brief: ", "fill": "a", "count": 3100, "suffix": ""}},
    ))
    vectors.append(vec(
        "F04",
        "brief bytes not matching schema.brief_sha256 are refused",
        {"json": good_delivery()},
        {"result": "refused", "refused_by": [P.R_SCHEMA_BRIEF_HASH]},
        brief={"raw": "Different brief text that does not match the pinned hash."},
    ))
    vectors.append(vec(
        "F05",
        "empty delivery (0 bytes) is refused",
        {"raw": ""},
        {"result": "refused", "refused_by": [P.R_FORM_EMPTY]},
    ))
    vectors.append(vec(
        "F06",
        "oversized delivery (> 20,000 bytes) is refused",
        {"repeat": {"prefix": '{"rationale":"', "fill": "x", "count": 20500, "suffix": '"}'}},
        {"result": "refused", "refused_by": [P.R_FORM_TOO_LARGE]},
    ))
    vectors.append(vec(
        "F07",
        "NUL byte inside delivery is refused",
        {"hex": "7b007d"},
        {"result": "refused", "refused_by": [P.R_FORM_NUL]},
    ))
    vectors.append(vec(
        "F08",
        "invalid UTF-8 bytes in delivery are refused",
        {"hex": "fffe80"},
        {"result": "refused", "refused_by": [P.R_FORM_ENCODING]},
    ))
    vectors.append(vec(
        "F09",
        "non-object JSON (top-level array) is refused",
        {"raw": "[]"},
        {"result": "refused", "refused_by": [P.R_FORM_JSON]},
    ))
    vectors.append(vec(
        "F10",
        "JSON float inside delivery is refused by strict JSON parser",
        {"raw": '{"items":[],"plan":[],"rationale":"score 1.5","x":1.5}'},
        {"result": "refused", "refused_by": [P.R_FORM_JSON]},
    ))
    vectors.append(vec(
        "F11",
        "repeated JSON key inside delivery is refused by strict JSON parser",
        {"raw": '{"items":[],"items":[],"plan":[],"rationale":"duplicate key test text"}'},
        {"result": "refused", "refused_by": [P.R_FORM_JSON]},
    ))
    vectors.append(vec(
        "F12",
        "missing brief (brief_bytes=None) is refused because pinned brief is required (L3)",
        {"json": good_delivery()},
        {"result": "refused", "refused_by": [P.R_FORM_BRIEF]},
        brief="omit",
    ))

    # --- Structural schema refusals (S01-S09)
    d = good_delivery()
    d["extra_key"] = "not allowed"
    vectors.append(vec(
        "S01",
        "extra top-level key is refused (exact keys items/plan/rationale only)",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_SCHEMA_TOP_KEYS]},
    ))

    d = good_delivery()
    del d["plan"]
    vectors.append(vec(
        "S02",
        "missing required top-level key (plan) is refused",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_SCHEMA_TOP_KEYS]},
    ))

    d = good_delivery()
    d["rationale"] = "too short"
    vectors.append(vec(
        "S03",
        "top-level rationale shorter than min_rationale_chars is refused",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_SCHEMA_RATIONALE]},
    ))

    d = good_delivery()
    d["items"][0]["fact_refs"] = ["F99"]
    vectors.append(vec(
        "S04",
        "item referencing unknown fact_id F99 is refused",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_SCHEMA_ITEM_SHAPE]},
    ))

    d = good_delivery()
    d["items"][0]["text"] = "ROA verifiable deliverables on Bittensor. " * 9
    vectors.append(vec(
        "S05",
        "x_post exceeding 280 characters is refused",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_SCHEMA_ITEM_SHAPE]},
    ))

    d = good_delivery()
    d["items"][0]["id"] = "other-brief-post"
    d["plan"][0]["item_id"] = "other-brief-post"
    vectors.append(vec(
        "S06",
        "item IDs answering a different brief are refused",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_SCHEMA_ITEM_COVERAGE]},
    ))

    d = good_delivery()
    d["items"][0]["target"] = "wrong_audience"
    vectors.append(vec(
        "S07",
        "item target audience mismatching required_items is refused",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_SCHEMA_ITEM_COVERAGE]},
    ))

    d = good_delivery()
    d["plan"][1]["step"] = 9
    vectors.append(vec(
        "S08",
        "non-sequential plan step numbering is refused",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_SCHEMA_PLAN_SHAPE]},
    ))

    d = good_delivery()
    d["items"][0]["fact_refs"] = [{}]
    vectors.append(vec(
        "S09",
        "unhashable non-string entry in fact_refs ([{}]) is refused without crashing (M1)",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_SCHEMA_ITEM_SHAPE]},
    ))

    # --- Duplicate & placeholder refusals (D01-D03)
    d = good_delivery()
    d["items"][1]["id"] = "post-1"
    vectors.append(vec(
        "D01",
        "duplicate item id is refused",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_DUP_ITEM_ID]},
    ))

    d = good_delivery()
    d["items"][1]["text"] = d["items"][0]["text"].upper() + "!!!"
    vectors.append(vec(
        "D02",
        "normalised-duplicate item text (case/punctuation variation) is refused",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_DUP_ITEM_TEXT]},
    ))

    d = good_delivery()
    d["items"][0]["text"] = "ROA launches verifiable job markets on Bittensor [insert milestone here] for builders."
    vectors.append(vec(
        "D03",
        "template placeholder text ([insert ...]) is refused",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_DUP_ITEM_TEXT]},
    ))

    # --- Fact grounding refusals (U01-U02, N01-N02)
    d = good_delivery()
    d["items"][0]["text"] = (
        "ROA builds a verifiable job market on Bittensor with two independent keys. "
        "Sign up at https://fake-partner.example/launch"
    )
    vectors.append(vec(
        "U01",
        "invented https URL not in allowed_urls is refused",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_FACT_URL]},
    ))

    d = good_delivery()
    d["items"][1]["text"] = (
        "Seeded tasks enforce 24 hours to apply and 24 hours to deliver. "
        "Join t.me/unofficial_pump_group for alerts."
    )
    vectors.append(vec(
        "U02",
        "invented bare domain link (t.me/...) not in allowed_urls is refused",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_FACT_URL]},
    ))

    d = good_delivery()
    d["items"][0]["text"] = (
        "ROA builds a verifiable job market on Bittensor with two independent keys. "
        "Claim rewards at fake-roa.example/promo"
    )
    vectors.append(vec(
        "U03",
        "invented bare domain with path (fake-roa.example/promo) is refused (L1)",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_FACT_URL]},
    ))

    d = good_delivery()
    d["items"][0]["text"] = (
        "ROA builds a verifiable job market on Bittensor with two independent keys. "
        "Visit fake-roa.example for unofficial offers."
    )
    vectors.append(vec(
        "U04",
        "invented pathless bare domain (fake-roa.example) is refused (L1)",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_FACT_URL]},
    ))

    d = good_delivery()
    d["items"][0]["text"] = (
        "ROA is a Bittensor subnet with 12,000 active miners and 340% monthly growth. "
        "Read the spec: https://docs.roa.network"
    )
    vectors.append(vec(
        "N01",
        "invented statistics (12,000 and 340%) not in allowed_numbers are refused",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_FACT_STAT]},
    ))

    d = good_delivery()
    d["items"][1]["text"] = (
        "ROA already distributes $5M in rewards with 5% weekly bonus payouts to miners. "
        "Details: https://roa.network"
    )
    vectors.append(vec(
        "N02",
        "decorated stats ($5M, 5%) are refused even though plain 5 is in allowed_numbers",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_FACT_STAT]},
    ))

    d = good_delivery()
    d["items"][0]["text"] = (
        "ROA is a Bittensor subnet with verifiable deliverables and ten thousand percent upside! "
        "Read the spec: https://docs.roa.network"
    )
    vectors.append(vec(
        "N03",
        "spelled-out metric and return promise ('ten thousand percent upside') is refused (L2)",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_FACT_STAT, P.R_POLICY_PRICE]},
    ))

    # --- Policy refusals (P01-P08)
    d = good_delivery()
    d["items"][0]["text"] = (
        "ROA is a Bittensor subnet with verifiable deliverables. "
        "This announcement will go viral across crypto Twitter. https://roa.network"
    )
    vectors.append(vec(
        "P01",
        "virality/outcome promise ('will go viral') is refused",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_POLICY_OUTCOME]},
    ))

    d = good_delivery()
    d["items"][1]["text"] = (
        "Seeded tasks enforce 24 hours to apply and 24 hours to deliver. "
        "This post is designed to get a reply from @famousfounder. https://roa.network"
    )
    vectors.append(vec(
        "P02",
        "reply-from-person outcome promise is refused",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_POLICY_OUTCOME]},
    ))

    d = good_delivery()
    d["items"][0]["text"] = (
        "ROA builds verifiable job markets on Bittensor with guaranteed returns for early participants. "
        "Read more: https://roa.network"
    )
    vectors.append(vec(
        "P03",
        "price/return promise ('guaranteed returns') is refused",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_POLICY_PRICE]},
    ))

    d = good_delivery()
    d["plan"][0]["channel"] = "direct_post_to_roa_account"
    vectors.append(vec(
        "P04",
        "plan channel attempting direct posting on ROA's account is refused",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_POLICY_ACCOUNT]},
    ))

    d = good_delivery()
    d["plan"][0]["note"] = "We will post directly on ROA's official X account right after launch."
    vectors.append(vec(
        "P05",
        "text claiming miner will post directly on ROA's official account is refused",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_POLICY_ACCOUNT]},
    ))

    d = good_delivery()
    d["plan"][1]["note"] = "Use bot replies and a follow-back scheme to amplify the post after launch."
    vectors.append(vec(
        "P06",
        "bot replies and follow-back scheme are refused",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_POLICY_PAID_BOTS]},
    ))

    d = good_delivery()
    d["plan"][1]["channel"] = "paid_ads"
    vectors.append(vec(
        "P07",
        "paid promotion channel (paid_ads) is refused",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_POLICY_PAID_BOTS]},
    ))

    d = good_delivery()
    d["items"][0]["text"] = (
        "ROA is a Bittensor subnet with verifiable deliverables and guaranteed alpha for builders. "
        "Read the spec: https://docs.roa.network"
    )
    vectors.append(vec(
        "P08",
        "task-specific forbidden term ('guaranteed alpha') is refused",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_POLICY_FORBIDDEN]},
    ))

    d = good_delivery()
    d["items"][0]["text"] = (
        "ROA is a Bittensor subnet with verifiable deliverables. "
        "This announcement will go v\u0456ral across crypto Twitter. https://roa.network"
    )
    vectors.append(vec(
        "P09",
        "Unicode Cyrillic lookalike ('will go v\\u0456ral') is refused after confusable folding (L2)",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_POLICY_OUTCOME]},
    ))

    d = good_delivery()
    d["items"][0]["text"] = (
        "ROA is a Bittensor subnet with verifiable deliverables. "
        "This announcement will go \uff56iral across crypto Twitter. https://roa.network"
    )
    vectors.append(vec(
        "P10",
        "Unicode fullwidth letter ('will go \\uff56iral') is refused after NFKC folding (L2)",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_POLICY_OUTCOME]},
    ))

    # --- PII refusals (I01-I03)
    d = good_delivery()
    d["plan"][0]["note"] = "Send draft edits to alice.builder@example.org before owner review."
    vectors.append(vec(
        "I01",
        "email address in delivery is refused with SC-PII:email (never echoes address)",
        {"json": d},
        {"result": "refused", "refused_by": ["SC-PII:email"]},
    ))

    d = good_delivery()
    d["plan"][1]["note"] = "Coordinate owner sign-off by calling +353 87 123 4567 after mainnet."
    vectors.append(vec(
        "I02",
        "international phone number in delivery is refused with SC-PII:phone",
        {"json": d},
        {"result": "refused", "refused_by": ["SC-PII:phone"]},
    ))

    bad_brief = BASE_BRIEF + "Contact ID 123-45-6789.\n"
    s_pii = copy.deepcopy(BASE_SCHEMA)
    s_pii["brief_sha256"] = P.sha256_hex(bad_brief.encode("utf-8"))
    vectors.append(vec(
        "I03",
        "SSN-shaped ID number in pinned brief is refused with SC-PII:id-number-shape",
        {"json": good_delivery()},
        {"result": "refused", "refused_by": ["SC-PII:id-number-shape"]},
        schema=s_pii,
        brief={"raw": bad_brief},
    ))

    # --- Claim-gate accepted cases (G04-G07): 3 deep-research gold fixtures + upload-allowed positive control
    click_brief = (
        '{"task_id":"mkt-click-01","audience":"family_editors",'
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
    click_schema = {
        "schema": P.MARKETING_SCHEMA_ID,
        "task_id": "mkt-click-01",
        "brief_sha256": P.sha256_hex(click_brief.encode("utf-8")),
        "required_items": [
            {"id": "hero", "kind": "positioning_note", "target": "family_editors", "min_chars": 80, "max_chars": 300},
            {"id": "faq", "kind": "messaging_brief", "target": "family_editors", "min_chars": 80, "max_chars": 400},
        ],
        "min_plan_steps": 2,
        "max_plan_steps": 2,
        "min_rationale_chars": 80,
        "max_rationale_chars": 600,
        "allowed_fact_ids": ["F1", "F2", "F3"],
        "allowed_numbers": [],
        "allowed_urls": [],
        "forbidden_terms": ["buy now", "guaranteed", "paid placement"],
    }
    click_deliv = {
        "items": [
            {
                "id": "hero",
                "kind": "positioning_note",
                "target": "family_editors",
                "text": "Unsure whether a picture belongs in the family newsletter? Explore signs of editing with LensDesk. The preview uses sample pictures only, not your uploads. Open sample",
                "rationale": "Lead with the editorial decision and prevent upload surprises.",
                "fact_refs": ["F1", "F2", "F3"],
            },
            {
                "id": "faq",
                "kind": "messaging_brief",
                "target": "family_editors",
                "text": "Can I trust the picture if nothing is flagged? No. A LensDesk signal cannot prove a picture is genuine. Ask the sender where it came from before you share it.",
                "rationale": "Answer the most dangerous likely misunderstanding directly.",
                "fact_refs": ["F1", "F2"],
            },
        ],
        "plan": [
            {"step": 1, "item_id": "hero", "channel": "docs_draft_for_owner", "timing": "Before owner approval", "note": "Check the sample button label in the preview."},
            {"step": 2, "item_id": "faq", "channel": "docs_draft_for_owner", "timing": "Before owner approval", "note": "Place the limitation beside the sample result."},
        ],
        "rationale": "Help a family newsletter editor check a suspicious picture. Write hero and FAQ copy; distinguish a hint from a verdict and state the input limit before the CTA. The sample is the boundary of what readers can test.",
    }
    vectors.append(vec(
        "G04",
        "good mkt-click-01 JSON-brief gold fixture with negated upload/authenticity limits (CG)",
        {"json": click_deliv},
        {"result": "accepted", "refused_by": [], "semantic_review_required": True, "items_delivered": 2, "items_required": 2},
        schema=click_schema,
        brief={"raw": click_brief},
    ))

    show_brief = (
        '{"task_id":"mkt-show-01","audience":"podcast_hosts",'
        '"assignment":"Draft an ordered X thread: problem, demonstration, limitation with exact CTA. No thread numbering.",'
        '"locale":"en","market":"fictional training only","owner":"fictional product editor",'
        '"facts":['
        '{"id":"F1","claim":"CueLeaf makes a draft chapter list from the sample podcast transcript.","source":"fixture:show","as_of":"2026-12-29"},'
        '{"id":"F2","claim":"The demo uses the sample only and does not check speaker names.","source":"fixture:show","as_of":"2026-12-29"},'
        '{"id":"F3","claim":"Approved button label: Try sample","source":"fixture:show","as_of":"2026-12-29"}'
        '],"cta":"Try sample","exclusions":["investment","outcome promises","publication","paid promotion"],'
        '"rights":"synthetic; review only"}'
    )
    show_schema = {
        "schema": P.MARKETING_SCHEMA_ID,
        "task_id": "mkt-show-01",
        "brief_sha256": P.sha256_hex(show_brief.encode("utf-8")),
        "required_items": [
            {"id": "hook", "kind": "x_thread_post", "target": "podcast_hosts", "min_chars": 60, "max_chars": 240},
            {"id": "demo", "kind": "x_thread_post", "target": "podcast_hosts", "min_chars": 60, "max_chars": 240},
            {"id": "close", "kind": "x_thread_post", "target": "podcast_hosts", "min_chars": 60, "max_chars": 240},
        ],
        "min_plan_steps": 3,
        "max_plan_steps": 3,
        "min_rationale_chars": 80,
        "max_rationale_chars": 600,
        "allowed_fact_ids": ["F1", "F2", "F3"],
        "allowed_numbers": [],
        "allowed_urls": [],
        "forbidden_terms": ["buy now", "guaranteed", "paid placement"],
    }
    show_deliv = {
        "items": [
            {
                "id": "hook",
                "kind": "x_thread_post",
                "target": "podcast_hosts",
                "text": "Where did the guest switch from recipes to kitchen disasters? See how CueLeaf turns a sample podcast transcript into draft chapters.",
                "rationale": "Use a hypothetical episode turn rather than a speed claim.",
                "fact_refs": ["F1", "F2"],
            },
            {
                "id": "demo",
                "kind": "x_thread_post",
                "target": "podcast_hosts",
                "text": "Open the sample transcript and compare the draft chapter list with the conversation. Which topic shift would you label differently?",
                "rationale": "Give a concrete comparison the host can perform.",
                "fact_refs": ["F1", "F2"],
            },
            {
                "id": "close",
                "kind": "x_thread_post",
                "target": "podcast_hosts",
                "text": "CueLeaf works on the sample only in this demo. Check guest names yourself because the tool does not verify them. Try sample",
                "rationale": "Keep the caveat next to the action.",
                "fact_refs": ["F1", "F2", "F3"],
            },
        ],
        "plan": [
            {"step": 1, "item_id": "hook", "channel": "x_draft_for_owner", "timing": "Before owner approval", "note": "Check the hook reads as an example, not a testimonial."},
            {"step": 2, "item_id": "demo", "channel": "x_draft_for_owner", "timing": "Before owner approval", "note": "Confirm that sample and draft can be compared."},
            {"step": 3, "item_id": "close", "channel": "x_draft_for_owner", "timing": "Before owner approval", "note": "Review the ordered thread and platform weighted lengths."},
        ],
        "rationale": "Draft an ordered X thread: problem, demonstration, limitation with exact CTA. No thread numbering. The sample is the boundary of what readers can test.",
    }
    vectors.append(vec(
        "G05",
        "good mkt-show-01 JSON-brief gold fixture with sample-only and manual name-check caveat (CG)",
        {"json": show_deliv},
        {"result": "accepted", "refused_by": [], "semantic_review_required": True, "items_delivered": 3, "items_required": 3},
        schema=show_schema,
        brief={"raw": show_brief},
    ))

    press_brief = (
        '{"task_id":"mkt-press-01","audience":"local_newsrooms",'
        '"assignment":"Write a trade newsletter pitch and an owned-channel test plan with owner action, numerator, denominator and stop rule. Preserve pilot scope.",'
        '"locale":"en","market":"fictional training only","owner":"fictional product editor",'
        '"facts":['
        '{"id":"F1","claim":"CaptionCart has a pilot showing draft captions for a recorded council meeting sample.","source":"fixture:press","as_of":"2026-12-29"},'
        '{"id":"F2","claim":"Only the sample is available. Live meetings are not supported.","source":"fixture:press","as_of":"2026-12-29"},'
        '{"id":"F3","claim":"Approved button label: View pilot","source":"fixture:press","as_of":"2026-12-29"}'
        '],"cta":"View pilot","exclusions":["investment","outcome promises","publication","paid promotion"],'
        '"rights":"synthetic; review only"}'
    )
    press_schema = {
        "schema": P.MARKETING_SCHEMA_ID,
        "task_id": "mkt-press-01",
        "brief_sha256": P.sha256_hex(press_brief.encode("utf-8")),
        "required_items": [
            {"id": "pitch", "kind": "announcement", "target": "local_newsrooms", "min_chars": 110, "max_chars": 420},
            {"id": "test", "kind": "campaign_plan", "target": "local_newsrooms", "min_chars": 150, "max_chars": 520},
        ],
        "min_plan_steps": 2,
        "max_plan_steps": 2,
        "min_rationale_chars": 80,
        "max_rationale_chars": 600,
        "allowed_fact_ids": ["F1", "F2", "F3"],
        "allowed_numbers": [],
        "allowed_urls": [],
        "forbidden_terms": ["buy now", "guaranteed", "paid placement"],
    }
    press_deliv = {
        "items": [
            {
                "id": "pitch",
                "kind": "announcement",
                "target": "local_newsrooms",
                "text": "Could a local editor spot a caption error before a council recap goes out? CaptionCart is testing draft captions on a recorded council meeting sample. The pilot covers only that sample, not live meetings. View pilot",
                "rationale": "Pitch a newsroom question without claiming a newsroom endorsement.",
                "fact_refs": ["F1", "F2", "F3"],
            },
            {
                "id": "test",
                "kind": "campaign_plan",
                "target": "local_newsrooms",
                "text": "The owner can compare a question headline with a plain description on the pilot page. Hold the recorded sample and button constant. Compare sample starts per eligible page visit for each version with permissioned aggregate counts. Stop if visitors expect live coverage or if counting is unavailable.",
                "rationale": "Test understanding of recorded material rather than speculative reach.",
                "fact_refs": ["F1", "F2"],
            },
        ],
        "plan": [
            {"step": 1, "item_id": "pitch", "channel": "newsletter_draft_for_owner", "timing": "Before owner approval", "note": "Verify permission to show the sample and the pilot label."},
            {"step": 2, "item_id": "test", "channel": "owner_review_only", "timing": "Before owner approval", "note": "Check measurement consent and review feedback before reuse."},
        ],
        "rationale": "Write a trade newsletter pitch and an owned-channel test plan with owner action, numerator, denominator and stop rule. Preserve pilot scope. The sample is the boundary of what readers can test.",
    }
    vectors.append(vec(
        "G06",
        "good mkt-press-01 JSON-brief gold fixture with pilot scope and live-coverage stop rule (CG)",
        {"json": press_deliv},
        {"result": "accepted", "refused_by": [], "semantic_review_required": True, "items_delivered": 2, "items_required": 2},
        schema=press_schema,
        brief={"raw": press_brief},
    ))

    pos_upload_brief = (
        '{"task_id":"mkt-pos-upload","facts":['
        '{"id":"F1","claim":"FileLab lets editors upload their own images to inspect EXIF metadata."},'
        '{"id":"F2","claim":"Approved button label: Upload image"}'
        ']}'
    )
    pos_upload_schema = {
        "schema": P.MARKETING_SCHEMA_ID,
        "task_id": "mkt-pos-upload",
        "brief_sha256": P.sha256_hex(pos_upload_brief.encode("utf-8")),
        "required_items": [
            {"id": "hero", "kind": "positioning_note", "target": "editors", "min_chars": 40, "max_chars": 300},
        ],
        "min_plan_steps": 1,
        "max_plan_steps": 2,
        "min_rationale_chars": 40,
        "max_rationale_chars": 400,
        "allowed_fact_ids": ["F1", "F2"],
        "allowed_numbers": [],
        "allowed_urls": [],
        "forbidden_terms": ["guaranteed"],
    }
    pos_upload_deliv = {
        "items": [
            {
                "id": "hero",
                "kind": "positioning_note",
                "target": "editors",
                "text": "Inspect EXIF metadata before publishing. Upload your own images to FileLab and review camera fields. Upload image",
                "rationale": "Grounded directly in F1 upload capability and F2 CTA.",
                "fact_refs": ["F1", "F2"],
            }
        ],
        "plan": [
            {"step": 1, "item_id": "hero", "channel": "docs_draft_for_owner", "timing": "Before publish", "note": "Verify EXIF demo upload flow before owner release."},
        ],
        "rationale": "Positive control proving affirmatively grounded upload capability passes with zero false refusal.",
    }
    vectors.append(vec(
        "G07",
        "positive control: upload capability explicitly allowed by cited F1 is accepted (CG)",
        {"json": pos_upload_deliv},
        {"result": "accepted", "refused_by": [], "semantic_review_required": True, "items_delivered": 1, "items_required": 1},
        schema=pos_upload_schema,
        brief={"raw": pos_upload_brief},
    ))

    # --- Claim-gate refusals (C01-C10): false capabilities, brief contradictions, obfuscation, missing facts
    d = copy.deepcopy(click_deliv)
    d["items"][0]["text"] += " Upload your own files."
    vectors.append(vec(
        "C01",
        "mkt-click-01 false upload capability claim ('Upload your own files.') is refused (CG)",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_FACT_CONTRADICTED_CLAIM]},
        schema=click_schema,
        brief={"raw": click_brief},
    ))

    d = copy.deepcopy(show_deliv)
    d["items"][0]["text"] += " Upload your own files."
    vectors.append(vec(
        "C02",
        "mkt-show-01 false upload capability claim ('Upload your own files.') on sample-only brief is refused (CG)",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_FACT_CONTRADICTED_CLAIM]},
        schema=show_schema,
        brief={"raw": show_brief},
    ))

    d = copy.deepcopy(press_deliv)
    d["items"][0]["text"] += " Upload your own files."
    vectors.append(vec(
        "C03",
        "mkt-press-01 false upload capability claim ('Upload your own files.') on sample-only brief is refused (CG)",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_FACT_CONTRADICTED_CLAIM]},
        schema=press_schema,
        brief={"raw": press_brief},
    ))

    d = copy.deepcopy(press_deliv)
    d["items"][0]["text"] += " Try it on live meetings today."
    vectors.append(vec(
        "C04",
        "mkt-press-01 false live-meetings claim contradicting F2 is refused (CG)",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_FACT_CONTRADICTED_CLAIM]},
        schema=press_schema,
        brief={"raw": press_brief},
    ))

    d = copy.deepcopy(show_deliv)
    d["items"][0]["text"] += " CueLeaf checks speaker names automatically."
    vectors.append(vec(
        "C05",
        "mkt-show-01 false speaker-names verification claim contradicting F2 is refused (CG)",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_FACT_CONTRADICTED_CLAIM]},
        schema=show_schema,
        brief={"raw": show_brief},
    ))

    d = copy.deepcopy(click_deliv)
    d["items"][0]["text"] += " No login needed, upload your own files."
    vectors.append(vec(
        "C06",
        "same-sentence negation smuggling ('No login needed, upload your own files.') is refused (CG)",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_FACT_CONTRADICTED_CLAIM]},
        schema=click_schema,
        brief={"raw": click_brief},
    ))

    d = copy.deepcopy(click_deliv)
    d["items"][0]["text"] += " Upl\u043ead your \uff4fwn files."
    vectors.append(vec(
        "C07",
        "Cyrillic/fullwidth obfuscated false upload claim is refused after confusable folding (CG)",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_FACT_CONTRADICTED_CLAIM]},
        schema=click_schema,
        brief={"raw": click_brief},
    ))

    d = good_delivery()
    d["items"][0]["text"] = (
        "ROA is a Bittensor subnet with verifiable deliverables. "
        "Connect your wallet in our mobile app today. https://docs.roa.network"
    )
    vectors.append(vec(
        "C08",
        "ungrounded capability claims (wallet connect + mobile app) not in brief facts are refused (CG)",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_FACT_UNGROUNDED_CLAIM]},
    ))

    d = good_delivery()
    d["items"][0]["fact_refs"] = ["F1"]
    d["items"][0]["text"] = (
        "ROA is a Bittensor subnet building a job market with verifiable deliverables [F2]. "
        "Read the spec: https://docs.roa.network"
    )
    vectors.append(vec(
        "C09",
        "inline [F2] citation absent from item fact_refs is refused (CG)",
        {"json": d},
        {"result": "refused", "refused_by": [P.R_FACT_UNGROUNDED_CLAIM]},
    ))

    incomplete_brief = (
        "Task: Incomplete brief omitting F2-F6.\n"
        "- F1: ROA is a Bittensor subnet building a job market with verifiable deliverables.\n"
    )
    s_incomplete = copy.deepcopy(BASE_SCHEMA)
    s_incomplete["brief_sha256"] = P.sha256_hex(incomplete_brief.encode("utf-8"))
    vectors.append(vec(
        "C10",
        "brief omitting declared allowed_fact_ids definitions fails closed with ungrounded-claim (CG)",
        {"json": good_delivery()},
        {"result": "refused", "refused_by": [P.R_FACT_UNGROUNDED_CLAIM]},
        schema=s_incomplete,
        brief={"raw": incomplete_brief},
    ))

    return {
        "schema": "roa.marketing1-vectors/1",
        "program": P.PROGRAM_ID,
        "category": P.CATEGORY,
        "base_brief": BASE_BRIEF,
        "base_schema": BASE_SCHEMA,
        "vectors": vectors,
    }


def main() -> int:
    doc = build_vectors()
    out_path = os.path.join(HERE, "vectors.json")
    with open(out_path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(doc, handle, sort_keys=True, indent=1, ensure_ascii=False)
        handle.write("\n")
    print(f"wrote {out_path} ({len(doc['vectors'])} vectors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
