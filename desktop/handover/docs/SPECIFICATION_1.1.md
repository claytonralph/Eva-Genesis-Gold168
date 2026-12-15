# GOLD168 specification 1.1 (documentation-only revision)

**Status: ADOPTED, 12 December 2026**, by the authority of the Research Director, Dr. Ralph Clayton
(VTM Labs), granted in the OPERATION AURORA — AXIOM FINALIS brief: "adopt specification 1.1 as a
documentation-only revision, provided the mathematical architecture remains unchanged".

* **The mathematical architecture is unchanged.** Every constant, matrix, domain string, round count
  and operation is identical to specification 1.0 (`specification_original/SPECIFICATION.md`). The
  normative data files `spec.json` and `PROFILE_FREEZE.json` are the 1.0 files, byte for byte. 1.0 is
  preserved permanently in `specification_original/`.
* **Behavioural identity is demonstrated** (`SPECIFICATION_CHANGELOG.md` §4): an implementation written
  from this text, rebuilding the matrices from their Cauchy parameters, reproduces all 900 frozen
  1.0 known-answer vectors in both directions and every expanded-key hash
  (`evidence/spec11_conformance.json`).
* **Conformance test:** an implementation conforms to 1.1 if and only if it conforms to 1.0, i.e.
  reproduces the 900 frozen known-answer vectors (`kat/gold168_kats.json`).
* **This is not a security specification.** No security level is claimed for any profile (§9).

Conventions. "MUST" is normative. Sections marked *informative* add explanation or history and impose
no requirement. Changes from 1.0 are tagged **[1.1-Cn]** and listed in the changelog.

---

## 1. Notation [1.1-C1]

| symbol | meaning |
|---|---|
| 𝔽 | GF(2⁷) = GF(2)[x]/(m(x)), m(x) = x⁷ + x + 1, encoded as the integer 131 (0x83). An element is a 7-bit integer; bit i is the coefficient of xⁱ |
| ⊕, + | addition in 𝔽 (bitwise XOR) |
| a·b | multiplication in 𝔽 |
| a⁻¹ | multiplicative inverse in 𝔽 (a ≠ 0) |
| w₀ … w₂₃ | the 24 words of the state, each in 𝔽 |
| R | number of rounds of the selected profile |
| k₀ … k_R | round keys, each a 24-word state |
| S | the S-layer: wᵢ ↦ wᵢ³ for every i |
| D₀, D₁ | the two diffusion layers (axis 0 and axis 1) |
| M[a][v], M⁻¹[a][v] | the matrix of axis a, variant v ∈ {0, 1}, and its inverse, as stored in `spec.json` `axes[a][v]` |
| τ | the transvection on one 7-bit word: τ(y) = y ⊕ ((y ≫ 1) & 1) |
| ‖ | byte-string concatenation |

## 2. State, packing and grid

Unchanged from 1.0. The block is exactly 21 bytes. Interpret it as an unsigned little-endian integer
N; word i is bits 7i … 7i + 6 of N, least significant bit first (wᵢ = (N ≫ 7i) & 0x7F). Packing is the
inverse. The 24 words are placed in a 4 × 6 grid in **row-major order**: row ρ, column c holds
w_{6ρ+c}, for ρ ∈ {0,…,3}, c ∈ {0,…,5}.

## 3. Groups, numbering and word order [1.1-C2, 1.1-C3]

1.0 said "store results back in group order" without defining the order inside a column, nor how
groups are numbered for the matrix-variant choice g mod 2. Both conventions below are those of the
reference `lab168.py` and are confirmed by all 900 KATs; 1.1 makes them explicit.

* **Axis 0 (rows).** There are four groups g = 0, 1, 2, 3, numbered top to bottom. Group g is the
  ordered vector (y₀, …, y₅) = (w_{6g}, w_{6g+1}, …, w_{6g+5}), i.e. left to right.
* **Axis 1 (columns).** There are six groups g = 0, …, 5, numbered left to right. Group g is the
  ordered vector (y₀, y₁, y₂, y₃) = (w_g, w_{6+g}, w_{12+g}, w_{18+g}), i.e. **top to bottom**, so y₀
  is the row-0 word.
* Results are written back to the same positions they were read from, in the same order.

## 4. Field and S-layer

Unchanged. S(a) = a³, S⁻¹(a) = a⁸⁵, with 0 ↦ 0. Since 3 · 85 = 255 ≡ 1 (mod 127), S⁻¹ ∘ S = id
(machine-checked; `FORMAL_PROOFS.md` Theorem 2).

## 5. Diffusion

### 5.1 Group map (normative, unchanged)

For round r, set a = r mod 2. For each group g of axis a, with y the group vector of §3:

1. y ← M[a][g mod 2] · y (matrix–vector product over 𝔽);
2. y₀ ← τ(y₀).

