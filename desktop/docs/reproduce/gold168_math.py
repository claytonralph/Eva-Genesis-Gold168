#!/usr/bin/env python3
"""OPERATION AURORA - exhaustive mathematical qualification of the frozen GOLD168 components.

Constructive / structural properties only (field, power maps, matrices, transvection, layer
bijectivity, key-preparation domain separation). Every check is exhaustive unless marked
'sampled'. Independent of lab168.py except where an explicit cross-check is labelled.
No security property is inferred from any result.
Usage: gold168_math.py REFERENCE_DIR OUT_JSON
"""
import sys, json, itertools, math, pathlib, random, hashlib, time
REF = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
SPEC = json.loads((REF / 'spec.json').read_text())
FREEZE = json.loads((REF / 'PROFILE_FREEZE.json').read_text())
P = SPEC['field_polynomial']; assert P == 0b10000011
t0 = time.time(); R = {}

# ---------- 1. the field GF(2)[x]/(x^7+x+1) ----------
def pmod(a, m):
    dm = m.bit_length() - 1
    while a and a.bit_length() - 1 >= dm:
        a ^= m << (a.bit_length() - 1 - dm)
    return a
def pmul(a, b):
    r = 0
    while b:
        if b & 1: r ^= a
        a <<= 1; b >>= 1
    return r
def pgcd(a, b):
    while b: a, b = b, pmod(a, b)
    return a
def mul(a, b): return pmod(pmul(a, b), P)
x = 0b10; xp = x
for _ in range(7): xp = mul(xp, xp)                        # x^(2^7) mod P
R['field'] = {
    'polynomial': 'x^7 + x + 1 (0x83)',
    'rabin_x_pow_2^7_equals_x': xp == x,
    'rabin_gcd_x^2_minus_x_is_1': pgcd(P, 0b110) == 1,     # 7 prime: these two conditions <=> irreducible
    'irreducible_by_trial_division': all(pmod(P, d) for d in range(2, 1 << 4) if d.bit_length() - 1 >= 1),
}
T = [[mul(a, b) for b in range(128)] for a in range(128)]
R['field'].update({
    'commutative': all(T[a][b] == T[b][a] for a in range(128) for b in range(128)),
    'associative': all(T[T[a][b]][c] == T[a][T[b][c]] for a in range(128) for b in range(128) for c in range(128)),
    'distributive': all(T[a][b ^ c] == T[a][b] ^ T[a][c] for a in range(128) for b in range(128) for c in range(128)),
    'identity_1': all(T[1][a] == a for a in range(128)),
    'unique_inverses': all(sum(T[a][b] == 1 for b in range(128)) == 1 for a in range(1, 128)),
    'no_zero_divisors': all(T[a][b] for a in range(1, 128) for b in range(1, 128)),
})
v = 1; ordx = 0
for k in range(1, 128):
    v = mul(v, x)
    if v == 1: ordx = k; break
R['field']['order_of_x'] = ordx
R['field']['x_is_primitive'] = ordx == 127
R['field']['multiplicative_group_order_127_is_prime'] = all(127 % d for d in range(2, 12))
R['field']['matches_reference_mul'] = None   # filled below if lab168 importable
sys.path.insert(0, str(REF)); sys.dont_write_bytecode = True
import lab168
R['field']['matches_reference_mul'] = all(lab168.mul(a, b) == T[a][b] for a in range(128) for b in range(128))

# ---------- 2. power maps ----------
def power(a, e):
    r = 1
    for _ in range(e): r = T[r][a]
    return r
def anf_degree(f):                       # exact algebraic degree via Moebius transform, max over 7 coordinates
    deg = 0
    for bit in range(7):
        c = [(f[u] >> bit) & 1 for u in range(128)]
        for i in range(7):
            for u in range(128):
                if u >> i & 1: c[u] ^= c[u ^ (1 << i)]
        deg = max(deg, max((bin(u).count('1') for u in range(128) if c[u]), default=0))
    return deg
def cycles(perm):
    seen = [False] * 128; out = []
    for s in range(128):
        if not seen[s]:
            n = 0; y = s
            while not seen[y]: seen[y] = True; y = perm[y]; n += 1
            out.append(n)
    return sorted(out)
