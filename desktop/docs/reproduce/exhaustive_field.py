#!/usr/bin/env python3
"""Exhaustive check of GF(2^7) multiplication associativity (all 128^3 triples), for the one field
axiom Z3 left UNKNOWN within 600 s. Usage: exhaustive_field.py OUT_JSON"""
import sys, json, time
def gmul(a, b):
    r = 0
    for _ in range(7):
        if b & 1: r ^= a
        b >>= 1; a <<= 1
        if a & 0x80: a ^= 0x83
    return r
t = time.time(); T = [[gmul(a, b) for b in range(128)] for a in range(128)]
bad = sum(1 for a in range(128) for b in range(128) for c in range(128) if T[T[a][b]][c] != T[a][T[b][c]])
json.dump(dict(statement='(a*b)*c = a*(b*c) over GF(2)[x]/(x^7+x+1)', triples=128**3, failures=bad, seconds=round(time.time()-t, 2)), open(sys.argv[1], 'w'), indent=1)
print(128**3, 'triples, failures', bad)
