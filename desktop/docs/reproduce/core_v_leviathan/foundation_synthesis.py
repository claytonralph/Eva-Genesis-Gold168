import itertools as it,json,collections

def rank(xs): return len(basis(xs))
def basis(xs):
    b={}
    for x in xs:
        for j in sorted(b,reverse=True):
            if x>>j&1:x^=b[j]
        if x:
            j=x.bit_length()-1
            for k in b:
                if b[k]>>j&1:b[k]^=x
            b[j]=x
    return tuple(b[k] for k in sorted(b,reverse=True))
def reduce(x,b):
    for y in b:
        if x & (1<<(y.bit_length()-1)): x^=y
    return x
def span(b):
    s=[0]
    for x in b:s += [y^x for y in s]
    return s
def spaces(n):
    level={()};yield 0,sorted(level)
    for d in range(1,n+1):
        level={basis((*b,x)) for b in level for x in range(1,1<<n) if reduce(x,b)}
        yield d,sorted(level)
def pairs(n): return list(it.combinations(range(n),2))
def wedge(a,b,n):return sum((((a>>i)&1)*((b>>j)&1)^((a>>j)&1)*((b>>i)&1))<<k for k,(i,j) in enumerate(pairs(n)))
def polar(q,a,n):return sum(((q&wedge(a,1<<i,n)).bit_count()%2)<<i for i in range(n))
def anf(t,n):
    a=list(t)
    for i in range(n):
        for x in range(1<<n):
            if x>>i&1:a[x]^=a[x^(1<<i)]
    return a
def qrows(t,n):
    a=anf(t,n);assert not any(v for i,v in enumerate(a) if i.bit_count()>2)
    return [sum(((a[(1<<i)|(1<<j)]>>o)&1)<<k for k,(i,j) in enumerate(pairs(n))) for o in range(n)]
def chi(x,n):return x^sum(((1^((x>>((i+1)%n))&1))*((x>>((i+2)%n))&1))<<i for i in range(n))
def mul(a,b,n,poly):
    z=0
    while b:
        if b&1:z^=a
        b>>=1;a<<=1
        if a>>n:a^=poly
    return z
def power(x,e,n,poly):
    z=1
    for _ in range(e):z=mul(z,x,n,poly)
    return z
def metrics(t,n):
    N=1<<n
    return {'bijective':len(set(t))==N,'delta':max(max(collections.Counter(t[x]^t[x^a] for x in range(N)).values()) for a in range(1,N)), 'walsh_max':max(abs(sum((-1)**(((x&a).bit_count()+(t[x]&b).bit_count())%2) for x in range(N))) for a in range(N) for b in range(1,N))}
def synth(t,n):
    q=qrows(t,n);Q=basis(q);D=len(pairs(n));piv={x.bit_length()-1 for x in Q};free=[i for i in range(D) if i not in piv]
    def quotient(x):
        z=reduce(x,Q);return sum(((z>>i)&1)<<j for j,i in enumerate(free))
    dec={}
    for a,b in it.combinations(range(1,1<<n),2):dec.setdefault(wedge(a,b,n),(a,b))
    assert 0 not in dec
    quot={z:quotient(z) for z in dec};hist=[];witness=None
    for d,level in spaces(len(free)):
        good=0;best=0
        for S in level:
            allowed=[z for z in dec if not reduce(quot[z],S)]
            B=basis(allowed);best=max(best,len(B))
            # Q subset span(allowed) is sufficient; at first successful dimension,
            # allowed span must be exactly Q+S or a smaller extension would work.
            if all(not reduce(z,B) for z in Q):
                good+=1
                if witness is None:
                    chosen=[]
                    for z in allowed:
                        if reduce(z,basis(chosen)):chosen.append(z)
                    assert len(chosen)==len(Q)+d
                    witness=chosen
        hist.append({'extra_dimension':d,'spaces':len(level),'feasible':good,'max_decomposable_span_rank':best})
        if witness is not None:break
    assert witness is not None
    masks={z:i for i,z in enumerate(span(witness))} # span enumerates subset masks in binary order
    gates=[dec[z] for z in witness];outputs=[masks[z] for z in q]
    def nonlinear(x):
        g=sum((((x&a).bit_count()%2)*((x&b).bit_count()%2))<<j for j,(a,b) in enumerate(gates))
        return sum(((g&mask).bit_count()%2)<<j for j,mask in enumerate(outputs))
    residual=[t[x]^nonlinear(x) for x in range(1<<n)];linear=[residual[1<<i]^residual[0] for i in range(n)]
    for x in range(1<<n):
        v=residual[0]
        for i,col in enumerate(linear):
            if x>>i&1:v^=col
        assert nonlinear(x)^v==t[x]
    return {'n':n,**metrics(t,n),'quadratic_rank':len(Q),'decomposable_forms':len(dec),'quotient_dimension':len(free),'exact_one_layer_ANDs':len(gates),'search':hist,'gates':gates,'output_masks':outputs,'linear_columns':linear,'constant':residual[0],'table':t}
def four():
    n=4;hist=collections.Counter();total=0;admissible=0
    for d,level in spaces(6):
        for S in level:
            total+=1
            if d>4 or any(rank(polar(q,1<<i,n) for i in range(n))==4 for q in span(S)):continue
            admissible+=1
            dr=min(rank(polar(q,a,n) for q in S) for a in range(1,16))
            hist[(d,1<<(n-dr))]+=1
    # Toffoli-like triangular permutation is a sharpness witness: delta 16? use chi3 + bit then delta16.
    # Two independent nonlinear triangular updates with common control x0, delta 8 if kernel directions each affect at least one product? common control leaves x3 unused unless choose all three.
    # F=(x0, x1+x0*x2, x2+x0*x3, x3+x0*x1) not invertible for x0=1. Use invertible 3x3 matrix without eigenvalue 1, so A+I full rank.
    t=[]
    for x in range(16):
        u=x>>1; v=u if not x&1 else ((u<<1)&7)^ (3 if u&4 else 0)
        t.append((v<<1)|(x&1))
    return {'subspaces_total':total,'necessary_balance_pass':admissible,'histogram':[{'rank':d,'delta':delta,'count':k} for (d,delta),k in sorted(hist.items())],'sharp_witness':t,'witness_metrics':metrics(t,4)}
if __name__=='__main__':
    maps={'chi3':(3,[chi(x,3) for x in range(8)]),'chi5':(5,[chi(x,5) for x in range(32)]),'gold3':(5,[power(x,3,5,0x25) for x in range(32)]),'gold5':(5,[power(x,5,5,0x25) for x in range(32)])}
    print(json.dumps({'four_bit':four(),'synthesis':{k:synth(t,n) for k,(n,t) in maps.items()}},indent=2))
