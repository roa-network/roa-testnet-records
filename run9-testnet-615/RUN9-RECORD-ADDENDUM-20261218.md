# RUN 9 RECORD — ADDENDUM (closes the audit-r1 record-text gaps), 2026-12-18 16:36 GMT

DRAFT ONLY — NO PUBLISH WITHOUT THE OWNER'S TYPED LINE.
This addendum sits beside `step6-run-record-S6-r5.md`; the S6 record text is NOT edited (it was
written by the S6 step from its own receipts). Each line below states the later evidence.

1. `ledger_equals_chain=False` in the S6 record vs `ledger_equals_chain=True` in the S7
   attestation. The S6 line was the step-6 self-consistency read BEFORE the S5 claim was
   signed; the on-chain proof is step 7. **S7 (v14) r9: measured_ledger_rao=143945994 ==
   chain_total_debits_rao=143945994 -> ledger_equals_chain=True.** The record's S6 value is a
   pre-signature snapshot, not a contradiction of the proof.

2. `rail_f_ok=False` in the S6 record vs `rail_f_ok=True` in step 7. Same provenance: the S6
   record echoed the S5 draft claim (`signature_verified=false`, `rail_f_ok=false`,
   `mode=EXECUTED_DRAFT_UNPUBLISHED`) written BEFORE the owner's signing GO
   (`GO ROA-TESTNET-RUN9 S7 sign rail-f fee claim`, 12:45 GMT). The signed claim
   (`rail-f-fee-claim-signed.json`, `roa.fee-claim/1`, signer `5EZyh8La…`, sig `0x326b91dd…`)
   is in the verify manifest (`rail_f_fee_claim`, sha16 `d55d0d8a4da08125`), and step 7
   verifies it cryptographically -> `rail_f_ok=True`. The record's False is the pre-signature
   draft value.

3. The 10,000,000 rao escrow fee. `step_s4_escrow_job_receipt_4_5.json`: `job_value_rao`
   100,000,000, `supplier_withdrawn_rao` 90,000,000, `treasury_fee_wei` 1e16 (= 10,000,000 rao):
   the escrow fee is `feeBp` 1,000 (10%) of the 100,000,000 rao job value, paid to the treasury
   holder at settlement; the supplier withdraws the remaining 90,000,000. This explains the
   100,000,000 -> 90,000,000 step (one line, as the audit asked).

4. r6 settlement time vs the amended S5 window. Amendment sha16 `f5bc98d989df6082`
   (`run9-s5-window-amendment.json`): `s5_earliest_utc` 2026-12-18T11:48Z, `s5_utc`
   2026-12-19T11:48Z; the amended r6 rail_f job `posted_utc` 08:48Z, `settled_utc` 10:43Z.
   The r6 fee tx is block 8687543 (`0x78fb5daa…`), executed at 11:52 GMT on 2026-12-18 —
   inside the amended window (started 11:48Z). Verified by the v14 S7 run (r6 VERIFIED_OK).

5. The personal identifier in the amendment JSON. `run9-s5-window-amendment.json` field
   `authority` names a person (and a chat message id). #11116 forbids personal identifiers in
   a published record. The amendment file is pinned evidence (sha16 `f5bc98d989df6082`) — do
   NOT silently edit it. If the record is published, the published copy must redact that field
   and say so; the pinned evidence keeps its bytes.

6. `runtime_spec=508` in the S6 record and the earlier S7 attestations is TRUTHFUL — the txs
   were executed on 508. The chain upgraded to 509 after (both finney and testnet). The v14
   S7 attestation (`step7-postrun-verify-S7-r9.md`, 16:27) states `runtime_spec_version=509`
   and is a NEW dated file; no earlier report was edited.

7. Duplicate rows. The S7 report printed each VERIFIED_OK row twice (16 lines for 8 txs) —
   fixed in v14 (8 data rows). Header adds `ledger rows outside the approved list ignored: 1`
   (the pinned S3 oath row, list `bfd24e15c01e74be`, block 8687354, is classified, not dropped).

8. Five #14459 checks per the v14 S7 attestation: 1 PASS · 2 PASS · 3 PASS · 4 PASS ·
   5 = the independent audit (this addendum answers its record-text gaps).

— t68bot (H1), 2026-12-18 16:36 GMT
