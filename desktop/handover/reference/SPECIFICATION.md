# Gold168 experimental specification (candidate freeze)
Research Director: Dr. Ralph Clayton, VTM Labs. This document describes the unchanged canonical Gold profiles. Not a production cipher specification or a security claim.

## State and arithmetic
The input and output are exactly 21 bytes (168 bits). Interpret the byte string as an unsigned little-endian integer; word i is bits 7i through 7i+6, least significant bit first. The 24 words are placed in a 4-row by 6-column grid in row-major order. Field arithmetic is GF(2^7) with polynomial x^7+x+1 (integer 131); addition is XOR. Substitution S(x)=x^3, inverse S^-1(x)=x^85, including 0 -> 0. The exponent inverse relation is 3*85 = 255 = 1 mod 127.

## Profile and key expansion
The master key is exactly 32 bytes. The immutable profile definitions are in PROFILE_FREEZE.json, which gives the complete domain byte strings (including terminal NUL). Expand with SHAKE256(domain || key) to exactly 21*(R+1) bytes. Slice sequentially into 21-byte round keys and unpack them using the state representation. G12 (R=12) is the frozen historical control; G20 (R=20) is the lead candidate; G24 (R=24) is the higher-round comparator. No domain strings have changed. The `rounds` property in spec.json belongs to the original G12 specification; select the explicit profile's round count, not the legacy property, for G20/G24.

## Diffusion
For round index r starting at zero, choose axis r mod 2. Axis 0 operates on four row groups of six words; axis 1 on six column groups of four words. Within each group g, apply the matrix in spec.json axes[axis][g mod 2].matrix to the column vector of group words. Then apply the bit transvection to the first output word y0: y0 ^= (y0 >> 1) & 1. Store results back in group order. The transvection is an involution; for inversion apply it first, then use the corresponding inverse matrix. It is GF(2)-linear, not GF(2^7)-linear, and preserves whether each word is zero or nonzero.

## Block permutation
Forward, for r=0..R-1: XOR round key r into state; apply S to all words; apply the selected diffusion. Finally XOR round key R. Inverse: XOR round key R; for r=R-1..0 apply inverse diffusion, then S^-1 to all words and XOR round key r. Pack into exactly 21 output bytes. No omitted last diffusion. No padding, chaining, authentication, nonce handling, mode of operation or production API is specified here. Standard AES modes with block-size restrictions must not be assumed compatible.

## Scope and qualification
The independent C implementation is a raw-block interoperability reference for synthetic inputs only. Its field multiply has data-dependent branches; it is not constant-time or masked. Existing guarded native and hardware research remains in the cumulative history, with outstanding leakage and external cryptanalysis gates. G20 is a research candidate, not a final security selection. The 900 test vectors are reproducible synthetic interoperability fixtures; they do not establish security. The `spec.json` matrices and PROFILE_FREEZE.json are normative for this candidate freeze.
