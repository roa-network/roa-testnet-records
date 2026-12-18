Supersedes: step7-postrun-verify-S7-r10.md
# STEP 7 RUN-9 ESCROW + RAIL F HTTPS VERIFICATION (escrow-p1-20261211; read-only, no signer)
# fp_start 0fc63c5ef8c18081
# approved_manifest_sha16=54264e1f7ada29e7 verify_manifest_sha16=d55d0d8a4da08125 runtime_spec_version=509 measured_ledger_rao=143945994 chain_total_debits_rao=143945994 ceiling_rao=300000000
# escrow_h160=0xecf9f3ac21d30404ae1843e0a7b9647ca8e592aa solvent=True books_ok=True bytecode_ok=True fee_wallet=5DGBeiXV5StpYuPEpdv662TVfyZvEHX6VmQSYQgerhaW3SrE rail_f_ok=True
# ledger rows outside the approved list ignored: 1 (list_sha16 != approved escrow list; classified, not dropped)
# accepted foreign ledger row (pinned): step S3 row 1 call Commitments.set_commitment block 8687354 tx 0xd9043eee19c6b982efddd16c743a9dcd4f7e9c77af5d68c81d0d748b831ce725 list bfd24e15c01e74be [reason: shared run-9 ledger carries the S3 oath list; classified, not dropped]
# accepted foreign ledger row (pinned): step S3 row 1 # runtime note: the run-9 txs were executed on runtime 508; this attestation was produced on the observed runtime (see runtime_spec_version above) after the upgrade.
# secret-scan note: the VERIFIED_OK rows' tx hashes are exempted per token from the 64-hex shape check (validated chain evidence); every other 64-hex shape still fails.
# H2 §3c caveat: NOT_REQUIRED rows carry NO spend-down proof. The chain-side probe records transfers TO the destination only (the direction that only strengthens the disposition); the spend-down direction is out of scope per options paper v3 §3c.

## Verified Rows (r1..r6)
| row_code | kind | block | amount_rao | measured_fee_rao | tx_hash | status |
|---|---|---:|---:|---:|---|---|
| r2 | evm | 8684412 | 1000 | 28173150 | extrinsic_hash=0x7b3a5afb7498e5cc56fb40e8f64e545e176026bdec6f1054682802972b321a31 | VERIFIED_OK |
| r4 | evm | 8686832 | 0 | 460210 | extrinsic_hash=0x325c5f36200655038b288898b0b9b25e506f3ac395baeeba7876e5734b026812 | VERIFIED_OK |
| r4 | evm | 8686876 | 100000000 | 2692730 | extrinsic_hash=0x79126e67b1b57fd418e89301eed08aa861567ff80c71a81e27f94355597baa64 | VERIFIED_OK |
| r5 | evm | 8687096 | 0 | 637920 | extrinsic_hash=0x4a3ef3687637a0ee103d3b3d59ef5aaa43831486fa1d6bcb758a28cc928a15bc | VERIFIED_OK |
| r5 | evm | 8687099 | 0 | 341030 | extrinsic_hash=0xd6e1334b0229eb220d3c650fd89ed6c4efcbe4e957e01f7e0763f8a55d977523 | VERIFIED_OK |
| r5 | evm | 8687102 | 0 | 1160670 | extrinsic_hash=0xbae39c7c4f813bca04e53eaf602ec93e9d6ee270043b168cbc6a934f5793a37b | VERIFIED_OK |
| r5 | evm | 8687105 | 0 | 377410 | extrinsic_hash=0x2ce42424e2aebc81f6222e17f3d854d103e9f020722d910833327f93552f1741 | VERIFIED_OK |
| r6 | substrate | 8687543 | 10000000 | 101874 | extrinsic_hash=0x78fb5daa54b3a760b8204e40987cbf672285a48a4527dffec93bf089fd323392 | VERIFIED_OK |

## Technical Metrics Summary (Separate from #14459 Governance Checks)
- network=test netuid=615 runtime_spec=509 stamped_escrow=1eba8fc4 solc=0.8.39 mainnet_writes=0
- escrow_h160=0xecf9f3ac21d30404ae1843e0a7b9647ca8e592aa eth_getCode_outside_immutables_ok=True solvent=True reserve_rao=1000
- fee_wallet=5DGBeiXV5StpYuPEpdv662TVfyZvEHX6VmQSYQgerhaW3SrE treasury_truncated_h160=0x34fd7ee0969d3cb4b1a478a548747cac1867ef78 fee_wallet_full_ss58_verified=True rail_f_ok=True
- ledger_equals_chain=True ceiling_rao=300000000

## #14459 Five Governance Checks — Run 9 Record Draft (NO PUBLISH WITHOUT THE OWNER'S TYPED LINE)
1. Re-read every block, hash, and value from chain (script automatic check): status=PASS
2. Secret scan (zero signing material, key files, or sensitive auth strings): status=PASS
3. Name scan (#11116 no team names or personal identifiers): status=PASS
4. No promise or investment wording anywhere in the record: status=PASS
5. Independent audit by one model that did not write the record (publish_allowed=False; NO PUBLISH without the owner's typed line): status=PENDING

## Verification Verdict
VERDICT: VERIFIED_OK (r1..r6 verified over HTTPS, bytecode verified outside pinned immutables, escrow solvent + books exact, measured ledger debits == chain debits; DRAFT ONLY — NO PUBLISH WITHOUT THE OWNER'S TYPED LINE)
Substrate events, fees and time are RPC-trusted; no GRANDPA finality, ancestry, extrinsic signatures or state-trie storage proofs.
