"""Review exact frozen runtime bytes; never execute candidate binaries or untrusted wheels."""
import hashlib, json, os, pathlib, re, ssl, struct, subprocess, sys, sysconfig, tarfile, zipfile
from collections import defaultdict

platform, archive, wheels, out = sys.argv[1:]
archive,wheels,out=map(pathlib.Path,(archive,wheels,out))
out.mkdir(parents=True,exist_ok=True)
hash_bytes=lambda b:hashlib.sha256(b).hexdigest()
def sha(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
assert sys.version_info[:3]==(3,14,11)
expect={"windows":"1d357ae29c6150be826f5f2cda99828c386e2fd04ae66534c237cee26140d1b3","linux-x64":"6f8198d363193bcc2adf4c42e0954f75e44e7597fb45b787bfa009cc2068e398","macos-arm64":"5d52f3c47dae28101ecf83137392c779997eece0dabf6deb0a34fbf53ba4edca"}
assert sha(archive)==expect[platform], "wrong candidate archive"
if platform=="windows":
    z=zipfile.ZipFile(archive)
    names=[x.filename for x in z.infolist() if not x.is_dir()]
    read=z.read
else:
    z=tarfile.open(archive,"r:gz")
    members={x.name:x for x in z if x.isfile()}
    names=list(members)
    def read(n): return z.extractfile(members[n]).read()
assert len(names)==len(set(names))
inventory_name=next(n for n in names if n.endswith("/licensing/runtime-notices/inventory.json"))
inventory=json.loads(read(inventory_name))
for name,h in inventory["files"].items():
    assert hash_bytes(read(inventory_name.rsplit("/",1)[0]+"/"+name))==h
native=re.compile(r"\.(?:dll|pyd|dylib|so(?:\.\d+)*|exe)$",re.I)
def native_path(n):
    basename=n.rsplit("/",1)[-1]
    return "/_internal/" in n and (native.search(basename) or basename in {"Python","Tcl","Tk"})
candidates={n:hash_bytes(read(n)) for n in names if native_path(n)}
targets=defaultdict(list)
for n,h in candidates.items():
    targets[n.rsplit("/",1)[-1].lower()].append(n)

def arm64_sections(data):
    """Compare file-backed Mach-O section contents, deliberately ignoring code signatures,
    rewritten load commands, fat wrappers, and linkedit metadata. Not whole-file identity."""
    if data[:4] in (b"\xca\xfe\xba\xbe",b"\xca\xfe\xba\xbf"):
        fat64=data[:4]==b"\xca\xfe\xba\xbf"
        count=struct.unpack_from(">I",data,4)[0]
        if not 0<count<=64: return None
        stride=32 if fat64 else 20
        for i in range(count):
            v=struct.unpack_from(">IIQQII" if fat64 else ">IIIII",data,8+i*stride)
            if v[0]==0x0100000c:
                offset,size=v[2:4]
                if offset+size>len(data): return None
                data=data[offset:offset+size];break
        else: return None
    if data[:4]!=b"\xcf\xfa\xed\xfe": return None
    _,cpu,_,_,ncmds,cmdbytes,_,_=struct.unpack_from("<8I",data)
    if cpu!=0x0100000c or ncmds>4096 or 32+cmdbytes>len(data): return None
    pos=32; sections={}
    for _ in range(ncmds):
        cmd,size=struct.unpack_from("<II",data,pos)
        if size<8 or pos+size>32+cmdbytes: return None
        if cmd==0x19:
            if size<72: return None
            nsects=struct.unpack_from("<I",data,pos+64)[0]
            if 72+80*nsects>size: return None
            for j in range(nsects):
                sec,seg,addr,n,off,align,reloff,nreloc,flags,r1,r2,r3=struct.unpack_from("<16s16sQQ8I",data,pos+72+j*80)
                name=seg.split(b"\0")[0].decode("ascii")+","+sec.split(b"\0")[0].decode("ascii")
                kind=flags&0xff
                if kind in (1,0xc,0x12): continue
                if off+n>len(data) or name in sections: return None
                sections[name]={"size":n,"sha256":hash_bytes(data[off:off+n])}
        pos+=size
    return sections if "__TEXT,__text" in sections and sections["__TEXT,__text"]["size"] else None

sources=defaultdict(list)
def add(p,kind):
    try:
        k=p.name.lower()
        if k in targets and p.is_file():
            h=sha(p)
            if not any(x["sha256"]==h and x["source"]==kind for x in sources[k]):
                entry={"sha256":h,"source":kind,"name":p.name}
                if platform=="macos-arm64": entry["sections"]=arm64_sections(p.read_bytes())
                sources[k].append(entry)
    except (OSError,PermissionError): pass
base=pathlib.Path(sys.base_prefix)
roots={base}
for v in ("LIBDIR","LIBPL"):
    p=sysconfig.get_config_var(v)
    if p and pathlib.Path(p).is_dir(): roots.add(pathlib.Path(p))
# Framework directories are conventional CPython/Tcl/Tk paths, not arbitrary host scans.
if platform=="macos-arm64":
    for n in ("Python.framework","Tcl.framework","Tk.framework"):
        p=pathlib.Path("/Library/Frameworks")/n
        if p.exists(): roots.add(p)
for root in roots:
    for current,dirs,files in os.walk(root,followlinks=False):
        dirs[:]=[x for x in dirs if x not in {".git","__pycache__","test","tests","site-packages"}]
        for f in files:
            if f.lower() in targets: add(pathlib.Path(current)/f,"CPYTHON_TOOLCHAIN")
if platform=="windows":
    system=pathlib.Path(os.environ["SystemRoot"])/"System32"
    for k in targets: add(system/k,"WINDOWS_SYSTEM32")
    pf=pathlib.Path(os.environ.get("ProgramFiles(x86)",r"C:\Program Files (x86)"))
    ucrt=pf/"Windows Kits"/"10"/"Redist"
    for p in ucrt.rglob("*.dll"):
        if p.name.lower() in targets and any(x.lower()=="x64" for x in p.parts): add(p,"WINDOWS_SDK_X64_REDIST")
    for root in (pf/"Microsoft Visual Studio",pathlib.Path(os.environ["ProgramFiles"])/"Microsoft Visual Studio"):
        if not root.exists(): continue
        for redist in root.glob("*/*/VC/Redist/MSVC"):
            for p in redist.rglob("*.dll"):
                if p.name.lower() in targets and any(x.lower()=="x64" for x in p.parts): add(p,"VISUAL_STUDIO_X64_REDIST")
# Exact downloaded wheel bytes are pinned by official PyPI version metadata; no installs.
wheel_receipts=[]
for p in sorted(wheels.glob("*.whl")):
    from urllib.request import urlopen,Request
    package,version=p.name.split("-")[:2]
    assert (package,version) in {("cffi","2.1.1"),("cryptography","51.0.1")}
    with urlopen(Request(f"https://pypi.org/pypi/{package}/{version}/json",headers={"User-Agent":"GOLD168-runtime-qualification"}),timeout=40) as f: meta=json.load(f)
    match=[x for x in meta["urls"] if x["filename"]==p.name]
    assert len(match)==1 and sha(p)==match[0]["digests"]["sha256"]
    wh=zipfile.ZipFile(p)
    notice_hashes={}
    for n in wh.namelist():
        f=n.rsplit("/",1)[-1]
        if f.lower() in targets and native.search(f):
            wb=wh.read(n)
            item={"sha256":hash_bytes(wb),"source":package.upper()+"_PYPI_WHEEL","name":f}
            if platform=="macos-arm64": item["sections"]=arm64_sections(wb)
            sources[f.lower()].append(item)
        if ".dist-info/" in n and ("/licenses/" in n or f.lower().startswith(("license","copying","notice"))):
            if not n.endswith("/"): notice_hashes[n]=hash_bytes(wh.read(n))
    wheel_receipts.append({"name":p.name,"sha256":sha(p),"notice_hashes":notice_hashes})
assert len(wheel_receipts)==2
rows=[]
for n,h in sorted(candidates.items()):
    base_name=n.rsplit("/",1)[-1]
    possible=sources[base_name.lower()]
    exact=[s for s in possible if s["sha256"]==h]
    b=read(n)
    versions=sorted({x.decode("ascii") for x in re.findall(rb"(?:OpenSSL [0-9]+\.[0-9]+\.[0-9]+|(?:Tcl|Tk) [0-9]+\.[0-9]+\.[0-9]+|9\.0\.5)",b)})
    row={"file":n,"sha256":h,"exact_matches":exact,"same_basename_sources":possible,"embedded_version_markers":versions}
    if platform=="macos-arm64":
        sections=arm64_sections(b)
        row["section_count"]=len(sections or {})
        row["section_content_sha256"]=hash_bytes(json.dumps(sections,sort_keys=True).encode()) if sections else None
        row["all_file_backed_section_matches"]=[{k:v for k,v in x.items() if k!="sections"} for x in possible if sections and x.get("sections")==sections]
        # Preserve only comparable aggregate identities rather than duplicating section maps.
        row["same_basename_sources"]=[{k:v for k,v in x.items() if k!="sections"} for x in possible]
    # Signature inspection is read-only and does not imply entitlement to redistribute.
    if platform=="windows" and base_name.lower().endswith(".dll"):
        tmp=out/"signature-input"; tmp.mkdir(exist_ok=True); f=tmp/base_name; f.write_bytes(b)
        try:
            cmd="$p=Get-Item -LiteralPath $env:NOTICE_FILE; $s=Get-AuthenticodeSignature -LiteralPath $p.FullName; [pscustomobject]@{status=[string]$s.Status; signer=if($s.SignerCertificate){$s.SignerCertificate.Subject}else{''}; company=$p.VersionInfo.CompanyName; version=$p.VersionInfo.FileVersion}|ConvertTo-Json -Compress"
            env=os.environ.copy();env["NOTICE_FILE"]=str(f.resolve())
            a=subprocess.run(["pwsh","-NoProfile","-Command",cmd],env=env,capture_output=True,text=True,timeout=30)
            if a.returncode==0: row["authenticode"]=json.loads(a.stdout)
            else: row["signature_inspection_error"]=True
        finally: f.unlink()
    rows.append(row)
out.joinpath("native-provenance.json").write_text(json.dumps({"schema":"gold168.runtime-provenance.v1","platform":platform,"scope":"Exact byte identity against pinned host Python, pinned PyPI wheel and Windows system components; matching names/version markers alone do not establish byte identity or licence clearance","portable_sha256":expect[platform],"python":sys.version,"host_openssl":ssl.OPENSSL_VERSION,"native_files":rows,"matched":sum(bool(x["exact_matches"]) for x in rows),"unmatched":sum(not x["exact_matches"] for x in rows),"section_content_matches":sum(bool(x.get("all_file_backed_section_matches")) for x in rows),"bundled_notice_inventory_sha256":hash_bytes(read(inventory_name)),"bundled_notice_files":inventory["files"],"wheels":wheel_receipts},indent=2,sort_keys=True)+"\n")
print(platform,"native inventory",len(rows),"exact matches",sum(bool(x["exact_matches"]) for x in rows))