The inverse group map applies τ to y₀ first, then multiplies by M⁻¹[a][g mod 2]. The groups of one
axis partition the 24 words, so D_a is the parallel application of its group maps.

### 5.2 Matrix construction [1.1-C4] (informative description of the normative constants)

Each stored matrix is a **row-scaled Cauchy matrix**. With the vectors `source_rows` (u), `source_cols`
(v) and `scales` (λ) stored beside it in `spec.json`,

  M[i][j] = λᵢ · (uᵢ + vⱼ)⁻¹,  0 ≤ i, j < n,

where u₀ … u_{n−1}, v₀ … v_{n−1} are 2n distinct elements of 𝔽 and every λᵢ ≠ 0 (verified for all four
matrices; `evidence/gold168_math.json`). Consequences, proved in `FORMAL_PROOFS.md` Theorem 6:
every square submatrix is nonsingular (923 minors per 6 × 6 matrix, 69 per 4 × 4, none zero), so each
matrix is MDS and each group map x ↦ Mx has branch number n + 1. τ acts on one coordinate after the
matrix; Theorem 7 records that τ preserves whether a word is zero, so the count of non-zero words of a
group output is the same with or without τ.

The stored `matrix` and `inverse` arrays remain the normative values. Implementers SHOULD use the
stored arrays; recomputing M from (u, v, λ) gives the same arrays and MAY serve as a self-check.

### 5.3 The transvection (unchanged; one clarification)

τ = I + E₀₁ on GF(2)⁷ (bit 1 is added into bit 0). It is an involution, GF(2)-linear, has determinant
1, fixes exactly the 64 words with bit 1 = 0, and is **not** 𝔽-linear (τ(2·1) = 3 ≠ 2 = 2·τ(1)).

## 6. Profiles, domains and key preparation [1.1-C5, 1.1-C6]

The master key is exactly 32 bytes. Round-key material is SHAKE256(δ_P ‖ K), truncated to
21 · (R + 1) bytes and sliced into R + 1 consecutive 21-byte strings, each unpacked as in §2.

**Normative profile table.** In 1.0, G12's domain string appeared in `spec.json` while G20 and G24 were
only in `PROFILE_FREEZE.json`. 1.1 gives one table. The values are copied from `PROFILE_FREEZE.json`,
which remains the authority.

| profile | R | S exponent / inverse | domain δ_P (ASCII; ␀ = one terminating 0x00 byte) | historical designation (informative) |
|---|---:|---|---|---|
| G12 | 12 | 3 / 85 | `EVA-GENESIS/CORE-VI/Gold168/round-keys/v1␀` | frozen historical control |
| G20 | 20 | 3 / 85 | `EVA-GENESIS/168-LAB/v2/G20/e3/r20/round-keys/v1␀` | "lead candidate" (1.0 wording) |
| G24 | 24 | 3 / 85 | `EVA-GENESIS/168-LAB/v2/G24/e3/r24/round-keys/v1␀` | higher-round comparator |

**No canonical selection between G20 and G24 is made by this specification.** "Lead candidate" is preserved
only as the historical designation used by 1.0; it is not a selection (see `CLAIMS_REGISTER.md` G-18).

**Out-of-scope profiles.** `PROFILE_FREEZE.json` also lists G16 and the H-profiles H11-12, H23-12,
H23-16, H126-12 and H126-16 (exponent pairs 11/104, 23/116, 126/126). They are historical research
profiles from CORE XVI and are **not normative** for GOLD168 1.x. Their domain strings follow the
pattern `EVA-GENESIS/168-LAB/v2/<name>/e<e>/r<R>/round-keys/v1␀`.

**Legacy fields.** `spec.json` `rounds` (= 12) and `domain_hex` describe G12 only. They are retained
unchanged for compatibility and are **non-normative for G20 and G24**; implementations MUST take R and
δ_P from the table above.

## 7. Block permutation (unchanged)

```
encrypt(P, K, profile):
    k[0..R] = expand(profile, K); s = unpack(P)
    for r in 0 .. R-1:
        s = s XOR k[r];  s = S(s);  s = D_(r mod 2)(s)
    return pack(s XOR k[R])

decrypt(C, K, profile):
    k[0..R] = expand(profile, K); s = unpack(C) XOR k[R]
    for r in R-1 .. 0:
        s = D_(r mod 2)^-1 (s);  s = S^-1(s);  s = s XOR k[r]
    return pack(s)
```

Every round, including the last, applies its diffusion; the final key addition k_R has no diffusion
after it. No padding, mode of operation, nonce handling, authentication or production API is
specified. Standard AES modes must not be assumed compatible with a 168-bit block.

## 8. Test vectors [1.1-C7]

