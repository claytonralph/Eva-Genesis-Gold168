"""Qualify the immutable existing Python wheel and Go module on a native target."""
import hashlib, json, os, pathlib, platform, subprocess, sys, tarfile
root=pathlib.Path.cwd()
out=pathlib.Path(sys.argv[1]).resolve();out.mkdir(parents=True,exist_ok=False)
inputs=pathlib.Path(sys.argv[2]).resolve()
sha=lambda p: hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
archive=inputs/'g168-sdk-distribution.tar.gz'
assert sha(archive)=='d6858461f67d3af223e2cc066e418263cc8efd2bf5b6d814852b022c9ff698e6'
wheelname='gold168-1.0.0-py3-none-any.whl'
wheel=out/wheelname
with tarfile.open(archive) as tf:
    row=tf.getmember('packages/'+wheelname);assert row.isfile()
    wheel.write_bytes(tf.extractfile(row).read())
assert sha(wheel)=='a86d6aef3bbf7e29be42550990e06af4618f0736e77a5572d1cc4ca5afe1ae78'
platform_key='windows' if os.name=='nt' else 'macos'
wheels={
 'windows':{
 'cffi-2.1.1-cp314-cp314-win_amd64.whl':'3222ba5d678f80a030e6afbcc33dc1ae5cb45facabb61cee2c7016b8432fde48',
 'cryptography-51.0.1-cp311-abi3-win_amd64.whl':'4cff43c6fde29acf0466adca952a9be5832e08fc4486d2e2bc500578b15c4854'},
 'macos':{
 'cffi-2.1.1-cp314-cp314-macosx_11_0_arm64.whl':'661c298b4821edebead0c91edd2b00374d67ad7c5a1f7a91d4442633b79d6a72',
 'cryptography-51.0.1-cp311-abi3-macosx_11_0_arm64.whl':'bd30acaa76c9f3a0037cb2a9250558bf207b98b9fc97dc1322654986f8a789c2'}}[platform_key]
def run(args,log,env=None,cwd=None):
    cmd=[str(x) for x in args]
    p=subprocess.run(cmd,env=env,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace')
    (out/log).write_text(p.stdout,encoding='utf-8');print(p.stdout,flush=True)
    p.check_returncode()
    return p.stdout
deps=out/'deps';deps.mkdir()
run([sys.executable,'-m','pip','download','--only-binary=:all:','--no-deps','--dest',deps,'cryptography==51.0.1','cffi==2.1.1','pycparser==3.12'],'download.log')
files={p.name:sha(p) for p in deps.glob('*.whl')}
assert len(files)==3 and all(files.get(k)==v for k,v in wheels.items()),files
venv=out/'venv'
run([sys.executable,'-m','venv',venv],'venv.log')
py=venv/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
run([py,'-m','pip','install','--no-index','--no-deps',*sorted(deps.glob('*.whl')),wheel],'install.log')
run([py,'-m','pip','check'],'pip-check.log')
env=dict(os.environ,GOLD_SOURCE=str(root/'desktop'),GOLD168_PYTHON=str(py),GOTOOLCHAIN='local',GOPROXY='off',GOSUMDB='off',PYTHONDONTWRITEBYTECODE='1')
log=run([py,'-B',root/'sdk/python/sdk_integration_check.py'],'python-sdk.log',env=env)
assert 'PASS: installed SDK 900 vectors' in log and all('PASS: desktop/SDK both directions G'+str(p) in log for p in (12,20,24))
gover=run(['go','version'],'go-version.log')
log=run(['go','test','-count=1','-v','./...'],'go-sdk.log',env=env,cwd=root/'sdk/go')
assert '--- PASS: TestRoundTrip' in log and '--- PASS: TestOptionLikePaths' in log and 'SKIP' not in log
(out/'qualification.json').write_text(json.dumps({'status':'PASS','platform':platform.platform(),'wheel_sha256':sha(wheel),'python':sys.version,'go':gover.strip(),'dependency_wheels':files,'python_vectors':900,'python_desktop_interoperability_profiles':[12,20,24],'go_tests':2,'scope':'Original unchanged universal wheel and Go adapter; dependencies used for testing, not distributed'},indent=2)+'\n')
