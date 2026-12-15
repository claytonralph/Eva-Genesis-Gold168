import hashlib,json,os,platform,subprocess,sys,tempfile,traceback,zipfile
from pathlib import Path
root=Path(sys.argv[1]).resolve()
out=Path(tempfile.mkdtemp(prefix='GOLD168-acceptance-',dir=Path.home()))
r={'status':'FAIL','platform':platform.platform(),'python':sys.version,'stages':{},'scope':'Functional qualification of installed source; not security certification'}
env={k:v for k,v in os.environ.items() if not k.upper().startswith('PYTHON')}
env.update(PYTHONDONTWRITEBYTECODE='1',PYTHONNOUSERSITE='1')
def run(name,args):
    print('Running '+name,flush=True)
    with (out/(name+'.log')).open('wb') as log:
        p=subprocess.run([sys.executable,'-B',*map(str,args)],cwd=root,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=3600)
    r['stages'][name]=p.returncode
    print(name+': '+('PASS' if p.returncode==0 else 'FAIL'),flush=True)
    return p.returncode==0
try:
    if hashlib.sha256((root/'SHA256SUMS.txt').read_bytes()).hexdigest() not in ('68b331fa2619be5e41d8f4241d0778b66cca7eb7d3117fcaded6192b5ad90d64', 'af3641c871b9f4deace2f28eef1eeed8a8ded43b100d81e65d367dee4fda78d1', '6a96faa0b1abd5db521d8e97fd7602e9e5a6477a8cb5ff38dd53e9f3bc93936f', '2f85d36e769e44402a2a8275aafcd9d5a41e049a947baff22929c14cef11e2d0', '67987e7fce4c3ff15093ad676d1e92357f654d038b9ec7079f12b84336f09ba4'): raise ValueError('Different source baseline')
    if not run('integrity-before',['scripts/verify_package.py']): raise ValueError('Integrity failure')
    if not run('dependency',['-c',"import tkinter, cryptography; from importlib.metadata import version; print(cryptography.__version__); assert cryptography.__version__ == version('cryptography') == '46.0.4'"]): raise ValueError('Unexpected dependency')
    a=run('source-suites',['scripts/qualify_native_source.py',out/'source-suites'])
    b=run('desktop-qualification',['main.py','--qualification-report',out/'desktop-qualification.json'])
    c=run('integrity-after',['scripts/verify_package.py'])
    if a and b and c: r['status']='PASS'
except Exception:
    r['error']=traceback.format_exc(); print(r['error'],flush=True)
finally:
    (out/'summary.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
    archive=out.with_suffix('.zip')
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for p in sorted(out.rglob('*')):
            if p.is_file(): z.write(p,p.relative_to(out).as_posix())
    print('\nOverall: '+r['status']+'\nReturn this ZIP:\n'+str(archive),flush=True)
sys.exit(0 if r['status']=='PASS' else 1)
