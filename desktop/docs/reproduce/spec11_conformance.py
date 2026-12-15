#!/usr/bin/env python3
"""Specification 1.1 behavioural-identity check.
An implementation written from SPECIFICATION_1.1.md alone: §3 group order stated explicitly,
§5.2 matrices REBUILT from (source_rows, source_cols, scales) by the Cauchy formula and their
inverses computed by Gauss–Jordan elimination (never read from the stored arrays), §6 profile table.
It must reproduce all 900 frozen KATs of specification 1.0 in both directions and the expanded-key
hashes; it also confirms the rebuilt matrices equal the stored ones and that the 1.0 normative files
are byte-identical to the copies kept beside 1.1.
Usage: spec11_conformance.py REFERENCE_DIR KATS_JSON ORIGINAL_EVENT_HORIZON_REFERENCE_DIR OUT_JSON"""
import sys, json, hashlib, pathlib
REF, KATS, EH, OUT = pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3]), sys.argv[4]
spec = json.loads((REF / 'spec.json').read_text())

def mul(a, b):                                    # §1: GF(2)[x]/(x^7+x+1)
    r = 0
    while b:
        if b & 1: r ^= a
        a <<= 1
        if a & 0x80: a ^= 0x83
        b >>= 1
    return r
def inv(a):
    for b in range(1, 128):
        if mul(a, b) == 1: return b
def cauchy(u, v, lam):                            # §5.2: M[i][j] = λ_i (u_i + v_j)^-1
    return [[mul(lam[i], inv(u[i] ^ v[j])) for j in range(len(v))] for i in range(len(u))]
def gauss_inverse(m):
    n = len(m); a = [row[:] + [int(i == j) for j in range(n)] for i, row in enumerate(m)]
    for c in range(n):
        p = next(r for r in range(c, n) if a[r][c]); a[c], a[p] = a[p], a[c]
        k = inv(a[c][c]); a[c] = [mul(k, x) for x in a[c]]
        for r in range(n):
            if r != c and a[r][c]:
                f = a[r][c]; a[r] = [x ^ mul(f, y) for x, y in zip(a[r], a[c])]
    return [row[n:] for row in a]
M = {}; rebuilt_equal = True
for ax in (0, 1):
    for v in (0, 1):
        d = spec['axes'][ax][v]; m = cauchy(d['source_rows'], d['source_cols'], d['scales']); mi = gauss_inverse(m)
        rebuilt_equal &= (m == d['matrix'] and mi == d['inverse']); M[ax, v] = (m, mi)
tau = lambda y: y ^ ((y >> 1) & 1)                # §5.3
def groups(ax):                                   # §3, stated order
    return [[6 * g + c for c in range(6)] for g in range(4)] if ax == 0 else [[g, 6 + g, 12 + g, 18 + g] for g in range(6)]
def mv(m, y):
    out = []
    for row in m:
        s = 0
        for x, z in zip(row, y): s ^= mul(x, z)
        out.append(s)
    return out
def D(ax, s, inverse=False):
    s = s[:]
    for g, idx in enumerate(groups(ax)):
        m, mi = M[ax, g % 2]; y = [s[i] for i in idx]
        if inverse: y[0] = tau(y[0]); y = mv(mi, y)
        else: y = mv(m, y); y[0] = tau(y[0])
        for i, val in zip(idx, y): s[i] = val
    return s
PROFILES = {  # §6 table
    'G12': (12, b'EVA-GENESIS/CORE-VI/Gold168/round-keys/v1\0'),
    'G20': (20, b'EVA-GENESIS/168-LAB/v2/G20/e3/r20/round-keys/v1\0'),
    'G24': (24, b'EVA-GENESIS/168-LAB/v2/G24/e3/r24/round-keys/v1\0')}
unpack = lambda b: [(int.from_bytes(b, 'little') >> (7 * i)) & 0x7F for i in range(24)]
pack = lambda w: sum(x << (7 * i) for i, x in enumerate(w)).to_bytes(21, 'little')
def expand(p, key):
    R, dom = PROFILES[p]; raw = hashlib.shake_256(dom + key).digest(21 * (R + 1))
    return R, raw, [unpack(raw[21 * i:21 * i + 21]) for i in range(R + 1)]
S = [0] + [None] * 127
for a in range(1, 128): S[a] = mul(mul(a, a), a)
SI = [S.index(y) for y in range(128)]
def enc(p, key, pt):
    R, raw, k = expand(p, key); s = unpack(pt)
    for r in range(R): s = D(r % 2, [S[x ^ y] for x, y in zip(s, k[r])])
    return pack([x ^ y for x, y in zip(s, k[R])]), raw
def dec(p, key, ct):
    R, raw, k = expand(p, key); s = [x ^ y for x, y in zip(unpack(ct), k[R])]
    for r in reversed(range(R)): s = [SI[x] ^ y for x, y in zip(D(r % 2, s, True), k[r])]
    return pack(s)
kats = json.load(open(KATS)); e = d = h = 0
for t in kats:
    key, pt, ct = (bytes.fromhex(t[x]) for x in ('key', 'input', 'output'))
    c, raw = enc(t['profile'], key, pt); e += c == ct; d += dec(t['profile'], key, ct) == pt
    h += hashlib.sha256(raw).hexdigest() == t['expanded_key_sha256']
files = ['SPECIFICATION.md', 'spec.json', 'PROFILE_FREEZE.json', 'lab168.py', 'gold168.c', 'gold168.h', 'params.h', 'generate_params.py', 'qualify.py']
same = {f: hashlib.sha256((REF / f).read_bytes()).hexdigest() == hashlib.sha256((EH / f).read_bytes()).hexdigest() for f in files}
res = dict(kats=len(kats), encrypt_ok=e, decrypt_ok=d, expanded_key_hash_ok=h, matrices_rebuilt_from_cauchy_equal_stored=rebuilt_equal,
           normative_files_byte_identical_to_1_0=same, all_ok=(e == d == h == len(kats) and rebuilt_equal and all(same.values())))
json.dump(res, open(OUT, 'w'), indent=1); print(res)
