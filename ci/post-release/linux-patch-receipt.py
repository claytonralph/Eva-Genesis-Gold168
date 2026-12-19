import json,pathlib,subprocess,sys,urllib.request,time
from download import ROOT,sha
out=pathlib.Path(sys.argv[1]); bundle=out/"dist/GOLD168"
data=json.loads((ROOT/"docs/qualification/linux-native-notices/linux-native-notices.json").read_text())
expected={"libexpat1":"2.6.1-2ubuntu0.9","libgcc-s1":"14.2.0-4ubuntu2~24.04.2","libzstd1":"1.5.5+dfsg2-2ubuntu0.1","libssl3t64":"3.0.13-0ubuntu3.18"}
def cmd(*args):return subprocess.check_output(args,text=True)
rows=[]; queries=[]
for binary,version in expected.items():
    installed,source,source_version=cmd("dpkg-query","-W","-f=$"+"{Version}\t$"+"{source:Package}\t$"+"{source:Version}",binary).strip().split("\t")
    assert installed==version,(binary,installed,version)
    files=[pathlib.Path(x) for x in cmd("dpkg-query","-L",binary).splitlines() if x.startswith("/")]
    matches=[]
    for old in data["files"]:
        if old.get("package","").split(":")[0]!=binary:continue
        target=bundle/old["file"]
        assert target.is_file(),target
        digest=sha(target)
        sources=sorted({str(p) for p in files if p.is_file() and (p.name==target.name or p.name.startswith(target.name+".")) and sha(p)==digest})
        assert sources, (binary,old["file"],digest)
        matches.append({"file":old["file"],"old_sha256":old["sha256"],"candidate_sha256":digest,"matches_package_paths":sources,"changed":digest!=old["sha256"]})
    assert matches,binary
    rows.append({"binary":binary,"binary_version":installed,"source_package":source,"source_version":source_version,"exact_candidate_file_matches":matches})
    queries.append({"package":{"ecosystem":"Ubuntu:24.04:LTS","name":source},"version":source_version})
req=urllib.request.Request("https://api.osv.dev/v1/querybatch",data=json.dumps({"queries":queries}).encode(),headers={"Content-Type":"application/json","User-Agent":"GOLD168-patch-candidate"})
for attempt in range(3):
    try:
        with urllib.request.urlopen(req,timeout=60) as r: advisory=json.load(r)
        break
    except Exception:
        if attempt==2:raise
        time.sleep(3)
assert len(advisory["results"])==len(rows)
for row, result in zip(rows,advisory["results"]):
    assert not result.get("next_page_token"), "Incomplete OSV results"
    row["remaining_osv_matches"]=sorted(v["id"] for v in result.get("vulns",[]))
    print(row["binary"],row["binary_version"],len(row["exact_candidate_file_matches"]),"exact patched file matches; remaining OSV ids:",row["remaining_osv_matches"],flush=True)
files=[out/"GOLD168-1.0-Portable.tar.gz",*sorted((out/"installer").glob("*.deb"))]
assert len(files)==2
(out/"linux-runtime-patch-candidate.json").write_text(json.dumps({"schema":"gold168.linux-runtime-patch-candidate.v1","status":"PATCHED_PACKAGE_BYTES_VERIFIED","scope":"Unpublished candidate using four exact newer Ubuntu binary versions; no production clearance, no replacement of the v1.0.0 tagged release, remaining OSV entries require review.","packages":rows,"candidate_assets":{p.name:sha(p) for p in files}},indent=2)+"\n")
