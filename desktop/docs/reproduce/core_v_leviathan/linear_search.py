"""Bounded structured Cauchy/Hadamard diffusion search, research only."""
import itertools as it, json, random, functools
from certify import xor_program
from foundation_synthesis import mul
@functools.lru_cache(None)
def field(w,p):
    n=1<<w
    M=[[mul(a,b,w,p) for b in range(n)] for a in range(n)]
    I=[0]+[M[a].index(1) for a in range(1,n)]
    return M,I

def rank(mat,w,p):
    M,I=field(w,p);a=[r.copy() for r in mat];n=len(a);r=0
    for j in range(len(a[0])):
        k=next((k for k in range(r,n) if a[k][j]),None)
        if k is None:continue
        a[r],a[k]=a[k],a[r];a[r]=[M[I[a[r][j]]][x] for x in a[r]]
        for k in range(r+1,n):
            v=a[k][j]
            if v:a[k]=[x^M[v][y] for x,y in zip(a[k],a[r])]
        r+=1
        if r==n:break
    return r

def inverse(a,w,p):
    M,I=field(w,p);n=len(a);a=[r.copy()+[int(i==j) for j in range(n)] for i,r in enumerate(a)]
    for i in range(n):
        k=next(k for k in range(i,n) if a[k][i]);a[i],a[k]=a[k],a[i];a[i]=[M[I[a[i][i]]][x] for x in a[i]]
        for k in range(n):
            if k!=i and a[k][i]:v=a[k][i];a[k]=[x^M[v][y] for x,y in zip(a[k],a[i])]
    return [r[n:] for r in a]

def targets(a,w,p):
    M,_=field(w,p);n=len(a)
    return [sum(((M[a[i][j]][1<<b]>>o)&1)<<(w*j+b) for j in range(n) for b in range(w)) for i in range(n) for o in range(w)]

def cost(a,w,p):return xor_program(targets(a,w,p),w*len(a))
def xor(xs):return functools.reduce(int.__xor__,xs,0)
def apply(a,v,w,p):
    M,_=field(w,p);return [xor(M[u][x] for u,x in zip(r,v)) for r in a]

def make(n,w,p,space,offset,scale):
    M,I=field(w,p);return [[M[scale][I[space[i]^space[j]^offset]] for j in range(n)] for i in range(n)]

def search(n,w,p):
    M,I=field(w,p);rng=random.Random(83100+n*100+w);q=1<<w;dim=(n-1).bit_length();weight=[sum(M[a][1<<b].bit_count() for b in range(w)) for a in range(q)]
    records={}; rejected=0
    for _ in range(3000):
        space=[0]
        for j in range(dim):
            b=rng.choice([x for x in range(1,q) if x not in space]);space += [x^b for x in space]
        offset=rng.choice([x for x in range(q) if x not in space]);scale=rng.randrange(1,q)
        # full power-of-two Hadamard row sum normalized for one candidate class
        if n==len(space) and _%2==0:
            total=xor(I[x^offset] for x in space);assert total;scale=I[total]
        a=make(n,w,p,space,offset,scale);key=tuple(map(tuple,a))
        proxy=sum(weight[x] for row in a for x in row)-n*w
        if key in records:rejected+=1;continue
        records[key]=(proxy,space,offset,scale)
    # baseline and additional AES-style 4-word control in same field
    base=make(n,w,p,list(range(1<<dim)),1<<dim,1);opts=[]
    for a0,(pr,sp,off,sc) in sorted(records.items(),key=lambda x:(x[1][0],x[0]))[:8]:
        a=[list(r) for r in a0];prog=cost(a,w,p);opts.append((len(prog['ops']),pr,a,prog,sp,off,sc))
    bp=cost(base,w,p);opts.append((len(bp['ops']),sum(weight[x] for r in base for x in r)-n*w,base,bp,list(range(1<<dim)),1<<dim,1))
    best=min(opts,key=lambda x:(x[0],x[1],x[2]));_,_,a,prog,sp,off,sc=best
    inv=inverse(a,w,p);ip=cost(inv,w,p);checks=0
    for k in range(1,n+1):
        if n<=8: pairs=it.product(it.combinations(range(n),k),repeat=2)
        else:pairs=((rng.sample(range(n),k),rng.sample(range(n),k)) for _ in range(64))
        for r,c in pairs:
            assert rank([[a[i][j] for j in c] for i in r],w,p)==k;checks+=1
    assert all(apply(inv,apply(a,[int(i==j) for i in range(n)],w,p),w,p)==[int(i==j) for i in range(n)] for j in range(n))
    # comparator uses exact same scheduler
    aes=None
    if n==4:
        ar=[2,3,1,1];aa=[[ar[(j-i)%4] for j in range(4)] for i in range(4)]
        if all(rank([[aa[i][j] for j in c] for i in r],w,p)==k for k in range(1,5) for r,c in it.product(it.combinations(range(4),k),repeat=2)):
            aes={'matrix':aa,'xors':len(cost(aa,w,p)['ops'])}
    return dict(words=n,w=w,polynomial=p,unique_candidates=len(records),duplicate_candidates=rejected,baseline_xors=len(bp['ops']),best_xors=len(prog['ops']),inverse_xors=len(ip['ops']),matrix=a,inverse=inv,program=prog,inverse_program=ip,space=sp,offset=off,scale=sc,minor_checks=checks,exhaustive=n<=8,shortlist_costs=[x[0] for x in opts],aes_style_control=aes,row_sums=[xor(r) for r in a],branch_number=n+1)

if __name__=='__main__':
    rows=[search(n,w,p) for n,w,p in [(4,7,0x83),(8,7,0x83),(16,7,0x83),(7,4,0x13),(7,8,0x11b)]]
    print(json.dumps(rows,indent=2))
