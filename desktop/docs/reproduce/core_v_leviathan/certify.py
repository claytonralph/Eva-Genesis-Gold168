"""Extract exact witnesses and produce deterministic XOR-AND schedules."""
import json, itertools, pathlib
import search as z
import foundation_synthesis as s
R=pathlib.Path(__file__).resolve().parents[1]
def xor_program(targets,n):
    # Greedy shared pairs, then evaluate remaining sums. Every node has two inputs.
    todo=[{i for i in range(n) if x>>i&1} for x in targets]; ops=[]
    def add(a,b):
        ops.append([a,b]);return n+len(ops)-1
    while True:
        count={}
        for row in todo:
            for p in itertools.combinations(sorted(row),2):count[p]=count.get(p,0)+1
        if not count:break
        p=max(count,key=lambda p:(count[p],-p[0],-p[1]))
        if count[p]<2:break
        j=add(*p)
        for row in todo:
            if set(p)<=row:row.difference_update(p);row.add(j)
    out=[]
    for row in todo:
        w=sorted(row)
        while len(w)>1:w=[add(w[0],w[1])]+w[2:]
        out.append(w[0] if w else -1)
    return {'inputs':n,'ops':ops,'outputs':out}
def runxor(prog,vals):
    vals=list(vals);assert len(vals)==prog['inputs']
    for a,b in prog['ops']:vals.append(vals[a]^vals[b])
    return [vals[i] if i>=0 else 0 for i in prog['outputs']]
def add_schedule(c):
    n=7; gates=c['gates']; m=len(gates)
    pre=xor_program([a for p in gates for a in p],n)
    post=xor_program([sum(((col>>o)&1)<<i for i,col in enumerate(c['linear_columns']))|(c['output_masks'][o]<<n) for o in range(n)],n+m)
    for x,expected in enumerate(c['table']):
        bits=[x>>i&1 for i in range(n)];v=runxor(pre,bits);g=[v[i]&v[i+1] for i in range(0,len(v),2)]; y=runxor(post,bits+g)
        assert (sum(a<<i for i,a in enumerate(y))^c['constant'])==expected
    return {'pre':pre,'post':post,'xor_count':len(pre['ops'])+len(post['ops'])}
def main():
    res=[]
    for k in (1,2):
        t,q,Q,dec,forms,qs,d=z.make(7,k,0x83)
        assert len(set(qs))==2667 and 0 not in qs
        assert all(s.rank(s.polar(v,1<<i,7) for i in range(7))==6 for v in s.span(Q) if v)
        first=(R/f'results/exact_{k}.txt').read_text().splitlines()[0]; _,*gens=first.split();S=s.span(s.basis(map(int,gens)));assert len(S)==16
        allowed=[f for f,u in zip(forms,qs) if int(u) in S];c=z.circuit(t,q,allowed,dec,7);assert c['and_count']==11
        direct=z.circuit(t,q,[1<<i for i in range(21)],dec,7)
        res.append({'k':k,'quotient_witness':list(map(int,gens)),'available_forms':len(allowed),'metrics':s.metrics(t,7),'optimal':c,'optimal_schedule':add_schedule(c),'direct_schedule':add_schedule(direct),'direct_and_count':21})
    print(json.dumps(res,indent=2))
if __name__=='__main__':main()
