# Independent reviews of RC12

Six independent reviews of the RC12 candidate (495 files). Each review was read-only: it examined the supplied diffs, code, and receipts and reported a verdict and findings. Reviews are numbered 1 to 6. No reviewer names are given.

## Verdicts and counts

All six reviews returned **PASS-WITH-NOTES**. No review returned a fail. No review raised a High finding.

Counts are for findings that are new in RC12, as each review rated them. Rows that only record the closure of a finding from the previous round are not counted here. Those closures are listed below.

| Review | Verdict | High | Medium | Low |
|--------|---------|------|--------|-----|
| 1 | PASS-WITH-NOTES | 0 | 0 | 6 |
| 2 | PASS-WITH-NOTES | 0 | 0 | 4 |
| 3 | PASS-WITH-NOTES | 0 | 0 | 4 |
| 4 | PASS-WITH-NOTES | 0 | 1 | 2 |
| 5 | PASS-WITH-NOTES | 0 | 0 | 4 |
| 6 | PASS-WITH-NOTES | 0 | 0 | 3 |
| **Total** | | **0** | **1** | **23** |

## High and Medium findings and how each was closed

- **Review 4, Medium (pre-push gate, now closed): release evidence and export scan.** The review asked for three things before the public push: the raw receipts of the three full runs, with skip reasons; a manifest check against both the tested tree and the staged export; and a secret, domain, and address scan of the exact export bytes.
  - Partly closed in this package: the three run summaries and the four skip reasons are in TEST-RUNS.md, and the manifest copy is included with its check command.
  - Closed before the push on 2026-11-29: the staged export was checked against the manifest (495 of 495 files match, no extra file), and the published repository was cloned fresh without credentials and checked again (495 of 495 match). The byte scan of the same 495 files found no private keys, tokens or recovery phrases, none of our own server addresses or host names, and no person names.
- **Previous-round Medium, closed in RC12 (raised in the RC11 review round, confirmed closed by all six reviews in this round).** Two bindings were compared by plain equality before signing, so a true value could match the integer 1, and a float could match an integer, while the signed bytes differed. Closed by a canonical-digest check on the exact seven fields and their exact types, applied on both signing paths and on the re-read. Seven new tests fail on the previous candidate and pass on RC12. All six reviews confirm the fix.

## Previous-round Low findings, closed in RC12

All six reviews confirm these as closed or tightened: a runtime error during record reading now refuses cleanly and is never retried; a live record without its digest is refused rather than crashing; the refusal messages are now exact per branch; a missing answer-store folder is reported; and a stale description in a test module is corrected.

## Low findings (summary by theme)

These are open and do not weaken any rule. Each review confirmed that no check was loosened.

- **Documentation and wording:** the answer-store description should say "no answers to inspect" rather than "none published"; the duplicate-publication behaviour should be described precisely; one runbook reference should be confirmed.
- **Coupling and defence in depth:** one binding helper should be tied to the binding function that builds it; one lookup could read the binding from the owned copy; one resume path could use the canonical comparison too.
- **Diagnostics:** one store error case could be reported more precisely, since a permission error can currently look like a missing folder.
- **Evidence and export:** the same release-evidence and export-scan gate described above, raised by several reviews; closed as described above.
- **Carried items:** the limits listed in KNOWN-LIMITS.md were carried forward unchanged, as the reviews accept for the testnet preview.
