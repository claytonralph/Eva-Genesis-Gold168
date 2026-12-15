"""Fixed-fixture-only demonstration adapter. No payload input or crypto service."""
import hashlib, json, pathlib, sys, zipfile, re
from dataclasses import dataclass
ROOT = pathlib.Path(__file__).resolve().parent.parent
HANDOVER = ROOT / 'handover'
MANIFEST_SHA = 'af616206d8ee91ed6353c0f4c268b7bd35ca75d9c9cbf11b600be79b6a9a27b2'
MANIFEST_COUNT = 32
PROFILES = {'G12': '12 rounds', 'G20': '20 rounds', 'G24': '24 rounds'}
def digest(data): return hashlib.sha256(data).hexdigest()
def protected_roots():
    """All immutable application/reference roots, including a bundled interpreter."""
    root=ROOT.resolve()
    executable=pathlib.Path(sys.executable).resolve()
    if getattr(sys,'frozen',False): root=executable.parent
    elif executable.parent.parent == root.parent / 'runtime': root=root.parent
    return (root,HANDOVER.resolve())
def protected_output(path):
    path=pathlib.Path(path).resolve()
    return any(path==root or root in path.parents for root in protected_roots())
def verify_handover():
    manifest = (HANDOVER / 'SHA256SUMS.txt').read_bytes()
    if digest(manifest) != MANIFEST_SHA: raise ValueError('Frozen handover manifest mismatch')
    entries = {}
    for line in manifest.decode('utf-8').splitlines():
        h, name = line.split('  ', 1)
        if name in entries or pathlib.PurePosixPath(name).is_absolute() or '..' in pathlib.PurePosixPath(name).parts: raise ValueError('Invalid manifest')
        entries[name] = h
    actual = {p.relative_to(HANDOVER).as_posix() for p in HANDOVER.rglob('*') if p.is_file() and p.name != 'SHA256SUMS.txt'}
    if set(entries) != actual: raise ValueError('Frozen handover membership mismatch')
    for name, h in entries.items():
        p = HANDOVER / name
        if p.is_symlink() or digest(p.read_bytes()) != h: raise ValueError('Frozen handover mismatch: ' + name)
    return entries
@dataclass(frozen=True)
class Fixture:
    id: str
    profile: str
    key: str
    input: str
    output: str
    expanded_key_sha256: str
@dataclass(frozen=True)
class Result:
    id: str
    profile: str
    forward: bool
    inverse: bool
    expansion: bool
    computed_output: str
    @property
    def passed(self): return self.forward and self.inverse and self.expansion
def validate_fixtures(data):
    """Validate only the frozen corpus schema, not a user payload interface."""
    if not isinstance(data, list): raise ValueError('Fixture corpus must be a list')
    counts = dict.fromkeys(PROFILES, 0)
    fixtures = {}
    widths = {'key':64, 'input':42, 'output':42, 'expanded_key_sha256':64}
    for index, row in enumerate(data, 1):
        prefix = f'Fixture row {index}: '
        if not isinstance(row, dict) or set(row) != {'profile', *widths}:
            raise ValueError(prefix + 'unexpected or missing fields')
        profile = row['profile']
        if not isinstance(profile, str) or profile not in PROFILES:
            raise ValueError(prefix + 'unknown profile')
        for field, width in widths.items():
            value = row[field]
            if not isinstance(value, str) or len(value) != width or re.fullmatch('[0-9a-f]+', value) is None:
                raise ValueError(prefix + f'invalid {field} (expected {width} lowercase hexadecimal characters)')
        counts[profile] += 1
        fid = f'{profile}-{counts[profile]:03}'
        fixtures[fid] = Fixture(fid, **row)
    if counts != dict.fromkeys(PROFILES, 300): raise ValueError(f'Unexpected frozen corpus counts: {counts}')
    return fixtures

def historical_summary():
    """Only counts from the verified frozen XV record, not current-run results."""
    record = json.loads((HANDOVER/'evidence/foundation/qualification.json').read_text(encoding='utf-8'))
    native = sum(item['comparisons'] for item in record['native'].values())
    return f'Reference: {native:,} native comparisons; {record["sanitizer_comparisons"]:,} sanitizer comparisons.\nAdditional compiler and emulated architecture results are in the documentation.'

