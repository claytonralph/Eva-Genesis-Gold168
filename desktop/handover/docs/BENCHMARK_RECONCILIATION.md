# Benchmark and figure reconciliation

OPERATION AURORA FINALIS · 12 December 2026 · Dr. Ralph Clayton — VTM Labs.

AURORA's reports were compared, figure by figure, with the machine-readable evidence they cite.
`src/reconcile.py` reads each evidence file and writes `evidence/reconciliation.json`; the table in
§4 is generated from that file. **No measurement was repeated to replace a reported figure.** Where a
figure has no evidence record, it is withdrawn rather than re-measured. Two records were *added* in
FINALIS and are labelled as such: the environment capture (`evidence/environment_lscpu.txt`,
`evidence/environment_versions.txt`) and the saved historical replay outputs with their numerical
diffs (`evidence/historical_replay/replay_*.json`, `numdiff_*.json`). Both come from the same
container as AURORA, in a later session; neither changes any AURORA result.

Result: **35 figures checked: 28 confirmed, 5 corrected, 2 withdrawn as unsupported.**

## 1. The C-versus-Python discrepancy (AURORA finding E1) — withdrawn

AURORA's Engineering Report §5 stated that the C reference was *slower* than the Python reference and
offered an explanation (bit-serial arithmetic and buffer wiping in C). That conclusion is wrong. The
evidence file `evidence/resources.json` records Python in **milliseconds per block** and C in
**microseconds per call**; the report compared 0.35 with 307 as though both were in the same unit.

| profile | Python encrypt (resources.json) | same, in µs | C -O2 encrypt incl. ctypes and key expansion (µs) | Python ÷ C |
|---|---:|---:|---:|---:|
| G12 | 0.376 ms | 376 | 165.72 | 2.27 |
| G20 | 0.354 ms | 354 | 307.24 | 1.15 |
| G24 | 0.446 ms | 446 | 338.75 | 1.32 |

So the C reference is faster in all three profiles, even though its timing includes the ctypes call
overhead and a SHAKE256 key expansion on every call. Python's decrypt figures (0.23 / 0.34 / 0.445 ms)
were measured but no C decrypt timing was recorded, so no decrypt comparison is made.

What the corrected comparison does **not** show: these are single runs on a shared two-core virtual
machine (Python 200 calls per direction, C 20,000 calls; `src/resources.py`), with no repetitions and
therefore no variance estimate. They are functional engineering observations, not performance claims,
and they say nothing about optimised implementations, hardware, or AES.

## 2. Other corrections

* **Python G12 encrypt.** The report printed 0.24 ms; the evidence records 0.376 ms. The source of 0.24
  cannot be traced to any evidence file (the nearest recorded value, G12 *decrypt* 0.23 ms, is a
  different quantity). The evidence value stands. The resulting anomaly — G12 measured slower than
  G20 although it has fewer rounds — is preserved as recorded. With n = 200 and no repetitions it is
  most plausibly timing noise; this is not tested here and no replacement measurement is offered.
* **`qualify.py` size.** "~100 lines" → 82 lines (`wc -l`).
* **Unit-test duration.** "4 s" → 3.64 s under coverage (rounding only; count of 19 confirmed).
* **OMEGA VIII replay.** AURORA gave only the absolute float difference (≤ 6.7·10⁻¹⁶). The relative
  difference is 9.3·10⁻⁶; it arises on a quantity of size 1.2·10⁻¹¹ (the solver-objective agreement), so
  it is significant only relative to the optimiser's tolerance. The 120-versus-119 convergence count
  is confirmed.
* **Timing sample sizes** were not stated anywhere in AURORA; they are now recorded (§1).

## 3. Withdrawn (no evidence record exists)

* Archive inventory run time "35 s".
* Clean-room run time "4.7 s" (the 900/900/900 result itself is confirmed from `cleanroom_result.json`).

The CPU description ("Intel Xeon @ 2.10 GHz, 2 vCPUs") was quoted by AURORA without a saved record;
FINALIS captured `lscpu`, which confirms it.

## 4. Full reconciliation table (generated from `evidence/reconciliation.json`)

