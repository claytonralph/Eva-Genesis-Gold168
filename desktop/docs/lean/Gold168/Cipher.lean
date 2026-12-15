/-
  GOLD168 formalisation — Part 5: structural theorems that need no computation
  (FORMAL_PROOFS Theorems 9 and 10). Fully general statements; no `decide`.
  STATUS: SOURCE ONLY — NOT COMPILED (see ../VERIFICATION_STATUS.md).
-/
import Gold168.Basic

namespace Gold168

/-! ## Theorem 9: the specified decryption inverts encryption

  Abstract over the state type σ, the per-round key addition `key r`, the S-layer and the
  per-round diffusion `D r`. Assumptions are exactly those proved elsewhere:
  key addition is an involution, S⁻¹ ∘ S = id, D_r⁻¹ ∘ D_r = id. -/

section Rounds
variable {σ : Type} (key : Nat → σ → σ) (S Sinv : σ → σ) (D Dinv : Nat → σ → σ)

/-- r rounds of: key addition, S-layer, diffusion. -/
def encRounds : Nat → σ → σ
  | 0,     s => s
  | r + 1, s => D r (S (key r (encRounds r s)))

/-- The specification's decryption order: undo round r first. -/
def decRounds : Nat → σ → σ
  | 0,     s => s
  | r + 1, s => decRounds r (key r (Sinv (Dinv r s)))

theorem dec_enc_rounds
    (hk : ∀ r s, key r (key r s) = s) (hS : ∀ s, Sinv (S s) = s) (hD : ∀ r s, Dinv r (D r s) = s) :
    ∀ R s, decRounds key Sinv Dinv R (encRounds key S D R s) = s := by
  intro R
  induction R with
  | zero => intro s; rfl
  | succ r ih => intro s; simp only [encRounds, decRounds, hD, hS, hk, ih]

/-- Full permutation with the final key addition `key R` (no diffusion after it). -/
def encrypt (R : Nat) (s : σ) : σ := key R (encRounds key S D R s)
def decrypt (R : Nat) (c : σ) : σ := decRounds key Sinv Dinv R (key R c)

theorem decrypt_encrypt
    (hk : ∀ r s, key r (key r s) = s) (hS : ∀ s, Sinv (S s) = s) (hD : ∀ r s, Dinv r (D r s) = s) :
    ∀ R s, decrypt key Sinv Dinv R (encrypt key S D R s) = s := by
  intro R s
  simp only [encrypt, decrypt, hk]
  exact dec_enc_rounds key S Sinv D Dinv hk hS hD R s

end Rounds

/-- Key addition on states `Fin 24 → Nat` is an involution (discharges `hk` above). -/
def xorKey (k s : Fin 24 → Nat) : Fin 24 → Nat := fun i => s i ^^^ k i

theorem xorKey_involution (k s : Fin 24 → Nat) : xorKey k (xorKey k s) = s := by
  funext i
  simp [xorKey, Nat.xor_assoc, Nat.xor_self, Nat.xor_zero]

/-! ## Theorem 10: (profile, key) ↦ δ_P ‖ K is injective when keys have fixed length -/

theorem domain_key_injective {α : Type} {d₁ d₂ k₁ k₂ : List α}
    (hk : k₁.length = k₂.length) (h : d₁ ++ k₁ = d₂ ++ k₂) : d₁ = d₂ ∧ k₁ = k₂ :=
  List.append_inj' h hk

/-- The nine frozen domain strings (without the terminating NUL, which all share). -/
def frozenDomains : List String :=
  [ "EVA-GENESIS/CORE-VI/Gold168/round-keys/v1",
    "EVA-GENESIS/168-LAB/v2/G16/e3/r16/round-keys/v1",
    "EVA-GENESIS/168-LAB/v2/G20/e3/r20/round-keys/v1",
    "EVA-GENESIS/168-LAB/v2/G24/e3/r24/round-keys/v1",
    "EVA-GENESIS/168-LAB/v2/H11-12/e11/r12/round-keys/v1",
    "EVA-GENESIS/168-LAB/v2/H23-12/e23/r12/round-keys/v1",
    "EVA-GENESIS/168-LAB/v2/H23-16/e23/r16/round-keys/v1",
    "EVA-GENESIS/168-LAB/v2/H126-12/e126/r12/round-keys/v1",
    "EVA-GENESIS/168-LAB/v2/H126-16/e126/r16/round-keys/v1" ]

/-- Assumption A1 of Theorem 10 holds for the frozen data: the domains are pairwise distinct. -/
theorem frozen_domains_distinct : frozenDomains.Nodup := by decide

end Gold168
