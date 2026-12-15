"""Synthetic rectangular SPN research harness. Never use for encryption."""
import json, random, itertools, math, pathlib, ctypes as C
from linear_search import field,rank,inverse,cost,apply,xor
from certify import runxor
ROOT=pathlib.Path(__file__).resolve().parents[1]
def matrix_search(n,w,p,seed):
 rng=random.Random(seed);M,I=field(w,p);q=1<<w
 weight=[sum(M[a][1<<b].bit_count() for b in range(w)) for a in range(q)]
 candidates=[]
 for _ in range(128):
  u=rng.sample(range(q),2*n);a,b=u[:n],u[n:];sc=rng.sample(range(1,q),n)
  mat=[[M[s][I[x^y]] for y in b] for s,x in zip(sc,a)]
  if len(set(map(xor,mat)))!=n or 0 in map(xor,mat):continue
  candidates.append((sum(weight[x] for r in mat for x in r),a,b,sc,mat))
 opts=[]
 for _,a,b,sc,mat in sorted(candidates)[:4]:
  pr=cost(mat,w,p);opts.append((len(pr['ops']),a,b,sc,mat,pr))
 _,a,b,sc,mat,pr=min(opts); inv=inverse(mat,w,p);ip=cost(inv,w,p)
 assert len(set(a+b))==2*n and all(sc)
 checks=0
 for k in range(1,n+1):
  for rr,cc in itertools.product(itertools.combinations(range(n),k),repeat=2):
   assert rank([[mat[i][j] for j in cc] for i in rr],w,p)==k;checks+=1
 for i in range(n*w):
  x=[0]*n;x[i//w]=1<<(i%w)
  for mm,pp in ((mat,pr),(inv,ip)):
   assert lin(pp,x,w)==apply(mm,x,w,p)
 return dict(matrix=mat,inverse=inv,program=pr,inverse_program=ip,source_rows=a,source_cols=b,scales=sc,checks=checks,basis_checks=2*n*w,accepted_draws=len(candidates),xors=len(pr['ops']),inverse_xors=len(ip['ops']),row_sums=list(map(xor,mat)))
def lin(pr,v,w):
 bits=runxor(pr,[x>>i&1 for x in v for i in range(w)])
 return [sum(bits[j+i]<<i for i in range(w)) for j in range(0,len(bits),w)]
def table(w,p):
 M,I=field(w,p)
 if w==7:return [M[M[x][x]][x] for x in range(128)]
 def rot(x,i):return ((x<<i)|(x>>(8-i)))&255
 return [x^rot(x,1)^rot(x,2)^rot(x,3)^rot(x,4)^99 for x in I]
def groups(a,axis):
 r,c=a['rows'],a['cols'];return [[i*c+j for j in range(c)] for i in range(r)] if axis==0 else [[i*c+j for i in range(r)] for j in range(c)]
def transform(a,x,keys,rev=False):
 v=list(x);s=a['sbox'];si=a['sbox_inverse'];w=a['w']
 for h in (range(len(keys)-1,-1,-1) if rev else range(len(keys))):
  ax=h%2
  if not rev:v=[s[i^j] for i,j in zip(v,keys[h])]
  for g,idx in enumerate(groups(a,ax)):
   mat=a['axes'][ax][g%2];y=lin(mat['inverse_program' if rev else 'program'],[v[i] for i in idx],w)
   for i,z in zip(idx,y):v[i]=z
  if rev:v=[si[i]^j for i,j in zip(v,keys[h])]
 return v
def build():
 results=[]
 for name,r,c,w,p,ands,xors in [('Gold168',4,6,7,0x83,11,50),('AESref168',3,7,8,0x11b,32,81)]:
  axes=[[matrix_search(n,w,p,9000+w*100+ax*10+j) for j in range(2)] for ax,n in enumerate((c,r))]
  s=table(w,p);a=dict(name=name,rows=r,cols=c,w=w,p=p,axes=axes,sbox=s,sbox_inverse=[s.index(i) for i in range(len(s))]);assert r*c*w==168
  costs=[5*ands*r*c+xors*r*c+sum(axes[ax][g%2]['xors'] for g in range(n)) for ax,n in enumerate((r,c))]
  active=(r+1)*(c+1);a.update(cost_per_axis=costs,active_four_rounds=active,trail_exponent=6*active,linear_exponent=3*active,targets={str(t):dict(rounds=4*math.ceil(t/(6*active)),proxy=2*sum(costs)*math.ceil(t/(6*active))) for t in (120,240)})
  diag=sum(len(set(transform(a,[x]*(r*c),[[0]*(r*c)])))>1 for x in range(1<<w));a['zero_key_diagonal_leaving']=diag
  results.append(a)
 return results
if __name__=='__main__':print(json.dumps(build(),indent=2))
