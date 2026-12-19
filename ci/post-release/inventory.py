"""Verify published archive notice membership, native provenance and Ubuntu advisory coverage."""
import hashlib, json, pathlib, sys, tarfile, zipfile, urllib.request, time
from download import ROOT, download, sha
out=pathlib.Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True)
prov=ROOT/"docs/qualification/runtime-provenance"
linux_notices=json.loads((ROOT/"docs/qualification/linux-native-notices/linux-native-notices.json").read_text())
def dump(name,obj):
    (out/name).write_text(json.dumps(obj,indent=2,sort_keys=True)+"\n")
platforms={}
for platform,filename in (
    ("windows","GOLD168-1.0-Windows-x64-Portable.zip"),
    ("linux-x64","GOLD168-1.0-Linux-x64-Portable.tar.gz"),
    ("macos-arm64","GOLD168-1.0-macOS-arm64-Portable.tar.gz"),
):
    archive=download(filename,out.parent/"release-downloads")
    prior=json.loads((prov/platform/"native-provenance.json").read_text())
    with (zipfile.ZipFile(archive) if archive.suffix==".zip" else tarfile.open(archive)) as z:
        def data(name):
            if isinstance(z,zipfile.ZipFile): return z.read(name)
            with z.extractfile(name) as f: return f.read()
        def verify(name,digest):
            assert hashlib.sha256(data(name)).hexdigest()==digest, name
        notice_root="GOLD168/licensing/runtime-notices/"
        inv_data=data(notice_root+"inventory.json")
        assert hashlib.sha256(inv_data).hexdigest()==prior["bundled_notice_inventory_sha256"]
        inv=json.loads(inv_data)
        assert inv["files"] == prior["bundled_notice_files"]
        for name,digest in inv["files"].items(): verify(notice_root+name,digest)
        verify("GOLD168/licensing/openssl-4.1.1/LICENSE.txt",
               sha(ROOT/"desktop/licensing/openssl-4.1.1/LICENSE.txt"))
        native={}
        for row in prior["native_files"]:
            verify(row["file"],row["sha256"])
            native[row["file"]]={"sha256":row["sha256"],"prior_exact_source_matches":row.get("exact_matches",[]),"prior_section_content_matches":row.get("all_file_backed_section_matches",[])}
        supplemental=[]
        if platform=="linux-x64":
            for row in linux_notices["files"]:
                if row["status"]!="EXACT_HOST_FILE_AND_NOTICE": continue
                path="GOLD168/"+row["file"]
                verify(path,row["sha256"])
                notice=ROOT/"docs/qualification/linux-native-notices"/row["notice"]
                assert sha(notice)==row["notice_sha256"], row["notice"]
                supplemental.append({k:row[k] for k in ("file","package","version","source_package","source_version","notice","notice_sha256")})
                native[path]={"sha256":row["sha256"],"ubuntu_package":row["package"],"ubuntu_version":row["version"],"notice_evidence":row["notice"]}
        platforms[platform]={
          "asset":filename,"archive_sha256":sha(archive),"notice_count":len(inv["files"]),
          "notice_inventory_sha256":hashlib.sha256(inv_data).hexdigest(),
          "runtime":{k:inv[k] for k in ("python","stdlib_openssl","cryptography_openssl","tk")},
          "recorded_python_distributions":inv["distributions"],
          "bundled_notice_hashes":inv["files"],"known_missing_in_bundle":inv["missing"],
          "native_files_verified":len(native),"native_files":native,
          "supplemental_linux_notices":supplemental,
          "scope":"Actual archived hashes; historical source matches and supplemental notices cross-checked. Not legal approval, complete component identification or a change to the original archive."
        }
        print("PASS",platform,len(inv["files"]),"notice hashes,",len(native),"scoped native file hashes",flush=True)
dump("release-component-inventory.json",{"schema":"gold168.release-component-inventory.v1","status":"PASS","platforms":platforms})
# Exact source-package versions from the verified Ubuntu provenance, not generic upstream version guesses.
packages=sorted({(x["source_package"],x["source_version"]) for x in linux_notices["files"] if x["status"]=="EXACT_HOST_FILE_AND_NOTICE"})
queries=[{"package":{"ecosystem":"Ubuntu:24.04:LTS","name":name},"version":version} for name,version in packages]
def osv(path, body):
    for attempt in range(3):
        try:
            req=urllib.request.Request("https://api.osv.dev/v1/"+path,data=json.dumps(body).encode(),headers={"Content-Type":"application/json","User-Agent":"GOLD168-qualification"})
            with urllib.request.urlopen(req,timeout=60) as response: return json.load(response)
        except Exception:
            if attempt==2: raise
            time.sleep(4)
response=osv("querybatch",{"queries":queries})
assert len(response["results"])==len(queries)
results=[]
for q,r in zip(queries,response["results"]):
    findings=list(r.get("vulns",[]))
    while r.get("next_page_token"):
        r=osv("query",{**q,"page_token":r["next_page_token"]})
        findings.extend(r.get("vulns",[]))
    results.append({"name":q["package"]["name"],"version":q["version"],"advisory_ids":sorted({v["id"] for v in findings})})
count=sum(bool(row["advisory_ids"]) for row in results)
dump("ubuntu-native-advisories.json",{"schema":"gold168.ubuntu-native-osv.v1","status":"FINDINGS_REQUIRE_TRIAGE" if count else "NO_MATCHES_RETURNED","queried_versions":len(results),"versions_with_findings":count,"packages":results,"scope":"OSV database exact Ubuntu 24.04 LTS source package/version queries; no comprehensive native/OS advisory or reachability clearance."})
print("Ubuntu exact source package versions:",len(results),"with returned advisories:",count,flush=True)
