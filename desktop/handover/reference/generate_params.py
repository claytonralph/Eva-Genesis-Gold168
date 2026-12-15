"""Generate C constants from the frozen reference spec, not a new cipher."""
import json,pathlib
p=pathlib.Path(__file__).resolve().parent
s=json.loads((p/'spec.json').read_text()); f=json.loads((p/'PROFILE_FREEZE.json').read_text())
lines=['/* Generated from frozen spec.json and PROFILE_FREEZE.json. */','#include <stdint.h>']
for a,axis in enumerate(s['axes']):
 for g,mat in enumerate(axis):
  for inv,k in enumerate(('matrix','inverse')):
   m=mat[k]; n=len(m); vals=',\n'.join(','.join(map(str,r)) for r in m)
   lines.append(f'static const uint8_t m{a}{g}{inv}[{n*n}]={{\n{vals}\n}};')
for d in f['profiles']:
 if d['name'] not in ('G12','G20','G24'):continue
 h=bytes.fromhex(d['domain_hex']); lines.append(f'static const uint8_t domain{d["rounds"]}[]={{'+','.join(map(str,h))+'};')
(p/'params.h').write_text('\n'.join(lines)+'\n')
