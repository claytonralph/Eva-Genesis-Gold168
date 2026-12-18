"""Query two public advisory databases for exact recorded PyPI toolchain releases.
This is coverage evidence, not a full native-library or cryptographic security audit.
"""
import datetime
import json
import pathlib
import re
import sys
import urllib.parse
import urllib.request

root, out = map(pathlib.Path, sys.argv[1:])
out.mkdir(parents=True, exist_ok=True)
platforms = {}
for platform in ("windows", "linux-x64", "macos-arm64"):
    directory = root / platform
    freeze = next(directory.glob("*-toolchain.txt"))
    provenance = json.loads(next(directory.glob("*-wheel-provenance.json")).read_text(encoding="utf-8-sig"))
    packages = {}
    for line in freeze.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("cryptography @ "):
            # The local wheel reference must identify the exact previously pinned artifact.
            if not re.search(r"cryptography-51\.0\.1-cp311-abi3-.*\.whl#sha256=[a-f0-9]{64}$", line):
                raise ValueError("Unexpected recorded wheel reference")
            name, version = "cryptography", "51.0.1"
        else:
            m = re.fullmatch(r"([A-Za-z0-9_.-]+)==([A-Za-z0-9_.+!-]+)", line)
            if not m:
                raise ValueError(f"Unrecognised freeze line: {line!r}")
            name, version = m.groups()
        name = re.sub(r"[-_.]+", "-", name).lower()
        if name in packages:
            raise ValueError("Duplicate package")
        packages[name] = version
    if packages.get("cryptography") != "51.0.1" or packages.get("pyinstaller") != "6.22.3":
        raise ValueError("Wrong runtime identity")
    platforms[platform] = packages

def request(url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers={"Accept":"application/json","Content-Type":"application/json","User-Agent":"GOLD168-release-qualification/1.0"})
    with urllib.request.urlopen(req, timeout=40) as response:
        return json.load(response)

pairs = sorted({(name, version) for packages in platforms.values() for name, version in packages.items()})
report = {"schema":"gold168.python-advisory-scan.v1","utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"scope":"Exact recorded build-toolchain versions, including runtime dependencies; not native-library or cryptographic clearance","platforms":platforms,"packages":[], "status":"INCOMPLETE"}
try:
    queries = [{"package":{"ecosystem":"PyPI","name":n},"version":v} for n,v in pairs]
    osv = request("https://api.osv.dev/v1/querybatch", {"queries":queries})["results"]
    if len(osv) != len(pairs):
        raise ValueError("Unexpected OSV result count")
    for (n,v), record in zip(pairs,osv):
        if record.get("next_page_token"):
            raise ValueError("OSV response requires pagination")
        py = request("https://pypi.org/pypi/"+urllib.parse.quote(n,safe="")+"/"+urllib.parse.quote(v,safe="")+"/json")
        if py["info"]["version"] != v or not isinstance(py["vulnerabilities"],list) or not py["urls"]:
            raise ValueError("Unexpected PyPI release metadata")
        active = [x for x in py["vulnerabilities"] if not x.get("withdrawn")]
        details = [request("https://api.osv.dev/v1/vulns/"+urllib.parse.quote(x["id"],safe="")) for x in record.get("vulns",[])]
        active_osv = [x for x in details if not x.get("withdrawn")]
        row = {"name":n,"version":v,"pypi_advisories":active,"osv_advisories":active_osv,"all_release_files_yanked":all(f.get("yanked",False) for f in py["urls"])}
        report["packages"].append(row)
    flagged = [p for p in report["packages"] if p["pypi_advisories"] or p["osv_advisories"] or p["all_release_files_yanked"]]
    report["status"] = "REVIEW_REQUIRED" if flagged else "NO_ADVISORIES_RETURNED"
    print(report["status"],len(pairs),"exact releases; flagged",[(p["name"],p["version"]) for p in flagged])
    if flagged:
        sys.exit(1)
except Exception as e:
    report["error"] = f"{type(e).__name__}: {e}"
    raise
finally:
    (out/"python-advisories.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
