# ROA testnet record - Run 9 on testnet subnet 615

Network: Bittensor testnet, subnet 615. Date: 2026-12-18. Runtime at run time: spec 508 (the chain
moved to spec 509 after the run; the S7 attestation records the runtime observed when it ran).

Run 9 is the escrow + Rail F run: an escrow contract is deployed on testnet 615, one job is run
through it (fund, deliver, accept, settle, withdraw), and a Rail F fee claim is signed by the
buyer. Every row below is a testnet transaction; testnet TAO has no value.

## What this run covered

| step | what it did | rows |
|---|---|---|
| S1 | read-only list of the run rows | - |
| S2 | deploy the RoaEscrow contract on 615 | r2 |
| S3 | record the council oath on chain | S3 row 1 (outside the escrow list) |
| S4 | the escrow job: setInvited, fund, deliver, accept, settle, withdraw | r4, r5 (4 rows) |
| S5 | Rail F fee claim | r6 |
| S6 | receipt summary (self-consistency only) | - |
| S7 | on-chain verification of every row (the proof) | all rows |

## Rows (8 verified)

| row | step | block | amount (rao) | measured fee (rao) | tx hash |
|---|---|---|---|---|---|
| r2 | S2 deploy | 8684412 | 1,000 | 28,173,150 | 0x7b3a5afb7498e5cc56fb40e8f64e545e176026bdec6f1054682802972b321a31 |
| r4 | S4 setInvited | 8686832 | 0 | 460,210 | 0x325c5f36200655038b288898b0b9b25e506f3ac395baeeba7876e5734b026812 |
| r4 | S4 fund | 8686876 | 100,000,000 | 2,692,730 | 0x79126e67b1b57fd418e89301eed08aa861567ff80c71a81e27f94355597baa64 |
| r5 | S4 deliver | 8687096 | 0 | 637,920 | 0x4a3ef3687637a0ee103d3b3d59ef5aaa43831486fa1d6bcb758a28cc928a15bc |
| r5 | S4 accept | 8687099 | 0 | 341,030 | 0xd6e1334b0229eb220d3c650fd89ed6c4efcbe4e957e01f7e0763f8a55d977523 |
| r5 | S4 settle | 8687102 | 0 | 1,160,670 | 0xbae39c7c4f813bca04e53eaf602ec93e9d6ee270043b168cbc6a934f5793a37b |
| r5 | S4 withdraw | 8687105 | 0 | 377,410 | 0x2ce42424e2aebc81f6222e17f3d854d103e9f020722d910833327f93552f1741 |
| r6 | S5 Rail F fee claim | 8687543 | 10,000,000 | 101,874 | 0x78fb5daa54b3a760b8204e40987cbf672285a48a4527dffec93bf089fd323392 |

Plus the S3 council oath record (outside the escrow list): tx
0xd9043eee19c6b982efddd16c743a9dcd4f7e9c77af5d68c81d0d748b831ce725, block 8687354, fee 0.

## Totals

- measured fees: 33,944,994 rao
- amounts: 110,001,000 rao
- **measured total: 143,945,994 rao**
- ceiling: 300,000,000 rao
- runtime at run time: spec 508; verification attestation ran on spec 509 (the chain upgraded)

## Where the proof is

- `step7-postrun-verify-S7-r11.md` - the on-chain verification attestation: every row VERIFIED_OK,
  measured ledger debits equal chain debits (143,945,994 = 143,945,994), bytecode verified,
  escrow solvent.
- `RUN9-RECORD-ADDENDUM-20261218.md` - notes on the record text (the escrow fee line, the window
  naming, and the runtime upgrade note).
- `run9-s5-window-amendment-REDACTED.json` - the S5 window amendment as published (the pinned
  evidence file keeps its bytes; one personal identifier is redacted here).

## #14459 governance checks

1. Re-read every block, hash, and value from chain: PASS
2. Secret scan (no key material): PASS
3. Name scan (no team names or personal identifiers in this published text): PASS
4. No promise or investment wording: PASS
5. Independent audit by a model that did not write the record: PASS (conditionally publishable;
   the blocking gaps of the first audit were closed)

## Notes and limits

- Testnet only. Testnet TAO has no value. Nothing here is a mainnet decision or an offer.
- The escrow contract is stamped (solc 0.8.39, immutables pinned); no mainnet write was made.
- The run-9 ledger is shared by two lists; the S3 oath row belongs to the other list and is
  classified, not dropped (the attestation prints the accepted row).
- The record text was written by the S6 step from its own receipts; the addendum is the later
  evidence and does not rewrite it.

Not investment advice, an offer, or a promise of value.
