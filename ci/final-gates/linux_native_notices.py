"""Compare bundled native library bytes with host package files and retain vendor notices.
Unmatched bytes are unresolved, not attributed to a guessed package.
"""
import hashlib, json, os, pathlib, re, shutil, subprocess, sys
bundle,out=map(pathlib.Path,sys.argv[1:]); out.mkdir(parents=True, exist_ok=True)
def digest(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def cmd(*a):
    p=subprocess.run(a,text=True,capture_output=True)
    return p.stdout.strip() if p.returncode==0 else ""
libmap={}
for line in cmd("ldconfig","-p").splitlines():
    m=re.search(r"\s(\S+)\s+\(.+\)\s+=>\s+(\S+)$",line)
    if m: libmap.setdefault(m[1],[]).append(pathlib.Path(m[2]))
rows=[]
for p in sorted((bundle/"_internal").iterdir()):
    if not p.is_file() or p.is_symlink() or not re.search(r"\.so(?:\.|$)",p.name):
        continue
    h=digest(p); row={"file":p.relative_to(bundle).as_posix(),"sha256":h,"status":"UNMATCHED"}
    for host in libmap.get(p.name,[]):
        if not host.is_file() or digest(host)!=h: continue
        real=host.resolve()
        for query in dict.fromkeys([str(host),str(real),str(real).removeprefix("/usr")]):
            matches=cmd("dpkg-query","-S",query)
            if not matches: continue
            pkg=matches.splitlines()[0].split(": ",1)[0]
            if not re.fullmatch(r"[a-zA-Z0-9.+-]+(?::[a-zA-Z0-9-]+)?",pkg): continue
            info=cmd("dpkg-query","-W","-f=${binary:Package}\t${Version}\t${source:Package}\t${source:Version}",pkg)
            if not info: continue
            values=info.split("\t")
            if len(values)!=4: continue
            copyright=pathlib.Path("/usr/share/doc")/pkg.split(":")[0]/"copyright"
            if not copyright.is_file(): continue
            dest=out/(pkg.replace(":","_")+".copyright.txt"); shutil.copyfile(copyright,dest)
            row.update(status="EXACT_HOST_FILE_AND_NOTICE",package=values[0],version=values[1],source_package=values[2],source_version=values[3],notice=dest.name,notice_sha256=digest(dest))
            break
        if row["status"]=="EXACT_HOST_FILE_AND_NOTICE": break
    rows.append(row)
report={"schema":"gold168.linux-native-notice-matching.v1","scope":"Only byte-identical current host library files and their packaged notices; other components and redistribution review remain open","files":rows,"matched":sum(r["status"]=="EXACT_HOST_FILE_AND_NOTICE" for r in rows),"unmatched":sum(r["status"]=="UNMATCHED" for r in rows)}
(out/"linux-native-notices.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
print("Exact host match",report["matched"],"unmatched",report["unmatched"])
