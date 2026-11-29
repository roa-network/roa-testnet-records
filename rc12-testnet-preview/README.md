# ROA subnet testnet preview: public test records (RC12)

This package holds the public test records for the ROA subnet **testnet preview, release candidate 12 (RC12)**.

- **Scope:** testnet only. These records are not for mainnet. Nothing here is a mainnet launch, a mainnet commitment, or an investment statement.
- **Code:** github.com/roa-network/roa-subnet at tag `testnet-preview-rc12`.

## Contents

- `MANIFEST-RC12-SHA256.txt`: SHA-256 digests of the RC12 release candidate files. Paths are relative to the root of the code repository.
- `rc12/TEST-RUNS.md`: three full test runs (counts, UTC times, and the four skipped tests with reasons).
- `rc12/AUDITS.md`: six independent review verdicts, with finding counts by severity and how each High and Medium finding was closed.
- `rc12/KNOWN-LIMITS.md`: documented testnet limits. The BLS check must pass before any mainnet decision.
- `rc12/FIX-HISTORY.md`: one line per fix round, AA to AF4.
- `SCAN.txt`: the scrub scan run over this package before publication.
- `SHA256SUMS.txt`: SHA-256 digests of every other file in this package. It does not list itself.

## How to verify

1. Clone the code at the release tag:

   ```
   git clone --branch testnet-preview-rc12 https://github.com/roa-network/roa-subnet.git
   cd roa-subnet
   ```

2. Copy `MANIFEST-RC12-SHA256.txt` from this package into the root of the clone. Then check the release candidate files:

   ```
   sha256sum -c MANIFEST-RC12-SHA256.txt
   ```

   Every line should report `OK`.

3. To check this records package, run from the package directory:

   ```
   sha256sum -c SHA256SUMS.txt
   ```

4. Read `rc12/KNOWN-LIMITS.md` before drawing any conclusion from the test results.
