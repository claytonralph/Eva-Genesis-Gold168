# Specification changelog: 1.0 (candidate freeze) → 1.1 (adopted, documentation only)

OPERATION AURORA — AXIOM FINALIS · 12 December 2026 · Dr. Ralph Clayton — VTM Labs.
**1.1 is adopted** under the Director's authorisation for "a documentation-only revision, provided the
mathematical architecture remains unchanged". Specification 1.0 is preserved permanently in
`specification_original/` and is not edited. The FINALIS draft that preceded adoption is kept in
`finalis_previous/SPECIFICATION_1.1_DRAFT.md`.

## 1. Invariants — what did not change

| item | 1.0 | 1.1 | evidence |
|---|---|---|---|
| field polynomial, S-box exponent and inverse | 131; 3 / 85 | identical | spec.json (same file) |
| four matrices and inverses | spec.json `axes` | identical (same file); also rebuilt from the Cauchy formula and found equal | spec11_conformance.json |
| transvection, operation order, final key addition | as stated | identical text | §5, §7 |
| profiles, round counts, domain strings | PROFILE_FREEZE.json | identical (same file) | byte hashes §5 |
| packing, key length, SHAKE256 output length | as stated | identical | §2, §6 |
| known-answer vectors | 900 | the same 900 file, still the conformance test | kat/gold168_kats.json |
| reference code (lab168.py, gold168.c/.h, params.h, generate_params.py, qualify.py) | — | unchanged | byte hashes §5 |

**No profile was selected.** G20 and G24 remain open; "lead candidate" is kept only as a historical
designation.

## 2. Documentation changes

| tag | 1.0 text / gap | 1.1 text | source finding |
|---|---|---|---|
| 1.1-C1 | no notation table | §1 notation table | A9 |
| 1.1-C2 | word order inside a column group implicit ("store results back in group order") | column group g = (w_g, w_{6+g}, w_{12+g}, w_{18+g}), top to bottom | A1 |
| 1.1-C3 | group numbering for g mod 2 undefined | rows numbered top to bottom 0–3, columns left to right 0–5 | A2 |
| 1.1-C4 | matrices given as numbers only | row-scaled Cauchy formula and MDS argument; stored arrays remain normative | A3 |
| 1.1-C5 | G20/G24 domains only in PROFILE_FREEZE.json | one profile table; legacy `rounds`/`domain_hex` declared non-normative for G20/G24 | A5 |
| 1.1-C6 | G16 and H-profiles present without status | declared historical, non-normative | A6 |
| 1.1-C7 | no intermediate vectors | informative annex of 9 vectors (not normative) | A7 |
| 1.1-C8 | scope paragraph only | explicit claims / non-claims section | A8 |
| 1.1-C9 | no provenance | provenance table; full record in MATHEMATICAL_PROVENANCE.md | A4, A9 |
| 1.1-C10 | — | status block recording adoption | adoption |

## 3. Why these changes cannot alter behaviour

Each change either (a) states a convention that the frozen KATs already fix uniquely (C2, C3), (b)
explains stored constants without replacing them (C4, C9), (c) restates values held in unchanged
normative files (C5, C6), or (d) adds non-normative material (C1, C7, C8, C10). None introduces a new
operation, constant, parameter or option.

## 4. Demonstration of behavioural identity

`src/spec11_conformance.py` is an implementation written from the 1.1 text alone. It takes the group
order from §3 as stated, rebuilds all four matrices from their Cauchy parameters (§5.2) and computes
their inverses by Gauss–Jordan elimination instead of reading the stored arrays, and takes R and δ_P
from the §6 table. Result (`evidence/spec11_conformance.json`):

| check | result |
|---|---|
| 1.0 KATs, encryption | 900 / 900 |
| 1.0 KATs, decryption | 900 / 900 |
| expanded-key SHA-256 | 900 / 900 |
| rebuilt matrices and inverses equal the stored arrays | true |
| all nine 1.0 normative and reference files byte-identical to the EVENT HORIZON originals | true (9 / 9) |

The unchanged reference implementations also continue to pass: `lab168.py` (6/6 cross-version
regenerations) and `gold168.c` (14/14 builds × 3,600 checks, five architectures) — see
REPRODUCIBILITY_REGISTER.md. Since the normative files are byte-identical and an independent
implementation of the new text reproduces every vector, 1.1 introduces no mathematical or behavioural
change.

## 5. Preserved 1.0 files (SHA-256)

```
1592a05d15d402708370cd5a47601869ccfe40c0fc18360f2d4a6ae65d8bcdec  PROFILE_FREEZE.json
ccbead88bc2aeb365fa0c20a0c7a523364ccb74331e0a55e30b4f43d51280602  SPECIFICATION.md
a90951b67af00813988428ae12a69e5fca1442a4639aafcb5fce2f38c72c051b  generate_params.py
a5a452fec4f567c8f6c2f8cab8f51bc57005dddaa95921646cf07144d5d0395c  gold168.c
51a13425cb4aed6c3744b0e90b276e9fbc79689bff027a9d7c93f3e2556afa9c  gold168.h
d451390b14394b2f734b43450f8be6ca7e9e9d48c4b717aa34f50583f49a7faf  lab168.py
fc3c24d99f47ee07713de07504ef1f012cfa1f4546aea8e253e55bda4aa85e9a  params.h
b76b2de14662fd613d8f6f46ab564425d7124d428d2fcd83727edab8878e834e  qualify.py
fffd0a8581d20af307c45745fbb0289d743d6ee8e9180c0a65a81635d1583ddf  spec.json
```