* **Normative:** the 900 known-answer vectors of 1.0 (`gold168_kats.json`, 300 per profile).
* **Informative annex (adopted as informative, not normative):**
  `specification_1.1_annex/intermediate_vectors.json` — 9 vectors (3 per profile) giving all R + 1
  round keys and the state after each round's diffusion, cross-checked between the clean-room
  implementation and `lab168.py` primitives (`evidence/intermediate_crosscheck.json`). Making them
  normative would be a separate decision; the 900 KATs remain the conformance test.

## 9. Claims and non-claims [1.1-C8]

**Established (functional and mathematical; evidence in `CLAIMS_REGISTER.md`):** the field is a field;
S is a permutation with inverse x⁸⁵; the four matrices are MDS; D₀ and D₁ are invertible; E_K is a
permutation for every key and the decryption above inverts it; the SHAKE256 input is injective in
(profile, key); the text plus data files suffice to build an interoperable implementation.

**Not claimed:** any security level for any profile; resistance to any class of attack; security in
the related-key, multi-user or quantum settings; side-channel or fault resistance (the C reference is
not constant-time); equivalence or superiority to AES; production readiness; a final round count.
Mathematical correctness and functional qualification are not evidence of cryptographic security. No
independent full-cipher cryptanalysis of G12, G20 or G24 exists.

## 10. Provenance of constants and design decisions [1.1-C9] (informative)

Sources are the restored, manifest-verified archives (`RESEARCH_CHRONOLOGY.md`). "Undocumented" means
that no rationale was found in any supplied archive; none has been invented.

| element | origin | documented rationale | status |
|---|---|---|---|
| field polynomial x⁷ + x + 1 (131) | earliest occurrence traced: CORE II FOUNDATION `gold_scaling.py` (analysis at n = 7 with 0x83, beside n = 5 with 0x25); then CORE V and every GOLD168 specification | **none found** | undocumented. *Observation only:* 131 (and 0x25 = 37 at n = 5) is the smallest integer encoding an irreducible binary polynomial of its degree; whether that motivated the choice is not recorded |
| S = x³ (Gold map) | CORE II / III (quadratic-circuit synthesis, 11-AND circuit) | archived as the low-degree Gold power map | documented (circuit-cost motivation) |
| four diffusion matrices | **CORE V LEVIATHAN** generator `leviathan.matrix_search(n, 7, 0x83, seed)` | procedure is fully specified by the archived code (below) | **reproduced exactly in FINALIS** |
| seed base 9000 in `seed = 9000 + 100·w + 10·axis + j` | CORE V `build()` | **none found** | undocumented |
| transvection τ | CORE VI TRANSCENDENCE | to exclude coordinatewise field-scalar covariance across a modified group while preserving word supports and branch numbers (CORE VI `research/01_CORE.md`) | documented, with an archived proof of the stated narrow property |
| 12 rounds and the G12 domain | CORE VI (first 12-round 168-bit profile with SHAKE256 key preparation) | no quantitative rationale for 12 found | partly documented |
| G20, G24 (and G16, H-profiles) | CORE XVI JUDGEMENT DUAL168 | recorded only as "experimental decisions"; the G20 domain first appears in CORE XVIII FORTRESS binaries | **undocumented rationale** |
| alternating axes (rows, columns) | CORE V architecture | structural choice; no comparative rationale in the specification | partly documented |

**Matrix generation procedure (reproduced).** For axis a with group size n (6 for axis 0, 4 for axis
1) and variant j: seed = 9000 + 100·7 + 10·a + j, giving 9700, 9701, 9710, 9711. Python
`random.Random(seed)` makes 128 draws, each of `sample(range(128), 2n)` (points u ‖ v) and
`sample(range(1, 128), n)` (scales λ); draws whose rows have a repeated or zero XOR-sum are rejected;
the accepted draws are ranked by the total bit weight of their multiplication matrices and the best
four are kept; of those, the one with the fewest operations in the archived XOR-programme search
(`linear_search.cost`) is chosen. Accepted draws 107, 111, 123, 117; XOR counts 332, 342, 152, 157.
Running the archived code reproduces every stored matrix, inverse, point and scale exactly under
CPython 3.12.3 and 3.13.18 (`evidence/matrix_provenance_replay.json`,
`evidence/matrix_provenance_cross_version.txt`; script `src/matrix_provenance.py`). The procedure
depends on CPython's Mersenne-Twister `random.sample` implementation; that dependency is a portability
note, not an architecture change. CORE IV MONOLITH described a different construction (offset points,
4-word circulant [2, 3, 1, 1]); it does **not** match the frozen matrices (`evidence/core_iv_comparison.json`).

## 11. Implementation notes (informative)

`lab168.py` follows this text step by step. `gold168.c` is an independent byte-oriented reference,
confirmed on little- and big-endian, 32- and 64-bit targets; its field multiply branches on data and it
is not constant-time. Both re-expand the key on every call.
