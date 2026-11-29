# Test runs: testnet preview RC12

Three full runs of the complete test suite on the RC12 tree. Times are UTC. Source: the run summary captured for this release.

## Runs

| Run | Start (UTC) | Duration (runner) | Passed | Skipped | Failed | Warnings |
|-----|-------------|-------------------|--------|---------|--------|----------|
| 1 | 2026-11-29 02:53:09Z | 0:08:34 | 5227 | 4 | 0 | 1 |
| 2 | 2026-11-29 03:01:50Z | 0:08:08 | 5227 | 4 | 0 | 1 |
| 3 | 2026-11-29 03:10:03Z | 0:07:46 | 5227 | 4 | 0 | 1 |

- All three runs finished by 2026-11-29 03:17:54Z.
- Each run collected 5231 tests: 5227 passed and 4 skipped.
- The run summary reports no failures in any run.
- The one warning per run is not named in the captured summary.

## Before the runs

- Manifest check: 495 files verified against the release manifest.
- Tree check: the tree held 495 files, with no extra file.
- Targeted tests for the last fix round were reported at 455 passed (the new tests plus the earlier fix tests), and the follow-up recheck at 69 passed.

## The four skipped tests (same in every run)

1. `tests/test_cli_acceptance.py`, line 809 (1 test). The test needs the private chain running in a container (local mode). No chain image digest is pinned yet, so it cannot run in this release.
2. `tests/test_intro_l0_plugins.py`, line 224 (1 test). The test needs a test chain endpoint set in the environment. None was set for these runs.
3. `tests/test_judges_v15r2_drand.py`, line 259 (2 tests). The BLS library is not installed on the test host, so the real BLS check did not run. This must run and pass before any mainnet decision. See KNOWN-LIMITS.md.

Reason text is quoted from the captured summary. That summary clips the reason for skip 1 mid-sentence.