| id | AURORA location | claim | AURORA stated | evidence value | evidence file | verdict |
|---|---|---|---|---|---|---|
| R-G12-py | ENGINEERING_REPORT §5 | Python encrypt, G12 (ms/block) | 0.24 | 0.376 | resources.json | **CORRECTED** |
| R-G20-py | ENGINEERING_REPORT §5 | Python encrypt, G20 (ms/block) | 0.35 | 0.354 | resources.json | **CONFIRMED** |
| R-G24-py | ENGINEERING_REPORT §5 | Python encrypt, G24 (ms/block) | 0.45 | 0.446 | resources.json | **CONFIRMED** |
| R-G12-c | ENGINEERING_REPORT §5 | C encrypt incl. ctypes + key expansion, G12 (µs/call) | 166 | 165.72 | resources.json | **CONFIRMED** |
| R-G20-c | ENGINEERING_REPORT §5 | C encrypt incl. ctypes + key expansion, G20 (µs/call) | 307 | 307.24 | resources.json | **CONFIRMED** |
| R-G24-c | ENGINEERING_REPORT §5 | C encrypt incl. ctypes + key expansion, G24 (µs/call) | 339 | 338.75 | resources.json | **CONFIRMED** |
| R-E1 | ENGINEERING_REPORT §5, §8 E1; SCIENTIFIC_REPORT §4 | C reference slower than Python | C slower | C faster: Python/C time ratio {'G12': 2.27, 'G20': 1.15, 'G24': 1.32} | resources.json | **CORRECTED** |
| R-rss | ENGINEERING_REPORT §5 | peak RSS (MiB) | 22.7 | 22.7 | resources.json | **CONFIRMED** |
| R-n | ENGINEERING_REPORT §5 | timing sample sizes | not stated | Python 200 calls per direction; C 20,000 calls | src/resources.py | **CORRECTED** |
| C-py | ENGINEERING_REPORT §3 | lab168.py statements / branches / coverage | 75 lines, 34 branches, 100 % | 75 statements, 34 branches, 0 missed statements, 0 partial branches, 100 % | lab168_coverage.txt | **CONFIRMED** |
| C-tests | ENGINEERING_REPORT §3 | test count and duration | 19 tests, 4 s | 19 tests, 3.642 s (under coverage) | unit_tests.log | **CONFIRMED** |
| C-c | ENGINEERING_REPORT §3 | gold168.c coverage | 100 % lines (44/44), 100 % branches executed, 94.9 % taken (93/98) | Lines executed:100.00% of 44 / Branches executed:100.00% of 98 / Taken at least once:94.90% of 98 / Calls executed:100.00% of 27 | gold168c_coverage.txt | **CONFIRMED** |
| B-matrix | REPRODUCIBILITY §2 | C build matrix | 14/14 builds, 3,600/3,600 each | 14 builds, all 3600/3600: True | c_build_matrix.json | **CONFIRMED** |
| B-static | ENGINEERING_REPORT §4 | static analysis diagnostics | all 0 | {"gcc -fanalyzer": 0, "clang --analyze": 0, "gcc -Wconversion -Wsign-conversion -Wshadow -Wcast-qual": 0, "cppcheck --enable=all": 0} | c_build_matrix.json | **CONFIRMED** |
| X-version | REPRODUCIBILITY §2 | qualifier across Python 3.11/3.12/3.13 × 2 seeds | 6/6 identical, prefixes 539defc2…, badf7b24… | 6 runs exit 0, identical to frozen: True; prefixes 539defc2…, badf7b24… | cross_version.txt | **CONFIRMED** |
| X-arch | REPRODUCIBILITY §2 | architectures passing (with SHAKE256 test shim) | 5 | 5 | portability.log | **CONFIRMED** |
| A-inv | REPRODUCIBILITY §1 | archive instances / unique / duplicates / pass / no manifest / fail | 111 / 81 / 30 / 70 / 11 / 0 | 111 / 81 / 30 / 70 / 11 / 0 | archive_inventory.json | **CONFIRMED** |
| A-time | REPRODUCIBILITY §1 | inventory run time | 35 s | not recorded in any evidence file | — | **UNSUPPORTED** |
| S-clean-time | SPECIFICATION_REVIEW / carried into AURORA | clean-room run time | 4.7 s | not recorded | cleanroom_result.json | **UNSUPPORTED** |
| S-clean | REPRODUCIBILITY §2 | clean-room KATs (enc/dec/key-hash) | 900/900/900 of 900 | 900/900/900 of 900 | cleanroom_result.json | **CONFIRMED** |
| ENV-cpu | REPRODUCIBILITY header | CPU | Intel Xeon @ 2.10 GHz, 2 vCPUs | Intel Xeon @ 2.10GHz, 2 CPUs | environment_lscpu.txt (captured in FINALIS) | **CONFIRMED** |
| M-minors | FORMAL_PROOFS Thm 6 | square minors per matrix (6×6, 6×6, 4×4, 4×4), zero minors | 923, 923, 69, 69; none zero | [[6, 923, 0], [6, 923, 0], [4, 69, 0], [4, 69, 0]] | gold168_math.json | **CONFIRMED** |
| M-rank | FORMAL_PROOFS Thm 8 | binary rank of D0, D1 | 168, 168 | [168, 168] | gold168_math.json | **CONFIRMED** |
| M-rt | FORMAL_PROOFS Thm 9 | random round trips | 900 (both orders) | 900 of 900 | gold168_math.json | **CONFIRMED** |
| M-deg | FORMAL_PROOFS Thm 3 | degrees (e: deg, deg of inverse) | 3:(2,4) 11:(3,3) 23:(4,4) 126:(6,6) | {"3": [2, 4], "11": [3, 3], "23": [4, 4], "126": [6, 6]} | gold168_math.json | **CONFIRMED** |
| M-time | REPRODUCIBILITY §2 | math qualification run time | 2 s | 2.1 | gold168_math.json | **CONFIRMED** |
| AX-B1 | FORMAL_PROOFS B1 | product factorisation exact cases | 2000/2000, 2000/2000 | 2000/2000, 2000/2000 | axiom_checks.json | **CONFIRMED** |
| AX-B2 | FORMAL_PROOFS B2 | T19 exact equalities | 10000/10000 | 10000/10000 | axiom_checks.json | **CONFIRMED** |
| AX-B3 | FORMAL_PROOFS B3 | variance identity max residual | ≤ 5.3e-16 | 5.27e-16 | axiom_checks.json | **CONFIRMED** |
| AX-B4 | FORMAL_PROOFS B4 | attainability max residual | 3.1e-15 | 3.11e-15 | axiom_checks.json | **CONFIRMED** |
| AX-B5 | FORMAL_PROOFS B5 | sharpness examples / random violations | 2000/2000, 0 | 2000/2000, 0 | axiom_checks.json | **CONFIRMED** |
| H-IX | REPRODUCIBILITY §3 | OMEGA IX axiom_center float differences | 3 fields, ≤ 3.9e-16 | 3 fields, max abs 3.89e-16, max rel 4.49e-15 | numdiff_omega_ix_axiom_center.json (saved in FINALIS from the AURORA replay output) | **CONFIRMED** |
| H-VIII | REPRODUCIBILITY §3 | OMEGA VIII float diffs and solver count | 2 floats ≤ 6.7e-16; 120 vs 119 | 2 floats, max abs 6.66e-16, max rel 9.32e-06; solver_success [['/solver_success', 120, 119]] | numdiff_omega_viii_axiom.json | **CORRECTED** |
| HDL | REPRODUCIBILITY §4 | HDL replays | 59/59 in 26 s; 115/115 in 54 s; identical hashes | g12_enc_balanced_AB QUALIFIED True checks 59 / 59 testbench_sha_identical True rtl_sha_identical True secs 26; g12_enc_balanced_regmask_ce QUALIFIED True checks 115 / 115 testbench_sha_identical True rtl_sha_identical True secs 54 | hdl_replay.txt | **CONFIRMED** |
| ENG-lines | ENGINEERING_REPORT §1 | file sizes (lines) lab168.py / gold168.c / gold168.h / qualify.py | 77 / 57 / 18 / ~100 | 77 / 57 / 18 / 82 | reference files (wc -l) | **CORRECTED** |

Percentages and coverage units: `lab168.py` coverage is counted by coverage.py in *statements*
(75), not physical lines (77); `gold168.c` coverage is counted by gcov in lines (44) and branches (98).
The 94.90 % "taken at least once" figure equals 93/98 exactly.

## 5. Reproduce

```
python3 src/reconcile.py evidence specification_original evidence/reconciliation.json
```
