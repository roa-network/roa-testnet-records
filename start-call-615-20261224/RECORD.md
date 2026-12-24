# ROA testnet record — start-call day on testnet subnet 615 (2026-12-24)

Network: Bittensor testnet, subnet 615. Date: 2026-12-24.

This is the record of the day the 615 testnet gate chain closed: one seeded data/1 task was awarded,
delivered and scored; the day-5 evidence was anchored on chain with the 5FZK anchor hotkey; the
validation start record was built and signed with both keys (record-signer + operator), and
validation_start was set for 2026-12-25 (UTC).

Every value below is a testnet value. Testnet TAO has no value. Nothing here is a mainnet decision.

## Day chain (all times UTC, 2026-12-24)

| step | value |
|---|---|
| job | data1-seed-03-r3 (data/1 seeded task, data.check/1) |
| bid record sha256 | 1f20d963593d41369bbffb99f9021a17ff0e66b051f71f34cb77c3476c5876b3 |
| award record sha256 | a6c9e2770f9e66693dcb91a1239a8794d4bad677fb57e774ebb14700b17dc832 |
| award_utc | 2026-12-24T16:20:15Z (award_units 5,000,000; supplier 5Cr8nao…uid 34) |
| delivery record sha256 | ce610d20f3dd3b288da30f90a63b1e2c08ce10f47070de98202b4dba16be32d0 |
| delivery_sha256 (answer bytes) | 1af56ded0af3ca011ba9a002307f58364e283d5231089a9145c02d02762bb212 |
| verdict record sha256 | f83cfde077d578002e88bd13fd9b0e1b1f199f643dec4cd7b8cb41d452af21b9 |
| verdict | quality_bp 10000, method program, proof_sha256 09a12d079893750c7aa524a0f264de4ef6dfd7e1aa58644445775302ebcd40a5, verdict_utc 2026-12-24T16:25:24Z |
| day | 2026-12-23 (day_number 5), work records 1, scored true |
| evidence sha256 | cc40728497782f2780ac29ff81e98d017acf551a3cb4c87d17814f5b1e9c4870 |

## Anchors (5FZK anchor hotkey 5FZKvHwkzAsfxoEjUWnyWMTjLXfuwc9hjFzzn4MQ5yyjhnjC)

| day | anchor head | block |
|---|---|---|
| 2026-12-19 | d52582b240442ee0536e9545417b58263620b2f2d690b80c354714e52f06385f | 8691204 |
| 2026-12-23 (day 5) | 2e252c5a15286032ab33bb64c07ebb7e7c71a0493a91b15102edc8684ee3ea3e | 8732204 |
| 2026-12-20 | f1fd95a3aa0ced827fe5ad3678b01b4953154d8f1fb740dc4579e005e86af210 | 8732302 |
| 2026-12-21 | 73d624750537f823581158c95c1edcd2363a732fe3e6e03f1d45a7b0cd487bc6 | 8732305 |
| 2026-12-22 | 0168ca6e9a474c9f1841bf0fd09e05789667a23bef17c9bcba8c176fb99adbb2 | 8732308 |

The day-5 anchor payload: document_sha256 cc407284…, kind day-evidence, leaves 1,
merkle_root 343256c77b4cbdd4c50972fb2aa15456104b03e97ef35c139d808ef74ecee7f7, netuid 615,
week_of 2026-12-23.

## Validation start record

| field | value |
|---|---|
| record sha256 | 5a2b1097748366c4dd91b6ada7a8559b83671521f8ca0a04df886d4bf6226972 |
| start_day | 2026-12-25 |
| netuid | 615 |
| network | test |
| burn_uid | 0 |
| params_sha256 | 848d4c1d0f92b72ce5aacd807e20bde7af95511388e6ae5082b1b4ee061fe558 |
| signatures | 2: record-signer 5Cw24bDQd86chMe59B5BryBpTip1mZVJC2Ve2ZxhZemu1cjV, operator 5FZKvHwkzAsfxoEjUWnyWMTjLXfuwc9hjFzzn4MQ5yyjhnjC |
| config | config/networks/test-615.json validation_start {day 2026-12-25, record_sha256 5a2b1097…} |

## 14 gates (gate-14 block as typed by the owner)

```
GATE-14-OWNER-GO-PASS2.txt (file sha256 428b7e6d3d28cb40e425…; owner-go = 5f7b16c6…)
```

## Checksums

See SHA256SUMS.txt in this folder.
