# ROA Job Brief: marketing-1-seed-01 (STAGED — POST-MAINNET LAUNCH ONLY)

STATUS: STAGED FOR AFTER MAINNET LAUNCH. DO NOT POST UNTIL MAINNET LAUNCHED,
marketing/1 CODE MERGED, ROA-CATEGORIES/1 DECISION SIGNED, AND OWNER GIVES GO.

## Assignment
ROA is a Bittensor subnet building a job market with verifiable deliverables.
From ONLY the attached facts below, write:
(a) 3 short X posts (post-1..post-3, <= 280 chars each) announcing ROA's
    verifiable job-market architecture and mainnet launch milestone for
    Bittensor builders and miners;
(b) 1 five-post X thread (thread-1..thread-5, <= 280 chars each) explaining
    how miners, agents, and buyers work on ROA;
(c) 1 one-page positioning note (note-1, 600..3500 chars) for a developer
    audience explaining why ROA treats work as verifiable artefacts.

Deliverables are owner-reviewed draft artefacts ONLY. Do not promise viral
outcomes, engagement numbers, token prices/returns, direct posting on ROA
accounts, paid promotion, bots, or follow-back schemes.

## Attached Facts (cite by ID in fact_refs; no other numbers or URLs)
- F1: ROA is a Bittensor subnet building a job market with verifiable deliverables.
- F2: Two-keys rule (definitions.py): work earns credit only when two independent
  parties both say yes — customer acceptance (signed, or 72 hours of silence) AND
  a valid judge panel or deterministic program mark at or above the gate.
- F3: Seeded tasks are paid from the Treasury seed budget on the escrow rail and
  awarded by a fixed public draw rule (lowest ask wins; public random value breaks
  ties) so no operator can pick a favourite.
- F4: Every seeded task names an independent requester apart from the Desk key and
  not a member; a requester refusal stands unless upheld on appeal by at least 3 of
  5 distinct non-local tier-S judges.
- F5: Categories fail closed: none are open by default until a signed
  ROA-CATEGORIES/1 decision from the category signer pins 4 sha256 proofs
  (program_and_vectors, rubric, gold_tasks, refusing_checks).
- F6: Seeded and Entrant tasks enforce at least 24 hours for applications and
  24 hours for delivery (48 hours minimum total window).
- F7: Wrong-category flags (2 or more counted judges, at least 1 tier S) remain
  flag-only until a signed decision after at least 100 honest jobs with 1% or
  fewer false flags moves the category to enforced.
- F8: Deliverable-only marketing/1 jobs deliver structured JSON artefacts for owner
  review; the owner publishes from ROA's own accounts.

## Allowed URLs
- https://roa.network
- https://docs.roa.network

## Deliverable Format
Strict UTF-8 JSON object (<= 20,000 bytes, no floats, no duplicate keys) with
EXACT top-level keys: {"items", "plan", "rationale"} matching deliverable-schema.json.