class Lab:
    def __init__(self):
        self.entries = verify_handover()
        # Import only after checking the frozen reference bytes; no __pycache__ in the handover.
        import importlib.util
        spec = importlib.util.spec_from_file_location('_gold168_frozen_reference', HANDOVER/'reference/lab168.py')
        self._ref = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = self._ref
        exec(compile((HANDOVER/'reference/lab168.py').read_bytes(), spec.origin, 'exec'), self._ref.__dict__)
        freeze = json.loads((HANDOVER/'reference/PROFILE_FREEZE.json').read_text(encoding='utf-8'))
        for name, h in freeze['files'].items():
            if self.entries['reference/'+pathlib.PurePosixPath(name).name] != h: raise ValueError('Profile freeze mismatch')
        for p in freeze['profiles']:
            r = self._ref.profile(p['name'])
            if (r.rounds,r.exponent,r.inverse,r.domain.hex()) != (p['rounds'],p['exponent'],p['inverse_exponent'],p['domain_hex']): raise ValueError('Profile definition mismatch')
        self.corpus_sha = self.entries['evidence/foundation/gold168_kats.json']
        data = json.loads((HANDOVER/'evidence/foundation/gold168_kats.json').read_text(encoding='utf-8'))
        self._fixtures = validate_fixtures(data)
        self.results = {}
    def ids(self, profile=None):
        if profile is not None and profile not in PROFILES: raise ValueError('Unknown profile')
        return tuple(k for k,v in self._fixtures.items() if profile is None or v.profile == profile)
    def fixture(self, fixture_id): return self._fixtures[fixture_id]
    def run(self, fixture_id):
        f = self.fixture(fixture_id); k,b,o = map(bytes.fromhex,(f.key,f.input,f.output))
        actual = self._ref.encrypt_block(f.profile,k,b)
        r = Result(f.id,f.profile,actual==o,self._ref.decrypt_block(f.profile,k,o)==b,digest(self._ref.expand(f.profile,k))==f.expanded_key_sha256,actual.hex())
        self.results[f.id] = r
        return r
    def export(self):
        results = [dict(id=k, profile=self.results[k].profile, forward=self.results[k].forward, inverse=self.results[k].inverse, expansion=self.results[k].expansion, passed=self.results[k].passed) for k in self.ids() if k in self.results]
        return json.dumps({'schema':'gold168.fixture-results.v1','application':'GOLD168 1.0 Prototype','engine':'frozen Python reference','scope':'recorded test vector checks','corpus_sha256':self.corpus_sha,'reference_sha256':self.entries['reference/lab168.py'],'total_fixtures':len(self._fixtures),'completed':len(results),'passed':sum(r['passed'] for r in results),'failed':sum(not r['passed'] for r in results),'results':results},sort_keys=True,indent=2)+'\n'
    def export_csv(self):
        """Deterministic tabular export of the same metadata as JSON."""
        import csv, io
        report=json.loads(self.export()); stream=io.StringIO(newline='')
        fields=('id','profile','forward','inverse','expansion','passed','corpus_sha256','reference_sha256')
        writer=csv.DictWriter(stream,fieldnames=fields,lineterminator='\n'); writer.writeheader()
        for result in report['results']:
            writer.writerow({**result,'corpus_sha256':report['corpus_sha256'],'reference_sha256':report['reference_sha256']})
        return stream.getvalue()
# Curated, read-only evidence; never accepts a user-provided path or archive.
EVIDENCE = {
    'Frozen specification': ('reference/SPECIFICATION.md', None),
    'Specification 1.1': ('docs/SPECIFICATION_1.1.md', None),
    'Mathematical provenance': ('docs/MATHEMATICAL_PROVENANCE.md', None),
    'Formal proofs': ('docs/FORMAL_PROOFS.md', None),
    'Benchmark reconciliation': ('docs/BENCHMARK_RECONCILIATION.md', None),
    'Bibliography': ('docs/BIBLIOGRAPHY.md', None),
    'Claims register': ('docs/CLAIMS_REGISTER.md', None),
    'Specification changelog': ('docs/SPECIFICATION_CHANGELOG.md', None),
    'Lean formalisation status': ('docs/LEAN_STATUS.md', None),
    'Reference qualification': ('evidence/foundation/qualification.json', None),
    'Specification conformance': ('docs/evidence/spec11_conformance.json', None),
    'Field verification': ('docs/evidence/field_associativity_exhaustive.json', None),
}
def evidence_text(name):
    path, member = EVIDENCE[name]
    if member:
        with zipfile.ZipFile(HANDOVER/path) as z: return z.read(member).decode('utf-8')
    return (HANDOVER/path).read_text(encoding='utf-8')
