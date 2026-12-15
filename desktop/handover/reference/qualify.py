"""Independent native reference replay and exact field/matrix checks. Synthetic keys only."""
import ctypes as c, hashlib, itertools, json, pathlib, random, subprocess, tempfile, sys
import lab168 as ref
P=pathlib.Path(__file__).resolve().parent; E=P.parent/'evidence'; E.mkdir(exist_ok=True)
profiles=('G12','G20','G24'); counts={}; rng=random.Random(16828)
freeze=json.loads((P/'PROFILE_FREEZE.json').read_text())
for path,h in freeze['files'].items():assert hashlib.sha256((P/pathlib.Path(path).name).read_bytes()).hexdigest()==h
for d in freeze['profiles']:
 p=ref.profile(d['name']); assert (p.rounds,p.exponent,p.inverse,p.domain.hex())==(d['rounds'],d['exponent'],d['inverse_exponent'],d['domain_hex'])
# Independent polynomial multiply, exact invertibility checks.
def mul(a,b):
 p=0
 for j in range(7):
  if b>>j&1:p^=a<<j
 for j in range(12,6,-1):
  if p>>j&1:p^=131<<(j-7)
 return p
T=[[mul(a,b) for b in range(128)] for a in range(128)]
assert all(T[a][b]==ref.mul(a,b) for a in range(128) for b in range(128))
inv={a:next(b for b in range(1,128) if T[a][b]==1) for a in range(1,128)}
def nonsing(m):
 m=[list(x) for x in m]; n=len(m)
 for j in range(n):
  k=next((i for i in range(j,n) if m[i][j]),None)
  if k is None:return False
  m[j],m[k]=m[k],m[j]; m[j]=[T[inv[m[j][j]]][x] for x in m[j]]
  for i in range(j+1,n):
   a=m[i][j];m[i]=[x^T[a][y] for x,y in zip(m[i],m[j])]
 return True
minor=[]
for a,axis in enumerate(ref.SPEC['axes']):
 for g,mat in enumerate(axis):
  m,mi=mat['matrix'],mat['inverse'];n=len(m);ct=0
  for i,j in itertools.product(range(n),repeat=2):
   from functools import reduce
   from operator import xor
   assert reduce(xor,(T[m[i][k]][mi[k][j]] for k in range(n)),0)==int(i==j)
  for k in range(1,n+1):
   for rows in itertools.combinations(range(n),k):
    for cols in itertools.combinations(range(n),k):
     assert nonsing([[m[i][j] for j in cols] for i in rows]);ct+=1
  minor.append({'axis':a,'group':g,'size':n,'nonzero_minors':ct})
counts['field_products']=16384;counts['mds_minors']=minor
# Verify inherited KATs for all 9 profiles, then build synthetic edge/random corpus for Gold.
old=json.loads((P/'vectors.json').read_text()); corpus=[]
for d in old:
 n=d['profile'];k,b,o=(bytes.fromhex(d[x]) for x in ('key','input','output'))
 assert ref.encrypt_block(n,k,b)==o and ref.decrypt_block(n,k,o)==b
 assert hashlib.sha256(ref.expand(n,k)).hexdigest()==d['expanded_key_sha256']
 if n in profiles:corpus.append(d)
counts['inherited_kats']=len(old)
for n in profiles:
 cases=[(bytes(32),bytes([255])*21),(bytes([255])*32,bytes(21)),(bytes(range(32)),bytes(range(21)))]
 cases += [(bytes(32),(1<<i).to_bytes(21,'little')) for i in range(168)]
 cases += [(rng.randbytes(32),rng.randbytes(21)) for _ in range(128)]
 for k,b in cases:
  o=ref.encrypt_block(n,k,b);assert ref.decrypt_block(n,k,o)==b
  corpus.append(dict(profile=n,key=k.hex(),input=b.hex(),output=o.hex(),expanded_key_sha256=hashlib.sha256(ref.expand(n,k)).hexdigest()))
(E/'gold168_kats.json').write_text(json.dumps(corpus,indent=2)+'\n')
counts['gold_vectors']=len(corpus);counts['native']={}
with tempfile.TemporaryDirectory() as td:
 for cc in ['gcc','clang']:
  so=pathlib.Path(td)/(cc+'.so');subprocess.run([cc,'-std=c11','-O2','-Wall','-Wextra','-Werror','-pedantic','-shared','-fPIC',str(P/'gold168.c'),'-lcrypto','-o',str(so)],check=True)
  lib=c.CDLL(str(so)); fn=lib.gold168_block;fn.argtypes=[c.c_uint,c.c_int,c.c_void_p,c.c_size_t,c.c_void_p,c.c_size_t,c.c_void_p,c.c_size_t];fn.restype=c.c_int
  ct=0
  for d in corpus:
   r=int(d['profile'][1:]);k,b,o=(bytes.fromhex(d[x]) for x in ('key','input','output'))
   for direction,i,expected in [(0,b,o),(1,o,b)]:
    out=c.create_string_buffer(21);assert fn(r,direction,k,32,i,21,out,21)==1 and out.raw==expected;ct+=1
    buf=c.create_string_buffer(i,21);assert fn(r,direction,k,32,buf,21,buf,21)==1 and buf.raw==expected;ct+=1
  invalid=0
  for args in [(0,0,b'K'*32,32,b'I'*21,21,21),(20,2,b'K'*32,32,b'I'*21,21,21),(20,0,b'K'*32,31,b'I'*21,21,21),(20,0,b'K'*32,32,b'I'*21,20,21),(20,0,b'K'*32,32,b'I'*21,21,20),(20,0,None,32,b'I'*21,21,21),(20,0,b'K'*32,32,None,21,21)]:
   r,d,k,kl,i,il,ol=args;out=c.create_string_buffer(b'Z'*21,21);assert fn(r,d,k,kl,i,il,out,ol)==0 and out.raw==b'Z'*21;invalid+=1
  assert fn(20,0,b'K'*32,32,b'I'*21,21,None,21)==0;invalid+=1
  counts['native'][cc]={'comparisons':ct,'invalid_cases':invalid}
# Standalone sanitizer harness from same fixed corpus.
def arr(x):return '{'+','.join(str(b) for b in bytes.fromhex(x))+'}'
rows=',\n'.join('{'+d['profile'][1:]+','+','.join(arr(d[k]) for k in ['key','input','output'])+'}' for d in corpus)
with tempfile.TemporaryDirectory() as td:
 t=pathlib.Path(td);f=t/'test.c';f.write_text('#include "gold168.h"\n#include <assert.h>\n#include <string.h>\n#include <stdio.h>\nstatic const struct {unsigned r; uint8_t k[32],p[21],c[21];} v[]={\n'+rows+'\n};\nint main(void){uint8_t out[21];for(size_t i=0;i<sizeof(v)/sizeof(v[0]);i++){assert(gold168_block(v[i].r,0,v[i].k,32,v[i].p,21,out,21));assert(!memcmp(out,v[i].c,21));assert(gold168_block(v[i].r,1,v[i].k,32,out,21,out,21));assert(!memcmp(out,v[i].p,21));}puts("sanitizer replay passed");}\n'); exe=t/'test';subprocess.run(['clang','-g','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all','-I',str(P),str(P/'gold168.c'),str(f),'-lcrypto','-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)
counts['sanitizer_comparisons']=2*len(corpus)
(E/'qualification.json').write_text(json.dumps(counts,indent=2)+'\n');print(json.dumps(counts,indent=2))
