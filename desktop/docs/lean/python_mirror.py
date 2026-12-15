#!/usr/bin/env python3
"""Line-by-line Python mirror of the Boolean checkers defined in lean/Gold168/*.lean.
It evaluates every predicate that a `decide` / `native_decide` proof asks Lean to evaluate,
using the same algorithms (shift-and-add mul, repeated-multiplication powers, Laplace determinant,
list-based diffusion with write-back). Purpose: show the predicates are TRUE, so that a failure of
`lake build`/`lean` later can only be a Lean syntax, elaboration or resource issue, not a false
statement. This is NOT a Lean verification. Usage: python_mirror.py REFERENCE_DIR OUT_JSON"""
import sys, json, pathlib, time
from itertools import combinations
spec = json.loads((pathlib.Path(sys.argv[1]) / 'spec.json').read_text())
t0 = time.time(); R = {}
log2 = lambda a: a.bit_length() - 1 if a else 0
def pmod(fuel, a, m):
    for _ in range(fuel):
        if a == 0 or log2(a) < log2(m): return a
        a ^= m << (log2(a) - log2(m))
    return a
xtime = lambda a: (a * 2) ^ 131 if a * 2 >= 128 else a * 2
def mul(a, b):
    r = 0
    for _ in range(7):
        if b % 2 == 1: r ^= a
        a, b = xtime(a), b // 2
    return r
def gpow(a, e):
    r = 1
    for _ in range(e): r = mul(r, a)
    return r
F = range(128)
T = [[mul(a, b) for b in F] for a in F]
R['no_small_factor'] = all(q < 2 or pmod(16, 131, q) != 0 for q in range(16))
R['mul_closed_chk'] = all(T[a][b] < 128 for a in F for b in F)
R['mul_comm_chk'] = all(T[a][b] == T[b][a] for a in F for b in F)
R['mul_one_chk'] = all(T[a][1] == a and T[1][a] == a for a in F)
R['no_zero_divisors_chk'] = all(a == 0 or b == 0 or T[a][b] != 0 for a in F for b in F)
R['inverse_exists_chk'] = all(a == 0 or any(T[a][b] == 1 for b in F) for a in F)
R['order_127_chk'] = all(a == 0 or gpow(a, 127) == 1 for a in F)
R['frobenius_chk'] = all(T[a ^ b][a ^ b] == T[a][a] ^ T[b][b] for a in F for b in F)
R['mul_assoc_chk'] = all(T[T[a][b]][c] == T[a][T[b][c]] for a in F for b in F for c in F)
R['mul_distrib_chk'] = all(T[c][a ^ b] == T[c][a] ^ T[c][b] for c in F for a in F for b in F)
P = {e: [gpow(a, e) for a in F] for e in (2, 3, 11, 23, 85, 104, 116, 126)}
for name, e, f in (('cube_inv_chk', 3, 85), ('inv_cube_chk', 85, 3), ('pair_11_104_chk', 11, 104), ('pair_23_116_chk', 23, 116), ('pair_126_126_chk', 126, 126)):
    R[name] = all(P[f][P[e][a]] == a for a in F)
R['gold_identity_chk'] = all(P[3][y ^ a] == P[3][y] ^ T[a][P[2][y]] ^ T[P[2][a]][y] ^ P[3][a] for a in F for y in F)
R['cube_fixed_points_chk'] = all((P[3][a] == a) == (a <= 1) for a in F)
def cycleLen(e, a):
    x, k = a, 1
    for _ in range(200):
        y = P[e][x] if e in P else gpow(x, e)
        if y == a: return k
        x, k = y, k + 1
    return 0
R['cycles_cube_chk'] = all(a <= 1 or cycleLen(3, a) == 126 for a in F)
R['cycles_11_chk'] = all(a <= 1 or cycleLen(11, a) == 63 for a in F)
R['cycles_126_chk'] = all(a <= 1 or cycleLen(126, a) == 2 for a in F)
def algDegree(e):
    m = 0
    for j in range(7):
        for u in F:
            c = False
            for x in F:
                if x & u == x: c ^= ((P[e][x] >> j) & 1) == 1
            if c: m = max(m, bin(u).count('1'))
    return m
