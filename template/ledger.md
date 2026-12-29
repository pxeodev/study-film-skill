# Claims ledger

Ground truth: `<source document or dataset>` at commit `<hash>`, or pulled on `<date>`.

The rows below belong to the example film and are invented. Replace all of them.

| # | Claim, in figures | Scope | Source | Recomputed by | Verified |
|---|---|---|---|---|---|
| 1 | 12 of 200 tests pass only sometimes | one suite, 50 runs each, retries off | `results/repeat-50.json` | `check/recount.py` | yes |
| 2 | 3 of those 12 hide a real bug | same runs | `results/triage.csv:2-13` | read by hand | yes |
| 3 | Hidden failures rose from 2 to 12 a week | weeks 1 to 8 | `results/weekly.csv` | `check/weekly.py` | yes |
| 4 | Reporting adds 9 minutes per build | median of 30 builds | `results/build-times.csv` | `check/median.py` | yes |
| 5 | A retry hides a failure because only the last attempt is reported | this test runner's default | `src/runner/report.ts:88-104` | code path read end to end | yes |

## Cut or demoted

| Claim | Why |
|---|---|
| Retries slow developers down | No source. Cut. |
| The result holds for suites that call real services | Not tested. Shown as the open question. |
