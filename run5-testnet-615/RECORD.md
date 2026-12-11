# ROA testnet record - Run 5 on testnet subnet 615
Network: Bittensor testnet, subnet 615. Date: 2026-12-10. Runtime at run time: spec 501.
Rulings cited (ids of the owner's approval messages, which are kept privately): T86540 (run 5 GO), T86537 (approved row list 7c55f2861fb071fe), T86512 (fee-payer limit), T85741 and B18715 (testnet key authority), T86489 (judges stay a dry-run in run 5).
## Rows (8)
| step | row | extrinsic hash | block |
|---|---|---|---|
| S1 | r2 funding | 0xbfc0864088d9be40c9f4b2e09879e4d049bfada39c774ea638d2f4d655b5a9c5 | 8632922 |
| S1 | r3 funding | 0x292400bcb77e04ba07f02b43c5bf758506ddcb33697ab15a2dd11ef4eed84b84 | 8632926 |
| S1 | r4 funding | 0xa5f946f4a82707c19da41557426fcc373c68c88555b83d9162a2dd2dd38f455c | 8632930 |
| S3 | r5 ballot 1 | 0x6170f2aacc69d38779e1be220b8d141abe16f3513c567b8a7a39cd19f4a9ea18 | 8632937 |
| S3 | r6 ballot 2 | 0x24ef52e8b2df4c267fde6f00ce4dbc786613836a1ccdae52c34ed0e3842498f1 | 8632941 |
| S3 | r7 council anchor (test) | 0x684d4f7c57f7f4920537e8c5dbde606466b7c827106f8c90b52bb58d987d704b | 8632945 |
| S3 | r8 oath | 0xb68ef46a81740810fd19630cad87174a9a082e7ea4bb144369c82cc838a855bf | 8632949 |
| S4 | r1 newcomer payment | 0x877933f38ec16b9a8998baacf73f96120ea51286753e02f67518d39016c001cb | 8632956 |
Total spent including fees: 200,407,496 rao (4 transfers of 50,000,000 rao = 200,000,000, plus 407,496 rao in fees; ceiling 1,800,000,000 rao). Only the 4 transfers paid fees (101,874 rao each); the 4 commitment rows paid no fee. 1 TAO = 1,000,000,000 rao, the smallest unit. Post-run check: all row deltas matched at block 8,632,965 (the last finalized block when the check ran).
State checked at block 8,632,965 (hash 0xa8f6b4c3eb3c58ead50480ab44013952e5227a0bda6ac10ace11c071b0930eaa, last finalized block when the post-run check ran). This is a checkpoint, not a payment row.
## Statements
- The judges were not run on chain in this run (off-chain dry-run).
- r7 is a test anchor for the council; it is not a real council decision.
- The oath is recorded on chain; it is not part of scoring in this run.
- Ballot 2 replaced ballot 1 in the same ballot slot; ballot 1 remains proven by its own block 8632937 (ballot 2: block 8632941).
- Any judge results shown alongside this record are dry-run output, not chain data.
- Testnet tokens have no monetary value; this record shows protocol mechanics only.
## Checks
1. Chain re-read, 2026-12-11: all 8 extrinsics found by hash in the blocks listed, each succeeded; 4 transfers of 50,000,000 rao; fees 4 x 101,874 = 407,496 rao; commitment rows paid no fee; total 200,407,496 rao matches. Read-only, public testnet endpoint.
2. Secret scan, 2026-12-11: pass (no keys, seeds, tokens, passwords, paths or server names; the only 64-character values are transaction and block hashes).
3. Name scan, 2026-12-11: pass after one rewording (0 hits on rescan).
4. Wording scan, 2026-12-11: pass (no promise or investment wording).
5. Independent review, 2026-12-11 (a model that did not write the draft): FIX with 0 High, 3 Medium, 7 Low wording findings, all applied; re-read of this version (NJ-338): PASS.
