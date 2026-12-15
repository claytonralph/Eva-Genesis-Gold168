# Mathematical foundations: consolidated results and proofs

OPERATION AURORA — AXIOM FINALIS · 13 December 2026 · Dr. Ralph Clayton — VTM Labs. Supersedes the
AURORA FINALIS version (`finalis_previous/FORMAL_PROOFS.md`) and the AURORA version (`aurora_previous/`).
Changes in AXIOM FINALIS: Lean 4 sources added (§0, §6), with their status stated exactly. No result was weakened; assumptions were
made explicit, two proofs were completed, and every result now carries a verification class.

## 0. Verification classes and what they mean

| class | meaning | what it does **not** mean |
|---|---|---|
| **MC** machine-checked | the statement, for *all* inputs, was proved by the Z3 SMT solver (4.13.0) on a bit-vector encoding: Z3 reported the negation UNSAT (`src/smt_proofs.py` → `evidence/smt_proofs.json`) | not a proof-assistant certificate; trusts Z3 and the correctness of the encoding |
| **EX** exhaustive computation | every case of a finite statement was enumerated by a script (`src/gold168_math.py`, `src/exhaustive_field.py`) | trusts the script and interpreter |
| **WP** written proof | a human-readable proof is given here; internally reviewed | **not** independent peer review |
| **CO** computational observation | supported by sampled or reproduced computation, not proved | not a proof |
| **UR** unreviewed proposition | stated in an archive; not re-examined | — |

**Proof assistant (Lean 4).** Complete Lean 4 sources covering ten of the eleven results are in
`lean/` (61 theorems, no `sorry`/`admit`/axioms). **They have not been compiled.** The Director
approved installation, but the Lean toolchain download (release.lean-lang.org) is refused by the
session's network policy (`lean/logs/`). The Lean column below therefore reads "source" and never
"verified". A Python mirror shows that every predicate the Lean proofs evaluate is true; that is not a
Lean check. These proofs have not been independently peer reviewed.

**Encoding note for MC.** 𝔽 elements are 7-bit bit-vectors; multiplication is shift-and-add reduced by
0x83; powers by square-and-multiply; τ(a) = a ⊕ ((a ≫ 1) & 1). These definitions match `lab168.py`
on all 16,384 products (EX, Theorem 1 check).

## 1. Summary of the eleven GOLD168 results

| # | result | WP | MC | EX | Lean 4 (not compiled) | final status |
|---|---|:-:|:-:|:-:|---|---|
| 1 | x⁷ + x + 1 irreducible; 𝔽 a field; 𝔽* cyclic of prime order 127 | ✓ | 7 of 8 field statements | ✓ all axioms incl. associativity (2,097,152 triples) | partial source | **proved (WP + MC + EX)** |
| 2 | xᵉ a permutation with inverse x^{e′} for the four frozen pairs | ✓ | ✓ all four pairs, both directions for 3/85 | ✓ | full source | **proved** |
| 3 | deg xᵉ ≤ wt(e); equality for the frozen exponents | bound ✓ | — | equality ✓ | partial source (equality) | bound proved; equality **by exhaustion** (literature theorem cited, not re-proved) |
| 4 | Gold identity (y + a)³ = y³ + ay² + a²y + a³ | ✓ | ✓ | ✓ | full source | **proved** |
| 5 | fixed points and cycle structure of xᵉ | ✓ | fixed points of x³ ✓ | ✓ | full source (frozen exponents) | **proved** |
| 6 | the four matrices are row-scaled Cauchy, hence MDS | ✓ | — | ✓ all minors | full source (frozen matrices) | **proved** |
| 7 | τ is an involutive transvection, not 𝔽-linear | ✓ | ✓ | ✓ | full source | **proved** |
| 8 | D₀, D₁ are GF(2)-linear bijections; inverse group map | ✓ (completed) | components ✓ | ✓ 168 basis vectors | partial source | **proved** (gap closed, §2) |
| 9 | E_K is a permutation; decryption inverts it | ✓ | — | 900 KATs (functional check) | full source (abstract) | **proved** from 2, 8 |
| 10 | (profile, key) ↦ δ_P ‖ K injective | ✓ (assumption tightened) | — | ✓ over the 9 frozen domains | full source | **proved** |
| 11 | deterministic test-vector generation | — | — | reproduced 6/6 | — | **CO** (reproducibility, not a theorem) |

One statement was posed to Z3 and **not** decided: associativity of multiplication (UNKNOWN after
600 s). It is settled by exhaustion over all 128³ triples, 0 failures
(`evidence/field_associativity_exhaustive.json`). Symbolic statements of the full 6-word group maps
(42-bit) did not finish within 10 minutes and were removed from the SMT run; Theorem 8 does not need
them (§2). Z3 results: 18 PROVED, 1 UNKNOWN, 0 REFUTED.

