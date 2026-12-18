"""Generate and independently check an axiom report for every named theorem."""
import json,pathlib,re,sys
root=pathlib.Path(sys.argv[2])
names=[]
for f in sorted((root/"Gold168").glob("*.lean")):
    for n in re.findall(r"^theorem\s+([A-Za-z0-9_']+)",f.read_text(),re.M):
        names.append("Gold168."+n)
assert len(names)==len(set(names))==61
if sys.argv[1]=="generate":
    (root/"AllAxioms.lean").write_text("import Gold168\n"+"".join(f"#print axioms {n}\n" for n in names))
else:
    log=pathlib.Path(sys.argv[3]).read_text()
    found={}
    for m in re.finditer(r"^'([^\n]+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)\s*$",log,re.M):
        name=m.group(1)
        assert name not in found
        found[name]=[x.strip() for x in (m.group(2) or "").split(",") if x.strip()]
    assert set(found)==set(names),(set(names)-set(found),set(found)-set(names))
    native=[]
    for n,axioms in found.items():
        for a in axioms:
            if a in ("propext","Classical.choice","Quot.sound"): continue
            assert re.fullmatch(r"(?:Gold168\.)?[A-Za-z0-9_']+\._native\.native_decide\.ax_\d+_\d+",a),(n,a)
            native.append(n)
    result={"schema":"gold168.full-axiom-audit.v1","status":"PASS","named_theorems":len(names),"compiler_native_axiom_theorems":sorted(set(native)),"kernel_standard_axioms_only":len(names)-len(set(native)),"axioms":found,"scope":"Lean 4.37.0 exact unchanged original theorem bodies; compiler-dependent native_decide axioms explicitly counted; no cipher security claim"}
    pathlib.Path(sys.argv[4]).write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print("PASS",len(names),"theorems; compiler-native",len(set(native)))
