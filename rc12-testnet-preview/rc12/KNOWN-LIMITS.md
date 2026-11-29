# Known limits: testnet preview RC12

These limits are documented and accepted for the **testnet preview only**. RC12 does not fix them. Each must be closed, or re-decided in writing, before any mainnet decision.

## Gate before mainnet

1. **The real BLS check has not run.** Two tests that check the real BLS library skip on the test host, because the library is not installed there. The check must run and pass before any mainnet decision. (TEST-RUNS.md, skip 3.)

## Test-environment gaps

2. **The private chain image is not pinned.** No chain container image digest is pinned yet, so the local-mode acceptance test skips. (TEST-RUNS.md, skip 1.)
3. **One test needs a test chain endpoint.** It skips unless an endpoint is set in the environment. (TEST-RUNS.md, skip 2.)

## Design limits, documented in the runbook

4. **Finalization provenance is checked inside one process.** A judging record counts as finalized by the judging service only through a token held within that process. The service does not yet own this check.
5. **The market binding is checked at a point in time.** The binding is checked before signing and again at final admission. It is not a revision guard through publication. A later market change can leave signed evidence on disk before final admission refuses.
6. **Plain-deadline refund is not authenticated.** A legacy deadline path refunds the payer without a signed authorization. This is a documented exception in the runbook.
7. **Answer-store identity is checked by file identity, not by one held file handle.** The store's device and inode are checked around the resume step. They are not pinned across every read through one open file.
8. **Diagnostics and clearance are not fully split.** Diagnostic checks and clearance checks are not separated, and the nested schema walk is not complete.

## Test and documentation gaps

9. **Fixtures are incomplete.** There is no end-to-end test that uses a genuine record issued by the judging service and held. Several unit fixtures remain open.
10. **One check order is open.** The order of two checks in the reopen path is a hygiene item and was not changed.
11. **Some wording is open.** The answer-store description should read "no answers to inspect", not "none published". The duplicate-publication behaviour needs a precise description. One runbook reference needs confirming.

## Release gate

12. **Export check: done.** Before the push, the staged export matched the manifest (495 of 495 files) and its bytes were scanned for secrets, addresses and identities with no finding. After the push, a fresh public clone matched the manifest again (495 of 495).
