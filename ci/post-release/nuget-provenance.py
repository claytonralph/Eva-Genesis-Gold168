"""Look for exact Microsoft UCRT bytes in official versioned NuGet SDK archives.
No historical SDK installer is executed, no proprietary binaries are republished.
"""
import hashlib, json, pathlib, subprocess, sys, urllib.request, zipfile
from download import ROOT, sha
out=pathlib.Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True)
prior=json.loads((ROOT/"docs/qualification/runtime-provenance/windows/native-provenance.json").read_text())
unmatched={pathlib.PurePosixPath(row["file"]).name.lower():row["sha256"] for row in prior["native_files"] if not row["exact_matches"]}
assert len(unmatched)==44 and all(n.startswith("api-ms-win-") or n=="ucrtbase.dll" for n in unmatched)
matches={name:[] for name in unmatched}; packages=[]
version="10.0.26100.1742"
for package in ("microsoft.windows.sdk.cpp.x64","microsoft.windows.sdk.cpp"):
    url=f"https://api.nuget.org/v3-flatcontainer/{package}/{version}/{package}.{version}.nupkg"
    target=out.parent/(package+"."+version+".nupkg")
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"GOLD168-qualification"}),timeout=120) as response,target.open("wb") as stream:
            while block:=response.read(1024*1024): stream.write(block)
        report={"name":package,"version":version,"url":url,"sha256":sha(target),"bytes":target.stat().st_size}
        verify=subprocess.run(["dotnet","nuget","verify","--all",str(target)],capture_output=True,text=True,timeout=180)
        report["signature_verification_exit"]=verify.returncode
        (out/(package+"-signature.log")).write_text(verify.stdout+"\n"+verify.stderr)
        with zipfile.ZipFile(target) as z:
            candidates=0
            for member in z.infolist():
                name=pathlib.PurePosixPath(member.filename).name.lower()
                if name not in unmatched or member.is_dir(): continue
                candidates+=1
                with z.open(member) as f: digest=hashlib.file_digest(f,"sha256").hexdigest()
                if digest==unmatched[name]:
                    matches[name].append({"package":package,"member":member.filename,"sha256":digest,"package_signature_verified":verify.returncode==0})
            report["candidate_members"]=candidates
        packages.append(report)
        print(package,"candidate members",candidates,flush=True)
    except Exception as exc:
        packages.append({"name":package,"version":version,"url":url,"error":str(exc)})
        print("Package evidence collection blocked:",package,type(exc).__name__,flush=True)
    finally:
        target.unlink(missing_ok=True)
    if all(any(m["package_signature_verified"] for m in paths) for paths in matches.values()): break
count=sum(any(m["package_signature_verified"] for m in paths) for paths in matches.values())
raw_count=sum(bool(paths) for paths in matches.values())
(out/"windows-ucrt-nuget-provenance.json").write_text(json.dumps({"schema":"gold168.windows-ucrt-nuget-provenance.v1","status":"EXACT_SIGNED_PACKAGE_MATCHES_ALL" if count==44 else "OPEN","total_previous_unmatched":44,"raw_byte_matches":raw_count,"signature_verified_matches":count,"packages":packages,"files":{name:{"release_sha256":unmatched[name],"exact_matches":m} for name,m in matches.items()},"scope":"Exact file comparison against official archived Microsoft SDK NuGet packages only, not installation, redistribution permission or legal certification. No package binaries retained."},indent=2)+"\n")
print("Signed official package byte matches:",count,"/44; raw matches",raw_count,flush=True)
if not any("candidate_members" in x for x in packages): raise SystemExit("No package examination completed")
