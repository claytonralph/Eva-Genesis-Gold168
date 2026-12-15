import ctypes,json,sys
from pathlib import Path
p=Path(sys.argv[1]); lib=ctypes.CDLL(str(p/'modules/linux-x64/libgold168.so'))
f=lib.gold168_block; f.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p,ctypes.c_size_t];f.restype=ctypes.c_int
rows=json.loads((p/'gold168_kats.json').read_text()); count=0
for r in rows:
 k,i,o=map(bytes.fromhex,(r['key'],r['input'],r['output'])); profile=int(r['profile'][1:]); b=ctypes.create_string_buffer(21)
 for dec,inp,out in [(0,i,o),(1,o,i)]:
  assert f(profile,dec,k,len(k),inp,len(inp),b,len(b))==1 and b.raw==out;count+=1
print('PASS:',count,'C library comparisons')
