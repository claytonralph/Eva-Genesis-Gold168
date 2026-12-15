---
title: "GOLD168: Mathematical Architecture, Computational Reproducibility and Functional Qualification"
author: "Dr. Ralph Clayton — VTM Labs"
date: "13 December 2026 — Specification 1.1"
lang: en-GB
geometry: "a4paper,margin=2.3cm"
fontsize: 11pt
mainfont: "DejaVu Serif"
sansfont: "DejaVu Sans"
monofont: "DejaVu Sans Mono"
linkcolor: blue
numbersections: true
toc: true
header-includes:
  - \usepackage{booktabs}
  - \usepackage{float}
  - \floatplacement{figure}{H}
  - \usepackage{caption}
  - \captionsetup{justification=raggedright,singlelinecheck=false,font=small}
---

\newpage

# Abstract

GOLD168 is an experimental 168-bit block permutation keyed by a 256-bit key, built from twenty-four
7-bit words over $\mathrm{GF}(2^7)$, the Gold power map $x^3$, and two alternating diffusion layers made of
row-scaled Cauchy matrices followed by a one-bit transvection. This paper documents its mathematical
architecture, the provenance of its constants, eleven formal results on its components, and the
reproducibility and functional qualification of its reference implementations. All four diffusion
matrices are reproduced exactly from an archived seeded generator, and the provenance of every other
constant is classified as recovered, recorded decision or undocumented. Eighteen component identities are
machine-checked for all inputs, and the remaining field axiom is settled by exhaustion. Three
independent implementations agree on 900 frozen test vectors, and the C reference gives identical
results on five architectures, including big-endian and 32-bit targets. A documentation-only
specification 1.1 has been adopted, and an implementation written from its text reproduces every
frozen vector. Complete Lean 4 sources for ten of the eleven results were written but could not be
compiled. A literature review finds that the component mathematics is established; the contribution
is documentation, provenance and verification engineering rather than new theorems. A previously
reported performance observation is corrected against its own evidence. **The paper claims no security level,
no superiority over AES and no production readiness.** Mathematical correctness and functional
qualification are not evidence of cryptographic security.

# Objectives and scope

1. State the architecture completely and unambiguously, without changing it.
2. Record where every constant and design decision came from, and say plainly where no rationale exists.
3. Prove, machine-check or exhaustively verify the component properties on which correctness rests,
   classifying each result by how it was established.
4. Make every reported figure reproducible from saved evidence, and correct any that are not.
5. Place each result in the published literature and classify its originality without overstatement.

Out of scope: cryptanalysis of any kind, a choice between the G20 and G24 profiles, side-channel
evaluation and performance engineering. Every quantitative statement below is followed by its evidence
file in brackets; the files are in `evidence/` of the accompanying distribution.

# Mathematical foundations

**Field.** $\mathbb{F} = \mathrm{GF}(2)[x]/(x^7+x+1)$, encoded as the integer 131. The polynomial is irreducible, so
$\mathbb{F}$ is a field of 128 elements and $\mathbb{F}^*$ is cyclic of prime order 127 [gold168_math.json;
smt_proofs.json].

