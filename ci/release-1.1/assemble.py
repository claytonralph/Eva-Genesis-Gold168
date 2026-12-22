import hashlib, io, json, pathlib, sys, tarfile, zipfile, subprocess, re
from collections import Counter
ROOT=pathlib.Path(sys.argv[1])
OUT=pathlib.Path(sys.argv[2])
REPO=pathlib.Path(sys.argv[3])
CONFIG=pathlib.Path(sys.argv[4])
SOURCE='256da58ac4787cbf57f156552356334fc4ac9eac'
RUN=51002946560
def sha(data): return hashlib.sha256(data).hexdigest()
def digest(path):
    with open(path,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def check(condition,label):
    if not condition: raise RuntimeError(label)
def safe(names):
    check(len(names)==len(set(names)), 'duplicate archive paths')
    for n in names:
        p=pathlib.PurePosixPath(n)
        check(not p.is_absolute() and '..' not in p.parts and '\\' not in n, 'unsafe archive path '+n)
def read(z,n): return json.loads(z.read(n).decode('utf-8-sig'))
def open_art(name): return zipfile.ZipFile(ROOT/(name+'.zip'))
def save(name, data):
    p=OUT/name
    check(not p.exists(), 'duplicate release filename '+name)
    p.write_bytes(data)
    return p
check(subprocess.check_output(['git','-C',str(REPO),'rev-parse','HEAD'],text=True).strip()==SOURCE,'source commit mismatch')
OUT.mkdir(parents=True,exist_ok=False)
metadata=json.loads(CONFIG.read_text())
check(len(metadata)==12,'expected twelve artifacts')
check({p.stem for p in ROOT.glob('*.zip')}=={a['name'] for a in metadata},'artifact set mismatch')
for a in metadata:
    p=ROOT/(a['name']+'.zip')
    check(not a['expired'] and p.stat().st_size==a['size_in_bytes'] and 'sha256:'+digest(p)==a['digest'],'artifact digest '+p.name)
    with zipfile.ZipFile(p) as z:
        safe(z.namelist()); check(z.testzip() is None,'bad artifact CRC '+p.name)
def qualification(q):
    check(q['status']=='PASS' and len(q['checks'])==25 and all(x['pass'] is True for x in q['checks']),'qualification checks')
    f=q['fixture_results']; check(f['passed']==900 and f['failed']==0 and f['completed']==900,'fixture totals')
    check(Counter(x['profile'] for x in f['results'])=={'G12':300,'G20':300,'G24':300} and len({x['id'] for x in f['results']})==900 and all(x['passed'] and x['expansion'] and x['forward'] and x['inverse'] for x in f['results']),'fixture rows')
results={}
with open_art('windows-1.1-evidence') as e,open_art('windows-1.1-binaries') as z,open_art('windows-1.1-installed-acceptance') as i:
    prefix='g168-windows/'
    qualification(read(e,prefix+'packaged-qualification.json')); qualification(read(i,'installed-qualification.json'))
    summ=read(i,'summary.json'); check(summ['status']=='PASS' and all(v=='PASS' for v in summ['stages'].values()),'Windows installed acceptance')
    data=z.read('installer/GOLD168-1.1-Prototype-Setup.exe')
    check(sha(data)==summ['installer_sha256'] and data[:2]==b'MZ','Windows setup digest')
    save('GOLD168-1.1-Prototype-Setup.exe',data)
    data=z.read('GOLD168-1.1-Windows-Portable.zip')
    manifest={n:h for h,n in (line.split('  ',1) for line in e.read(prefix+'PORTABLE-SHA256SUMS.txt').decode('utf-8-sig').splitlines() if line)}
    with zipfile.ZipFile(io.BytesIO(data)) as p:
        safe(p.namelist()); check(p.testzip() is None,'Windows portable CRC')
        files={n.removeprefix('GOLD168/'):n for n in p.namelist() if not n.endswith('/')}
        check(files.keys()==manifest.keys() and len(files)==184,'Windows portable membership')
        for n,h in manifest.items(): check(sha(p.read(files[n]))==h,'Windows portable hash '+n)
    save('GOLD168-1.1-Windows-Portable.zip',data); results['windows']={'status':'PASS','portable_files':len(manifest),'installed':summ}
for platform,artifact,tag,installer in [('linux','linux-x64','Linux-x64','GOLD168-1.1-Linux-amd64.deb'),('macos','macos-arm64','macOS-arm64','GOLD168-1.1-macOS-arm64.dmg')]:
    with open_art(artifact+'-1.1-evidence') as e,open_art(artifact+'-1.1-binaries') as z,open_art(platform+'-1.1-installed-acceptance') as i:
        prefix='g168-'+platform+'/'
        for n in ['packaged-qualification.json','relocated-qualification.json','installer-payload-qualification.json']: qualification(read(e,prefix+n))
        qualification(read(i,'installed-qualification.json')); summ=read(i,'summary.json'); check(summ['status']=='PASS',platform+' installed acceptance')
        data=z.read('installer/'+installer); rec=read(e,prefix+'installer-payload-receipt.json')
        check(rec['status']=='PASS' and rec['package']==installer and sha(data)==rec['sha256'],platform+' installer digest')
        save(installer,data)
        data=z.read('GOLD168-1.1-Portable.tar.gz'); rec=read(e,prefix+'posix-bundle-receipt.json'); manifest=read(e,prefix+'POSIX-PORTABLE-MANIFEST.json')['entries']
        check(rec['status']=='PASS' and sha(data)==rec['archive_sha256'],platform+' archive digest')
        with tarfile.open(fileobj=io.BytesIO(data)) as t:
            members=t.getmembers(); safe([m.name for m in members]); check(all(m.name.startswith('GOLD168/') for m in members),'unexpected archive root')
            actual={m.name.removeprefix('GOLD168/'):m for m in members}
            check(actual.keys()==manifest.keys() and len(actual)==rec['entries'],platform+' archive membership')
            for n,m in actual.items():
                expected=manifest[n]
                if m.isfile():
                    check(expected['type']=='file' and expected['size']==m.size and sha(t.extractfile(m).read())==expected['sha256'],platform+' file '+n)
                elif m.isdir(): check(expected['type']=='dir',platform+' directory '+n)
                elif m.issym(): check(expected['type']=='symlink' and m.linkname==expected['target'],platform+' symlink '+n)
                else: raise RuntimeError('unexpected member type '+n)
                if not m.issym(): check(m.mode & 0o777==expected['mode'],platform+' mode '+n)
        save('GOLD168-1.1-'+tag+'-Portable.tar.gz',data); results[platform]={'status':'PASS','portable_entries':rec['entries'],'portable_files':rec['files'],'symlinks':rec['symlinks'],'installed':summ}
with open_art('sdk-1.1-candidate-distribution') as z:
    expected={pathlib.PurePosixPath(n).name:h for h,n in (x.split(None,1) for x in z.read('g168-sdk/SDK-SHA256SUMS.txt').decode().splitlines())}
    check(len(expected)==4,'SDK digest list')
    for member in z.namelist():
        basename=pathlib.PurePosixPath(member).name
        if basename in expected:
            data=z.read(member); check(sha(data)==expected.pop(basename),'SDK hash '+basename)
            save('GOLD168-1.1-SDK-Linux-x64.tar.gz' if basename=='g168-sdk-distribution.tar.gz' else basename,data)
    check(not expected,'SDK members missing')
    results['sdk']={'status':'PASS','verified_packages':4}
with open_art('linux-1.1-filesystem-evidence') as z:
    for n in ['exfat.log','vfat.log']:
        log=z.read(n).decode(); check('PASS: filesystem does not support hard links' in log and 'PASS: v2 encryption and decryption on actual mounted filesystem' in log and 'PASS: race no-clobber, temporary-file cleanup' in log,'filesystem '+n)
with open_art('linux-1.1-physical-32gib-evidence') as z:
    cap=read(z,'capacity-32gib.json'); check(cap['status']=='PASS' and cap['frozen_unchanged'] and len(cap['runs'])==1,'capacity'); c=cap['runs'][0]; check(c['status']=='PASS' and c['input_bytes']==c['restored_bytes']==32*1024**3 and c['input_sha256']==c['restored_sha256']==c['source_sha256_after'],'capacity hashes'); results['capacity']=c
results['filesystems']={'status':'PASS','scope':'actual mounted Linux FAT32/exFAT loopback images; not USB hardware'}
source=OUT/'GOLD168-1.1-Prototype-source.tar.gz'
with source.open('wb') as f:
    p=subprocess.Popen(['git','-C',str(REPO),'archive','--format=tar','--prefix=GOLD168-1.1.0/',SOURCE],stdout=subprocess.PIPE)
    subprocess.run(['gzip','-n'],stdin=p.stdout,stdout=f,check=True); p.stdout.close(); check(p.wait()==0,'git archive')
receipt={'schema':'gold168.release-verification.v1','source_commit':SOURCE,'source_tree':subprocess.check_output(['git','-C',str(REPO),'rev-parse','HEAD^{tree}'],text=True).strip(),'qualified_run':RUN,'status':'PASS','artifact_records':metadata,'checks':results,'scope':'artifact integrity and functional qualification; not security certification'}
save('RELEASE-VERIFICATION.json',(json.dumps(receipt,indent=2)+'\n').encode())
with zipfile.ZipFile(OUT/'GOLD168-1.1-Documentation-and-Qualification.zip','w',zipfile.ZIP_STORED) as z:
    def add(path, name):
        info=zipfile.ZipInfo(name,(2026,12,22,0,0,0))
        info.external_attr=0o100644 << 16
        z.writestr(info,path.read_bytes())
    for a in metadata:
        if 'binaries' not in a['name']: add(ROOT/(a['name']+'.zip'),'runner-artifacts/'+a['name']+'.zip')
    for n in ['LICENSE','SECURITY.md','desktop/FILE_FORMAT.md','desktop/CHANGELOG.md','RELEASE-CANDIDATE-QUALIFICATION.md']:
        add(REPO/n,n)
    add(OUT/'RELEASE-VERIFICATION.json','RELEASE-VERIFICATION.json')
notes=CONFIG.with_name('RELEASE-NOTES.md')
save('RELEASE-NOTES.md',notes.read_bytes())
save('SHA256SUMS.txt',''.join(f'{digest(p)}  {p.name}\n' for p in sorted(OUT.iterdir())).encode())
print(json.dumps({'status':'PASS','assets':len(list(OUT.iterdir())),'bytes':sum(p.stat().st_size for p in OUT.iterdir()),'checks':results},indent=2))