## 2. Proofs, with assumptions made explicit

**Theorem 1 (field).** *Assumption:* none beyond the definition of m. m(x) = x⁷ + x + 1 is irreducible
over GF(2), so 𝔽 = GF(2)[x]/(m) is a field of order 128; 𝔽* is cyclic of prime order 127, and every
element other than 0 and 1 generates it.
*Proof.* Rabin's test for prime degree 7: m is irreducible iff x^{2⁷} ≡ x (mod m) and
gcd(x² − x, m) = 1. The gcd is 1 because m(0) = m(1) = 1; the congruence holds by seven squarings
(EX). A quotient of a polynomial ring by an irreducible is a field; 𝔽* is cyclic (finite subgroup of
a field's multiplicative group); its order 127 is prime, so by Lagrange every element ≠ 1 has order
127. ∎ *MC:* commutativity, distributivity, identity, no zero divisors, a ≠ 0 ⇒ a¹²⁷ = 1, Frobenius
additivity. *EX:* all axioms, unique inverses, agreement with `lab168.mul`.

**Theorem 2 (power permutations).** *Assumption:* 1 ≤ e ≤ 126 and e·e′ ≡ 1 (mod 127). Then
P_e(a) = aᵉ is a bijection of 𝔽 with inverse P_{e′}. Frozen pairs: 3/85, 11/104, 23/116, 126/126.
*Proof.* 0 ↦ 0. For a ≠ 0, (aᵉ)^{e′} = a^{1+127t} = a·(a¹²⁷)ᵗ = a by Theorem 1. ∎ *MC:* (a³)⁸⁵ = a,
(a⁸⁵)³ = a, x³ injective, (a¹¹)¹⁰⁴ = a, (a²³)¹¹⁶ = a, (a¹²⁶)¹²⁶ = a, all for every a.

**Theorem 3 (algebraic degree).** *Statement split.* (a) For every e, deg P_e ≤ wt(e). (b) For the
seven frozen exponents the degree equals wt(e): x³ 2, x⁸⁵ 4, x¹¹ 3, x¹⁰⁴ 3, x²³ 4, x¹¹⁶ 4, x¹²⁶ 6.
*Proof of (a).* With e = Σ_{i∈I} 2ⁱ, aᵉ = ∏_{i∈I} a^{2ⁱ}; each factor is GF(2)-linear in the bits of a
(Frobenius, MC), so every output coordinate is a GF(2)-polynomial of degree ≤ |I|. ∎
*(b)* is established by computing the algebraic normal form of every coordinate (Möbius transform,
EX). It is also an instance of the known theorem that the algebraic degree of a power function x^d on
GF(2ⁿ) is wt(d) (C. Carlet, *Boolean Functions for Cryptography and Coding Theory*, CUP 2021). The
general theorem is cited, not re-proved here.

**Theorem 4 (Gold identity).** For all a, y ∈ 𝔽: (y + a)³ = y³ + a·y² + a²·y + a³; hence
y ↦ (y + a)³ + y³ is GF(2)-affine for fixed a. *Proof.* Binomial expansion with coefficients 1, 3, 3, 1,
all odd, in characteristic 2; affinity because y ↦ y² is GF(2)-linear. ∎ *MC, EX.*

**Theorem 5 (fixed points and cycles).** *Assumption:* gcd(e, 127) = 1. P_e has 1 + gcd(e − 1, 127)
fixed points, and outside {0, 1} every cycle has length ord₁₂₇(e).
*Proof.* aᵉ = a ⇔ a = 0 or a^{e−1} = 1; the latter has gcd(e − 1, 127) solutions in the cyclic group
of order 127. Write a = xᵏ with x primitive (Theorem 1); P_e acts as k ↦ ek mod 127, and for k ≢ 0,
eʲk ≡ k ⇔ eʲ ≡ 1 because 127 is prime. ∎ *MC:* fixed points of x³ are exactly {0, 1}. *EX:* x³ and
x²³ are one 126-cycle, x¹¹ two 63-cycles, x¹²⁶ an involution with 63 transpositions.

**Theorem 6 (Cauchy ⇒ MDS).** *Assumptions (verified for the frozen data, EX):* u₀…u_{n−1},
v₀…v_{n−1} are 2n distinct field elements and every λᵢ ≠ 0. Then every square submatrix of
M = (λᵢ(uᵢ + vⱼ)⁻¹) is nonsingular, so M is MDS and x ↦ Mx has branch number n + 1.
*Proof.* A k × k submatrix of C = ((uᵢ + vⱼ)⁻¹) is the Cauchy matrix of the selected points; by
Cauchy's determinant formula (characteristic 2)
det = ∏_{i<j}(uᵢ + u_j)(vᵢ + v_j) / ∏_{i,j}(uᵢ + vⱼ), non-zero because all points are distinct. Row
scaling by non-zero λᵢ multiplies each minor by a non-zero product. A matrix all of whose square minors
are non-zero is MDS (standard; MacWilliams–Sloane, ch. 11). ∎ *EX:* the representation, the
determinant formula on each full matrix, and all 923 (6 × 6) / 69 (4 × 4) minors = C(2n, n) − 1, none zero.

**Theorem 7 (transvection).** τ = I + E₀₁ on GF(2)⁷ satisfies (τ − I)² = 0, rank(τ − I) = 1, det τ = 1,
τ² = I; it fixes exactly the 64 words with bit 1 = 0; it maps 0 to 0 and non-zero to non-zero; it is not
𝔽-linear. *Proof.* E₀₁ maps e₁ ↦ e₀ and the other basis vectors to 0, so E₀₁² = 0, hence τ² = I and
det τ = det(I + N) = 1 for nilpotent N. τ(y) = y ⇔ E₀₁y = 0 ⇔ bit 1 of y is 0. τ is injective
(involution) and τ(0) = 0, so it preserves non-zero. Counterexample to 𝔽-linearity: τ(2·1) = τ(2) = 3,
but 2·τ(1) = 2. ∎ *MC:* involution, GF(2)-linearity, zero/non-zero preservation, fixed set. *EX.*

**Theorem 8 (diffusion layers are invertible) — proof completed.** D₀ and D₁ are GF(2)-linear
bijections of GF(2)¹⁶⁸; the inverse group map is y ↦ M⁻¹(τ₀(y)), τ₀ = τ on y₀.
*Proof.* (i) *Linearity.* For fixed c ∈ 𝔽, a ↦ c·a is GF(2)-linear by distributivity (MC); hence
y ↦ My is GF(2)-linear on 𝔽ⁿ, and τ₀ is GF(2)-linear (Theorem 7, MC). A group map τ₀ ∘ M is a
composition of linear maps; D_a applies group maps to disjoint word sets, so D_a is linear.
(ii) *Bijectivity.* M is invertible (Theorem 6, its determinant is non-zero) and τ₀ is an involution, so
τ₀ ∘ M has inverse M⁻¹ ∘ τ₀. A map acting independently and bijectively on the blocks of a partition
is bijective. (iii) *Agreement with the stored inverses.* Because both the forward map and the stored
inverse are linear, checking inverse(forward(eᵢ)) = eᵢ on the 168 basis vectors eᵢ proves it for all
2¹⁶⁸ states (EX, done for both axes). ∎
*Change from AURORA:* AURORA listed linearity as "sampled (1,000 pairs)". Part (i) replaces the
sample by a proof, so the basis-vector check is now a complete argument, not evidence.

**Theorem 9 (permutation and correct decryption).** For every profile and every key K, E_K is a
bijection and the decryption of the specification equals E_K⁻¹.
*Proof.* E_K = A_{k_R} ∘ D_{(R−1) mod 2} ∘ S ∘ A_{k_{R−1}} ∘ … ∘ D₀ ∘ S ∘ A_{k₀}, where A_k is XOR with k
(an involution), S is bijective (Theorem 2) and D_a bijective (Theorem 8). The inverse of a composition
of bijections is the reverse composition of their inverses, which is exactly the specified decryption. ∎
The 900 KATs in both directions are a functional check, not part of the proof. *This is a functional
property and is not security evidence.*

**Theorem 10 (injective SHAKE256 input) — assumption tightened.** *Assumptions:* (A1) the domain
strings δ_P of distinct profiles are distinct; (A2) every key has the same length (32 bytes). Then
(P, K) ↦ δ_P ‖ K is injective.
*Proof.* If δ_P ‖ K = δ_Q ‖ K′, the two strings have equal length, and by A2 so do δ_P and δ_Q; their
equal-length prefixes coincide, so δ_P = δ_Q, hence P = Q by A1, and then K = K′. ∎
*Change from AURORA:* prefix-freeness (verified, EX) is a stronger property and is **not needed**;
A2 is what the proof uses and is now stated. *Not claimed:* injectivity or independence of SHAKE256
*outputs*, which rests on the standard assumptions about SHAKE256 and cannot be proved here.

**Proposition 11 (deterministic test vectors) — computational observation.** `qualify.py` derives its
corpus from `random.Random(16828)` plus fixed edge cases, and regenerates byte-identical
`gold168_kats.json` and `qualification.json` under CPython 3.11, 3.12 and 3.13 with two hash seeds each
(6/6; `evidence/gold168_replay/cross_version.txt`). It depends on CPython's Mersenne Twister and
`random.randbytes`, so it is a reproducibility observation, not a theorem.
