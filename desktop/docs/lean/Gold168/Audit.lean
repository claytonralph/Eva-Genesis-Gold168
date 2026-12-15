/-
  Axiom audit: prints the axioms each headline theorem depends on. A theorem proved only with
  `decide` and ordinary tactics shows at most propext / Classical.choice / Quot.sound; one that
  used `native_decide` additionally shows `Lean.ofReduceBool`. Output goes to the build log.
  STATUS: SOURCE ONLY — NOT COMPILED.
-/
import Gold168.Basic
import Gold168.PowerMaps
import Gold168.Transvection
import Gold168.Matrices
import Gold168.Cipher

open Gold168

#print axioms no_small_factor
#print axioms mul_comm'
#print axioms no_zero_divisors
#print axioms order_127_chk
#print axioms mul_assoc_chk
#print axioms mul_distrib_chk
#print axioms cube_left_inverse
#print axioms cube_right_inverse
#print axioms pair_11_104_chk
#print axioms gold_identity_chk
#print axioms cube_fixed_points_chk
#print axioms cycles_cube_chk
#print axioms degrees_chk
#print axioms tau_involution
#print axioms tau_gf2_linear_chk
#print axioms tau_not_field_linear
#print axioms cauchy_00
#print axioms inverse_00
#print axioms mds_00
#print axioms mds_10
#print axioms basis_roundtrip_chk
#print axioms decrypt_encrypt
#print axioms xorKey_involution
#print axioms domain_key_injective
#print axioms frozen_domains_distinct
