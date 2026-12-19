"""Build and qualify the unmodified C SDK against system OpenSSL; do not bundle OpenSSL."""
import ctypes, hashlib, json, os, pathlib, platform, shutil, subprocess, sys
root = pathlib.Path.cwd()
out = pathlib.Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=False)
sdk = root / 'sdk/c'
windows = platform.system() == 'Windows'
mac = platform.system() == 'Darwin'
configure = []
dll_dirs = []
dep = {}
def run(args, log, env=None):
    cmd = [str(x) for x in args]
    with (out / log).open('a', encoding='utf-8') as fp:
        fp.write('$ '+subprocess.list2cmdline(cmd)+'\n');fp.flush()
        p=subprocess.run(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace')
        fp.write(p.stdout);fp.flush()
        print(p.stdout, end='', flush=True)
        p.check_returncode()
def readcmd(args):
    return subprocess.check_output([str(x) for x in args], text=True, errors='replace').strip()
if windows:
    candidates=[pathlib.Path(x) for x in (os.environ.get('OPENSSL_ROOT_DIR'),os.environ.get('OPENSSL_DIR'),r'C:\Program Files\OpenSSL-Win64') if x]
    openssl=next((x for x in candidates if (x/'include/openssl/evp.h').is_file() and (x/'bin/libcrypto-3-x64.dll').is_file()),None)
    if openssl is None:
        vcpkg=pathlib.Path(os.environ.get('VCPKG_INSTALLATION_ROOT') or os.environ.get('VCPKG_ROOT') or r'C:\vcpkg')
        if not (vcpkg/'vcpkg.exe').is_file(): raise RuntimeError('No supported OpenSSL development installation')
        run([vcpkg/'vcpkg.exe','install','openssl:x64-windows','--disable-metrics'],'dependency.log')
        openssl=vcpkg/'installed/x64-windows'
        configure += ['-DCMAKE_TOOLCHAIN_FILE='+str(vcpkg/'scripts/buildsystems/vcpkg.cmake'),'-DVCPKG_TARGET_TRIPLET=x64-windows']
    configure += ['-A','x64','-DOPENSSL_ROOT_DIR='+str(openssl)]
    dll_dirs=[openssl/'bin',openssl/'debug/bin']
    dep={'openssl_root':str(openssl),'openssl_executable_version':None}
elif mac:
    openssl=pathlib.Path(readcmd(['brew','--prefix','openssl@3']))
    if not (openssl/'include/openssl/evp.h').is_file(): raise RuntimeError('Missing preinstalled OpenSSL headers')
    configure += ['-DOPENSSL_ROOT_DIR='+str(openssl),'-DCMAKE_OSX_ARCHITECTURES=arm64']
    dep={'openssl_root':str(openssl)}
else:
    raise RuntimeError('This focused workflow is for Windows and macOS only')
if (openssl/'bin/openssl.exe').is_file() or (openssl/'bin/openssl').is_file():
    dep['openssl_executable_version']=readcmd([openssl/'bin'/('openssl.exe' if windows else 'openssl'),'version','-a'])
env=os.environ.copy()
env['PATH']=os.pathsep.join([str(p) for p in dll_dirs]+[env['PATH']])
# Set PATH in the current Python process for ctypes and static/shared consumer DLL lookup.
os.environ['PATH']=env['PATH']
handles=[os.add_dll_directory(str(p)) for p in dll_dirs if windows and p.is_dir()]
results={}
for mode in ('static','shared'):
    b=out/('build-'+mode); install=out/('install-'+mode); relocated=out/('relocated-'+mode)
    log=mode+'.log'
    run(['cmake','-S',sdk,'-B',b,'-DCMAKE_BUILD_TYPE=Release','-DBUILD_SHARED_LIBS='+('ON' if mode=='shared' else 'OFF'),'-DCMAKE_INSTALL_PREFIX='+str(install),*configure],log,env)
    run(['cmake','--build',b,'--config','Release'],log,env)
    run(['ctest','--test-dir',b,'-C','Release','--output-on-failure'],log,env)
    run(['cmake','--install',b,'--config','Release'],log,env)
    install.rename(relocated)
    consumer=out/('consumer-'+mode)
    run(['cmake','-S',sdk/'consumer-example','-B',consumer,'-DCMAKE_PREFIX_PATH='+str(relocated),*configure],log,env)
    run(['cmake','--build',consumer,'--config','Release'],log,env)
    consumer_env=dict(env)
    if windows: consumer_env['PATH']=str(relocated/'bin')+os.pathsep+env['PATH']
    run(['ctest','--test-dir',consumer,'-C','Release','--output-on-failure'],log,consumer_env)
    results[mode]='PASS'
shared=out/'relocated-shared'
matches=list(shared.rglob('gold168.dll' if windows else 'libgold168.dylib'))
assert len(matches)==1,matches
libpath=matches[0]
if windows: handles.append(os.add_dll_directory(str(libpath.parent)))
lib=ctypes.CDLL(str(libpath))
f=lib.gold168_block; f.argtypes=[ctypes.c_uint,ctypes.c_int,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p,ctypes.c_size_t];f.restype=ctypes.c_int
rows=json.loads((root/'developer/gold168_kats.json').read_text());count=0
assert len(rows)==900,len(rows)
for r in rows:
    k,i,o=map(bytes.fromhex,(r['key'],r['input'],r['output']));profile=int(r['profile'][1:]);buf=ctypes.create_string_buffer(21)
    for dec,inp,expected in [(0,i,o),(1,o,i)]:
        assert f(profile,dec,k,len(k),inp,len(inp),buf,len(buf))==1 and buf.raw==expected,(count,profile,dec)
        count+=1
assert count==1800
# Record actual OpenSSL cmake cache and dynamic library inspection, not bundled dependencies.
for mode in ('static','shared'):
    cache=(out/('build-'+mode)/'CMakeCache.txt').read_text(errors='replace')
    dep[mode+'_cmake_openssl']=[line for line in cache.splitlines() if line.startswith(('OPENSSL_','OpenSSL_','_OPENSSL_')) and not line.startswith('//')]
if mac:
    run(['otool','-L',libpath],'dynamic-dependencies.log')
else:
    # dumpbin available from compiler environment is optional; CMake cache still records binding.
    dumpbin=shutil.which('dumpbin')
    if dumpbin:run([dumpbin,'/dependents',libpath],'dynamic-dependencies.log')
manifest={}
for mode in ('static','shared'):
    for path in sorted((out/('relocated-'+mode)).rglob('*')):
        if path.is_file(): manifest[path.relative_to(out).as_posix()]=hashlib.sha256(path.read_bytes()).hexdigest()
(out/'qualification.json').write_text(json.dumps({'status':'PASS','platform':platform.platform(),'machine':platform.machine(),'source_commit':readcmd(['git','rev-parse','HEAD']),'build_and_relocated_consumer':results,'vectors':len(rows),'comparisons':count,'openssl':dep,'sha256':manifest,'scope':'C reference only; external OpenSSL required, not bundled; not side-channel qualified'},indent=2)+'\n')
print(f'PASS: {count} C comparisons; four CTest invocations; {len(manifest)} installed files')
