"""Localise elaboration failure by compiling verbatim completed declaration prefixes.
No proof statements/tactics are replaced. A successful prefix is not a full proof build.
"""
import json, pathlib, subprocess, sys
src, out = map(pathlib.Path, sys.argv[1:])
lines = src.read_text(encoding="utf-8").splitlines(keepends=True)
# Last line of each complete source declaration; verify names and exact line layout.
ends = [(30,"allBelow_spec"),(41,"anyBelow_spec"),(50,"pmod"),(55,"no_small_factor"),(72,"gpow"),(77,"mul_closed_chk"),(80,"mul_comm_chk"),(85,"mul_comm'"),(87,"mul_one_chk"),(91,"no_zero_divisors_chk"),(97,"no_zero_divisors"),(100,"inverse_exists_chk"),(104,"order_127_chk"),(108,"frobenius_chk"),(113,"mul_assoc_chk"),(118,"mul_distrib_chk")]
def test(i):
    n, name = ends[i]
    p = out / f"prefix-{n}.lean"
    p.write_text("".join(lines[:n])+"\nend Gold168\n",encoding="utf-8")
    with (out/f"prefix-{n}.log").open("w") as log:
        try:
            ret=subprocess.run([lean,"-s=131072",str(p.name)],cwd=out,stdout=log,stderr=subprocess.STDOUT,timeout=90).returncode
        except subprocess.TimeoutExpired:
            ret=124
    results.append({"line":n,"declaration":name,"exit_code":ret})
    print(results[-1],flush=True)
    return ret == 0
lean = subprocess.check_output(["elan","which","lean"],text=True).strip()
results=[]
# Binary search for first failing cumulative prefix; earlier prefixes must succeed.
lo,hi=0,len(ends)-1
while lo<hi:
    mid=(lo+hi)//2
    if test(mid): lo=mid+1
    else: hi=mid
test(lo)
if lo>0: test(lo-1)
(out/"prefix-diagnostic.json").write_text(json.dumps(results,indent=2)+"\n")
