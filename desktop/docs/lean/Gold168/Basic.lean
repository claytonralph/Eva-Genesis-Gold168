/-
  GOLD168 formalisation — Part 1: bounded checks, GF(2^7) arithmetic, field identities.
  Lean 4 core only (no Mathlib). Target toolchain: leanprover/lean4:v4.15.0.

  STATUS (12 Dec 2026): SOURCE ONLY — NOT COMPILED. The Lean toolchain could not be installed
  (release.lean-lang.org is refused by the session's network policy). Nothing in this file has
  been checked by Lean. See ../VERIFICATION_STATUS.md. Run ../verify.sh where Lean is available.

  Proof styles used:
    * `by decide`        — kernel-checked evaluation (full Lean trust base).
    * `by native_decide` — evaluation by compiled code; adds the Lean compiler to the trust base
                           (`Lean.ofReduceBool` axiom). Used only for checks with 2^21 cases.
  No `sorry`, `admit` or custom `axiom` is used anywhere.
-/
namespace Gold168

set_option maxRecDepth 200000
set_option maxHeartbeats 0

/-! ## Bounded quantification over `Nat` via Boolean checks -/

/-- `allBelow n p` is `true` iff `p a = true` for every `a < n`. -/
def allBelow (n : Nat) (p : Nat → Bool) : Bool := (List.range n).all p

theorem allBelow_spec {n : Nat} {p : Nat → Bool} (h : allBelow n p = true) :
    ∀ a, a < n → p a = true := by
  intro a ha
  unfold allBelow at h
  rw [List.all_eq_true] at h
  exact h a (List.mem_range.mpr ha)

/-- `anyBelow n p` is `true` iff some `a < n` has `p a = true`. -/
def anyBelow (n : Nat) (p : Nat → Bool) : Bool := (List.range n).any p

theorem anyBelow_spec {n : Nat} {p : Nat → Bool} (h : anyBelow n p = true) :
    ∃ a, a < n ∧ p a = true := by
  unfold anyBelow at h
  rw [List.any_eq_true] at h
  obtain ⟨a, ha, hp⟩ := h
  exact ⟨a, List.mem_range.mp ha, hp⟩

/-! ## GF(2)[x] reduction and irreducibility of x^7 + x + 1 (= 131) -/

/-- Remainder of the binary polynomial `a` modulo `m` (both encoded as `Nat` bit vectors);
    `fuel` bounds the number of reduction steps. -/
def pmod : Nat → Nat → Nat → Nat
  | 0,        a, _ => a
  | fuel + 1, a, m =>
      if a == 0 || Nat.log2 a < Nat.log2 m then a
      else pmod fuel (a ^^^ (m <<< (Nat.log2 a - Nat.log2 m))) m

/-- No binary polynomial of degree 1, 2 or 3 (encodings 2 … 15) divides 131.
    For a degree-7 polynomial this is equivalent to irreducibility over GF(2). -/
theorem no_small_factor :
    allBelow 16 (fun q => q < 2 || pmod 16 131 q != 0) = true := by decide

/-! ## Field arithmetic, exactly as in the reference implementation -/

/-- Multiplication by x, reduced modulo x^7 + x + 1. -/
def xtime (a : Nat) : Nat := if a * 2 ≥ 128 then (a * 2) ^^^ 131 else a * 2

/-- Shift-and-add multiplication (7 steps). -/
def mulAux : Nat → Nat → Nat → Nat → Nat
  | 0,     _, _, r => r
  | n + 1, a, b, r => mulAux n (xtime a) (b / 2) (if b % 2 = 1 then r ^^^ a else r)

def mul (a b : Nat) : Nat := mulAux 7 a b 0

/-- Powers by repeated multiplication (`gpow a 0 = 1`). -/
def gpow (a : Nat) : Nat → Nat
  | 0     => 1
  | e + 1 => mul (gpow a e) a

/-! ## Field identities on 𝔽 = {0, …, 127} -/

theorem mul_closed_chk :
    allBelow 128 (fun a => allBelow 128 (fun b => decide (mul a b < 128))) = true := by decide

theorem mul_comm_chk :
    allBelow 128 (fun a => allBelow 128 (fun b => mul a b == mul b a)) = true := by decide

theorem mul_comm' : ∀ a b, a < 128 → b < 128 → mul a b = mul b a := by
  intro a b ha hb
  have h := allBelow_spec (allBelow_spec mul_comm_chk a ha) b hb
  simpa using h

theorem mul_one_chk : allBelow 128 (fun a => mul a 1 == a && mul 1 a == a) = true := by decide

theorem no_zero_divisors_chk :
    allBelow 128 (fun a => allBelow 128 (fun b =>
      a == 0 || b == 0 || mul a b != 0)) = true := by decide

theorem no_zero_divisors : ∀ a b, a < 128 → b < 128 → a ≠ 0 → b ≠ 0 → mul a b ≠ 0 := by
  intro a b ha hb h0a h0b
  have h := allBelow_spec (allBelow_spec no_zero_divisors_chk a ha) b hb
  simp [h0a, h0b] at h
  exact h

theorem inverse_exists_chk :
    allBelow 128 (fun a => a == 0 || anyBelow 128 (fun b => mul a b == 1)) = true := by decide

/-- a^127 = 1 for every non-zero a (𝔽* has order 127). -/
theorem order_127_chk : allBelow 128 (fun a => a == 0 || gpow a 127 == 1) = true := by decide

/-- Additivity of squaring (Frobenius). -/
theorem frobenius_chk :
    allBelow 128 (fun a => allBelow 128 (fun b =>
      mul (a ^^^ b) (a ^^^ b) == (mul a a ^^^ mul b b))) = true := by decide

/-- Associativity: 2,097,152 cases. Compiled evaluation (trust base includes the compiler). -/
theorem mul_assoc_chk :
    allBelow 128 (fun a => allBelow 128 (fun b => allBelow 128 (fun c =>
      mul (mul a b) c == mul a (mul b c)))) = true := by native_decide

/-- Distributivity: 2,097,152 cases. Also gives GF(2)-linearity of a ↦ c·a (Theorem 8 (i)). -/
theorem mul_distrib_chk :
    allBelow 128 (fun c => allBelow 128 (fun a => allBelow 128 (fun b =>
      mul c (a ^^^ b) == (mul c a ^^^ mul c b)))) = true := by native_decide

end Gold168
