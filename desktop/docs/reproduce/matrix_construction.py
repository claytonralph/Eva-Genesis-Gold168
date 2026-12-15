#!/usr/bin/env python3
"""Identify how each frozen diffusion matrix relates to its stored source_rows/source_cols/scales.
Finding: M[i][j] = scales[i] * (source_rows[i] + source_cols[j])^-1 in GF(2^7) (row-scaled Cauchy).
Usage: matrix_construction.py REFERENCE_DIR OUT_JSON"""
import sys, json, pathlib
sys.dont_write_bytecode = True
ref = pathlib.Path(sys.argv[1]); sys.path.insert(0, str(ref))
import lab168 as g
S = json.loads((ref / 'spec.json').read_text())
inv = lambda a: next(b for b in range(1, 128) if g.mul(a, b) == 1)
out = []
for ai, axis in enumerate(S['axes']):
    for gi, m in enumerate(axis):
        X, Y, s, M = m['source_rows'], m['source_cols'], m['scales'], m['matrix']; n = len(M)
        distinct = len(set(X + Y)) == 2 * n
        row = all(M[i][j] == g.mul(inv(X[i] ^ Y[j]), s[i]) for i in range(n) for j in range(n))
        col = all(M[i][j] == g.mul(inv(X[i] ^ Y[j]), s[j]) for i in range(n) for j in range(n))
        out.append({'axis': ai, 'matrix_variant': gi, 'size': n, 'source_points_distinct': distinct,
                    'row_scaled_cauchy': row, 'column_scaled_cauchy': col, 'scales_nonzero': all(s)})
json.dump(out, open(sys.argv[2], 'w'), indent=1); print(json.dumps(out))
