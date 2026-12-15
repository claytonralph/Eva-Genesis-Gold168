"""Deterministic bounded hyperplane descent, not an optimality certificate."""
import itertools as it, json, random, argparse
import numpy as np
import foundation_synthesis as s

def fwht(v):
    v=v.copy(); h=1
    while h<len(v):
        x=v.reshape(-1,2*h); a=x[:,:h].copy(); b=x[:,h:].copy(); x[:,:h]=a+b; x[:,h:]=a-b; h*=2
    return v

def make(n,k,poly):
    t=[s.power(x,2**k+1,n,poly) for x in range(1<<n)]; q=s.qrows(t,n); Q=s.basis(q); free=[i for i in range(len(s.pairs(n))) if i not in {x.bit_length()-1 for x in Q}]
    dec={}
    for a,b in it.combinations(range(1,1<<n),2):dec.setdefault(s.wedge(a,b,n),(a,b))
    def quotient(x):
        z=s.reduce(x,Q);return sum(((z>>i)&1)<<j for j,i in enumerate(free))
    z=list(dec); qs=np.array([quotient(x) for x in z],dtype=np.int32)
    return t,q,Q,dec,z,qs,len(free)

def circuit(t,q,forms,dec,n):
    # greedily extract independent forms then reconstruct output masks and affine residue
    chosen=[]
    for z in forms:
        if s.reduce(z,s.basis(chosen)):chosen.append(z)
    lookup={z:i for i,z in enumerate(s.span(chosen))}; masks=[lookup[x] for x in q]; gates=[dec[z] for z in chosen]
    def nonlinear(x):
        g=sum((((x&a).bit_count()%2)*((x&b).bit_count()%2))<<j for j,(a,b) in enumerate(gates))
        return sum(((g&mask).bit_count()%2)<<j for j,mask in enumerate(masks))
    r=[v^nonlinear(x) for x,v in enumerate(t)]; cols=[r[1<<i]^r[0] for i in range(n)]
    for x,v in enumerate(t):
        a=r[0]
        for i,col in enumerate(cols):
            if x>>i&1:a^=col
        assert a^nonlinear(x)==v
    return dict(gates=gates,output_masks=masks,linear_columns=cols,constant=r[0],and_count=len(gates),table=t)

def search(k, trials):
    n=7; t,q,Q,dec,z,qs,d=make(n,k,0x83); N=1<<d; rng=random.Random(20261208+k); parity=np.array([i.bit_count()%2 for i in range(N)],dtype=np.uint8)
    best=circuit(t,q,[1<<i for i in range(21)],dec,n); counts={}; visited=set(); evaluations=0; improvements=[]
    # cache valid descents by tuple of indices; equivalent hyperplanes deduplicated by restricted subset.
    cache={}
    for trial in range(trials):
        ids=tuple(range(len(z)))
        while True:
            if ids not in cache:
                subq=qs[list(ids)]; hist=np.bincount(subq,minlength=N); coeff=fwht(hist); sizes=(coeff+len(ids))//2
                # deterministic sort by descending occupancy, randomly choose from top valid descendants later.
                masks=np.flatnonzero((sizes<len(ids))&(sizes>=len(Q)))
                order=masks[np.argsort(-sizes[masks],kind='stable')]; options=[]; seen=set(); ranks=[]
                for a in order:
                    sub=tuple(np.array(ids)[parity[subq&int(a)]==0].tolist())
                    if sub in seen:continue
                    seen.add(sub); B=s.basis(z[i] for i in sub); evaluations+=1
                    if all(not s.reduce(x,B) for x in Q):
                        options.append((sub,len(B)))
                        if len(options)>=12:break
                cache[ids]=options
            opts=cache[ids]
            if not opts:break
            # favour smaller actual span; top occupancy options may help next step
            opts=sorted(opts,key=lambda x:(x[1],-len(x[0])))
            ids,m=opts[0] if trial==0 else rng.choice(opts[:min(8,len(opts))])
            if m<best['and_count']:
                best=circuit(t,q,[z[i] for i in ids],dec,n); improvements.append({'trial':trial,'gates':m,'available_forms':len(ids)})
        m=len(s.basis(z[i] for i in ids)); counts[m]=counts.get(m,0)+1
    return {'k':k,'trials':trials,'rank_evaluations':evaluations,'cached_nodes':len(cache),'terminal_histogram':counts,'improvements':improvements,'best':best}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--trials',type=int,default=12);args=ap.parse_args();print(json.dumps([search(k,args.trials) for k in (1,2)],indent=2))
