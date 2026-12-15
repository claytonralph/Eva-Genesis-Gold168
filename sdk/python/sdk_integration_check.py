import sys,os,tempfile,subprocess,json, pathlib
from pathlib import Path
before=sys.dont_write_bytecode
import gold168
assert before==sys.dont_write_bytecode
assert gold168.verify_vectors()['passed']==900
print('PASS: installed SDK 900 vectors, no global bytecode change',flush=True)
with tempfile.TemporaryDirectory() as t:
 d=Path(t); src=d/'original'; data=os.urandom(1048577);src.write_bytes(data); pw='test password 2026 long'
 for p in (12,20,24):
  a=d/f'enc{p}'; b=d/f'dec{p}'; c=d/f'srcenc{p}'; e=d/f'sdkdec{p}'
  gold168.encrypt_file(src,a,pw,profile=p)
  def app(source,dest,dec):
   subprocess.run([sys.executable,'-B','-c','from app.file_vault import process; import sys; process(sys.argv[1],sys.argv[2],sys.argv[3],decrypt=sys.argv[4]=="1",profile=int(sys.argv[5]))',str(source),str(dest),pw,str(int(dec)),str(p)],cwd=os.environ['GOLD_SOURCE'],check=True)
  app(a,b,True); app(src,c,False); gold168.decrypt_file(c,e,pw); assert b.read_bytes()==e.read_bytes()==data
  print('PASS: desktop/SDK both directions G'+str(p),flush=True)
 try:gold168.encrypt_file(src,gold168._model.HANDOVER/'new.g168',pw)
 except gold168.VaultError: print('PASS: SDK immutable reference output rejected',flush=True)
 else:raise AssertionError('reference output permitted')
 assert gold168.verify_vectors('G20')['passed']==300
 print('PASS: SDK repeat verification',flush=True)
