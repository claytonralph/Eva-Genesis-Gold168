# Lean 4 formalisation — verification status

OPERATION AURORA — AXIOM FINALIS · 13 December 2026.

## Headline

**No theorem in this directory has been machine-verified by Lean.** The sources are complete (61
theorem declarations, with no `sorry`, `admit` or user-declared `axiom`), but they have **never been
compiled**. A file that has not been compiled may contain syntax or elaboration errors, and nothing
here should be cited as Lean-verified until `verify.sh` reports `BUILD SUCCEEDED`.

## Verification procedure

The required Lean toolchain was unavailable during the recorded qualification. No successful compilation is recorded. With the pinned toolchain installed, copy `docs/lean/` to a writable directory and run `sh verify.sh` there.

## What was done instead

* `python_mirror.py` re-implements, step by step, every Boolean predicate that a `decide` /
  `native_decide` proof asks Lean to evaluate. It uses the same algorithms (shift-and-add
  multiplication, repeated-multiplication powers, Laplace determinant in characteristic 2,
  list-based diffusion with write-back). All 50 predicates evaluate to `true`
  (`../evidence/lean_predicates_python_mirror.json`). This shows the statements are true. It does
  not show the Lean files compile, and it is **not** a Lean verification.
* The same statements were already established independently by Z3 and by exhaustive computation
  (`../FORMAL_PROOFS.md`).
* `gen_matrices.py` generates the matrix data from `spec.json` and asserts that the domain strings
  written in `Cipher.lean` equal `PROFILE_FREEZE.json`, so no constant was retyped by hand.

## Coverage of the eleven results (if the build succeeds)

Proof styles: **K** = `decide` / structural proof checked by the Lean kernel. **N** = `native_decide`
(adds the Lean compiler to the trust base via `Lean.ofReduceBool`; `Audit.lean` prints which theorems
depend on it).

| result | Lean file | what is formalised | style | coverage |
|---|---|---|---|---|
| 1 field | Basic | no factor of degree 1–3 divides 131 (⇔ irreducible for degree 7, by a standard fact not formalised); closure, commutativity, identity, no zero divisors, inverses, a¹²⁷ = 1, Frobenius; associativity and distributivity | K; N for the two 2²¹-case axioms | **partial**: the irreducibility criterion and "these axioms make a field" are not formalised |
| 2 power permutations | PowerMaps | (aᵉ)^{e′} = a for 3/85 both directions, 11/104, 23/116, 126/126; ∀-forms for x³ | K | **full** for 𝔽 = {0…127} |
| 3 algebraic degree | PowerMaps | degree of all seven frozen exponents via Möbius transform | N | **partial**: equality instances only; the general bound deg ≤ wt(e) is not formalised |
| 4 Gold identity | PowerMaps | all 16,384 pairs | K | **full** |
| 5 fixed points / cycles | PowerMaps | fixed points of x³; cycle lengths 126 / 63 / 2 for x³, x¹¹, x¹²⁶ | K; N | **full** for those exponents (x²³ omitted) |
| 6 Cauchy ⇒ MDS | Matrices | Cauchy representation, distinct points, non-zero scales, M·M⁻¹ = M⁻¹·M = I, all 923 / 69 minors non-zero | K; N | **full for the four frozen matrices**; the general Cauchy determinant theorem is not formalised |
| 7 transvection | Transvection | involution, GF(2)-linearity, zero/non-zero preservation, fixed set (64), non-𝔽-linearity | K | **full** |
| 8 D₀, D₁ bijective | Matrices + Basic | stored inverses undo both layers on all 168 basis vectors; GF(2)-linearity of a ↦ c·a and of τ | N; K | **partial**: the step "linear + basis check ⇒ all 2¹⁶⁸ states" is written, not formalised |
| 9 permutation / decryption | Cipher | general theorem: for any state type, key involution, S⁻¹∘S = id, D_r⁻¹∘D_r = id ⇒ decrypt ∘ encrypt = id; key XOR is an involution | K (structural, no computation) | **full** at the abstract level; the link from the abstract S, D to the concrete 168-bit maps is not formalised |
| 10 injective SHAKE input | Cipher | d₁ ‖ k₁ = d₂ ‖ k₂ ∧ \|k₁\| = \|k₂\| ⇒ d₁ = d₂ ∧ k₁ = k₂; the nine frozen domains are distinct | K | **full** |
| 11 deterministic KATs | — | not a theorem | — | not formalised |

Distinction requested by the brief:

* **Fully machine-verified theorems:** none yet (no successful build).
* **Fully formalised (pending a build):** results 2, 4, 7, 10; result 9 at the abstract level;
  results 5 and 6 for the frozen instances.
* **Partially formalised:** results 1, 3, 8.
* **Not formalised:** result 11; the general theorems behind 1, 3 and 6.

## Files

| file | contents |
|---|---|
| `lean-toolchain`, `lakefile.lean`, `Gold168.lean` | project (core Lean 4 v4.15.0, no dependencies) |
| `Gold168/Basic.lean` | bounded-check lemmas, GF(2)[x] remainder, field arithmetic, field identities |
| `Gold168/PowerMaps.lean` | Theorems 2–5 |
| `Gold168/Transvection.lean` | Theorem 7 |
| `Gold168/Matrices.lean` | generated: matrix data, Theorem 6, Theorem 8 basis check |
| `Gold168/Cipher.lean` | Theorems 9 and 10 (structural) |
| `Gold168/Audit.lean` | `#print axioms` for headline theorems |
| `verify.sh`, `logs/` | build script and verification logs |
| `gen_matrices.py`, `python_mirror.py` | data generator; predicate mirror |
