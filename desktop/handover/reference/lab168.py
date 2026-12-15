"""Synthetic research only: raw blocks, unmasked key schedule, not constant time."""
import hashlib,json,pathlib,functools
from dataclasses import dataclass
ROOT=pathlib.Path(__file__).resolve().parent
SPEC=json.loads((ROOT/'spec.json').read_text())
@dataclass(frozen=True)
class Profile:
    name:str
    rounds:int
    exponent:int
    @property
    def inverse(self): return pow(self.exponent,-1,127)
    @property
    def domain(self):
        if self.name=='G12': return bytes.fromhex(SPEC['domain_hex'])
        return f'EVA-GENESIS/168-LAB/v2/{self.name}/e{self.exponent}/r{self.rounds}/round-keys/v1\0'.encode('ascii')
PROFILES={p.name:p for p in [Profile('G12',12,3),Profile('G16',16,3),Profile('G20',20,3),Profile('G24',24,3),Profile('H11-12',12,11),Profile('H23-12',12,23),Profile('H23-16',16,23),Profile('H126-12',12,126),Profile('H126-16',16,126)]}
def profile(name):
    if name not in PROFILES: raise ValueError('unknown research profile')
    return PROFILES[name]
def mul(a,b):
    z=0
    while b:
        if b&1:z^=a
        b>>=1;a<<=1
        if a&128:a^=131
    return z
def power(a,e):
    z=1
    while e:
        if e&1:z=mul(z,a)
        a=mul(a,a);e>>=1
    return z
@functools.lru_cache(None)
def sbox(e): return tuple(power(x,e) for x in range(128))
MULT=tuple(tuple(mul(a,b) for b in range(128)) for a in range(128))
GROUPS=([[6*r+c for c in range(6)] for r in range(4)],[[6*r+c for r in range(4)] for c in range(6)])
def unpack(b):
    if type(b) is not bytes or len(b)!=21: raise ValueError('21-byte block required')
    x=int.from_bytes(b,'little');return [(x>>(7*i))&127 for i in range(24)]
def pack(w):
    if len(w)!=24 or any(type(x) is not int or not 0<=x<128 for x in w):raise ValueError('24 seven-bit words required')
    return sum(x<<(7*i) for i,x in enumerate(w)).to_bytes(21,'little')
def expand(name,key):
    p=profile(name)
    if type(key) is not bytes or len(key)!=32:raise ValueError('32-byte synthetic key required')
    return hashlib.shake_256(p.domain+key).digest(21*(p.rounds+1))
def keys(name,key):
    raw=expand(name,key);return [unpack(raw[i:i+21]) for i in range(0,len(raw),21)]
def diffuse(w,axis,inv=False):
    for j,g in enumerate(GROUPS[axis]):
        x=[w[i] for i in g]
        if inv:x[0]^=(x[0]>>1)&1
        m=SPEC['axes'][axis][j%2]['inverse' if inv else 'matrix']
        z=[]
        for row in m:
            a=0
            for b,c in zip(row,x):a^=MULT[b][c]
            z.append(a)
        if not inv:z[0]^=(z[0]>>1)&1
        for i,a in zip(g,z):w[i]=a
    return w
def transform(name,key,block,inverse=False):
    p=profile(name);ks=keys(name,key);w=unpack(block)
    if type(inverse) is not bool:raise ValueError('inverse must be bool')
    s=sbox(p.inverse if inverse else p.exponent)
    if inverse:
        w=[a^b for a,b in zip(w,ks[-1])]
        for r in range(p.rounds-1,-1,-1):
            diffuse(w,r%2,True);w=[s[a]^b for a,b in zip(w,ks[r])]
    else:
        for r in range(p.rounds):
            w=[s[a^b] for a,b in zip(w,ks[r])];diffuse(w,r%2)
        w=[a^b for a,b in zip(w,ks[-1])]
    return pack(w)
def encrypt_block(name,key,block):return transform(name,key,block)
def decrypt_block(name,key,block):return transform(name,key,block,True)