**Power maps.** For $\gcd(e,127)=1$, $a \mapsto a^e$ is a permutation with inverse $a^{e'}$,
$ee' \equiv 1 \pmod{127}$. GOLD168 uses $e=3$ with inverse $e'=85$, since $3 \cdot 85 = 255 = 2\cdot127+1$.
The algebraic degree of $a^e$ equals the binary weight of $e$: 2 for $x^3$ and 4 for $x^{85}$
[gold168_math.json].

**Cauchy matrices.** A matrix $M_{ij} = \lambda_i (u_i + v_j)^{-1}$, with $2n$ distinct points and non-zero scales,
has every square submatrix non-singular, and is therefore MDS [3].

**Transvection.** $\tau = I + E_{01}$ on $\mathrm{GF}(2)^7$ adds bit 1 into bit 0. It is an involution with
determinant 1, it is $\mathrm{GF}(2)$-linear but not $\mathbb{F}$-linear, and it maps zero to zero and non-zero to non-zero.

# Architecture

The 21-byte block is read as a little-endian integer and split into 24 words $w_0,\dots,w_{23}$ of 7 bits each.
The words sit in a $4 \times 6$ grid in row-major order (Figure 2). One round with key $k_r$ is

$$ s \leftarrow D_{r \bmod 2}\big(S(s \oplus k_r)\big), \qquad S: w_i \mapsto w_i^3, $$

for $r = 0,\dots,R-1$, followed by a final $s \oplus k_R$ (Figure 1). Round keys are the first $21(R+1)$ bytes of
$\mathrm{SHAKE256}(\delta_P \,\|\, K)$ [1], where $\delta_P$ is the profile's domain string.

![One GOLD168 round and the outer structure.](figures/fig1_round.png){width=95%}

**Diffusion.** Axis 0 acts on the four rows (groups of 6 words). Axis 1 acts on the six columns (groups
of 4 words, read top to bottom). Groups are numbered top to bottom and left to right. Group $g$ of
axis $a$ is mapped by $y \mapsto M_{a,\,g \bmod 2}\, y$, after which $\tau$ is applied to $y_0$. These two
conventions were implicit in specification 1.0 and are made explicit in the adopted specification 1.1.

![State grid, group numbering and column word order.](figures/fig2_grid.png){width=95%}

| profile | rounds $R$ | designation in specification 1.0 |
|---|---:|---|
| G12 | 12 | historical control |
| G20 | 20 | "lead candidate" (historical wording; not a selection) |
| G24 | 24 | higher-round comparator |

: The three in-scope profiles [PROFILE_FREEZE.json]. G16 and five H-profiles in the same file are historical and non-normative.

Domain strings $\delta_P$ (ASCII, each followed by one NUL byte):

* G12: `EVA-GENESIS/CORE-VI/Gold168/round-keys/v1`
* G20: `EVA-GENESIS/168-LAB/v2/G20/e3/r20/round-keys/v1`
* G24: `EVA-GENESIS/168-LAB/v2/G24/e3/r24/round-keys/v1`

# Provenance of constants

All four diffusion matrices come from the archived CORE V LEVIATHAN generator. For each matrix it
draws 128 candidate point and scale sets from Python's `random.Random(seed)`. It rejects sets with
repeated or zero row sums, keeps the four lightest by bit weight, and selects the one with the cheapest
XOR programme. Re-running it with seeds 9700, 9701, 9710 and 9711 reproduces every stored matrix,
inverse, point and scale exactly, under CPython 3.12.3 and 3.13.18 [matrix_provenance_replay.json;
matrix_provenance_replay_script_run*.json]. A different construction described in the earlier CORE IV
archive does not match [core_iv_comparison.json].

![Matrix generation procedure, as reproduced.](figures/fig3_provenance.png){width=95%}

| element | origin | recorded rationale |
|---|---|---|
| $x^7+x+1$ | first traced in CORE II | none found |
| $S = x^3$ | CORE II–III | low-degree Gold map with small circuits |
| matrices | CORE V generator (reproduced) | procedure fully specified by code |
| seed base 9000 | CORE V | none found |
| $\tau$ | CORE VI | excludes coordinatewise field-scalar covariance |
| 12 rounds / G12 domain | CORE VI | no quantitative rationale |
| G20, G24 | CORE XVI | "experimental decisions" only |

: Provenance summary [constant_provenance_trace.json]. Missing rationale is left undocumented, not reconstructed.

# Formal results

Results are classified as written proof (WP), machine-checked by Z3 for all inputs (MC), exhaustive
computation (EX) or computational observation (CO). Written proofs have undergone internal review, not independent peer review. Lean 4 sources were written for ten
results (61 theorem declarations, no placeholders) but have **not been compiled**: the required toolchain was unavailable. The
"Lean" column therefore records formalisation coverage, not verification.

| # | result | class | Lean 4 source |
|--|------------------------------|--------------------|------------|
| 1 | $\mathbb{F}$ is a field; $\mathbb{F}^*$ cyclic of order 127 | WP, MC (7 of 8 statements), EX (all) | partial |
| 2 | $x^e$ bijective with inverse $x^{e'}$ for 3/85, 11/104, 23/116, 126/126 | WP, MC, EX | full |
| 3 | $\deg x^e \le \mathrm{wt}(e)$; equality for the frozen exponents | WP (bound), EX (equality) | partial |
| 4 | Gold identity $(y+a)^3 = y^3+ay^2+a^2y+a^3$ | WP, MC, EX | full |
| 5 | fixed points and cycle lengths of $x^e$ | WP, EX; MC for $x^3$ fixed points | full (frozen exponents) |
| 6 | the four matrices are row-scaled Cauchy, hence MDS | WP, EX (923 / 69 minors) | full (frozen matrices) |
| 7 | $\tau$ is an involutive transvection, not $\mathbb{F}$-linear | WP, MC, EX | full |
| 8 | $D_0, D_1$ are $\mathrm{GF}(2)$-linear bijections | WP (completed), EX (168 basis vectors) | partial |
| 9 | $E_K$ is a permutation; decryption inverts it | WP | full (abstract) |
| 10 | $(P,K) \mapsto \delta_P \| K$ is injective (fixed key length) | WP, EX | full |
| 11 | test-vector generation is deterministic | CO (6/6 reproductions) | — |

: Eleven results [FORMAL_PROOFS.md; smt_proofs.json; field_associativity_exhaustive.json; gold168_math.json].

Z3 proved 18 statements, refuted none and left one undecided: associativity of multiplication, still
UNKNOWN after 600 s. That statement was then verified over all $128^3 = 2\,097\,152$ triples with zero
failures. The proof of Result 8 was completed in this work. Every map involved is
$\mathrm{GF}(2)$-linear, so checking the stored inverses on the 168 basis vectors proves them for all
$2^{168}$ states. An earlier record had relied on sampling for this step.

A further consistency check concerns the Lean sources. A Python mirror re-implements every Boolean
predicate the Lean proofs ask the kernel to evaluate, and all 50 evaluate to true
[lean_predicates_python_mirror.json]. This shows the formal statements are true. It does not show that
the files compile.

# Literature and originality

Each result was compared with the closest published statement [LITERATURE_REVIEW.md]. The field and its
primitivity are textbook [4, 5, 9]. The Gold map $x^3$ and its properties go back to Gold and Nyberg
[6, 10], and its degree is given in Carlet [2]. Cauchy matrices are MDS by Cauchy's determinant formula
[3, 11] and have served as cipher diffusion layers since at least 1997 [12]. Selecting matrices by
XOR count follows an established lightweight-design practice [13, 14]. Transvections are classical [15],
and two-dimensional MDS layouts follow the wide-trail tradition [16].

| class | meaning | GOLD168 items |
|---|---|---|
| N0 | documented mathematics | Results 1–7, 9, 10 |
| N0-R | known result, proof written independently | Result 8 completion; CORE VI symmetry exclusion |
| N1 | original engineering | matrix generator; one-bit transvection as a design device; Lean, Z3 and conformance tooling |
| N2–N5 | new application or theorem | none |

: Originality classes [ORIGINALITY_ASSESSMENT.md]. A failed search never raised a class.

**GOLD168 contains no novel mathematical theorem**, and no claim of one is made. 

# Methodology

* **Evidence first.** Every figure is produced by a script and saved in a machine-readable file. Reports are reconciled with those files, not with recollection.
* **Independent paths.** There are three implementations: the Python reference, the C reference, and a clean-room implementation written from the specification text alone.
* **No adversarial work.** Archived adversarial results are catalogued as out of scope and are not re-examined.
* **Negative results are kept.** These include withdrawn findings, a construction that does not match, and an undecided solver query.

# Reproducibility

| experiment | configuration | outcome |
|---|---|---|
| KAT regeneration | CPython 3.11, 3.12, 3.13 × 2 hash seeds | 6/6 byte-identical to frozen files |
| clean-room implementation | from the text | 900/900 encrypt, decrypt, key hash |
| C build matrix | GCC 13.3 and Clang 18.1, 7 settings each, OpenSSL 3.0.13 | 14/14 builds, 3,600/3,600 checks each |
| cross-architecture | x86-64, s390x, AArch64, ARMv7, i686 (QEMU, SHAKE256 test shim) | 3,600/3,600 on each |
| historical replays | CORE II, OMEGA V, VIII, IX | identical, or differences at the last floating-point digit; one extra optimiser convergence |
| archive restoration | 111 instances, 81 unique | 70 pass their manifests, 0 fail, 11 have none |

: Reproducibility summary [cross_version.txt; cleanroom_result.json; c_build_matrix.json; portability.log; historical_replay/; archive_inventory.json].

The cross-architecture runs used a small standalone SHAKE256 in place of OpenSSL, because
cross-architecture OpenSSL packages were unavailable on the qualification host. The C cipher code is
therefore confirmed portable, but OpenSSL itself has not been tested on non-x86 targets.

# Engineering

The Python reference has 100 % statement and branch coverage (75/75 statements, 34/34 branches). The C
reference has 44/44 lines covered and 93 of 98 branches taken; the five untaken branches are OpenSSL
failure paths [lab168_coverage.txt; gold168c_coverage.txt]. Four static-analysis configurations (GCC -fanalyzer, Clang --analyze, extended GCC warnings, cppcheck) report no
diagnostics [c_build_matrix.json].

**Correction.** An earlier report stated that the C reference was slower than the Python reference. It
had compared milliseconds with microseconds. The same evidence shows the opposite (Figure 4). These are
single runs on a shared two-core virtual machine, the C timing includes call overhead and key expansion,
and no performance claim is made [resources.json; BENCHMARK_RECONCILIATION.md].

![Single-run timing from the saved evidence, both series in microseconds.](figures/fig4_timing.png){width=70%}

# Hardware overview

The INT-1 hardware description work qualified 18 of 18 RTL cores under a strict simulation harness.
Two of them were replayed here with identical testbench and RTL hashes: 59/59 and 115/115 checks
[hdl_replay.txt]. This is functional simulation only. It involves no synthesis to silicon, no physical
measurement and no side-channel claim. The archived abstract masking result holds only within its
stated model.

# Results

1. The architecture is now fully specified in text. Specification 1.1, adopted as a
   documentation-only revision, changes no constant and resolves the two ordering conventions that
   implementers previously had to infer. An implementation of its text, which rebuilds the matrices from
   their Cauchy parameters, passes 900/900 in both directions [spec11_conformance.json].
2. The provenance of all diffusion constants is reproducible from archived code. The field polynomial,
   the seed base and the round counts have no recorded rationale.
3. Ten component results are proved, with machine and exhaustive support. One reproducibility
   observation is recorded.
4. All three implementations agree everywhere they were tested, across interpreters, compilers,
   optimisation levels, word sizes and byte orders.
5. Of 35 earlier reported figures, 28 were confirmed, 5 corrected and 2 withdrawn
   [reconciliation.json].
6. The contributions are documentary, reproducibility and verification engineering (N1). The component
   mathematics is established (N0).

# Limitations

* No independent cryptanalysis of any profile exists, and none was attempted. No security level is claimed.
* No comparison with AES is made, and no superiority over it is claimed. GOLD168 is not production-ready.
* The C reference is not constant-time. No side-channel evaluation exists.
* Lean 4 sources exist but have not been compiled; no result is proof-assistant verified. Fifteen of the Lean proofs would rely on compiled evaluation (`native_decide`). Written proofs have not been independently reviewed.
* The originality assessment has not received independent specialist review.
* Timing data are single runs. OpenSSL has not been tested on non-x86 targets, and Windows and macOS were not tested.
* The rationale for several design constants is undocumented.
* The G20/G24 selection remains open.

# Conclusions

GOLD168's definition, constants and component mathematics are now documented, traceable and
reproducible to the level that independent mathematical review requires. Reported figures are traceable to recorded evidence. The curated distribution includes selected evidence; the original internal archives are retained separately. What remains open is independent review, the documentary rationale for some
choices, licensing, and all questions of security. None of these is answered by the work described
here.

# References

1. NIST, *FIPS 202: SHA-3 Standard*, 2015.
2. C. Carlet, *Boolean Functions for Cryptography and Coding Theory*, CUP, 2021.
3. F. J. MacWilliams, N. J. A. Sloane, *The Theory of Error-Correcting Codes*, North-Holland, 1977.
4. R. Lidl, H. Niederreiter, *Finite Fields*, 2nd ed., CUP, 1997.
5. M. O. Rabin, "Probabilistic algorithms in finite fields", *SIAM J. Comput.* 9(2), 1980.
6. R. Gold, "Maximal recursive sequences with 3-valued recursive cross-correlation functions", *IEEE Trans. Inf. Theory* 14(1), 1968.
7. L. de Moura, N. Bjørner, "Z3: An efficient SMT solver", *TACAS 2008*.
8. VTM Labs internal archives, as indexed in `RESEARCH_CHRONOLOGY.md`.
9. N. Zierler, J. Brillhart, "On primitive trinomials (mod 2)", *Information and Control* 13, 1968.
10. K. Nyberg, "Differentially uniform mappings for cryptography", *EUROCRYPT '93*, LNCS 765.
11. R. M. Roth, G. Seroussi, "On generator matrices of MDS codes", *IEEE Trans. Inf. Theory* 31(6), 1985.
12. A. M. Youssef, S. Mister, S. E. Tavares, "On the design of linear transformations for substitution permutation encryption networks", *SAC 1997*.
13. K. Khoo, T. Peyrin, A. Y. Poschmann, H. Yap, "FOAM: Searching for hardware-optimal SPN structures and components with a fair comparison", *CHES 2014*.
14. T. Kranz, G. Leander, K. Stoffelen, F. Wiemer, "Shorter linear straight-line programs for MDS matrices", *IACR ToSC* 2017(4).
15. E. Artin, *Geometric Algebra*, Interscience, 1957.
16. J. Daemen, V. Rijmen, *The Design of Rijndael*, Springer, 2002.

\appendix

# Evidence map

| section | evidence files |
|---|---|
| Foundations, Formal results | gold168_math.json, smt_proofs.json, field_associativity_exhaustive.json |
| Provenance | matrix_provenance_replay*.json, matrix_provenance_cross_version.txt, core_iv_comparison.json, constant_provenance_trace.json |
| Reproducibility | cross_version.txt, cleanroom_result.json, c_build_matrix.json, portability.log, historical_replay/, archive_inventory.json |
| Engineering | lab168_coverage.txt, gold168c_coverage.txt, resources.json, reconciliation.json |
| Hardware | hdl_replay.txt |
| Specification 1.1 | spec11_conformance.json |
| Lean | lean/VERIFICATION_STATUS.md, lean/logs/, lean_predicates_python_mirror.json |
| Provenance originals | provenance_evidence/ (PROVENANCE_SHA256.txt) |

# Status of documents

Specification 1.1 was adopted on 12 December 2026 as a documentation-only revision. Its normative data
files are the 1.0 files, byte for byte, and specification 1.0 is preserved permanently in the
distribution. This paper is for the Research Director's review and has not been authorised for external
publication.
