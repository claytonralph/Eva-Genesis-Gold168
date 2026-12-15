# Claims register

OPERATION AURORA — AXIOM FINALIS · 13 December 2026 · Dr. Ralph Clayton — VTM Labs. Supersedes the
FINALIS register (`finalis_previous/`) and the AURORA register (`aurora_previous/`). Rows changed in
FINALIS are marked **Δ**; rows new or changed in AXIOM FINALIS are marked **ΔΔ**.

Status classes. **MC** machine-checked (Z3) · **EX** exhaustive computation · **WP** written proof
(internal review, not peer review) · **REPRODUCED** archived result re-run with
matching output · **CO** computational observation · **ARCHIVED** recorded in a verified archive, not
re-examined · **NEGATIVE** failed requirement or error found · **OPEN** · **WITHDRAWN** · **NOT CLAIMED** ·
**OUT-OF-SCOPE** (adversarial analysis, excluded by the brief). Functional correctness is never security
evidence.

## GOLD168 — mathematics

| id | claim | status | evidence |
|---|---|---|---|
| G-1 Δ | x⁷+x+1 irreducible; field axioms; 𝔽* cyclic of order 127 | WP, MC (7/8 statements), EX (all incl. associativity) | FORMAL_PROOFS Thm 1; smt_proofs.json; field_associativity_exhaustive.json |
| G-2 Δ | xᵉ bijective with inverse x^{e′} for 3/85, 11/104, 23/116, 126/126 | WP, MC, EX | Thm 2 |
| G-3 | deg xᵉ ≤ wt(e); equality for the frozen exponents | bound WP; equality EX + cited theorem | Thm 3 |
| G-4 Δ | Gold identity | WP, MC, EX | Thm 4 |
| G-5 | cycle structure of xᵉ | WP, EX; fixed points of x³ MC | Thm 5 |
| G-6 | four matrices row-scaled Cauchy ⇒ MDS | WP, EX | Thm 6 |
| G-7 Δ | τ involutive transvection, not 𝔽-linear | WP, MC, EX | Thm 7 |
| G-8 Δ | D₀, D₁ GF(2)-linear bijections | WP (linearity step completed in FINALIS), EX | Thm 8 |
| G-9 | E_K bijective; decryption correct | WP; KATs functional | Thm 9 |
| G-10 Δ | (profile, key) ↦ SHAKE input injective (assumes fixed key length) | WP, EX | Thm 10 |
| G-11 | KAT corpus deterministic across CPython 3.11–3.13 | REPRODUCED (CO) | cross_version.txt |

## GOLD168 — provenance (new in FINALIS)

| id | claim | status | evidence |
|---|---|---|---|
| P-1 Δ | all four frozen matrices are the output of the archived CORE V generator with seeds 9700, 9701, 9710, 9711 | REPRODUCED (CPython 3.12.3, 3.13.18) | matrix_provenance_replay.json; matrix_provenance_cross_version.txt |
| P-2 Δ | the CORE IV MONOLITH construction produced the frozen matrices | NEGATIVE (does not match) | core_iv_comparison.json |
| P-3 Δ | rationale for x⁷+x+1 | OPEN — undocumented in supplied archives | constant_provenance_trace.json |
| P-4 Δ | rationale for the seed base 9000 | OPEN — undocumented | CORE V leviathan.py |
| P-5 Δ | τ introduced in CORE VI to exclude coordinatewise field-scalar covariance | ARCHIVED (with archived proof) | CORE VI research/01_CORE.md |
| P-6 Δ | rationale for 12 / 20 / 24 rounds | OPEN — G20/G24 recorded only as "experimental decisions" (CORE XVI) | CORE XVI REPORT |

## GOLD168 — AXIOM FINALIS additions

| id | claim | status | evidence |
|---|---|---|---|
| S-1 ΔΔ | specification 1.1 adopted with no mathematical or behavioural change | **ESTABLISHED**: normative files byte-identical; an implementation of the 1.1 text (matrices rebuilt from Cauchy parameters) passes 900/900 enc, dec and key-hash | spec11_conformance.json; SPECIFICATION_CHANGELOG §4 |
| S-2 ΔΔ | specification 1.0 preserved permanently | ESTABLISHED (byte-identical copies, hashes recorded) | specification_original/ |
| L-1 ΔΔ | GOLD168 results machine-verified in Lean 4 | **NOT ESTABLISHED** — sources complete (61 theorems, no placeholders) but never compiled; toolchain download refused by network policy | lean/VERIFICATION_STATUS.md; lean/logs/ |
| L-2 ΔΔ | the predicates evaluated by the Lean proofs are true | CO (Python mirror, 50/50) — not a Lean check | lean_predicates_python_mirror.json |
| P-7 ΔΔ | the preserved copy of the CORE V generator in this distribution reproduces the four matrices | REPRODUCED | matrix_provenance_from_preserved_copy.json |
| O-1 ΔΔ | GOLD168 contains a novel mathematical theorem | **NOT CLAIMED** — all results N0 / N0-R; contributions are engineering (N1) | ORIGINALITY_ASSESSMENT.md |

## GOLD168 — engineering and reproducibility

| id | claim | status | evidence |
|---|---|---|---|
| G-12 | C reference portable to big-endian and 32-bit targets | REPRODUCED with SHAKE256 test shim; real OpenSSL on non-x86 OPEN | portability.log |
| G-13 | specification text sufficient to implement | EX (900/900 clean-room) | cleanroom_result.json |
| G-14 ΔΔ | specification gaps A1–A9 | resolved in SPECIFICATION_1.1.md (**adopted**, documentation only); A4 resolved except the undocumented seed base | SPECIFICATION_CHANGELOG.md |
| G-15 | INT-1 HDL qualification | ARCHIVED; 2 cores REPRODUCED | hdl_replay.txt |
| E-1 Δ | "C reference slower than Python" (AURORA E1) | **WITHDRAWN** — unit error; C is 2.27× / 1.15× / 1.32× faster (single runs) | BENCHMARK_RECONCILIATION.md; resources.json |
| E-2 Δ | AURORA Python G12 timing 0.24 ms | **corrected** to 0.376 ms (evidence) | resources.json |
| E-3 Δ | inventory 35 s; clean-room 4.7 s | **WITHDRAWN** (no record) | BENCHMARK_RECONCILIATION.md |

## GOLD168 — preserved limits

| id | claim | status |
|---|---|---|
| G-16 | reduced-round structural results (FORTRESS I–VI and earlier) | ARCHIVED, OUT-OF-SCOPE |
| G-17 | independent full-cipher cryptanalysis of G12/G20/G24 | **OPEN — none exists** |
| G-18 | G20 vs G24 canonical selection | OPEN; not selected; "lead candidate" is a historical designation only |
| G-19 | archived negative results (illegal CORE XXVI RTL, gadget not PINI, BC/B schedules leak, AES comparison caveats, etc.) | ARCHIVED, preserved |
| G-20 | any security level; superiority over AES; production readiness | **NOT CLAIMED** |