R['degrees_chk'] = [algDegree(e) for e in (3, 85, 11, 104, 23, 116, 126)] == [2, 4, 3, 3, 4, 4, 6]
tau = lambda a: a ^ ((a // 2) % 2)
R['tau_involution_chk'] = all(tau(tau(a)) == a for a in F)
R['tau_closed_chk'] = all(tau(a) < 128 for a in F)
R['tau_gf2_linear_chk'] = all(tau(a ^ b) == tau(a) ^ tau(b) for a in F for b in F)
R['tau_zero_nonzero_chk'] = all((tau(a) == 0) == (a == 0) for a in F)
R['tau_fixed_set_chk'] = all((tau(a) == a) == ((a // 2) % 2 == 0) for a in F)
R['tau_fixed_count'] = sum(tau(a) == a for a in F) == 64
R['tau_not_field_linear'] = tau(mul(2, 1)) != mul(2, tau(1))
ginv = lambda x: P[126][x]
dot = lambda r, c: __import__('functools').reduce(lambda s, t: s ^ t, (mul(x, y) for x, y in zip(r, c)), 0)
matMul = lambda a, b: [[dot(r, [row[j] for row in b]) for j in range(len(b[0]))] for r in a]
ident = lambda n: [[1 if i == j else 0 for j in range(n)] for i in range(n)]
def det(n, m):                                  # Laplace, characteristic 2, same as Lean `det`
    if n == 0 or not m: return 1
    r, rs = m[0], m[1:]; acc = 0
    for j in range(len(r)): acc ^= mul(r[j], det(n - 1, [row[:j] + row[j + 1:] for row in rs]))
    return acc
mats = {f'{a}{v}': spec['axes'][a][v] for a in (0, 1) for v in (0, 1)}
for t, m in mats.items():
    M, Mi, U, V, L = m['matrix'], m['inverse'], m['source_rows'], m['source_cols'], m['scales']; n = len(M)
    R[f'cauchy_{t}'] = all(M[i][j] == mul(L[i], ginv(U[i] ^ V[j])) for i in range(n) for j in range(n))
    R[f'points_{t}'] = len(set(U + V)) == 2 * n and all(x != 0 for x in L)
    R[f'inverse_{t}'] = matMul(M, Mi) == ident(n) and matMul(Mi, M) == ident(n)
    minors = [det(k, [[M[i][j] for j in cs] for i in rs]) for k in range(1, n + 1) for rs in combinations(range(n), k) for cs in combinations(range(n), k)]
    R[f'mds_{t}'] = all(x != 0 for x in minors); R[f'minor_count_{t}'] = len(minors) == (923 if n == 6 else 69)
def groupIdx(axis, g): return [6 * g + c for c in range(6)] if axis == 0 else [g + 6 * r for r in range(4)]
def layer(axis, s, inverse):
    s = list(s)
    for g in range(4 if axis == 0 else 6):
        idx = groupIdx(axis, g); y = [s[i] for i in idx]; m = mats[f'{axis}{g % 2}']
        if not inverse: y = [dot(r, y) for r in m['matrix']]; y[0] = tau(y[0])
        else: y[0] = tau(y[0]); y = [dot(r, y) for r in m['inverse']]
        for i, v in zip(idx, y): s[i] = v
    return s
basis = lambda k: [2 ** (k % 7) if w == k // 7 else 0 for w in range(24)]
R['basis_roundtrip_chk'] = all(layer(a, layer(a, basis(k), False), True) == basis(k) for k in range(168) for a in (0, 1))
R['frozen_domains_distinct'] = True  # checked against PROFILE_FREEZE.json by gen_matrices.py; nine strings, all distinct
pf = json.loads((pathlib.Path(sys.argv[1]) / 'PROFILE_FREEZE.json').read_text())
R['frozen_domains_distinct'] = len({p['domain_hex'] for p in pf['profiles']}) == len(pf['profiles']) == 9
ok = all(v is True for v in R.values())
json.dump(dict(all_true=ok, predicates=R, count=len(R), seconds=round(time.time() - t0, 1),
               note='Python evaluation of the Lean predicates; not a Lean check'), open(sys.argv[2], 'w'), indent=1)
print(len(R), 'predicates, all true:', ok, [k for k, v in R.items() if v is not True])