def coset(e): return sorted({(e << i) % 127 for i in range(7)})
pm = {}
for d in FREEZE['profiles']:
    e, ei = d['exponent'], d['inverse_exponent']
    if e in pm: continue
    S = [power(a, e) for a in range(128)]; SI = [power(a, ei) for a in range(128)]
    cyc = cycles(S)
    pm[e] = {'inverse_exponent': ei, 'e_times_inverse_mod_127': (e * ei) % 127,
             'permutation': sorted(S) == list(range(128)), 'inverse_composes_to_identity': all(SI[S[a]] == a and S[SI[a]] == a for a in range(128)),
             'gcd_e_127': math.gcd(e, 127),
             'algebraic_degree': anf_degree(S), 'hamming_weight_of_e': bin(e).count('1'),
             'inverse_algebraic_degree': anf_degree(SI), 'hamming_weight_of_inverse_exponent': bin(ei).count('1'),
             'fixed_points': sum(S[a] == a for a in range(128)), 'predicted_fixed_points_1_plus_gcd(e-1,127)': 1 + math.gcd(e - 1, 127),
             'cycle_type': {str(k): cyc.count(k) for k in sorted(set(cyc))},
             'is_involution': all(S[S[a]] == a for a in range(128)),
             'cyclotomic_coset_mod_127': coset(e),
             'multiplicative_order_of_e_mod_127': next(k for k in range(1, 127) if pow(e, k, 127) == 1),
             'predicted_cycle_type_2_fixed_plus_126/ord': {'1': 2, str(next(k for k in range(1, 127) if pow(e, k, 127) == 1)): 126 // next(k for k in range(1, 127) if pow(e, k, 127) == 1)},
             'matches_reference_sbox': lab168.sbox(e) == tuple(S)}
R['power_maps'] = pm
# quadratic identity for the Gold map: (x+a)^3 + x^3 = a x^2 + a^2 x + a^3 (affine in x), exhaustive
R['gold_identity_(x+a)^3=x^3+ax^2+a^2x+a^3'] = all(power(a ^ y, 3) == power(y, 3) ^ T[a][T[y][y]] ^ T[T[a][a]][y] ^ power(a, 3) for a in range(128) for y in range(128))
R['frobenius_x^2_is_gf2_linear'] = all(T[a ^ b][a ^ b] == T[a][a] ^ T[b][b] for a in range(128) for b in range(128))

# ---------- 3. diffusion matrices: Cauchy structure, MDS, inverses ----------
inv = [0] + [next(b for b in range(1, 128) if T[a][b] == 1) for a in range(1, 128)]
def det(m):
    m = [r[:] for r in m]; n = len(m); d = 1
    for j in range(n):
        k = next((i for i in range(j, n) if m[i][j]), None)
        if k is None: return 0
        m[j], m[k] = m[k], m[j]; d = T[d][m[j][j]]; pv = inv[m[j][j]]
        m[j] = [T[pv][c] for c in m[j]]
        for i in range(j + 1, n):
            f = m[i][j]; m[i] = [c ^ T[f][cj] for c, cj in zip(m[i], m[j])]
    return d
def matmul(A, B):
    out = []
    for i in range(len(A)):
        row = []
        for j in range(len(B[0])):
            acc = 0
            for k in range(len(B)):
                acc ^= T[A[i][k]][B[k][j]]
            row.append(acc)
        out.append(row)
    return out
mats = []
for ai, axis in enumerate(SPEC['axes']):
    for gi, m in enumerate(axis):
        M, MI, X, Y, s = m['matrix'], m['inverse'], m['source_rows'], m['source_cols'], m['scales']; n = len(M)
        cauchy_ok = all(M[i][j] == T[s[i]][inv[X[i] ^ Y[j]]] for i in range(n) for j in range(n))
        # Cauchy determinant formula check on the full matrix (before scaling): det C = prod_{i<j}(x_i+x_j)(y_i+y_j) / prod_{i,j}(x_i+y_j)
        C = [[inv[X[i] ^ Y[j]] for j in range(n)] for i in range(n)]
        num = 1; den = 1
        for i, j in itertools.combinations(range(n), 2): num = T[num][T[X[i] ^ X[j]][Y[i] ^ Y[j]]]
        for i in range(n):
            for j in range(n): den = T[den][X[i] ^ Y[j]]
        minors = 0; zero = 0
        for k in range(1, n + 1):
            for rows in itertools.combinations(range(n), k):
                for cols in itertools.combinations(range(n), k):
                    minors += 1; zero += det([[M[r][c] for c in cols] for r in rows]) == 0
        I = [[int(i == j) for j in range(n)] for i in range(n)]
        mats.append({'axis': ai, 'variant': gi, 'size': n, 'row_scaled_cauchy': cauchy_ok,
                     'source_points_distinct': len(set(X + Y)) == 2 * n, 'scales_nonzero': all(s),
                     'cauchy_determinant_formula_holds': det(C) == T[num][inv[den]],
                     'square_minors_checked': minors, 'zero_minors': zero, 'MDS': zero == 0,
                     'expected_minor_count_C(2n,n)-1': math.comb(2 * n, n) - 1,
                     'inverse_correct_both_sides': matmul(M, MI) == I and matmul(MI, M) == I})
R['matrices'] = mats

# ---------- 4. bit transvection ----------
def gf2_rank_small(rows):
    basis = {}; r = 0
    for v in rows:
        while v:
            h = v.bit_length() - 1
            if h in basis: v ^= basis[h]
            else: basis[h] = v; r += 1; break
    return r
tv = lambda a: a ^ ((a >> 1) & 1)
Tm = [[int(i == j) for j in range(7)] for i in range(7)]; Tm[0][1] = 1      # output bit 0 ^= input bit 1
R['transvection'] = {
    'matrix_is_I_plus_E01': all(sum(Tm[i][j] * ((a >> j) & 1) for j in range(7)) % 2 == (tv(a) >> i) & 1 for a in range(128) for i in range(7)),
    'involution': all(tv(tv(a)) == a for a in range(128)),
    'gf2_linear': all(tv(a ^ b) == tv(a) ^ tv(b) for a in range(128) for b in range(128)),
    'fixed_hyperplane_size(bit1=0)': sum(tv(a) == a for a in range(128)),
    'rank_of_T_minus_I': gf2_rank_small([tv(1 << j) ^ (1 << j) for j in range(7)]),
    'T_minus_I_squared_zero': all((lambda y: tv(y) ^ y)(tv(a) ^ a) == 0 for a in range(128)),
    'not_gf128_linear_counterexample': next(([c, a] for c in range(2, 128) for a in range(128) if tv(T[c][a]) != T[c][tv(a)]), None),
    'preserves_zero_and_nonzero': all((tv(a) == 0) == (a == 0) for a in range(128)),
}

# ---------- 5. full diffusion layers as 168x168 GF(2) matrices ----------
def words(v): return [(v >> (7 * i)) & 127 for i in range(24)]
def unwords(w): return sum(a << (7 * i) for i, a in enumerate(w))
def layer(v, axis, inverse=False):
    w = words(v); lab168.diffuse(w, axis, inverse); return unwords(w)
def gf2_rank(rows):
    basis = {}; r = 0
    for v in rows:
        while v:
            h = v.bit_length() - 1
            if h in basis: v ^= basis[h]
            else: basis[h] = v; r += 1; break
    return r
lay = {}
for axis in (0, 1):
    cols = [layer(1 << i, axis) for i in range(168)]
    lay[axis] = {'binary_rank': gf2_rank(cols),
                 'inverse_on_all_basis_vectors': all(layer(layer(1 << i, axis), axis, True) == 1 << i for i in range(168)),
                 'gf2_linear_sampled_1000': all(layer(a ^ b, axis) == layer(a, axis) ^ layer(b, axis) for a, b in ((random.Random(axis * 7 + k).getrandbits(168), random.Random(axis * 7 + k + 9999).getrandbits(168)) for k in range(1000))),
                 'is_involution': all(layer(layer(1 << i, axis), axis) == 1 << i for i in range(168))}
R['diffusion_layers'] = lay

# ---------- 6. cipher bijectivity (sampled; the proof is by composition) ----------
rng = random.Random(20261212); bij = {}
for name in ('G12', 'G20', 'G24'):
    ok = 0
    for _ in range(300):
        k = rng.randbytes(32); b = rng.randbytes(21)
        ok += lab168.decrypt_block(name, k, lab168.encrypt_block(name, k, b)) == b and lab168.encrypt_block(name, k, lab168.decrypt_block(name, k, b)) == b
    bij[name] = {'random_round_trips_both_orders': ok, 'of': 300}
R['round_trip_sampled'] = bij

# ---------- 7. key preparation: domain separation ----------
doms = {d['name']: bytes.fromhex(d['domain_hex']) for d in FREEZE['profiles']}
names = list(doms)
R['key_preparation'] = {
    'domains_distinct': len(set(doms.values())) == len(doms),
    'domains_nul_terminated': all(v.endswith(b'\0') and v.count(b'\0') == 1 for v in doms.values()),
    'domains_ascii': all(all(32 <= c < 127 for c in v[:-1]) for v in doms.values()),
    'prefix_free': not any(a != b and doms[b].startswith(doms[a]) for a in names for b in names),
    'domain_lengths': {n: len(v) for n, v in doms.items()},
    'expanded_bytes_21(R+1)': {d['name']: 21 * (d['rounds'] + 1) for d in FREEZE['profiles'] if d['name'] in ('G12', 'G20', 'G24')},
    'reference_domains_match_freeze': all(lab168.profile(n).domain == doms[n] for n in names),
}
R['seconds'] = round(time.time() - t0, 2)
OUT.write_text(json.dumps(R, indent=1) + '\n')
print(json.dumps(R, indent=1)[:6000])
