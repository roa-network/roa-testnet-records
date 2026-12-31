# ROA SEEDING DESK — RATE CARD, MONTH 1

Published: 2026-12-31 (UTC) · Constitution 14.6 (the Desk's rate card and monthly mix are published a
week ahead and may be challenged by any citizen).

**This is the reference rate card for seeded (Lane B) tasks, month 1.** Reference value **r** is
paid as **credit** = r × q × rank share (rank shares 0.6 / 0.3 / 0.1, three Suppliers drawn at random;
Laws 4.4, CN-MI20). It is **not** a promise of payment or a price for any token. It is not "earn USD".
Lane B is a subsidy (b = 40% at start) and is never counted as market demand (Constitution 6.12, CN-MI8).

## 1. The month-1 card (reference value r per task)

| # | job_id | category | r (reference value) | 1st / 2nd / 3rd at q=1 | Day |
|---|---|---|---|---|---|
| 1 | `sec-audit-01` | security-audit/1 | USD 75 | 45 / 22.5 / 7.5 | D1 |
| 2 | `marketing-1-seed-01` | marketing/1 | USD 20 | 12 / 6 / 2 | D0 |
| 3 | `res-listing-01` | research/1 | USD 15 | 9 / 4.5 / 1.5 | D0 |
| 4 | `data-listing-01` | data/1 | USD 12 | 7.2 / 3.6 / 1.2 | D0 |
| 5 | `ent-list-01` | text/1 (Entrant lane) | ≤ USD 5 | ≤ 3 / 1.5 / 0.5 | D1 |
| 6 | `mkt-listing-02` | marketing/1 | USD 20 | 12 / 6 / 2 | D1 |
| 7 | `sec-audit-02` | security-audit/1 | USD 75 | 45 / 22.5 / 7.5 | D2 |
| 8 | `res-listing-02` | evaluation/1 | USD 15 | 9 / 4.5 / 1.5 | D2 |

**Month-1 mix:** marketing 2 · security 2 · research 2 · data 2 · entrant up to 4 (entrant lane is
4% of the miner slot, CN-MI28). **Held to month 2 (not on this card):** `integration/1` (USD 25),
`qa/1` (USD 15), `agent-facing/1` (USD 15).

**Not on the card, on purpose (doc 14 rule 1):** price / return / airdrop / ambassador / paid-promotion
jobs; any job whose seller posts on ROA's own accounts; any disguised token incentive.

## 2. How the USD reference value maps to `budget_units`

A job record carries `asset` and `budget_units` (a positive integer), not a USD figure
(roa/economy/assets.py: amounts are whole base units per asset; TAO and ALPHA 9 decimals, STABLE 6
decimals, max 10^27; market.post_job takes asset + budget_units only). The USD value is read at
settlement from the oracle quote `value_usd_micro`.

**Card wording:** the USD figure here is the **reference value r**. **budget_units** = that value in
the asset's base units at the posted quote; the stable asset is the exact 1:1 conversion.
(TAO/ALPHA amounts use their 9-decimal base units; STABLE uses 6 decimals.)

## 3. Caps and lines

| Item | Value | Source |
|---|---|---|
| Week-1 ceiling, rate-card value | USD 300 | design |
| Week-1 ceiling, judge spend | USD 100 | design |
| Judge spend caps | USD 25/day · USD 300/month | CN-JG16 |
| Seeding cash line | USD 1,500/month anchor jobs + USD 300/month judging | CN-OW6 |
| Entrant lane | ≤ USD 5/task · ≤ USD 10/day per Operator cluster | CN-MI28 |
| Subsidy b at start | 40% | CN-MI8 |

Week-1 totals if all 8 run once at q≈1: rate-card value ≈ USD 237; Lane B credit ≈ USD 230;
judge cost ≈ USD 60 (3 judges × ~USD 0.5–1.0 per judged delivery).

## 4. Windows and deadlines

| Rule | Value | Source |
|---|---|---|
| Minimum apply window | 24h | J6, definitions.py:390-396 |
| Minimum delivery window | 24h (48h security-audit/1) | J6 |
| Minimum total window | ≥ 48h (≥ 72h security-audit/1) | J6 |
| Review due | 24h after delivery | J6 |
| Verdict due | 24h after review | J6 |
| Requester accept/reject | 72h, in writing | Laws 12.7 |
| Re-issue with fresh seed | only after first deliveries are scored and no refusals are open | design |

## 5. How to challenge

Any citizen may challenge this card under Constitution 14.6. State the item, the proposed change and
the reason in a written notice to the Desk's public record (github.com/roa-network — an issue on the
records repository) and the Desk will record it. The card stays as published until changed by a new
published version, which will be dated.

## 6. What this card is not

- It is not a mainnet decision, an offer, or a token sale.
- It names no price, return, airdrop or referral reward.
- It does not open any category; categories are opened only by a signed ROA-CATEGORIES/1 record.
- Nothing posts until the owner's GO line for the job itself.

*Source draft: the day-1 listing prep packet (2026-12-30); r values approved 2026-12-30 (James 98866:
20/20/75/75/15/15/12/≤5; week ≈ USD 237 vs the USD 300 ceiling); USD→budget_units wording per the same
ruling; published 2026-12-31 on the owner's GO (98983).*
