"""Map returned Ubuntu source advisories to actual shipped binaries and fixed versions."""
import json, pathlib, sys, urllib.request, subprocess, re, time
from download import ROOT
out=pathlib.Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
scan=json.loads((ROOT/"docs/qualification/post-release-assurance/ubuntu-native-advisories.json").read_text())
notice=json.loads((ROOT/"docs/qualification/linux-native-notices/linux-native-notices.json").read_text())
def get(id):
    for attempt in range(3):
        try:
            with urllib.request.urlopen("https://api.osv.dev/v1/vulns/"+id,timeout=60) as r:return json.load(r)
        except Exception:
            if attempt==2:raise
            time.sleep(3)
def cmd(*args):
    return subprocess.check_output(args,text=True)
def version_ge(a,b):
    return subprocess.run(["dpkg","--compare-versions",a,"ge",b]).returncode==0
results=[]
for row in scan["packages"]:
    if not row["advisory_ids"]:continue
    name,version=row["name"],row["version"]
    bundled=sorted({x["package"].split(":")[0] for x in notice["files"] if x.get("source_package")==name and x.get("source_version")==version})
    findings=[]
    for id in row["advisory_ids"]:
        d=get(id)
        affected=[a for a in d.get("affected",[]) if a.get("package",{}).get("ecosystem")=="Ubuntu:24.04:LTS" and a["package"]["name"]==name]
        assert affected,(name,id)
        fixed=sorted({e["fixed"] for a in affected for r in a.get("ranges",[]) for e in r.get("events",[]) if "fixed" in e})
        binary_records=[b for a in affected for b in a.get("ecosystem_specific",{}).get("binaries",[])]
        binary_names={b["binary_name"] for b in binary_records}
        findings.append({"id":id,"aliases":d.get("aliases",[]),"summary":d.get("summary"),"details":d.get("details"),"severity":d.get("severity",[]),"fixed_source_versions":fixed,"affected_shipped_binary_package_names":sorted(binary_names&set(bundled)),"binary_names_listed":sorted(binary_names),"withdrawn":d.get("withdrawn"),"references":d.get("references",[])})
    candidates=[]
    for binary in bundled:
        policy=cmd("apt-cache","policy",binary)
        m=re.search(r"Candidate:\s*(\S+)",policy)
        candidate=m.group(1) if m else None
        highest_fixed=[v for f in findings if binary in f["affected_shipped_binary_package_names"] for v in f["fixed_source_versions"]]
        candidates.append({"binary":binary,"candidate_binary_version":candidate,"candidate_at_least_reported_fixed_source_versions":bool(candidate and candidate!="(none)" and highest_fixed and all(version_ge(candidate,v) for v in highest_fixed)),"fixed_versions_to_review":sorted(set(highest_fixed))})
    results.append({"source_package":name,"published_source_version":version,"shipped_binary_packages":bundled,"findings":findings,"current_apt_candidates":candidates})
    print(name,version,"bundled",bundled,"candidate versions",[(c["binary"],c["candidate_binary_version"]) for c in candidates],flush=True)
(out/"ubuntu-native-advisory-triage.json").write_text(json.dumps({"schema":"gold168.ubuntu-native-advisory-triage.v1","scope":"Ubuntu OSV source and binary metadata and current runner apt candidate versions; patch availability evidence only. Binary-list overlap is not confirmed runtime reachability. Candidate comparison does not certify vulnerability remediation; published assets unchanged.","status":"OPEN_REMEDIATION_REVIEW","packages":results},indent=2)+"\n")
