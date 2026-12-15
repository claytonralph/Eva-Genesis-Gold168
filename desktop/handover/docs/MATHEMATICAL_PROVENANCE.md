# GOLD168 mathematical provenance — definitive record

OPERATION AURORA — AXIOM FINALIS · 12 December 2026 · Dr. Ralph Clayton — VTM Labs.

This document records where each constant and design decision of GOLD168 came from, using only the
restored, manifest-verified VTM Labs archives. Every entry is one of three kinds:

* **RECOVERED** — the origin is reproduced or quoted from archived code or text;
* **RECORDED DECISION** — the archive records that a choice was made but gives no quantitative reason;
* **UNDOCUMENTED** — no rationale exists in any supplied archive. **No explanation has been invented.**

The original evidence is preserved byte for byte in `provenance_evidence/` (hashes in
`provenance_evidence/PROVENANCE_SHA256.txt`; the CORE V, CORE VI and CORE II files were checked
against their archives' own SHA256SUMS manifests).

## 1. Summary

| element | kind | origin | evidence |
|---|---|---|---|
| four diffusion matrices (with inverses, points, scales) | **RECOVERED — reproduced exactly** | CORE V LEVIATHAN seeded generator | §2 |
| matrix-generation procedure | **RECOVERED** | CORE V `leviathan.matrix_search` and its helpers | §2 |
| word-size term 100·w in the seed | **RECOVERED** (from code) | CORE V `build()`: the same loop builds an 8-bit comparison object with w = 8 | §2.3 |
| seed base 9000 | **UNDOCUMENTED** | CORE V `build()` | §2.3 |
| transvection τ | **RECOVERED** (rationale and proof archived) | CORE VI TRANSCENDENCE | §3 |
| field polynomial x⁷ + x + 1 | **UNDOCUMENTED** (earliest use traced) | CORE II FOUNDATION | §4 |
| S = x³ | **RECOVERED** (as an inherited choice) | CORE II–III Gold-map work; stated as inherited in CORE VI | §4 |
| 4 × 6 grid of 7-bit words named "Gold168" | **RECOVERED** | CORE V `build()` | §2.3 |
| 12 rounds, G12 domain string | **RECORDED DECISION** | CORE VI | §5 |
| G16, G20, G24, H-profiles and their domain labels | **RECORDED DECISION** ("experimental decisions") | CORE XVI | §5 |
| construction described in CORE IV MONOLITH | **NEGATIVE** — not the origin | CORE IV | §6 |

## 2. The four diffusion matrices

### 2.1 Result

Running the archived CORE V function `matrix_search(n, 7, 0x83, seed)` with the seeds below reproduces
**every** stored entry of `spec.json` `axes`: matrix, inverse, `source_rows`, `source_cols` and
`scales`.

| axis | variant | n | seed | accepted draws (of 128) | XOR programme length | square minors checked |
|---|---|---:|---:|---:|---:|---:|
| 0 (rows) | 0 | 6 | 9700 | 107 | 332 | 923 |
| 0 (rows) | 1 | 6 | 9701 | 111 | 342 | 923 |
| 1 (columns) | 0 | 4 | 9710 | 123 | 152 | 69 |
| 1 (columns) | 1 | 4 | 9711 | 117 | 157 | 69 |

Reproduced under CPython 3.12.3 and 3.13.18, from the extracted archive and from the preserved copy
inside this distribution (`evidence/matrix_provenance_replay.json`,
`matrix_provenance_replay_script_run.json`, `matrix_provenance_replay_script_run_py312.json`,
`matrix_provenance_from_preserved_copy.json`; script `src/matrix_provenance.py`).

### 2.2 Procedure (as implemented in the archived code)

1. `rng = random.Random(seed)` (CPython Mersenne Twister).
2. 128 candidate draws, each `rng.sample(range(128), 2n)` (the 2n Cauchy points u ‖ v) and
   `rng.sample(range(1, 128), n)` (the n row scales λ).
3. Reject a draw whose row XOR-sums repeat or are zero.
4. Form M[i][j] = λᵢ (uᵢ + vⱼ)⁻¹; rank accepted draws by total bit weight of the 7 × 7 binary
   multiplication matrices; keep the best four.
5. Of those four, choose the one with the fewest XORs in the archived straight-line search
   (`linear_search.cost`, built on `certify.xor_program`).
6. Certify all square minors non-zero and compute the inverse.

The selection criterion (steps 4–5) is implementation cost. This is RECOVERED from code; the archive
contains no further statement of intent.

### 2.3 The seed formula

`build()` in CORE V `leviathan.py` contains the loop
`for name,r,c,w,p,… in [('Gold168',4,6,7,0x83,…), ('AESref168',3,7,8,0x11b,…)]` and computes
`seed = 9000 + w·100 + axis·10 + j`. So the term 100·w encodes the word size (w = 7 for Gold168, w = 8
for the 8-bit comparison object built in the same loop). The term 10·axis and the variant j index the
four matrices. **Why the base is 9000 is not recorded anywhere.** It is an arbitrary-looking constant
of the kind usually chosen to make a search reproducible; that remark is an observation, not a
recovered rationale.

### 2.4 Portability note

The procedure depends on CPython's `random.sample`. The constants themselves are fixed in `spec.json`
and do not depend on any interpreter.

## 3. The transvection τ (CORE VI TRANSCENDENCE)

CORE VI `research/01_CORE.md` introduces τ(x) = x ⊕ bit₁(x), applied to the first output word of every
group, while stating that "the inherited Gold168 geometry, field polynomial 0x83, cubic substitution
and all four selected diffusion matrices are unchanged". Its archived rationale is an exact
*restricted symmetry exclusion*: it proves that τ does not intertwine any non-trivial pair of
field-multiplication maps (τ ∘ M_a = M_b ∘ τ forces a = b = 1). The proof uses the fact that similar
multiplication operators have equal minimal polynomials, so b would be a Frobenius conjugate of a, and
then shows that no Frobenius power is compatible with τ(2) = 3. It also proves that τ preserves word
supports and branch numbers. Status: RECOVERED, with the archived proof preserved.

## 4. Field polynomial and S-box

* **x⁷ + x + 1 (131).** Earliest use traced: CORE II FOUNDATION `src/gold_scaling.py`, which analyses
  the Gold map at n = 7 with 0x83 alongside n = 5 with 0x25. No rationale appears there or later.
  *Observation only:* 131 and 37 (0x25) are each the smallest integer encoding an irreducible binary
  polynomial of their degree (`FORMAL_PROOFS.md`; checked exhaustively). Whether that motivated the
  choice is not recorded. Status: UNDOCUMENTED.
* **S = x³.** It comes from the CORE II–III quadratic-circuit synthesis of Gold power maps and is stated
  as inherited in CORE VI. Its classical properties (permutation for odd n = 7; algebraic degree 2;
  APN for odd n) are standard literature (`LITERATURE_REVIEW.md` §2.2). Status: RECOVERED as an
  inherited choice.

## 5. Rounds and profiles

* **G12 (12 rounds) and its domain string `EVA-GENESIS/CORE-VI/Gold168/round-keys/v1`.** These were
  introduced with CORE VI's fixed research profile and SHAKE256 key expansion. No quantitative reason
  for 12 rounds was found. Status: RECORDED DECISION.
* **G16, G20, G24 and H11-12, H23-12, H23-16, H126-12, H126-16.** These were introduced in CORE XVI
  JUDGEMENT DUAL168, whose report states that the selected candidate configurations and domain labels
  are experimental decisions and that G20 and H23-12 merit further research, not final selection.
  The G20 domain first appears in CORE XVIII FORTRESS binaries. Status: RECORDED DECISION; no
  quantitative rationale.

## 6. Checkpoints that are *not* the origin

CORE IV MONOLITH describes a Cauchy construction with one common scale and v_j = u_j + offset, and a
4-word circulant [2, 3, 1, 1]. None of the four frozen matrices fits that description
(`evidence/core_iv_comparison.json`). Status: NEGATIVE, preserved.

## 7. Historical checkpoints

| checkpoint | contribution to the frozen design |
|---|---|
| CORE II FOUNDATION | earliest traced 0x83; Gold-map circuit analysis |
| CORE III ARCHITECT | Gold-map x³ circuits |
| CORE IV MONOLITH | an earlier matrix construction (not used) |
| CORE V LEVIATHAN | "Gold168" geometry; the seeded matrix generator; the four matrices |
| CORE VI TRANSCENDENCE | τ with proof; 12-round profile; SHAKE256 key expansion; G12 domain |
| CORE XVI JUDGEMENT DUAL168 | G16/G20/G24/H-profiles as experimental decisions |
| CORE XVIII FORTRESS | first binaries containing the G20 domain |
| EVENT HORIZON | candidate-freeze specification 1.0 |
| AURORA FINALIS | provenance reproduced |
| AURORA — AXIOM FINALIS | specification 1.1 adopted (documentation only); this record |

## 8. What this record does not do

It does not supply reasons the archives lack, and it does not evaluate whether any constant was a good
choice from a security standpoint.
