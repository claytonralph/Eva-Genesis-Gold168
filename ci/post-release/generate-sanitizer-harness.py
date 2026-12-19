"""Compile generated recorded public KATs into a direct C sanitizer test."""
import json, pathlib, sys
root=pathlib.Path(__file__).resolve().parents[2]
rows=json.loads((root/"developer/gold168_kats.json").read_text())
assert len(rows)==900 and all(sum(x["profile"]==p for x in rows)==300 for p in ("G12","G20","G24"))
def array(h,n):
    raw=bytes.fromhex(h); assert len(raw)==n
    return "{"+",".join(str(x) for x in raw)+"}"
p=pathlib.Path(sys.argv[1])
with p.open("w") as f:
    f.write('#include "gold168.h"\n#include <stdio.h>\n#include <string.h>\n#include <stdlib.h>\n')
    f.write('struct row { unsigned rounds; uint8_t key[32], in[21], out[21]; };\nstatic const struct row rows[] = {\n')
    for r in rows:
        f.write("{"+str(int(r["profile"][1:]))+","+",".join(array(r[k],n) for k,n in (("key",32),("input",21),("output",21)))+"},\n")
    f.write('};\n')
    f.write(r'''
static void check(int ok, const char *label, unsigned n){
    if (!ok) { fprintf(stderr, "FAIL %s at %u\n",label,n); exit(1); }
}
int main(void){
    unsigned count=0; uint8_t b[21], sentinel[21], k[32]={0}, in[21]={0};
    for(unsigned i=0;i<sizeof(rows)/sizeof(rows[0]);i++){
        const struct row *r=&rows[i];
        check(gold168_block(r->rounds,0,r->key,32,r->in,21,b,21)==1 && !memcmp(b,r->out,21),"forward",i); count++;
        check(gold168_block(r->rounds,1,r->key,32,r->out,21,b,21)==1 && !memcmp(b,r->in,21),"inverse",i); count++;
        memcpy(b,r->in,21);
        check(gold168_block(r->rounds,0,r->key,32,b,21,b,21)==1 && !memcmp(b,r->out,21),"in-place forward",i); count++;
        check(gold168_block(r->rounds,1,r->key,32,b,21,b,21)==1 && !memcmp(b,r->in,21),"in-place inverse",i); count++;
    }
    memset(sentinel,0xa5,sizeof sentinel); memcpy(b,sentinel,21);
    check(!gold168_block(13,0,k,32,in,21,b,21)&&!memcmp(b,sentinel,21),"invalid rounds",0);
    check(!gold168_block(20,2,k,32,in,21,b,21)&&!memcmp(b,sentinel,21),"invalid direction",0);
    check(!gold168_block(20,0,k,31,in,21,b,21)&&!memcmp(b,sentinel,21),"invalid key length",0);
    check(!gold168_block(20,0,k,32,in,20,b,21)&&!memcmp(b,sentinel,21),"invalid input length",0);
    check(!gold168_block(20,0,k,32,in,21,b,20)&&!memcmp(b,sentinel,21),"invalid output length",0);
    check(!gold168_block(20,0,NULL,32,in,21,b,21)&&!memcmp(b,sentinel,21),"null key",0);
    check(!gold168_block(20,0,k,32,NULL,21,b,21)&&!memcmp(b,sentinel,21),"null input",0);
    check(!gold168_block(20,0,k,32,in,21,NULL,21),"null output",0);
    printf("PASS %u C KAT comparisons including in-place calls; 8 API rejection checks\n",count);
    return 0;
}
''')
