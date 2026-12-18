"""Consolidate already qualified source/SDK artefacts without republishing held application binaries."""
import hashlib, json, pathlib, subprocess, sys, shutil
inputs, out = map(pathlib.Path, sys.argv[1:])
repo = pathlib.Path.cwd()
source = '1f65d5575e87f80b70cf9243bc2a682229fa13c9'
subprocess.run(['git','merge-base','--is-ancestor',source,'HEAD'],check=True)
changes=subprocess.check_output(['git','diff','--name-only',source,'HEAD'],text=True).splitlines()
assert set(changes)=={'.github/workflows/gold168-candidate-handoff.yml','ci/assemble-handoff.py'},changes
files = {
 'windows/GOLD168-1.0-Windows-Portable.zip':'1d357ae29c6150be826f5f2cda99828c386e2fd04ae66534c237cee26140d1b3',
 'windows/installer/GOLD168-1.0-Prototype-Setup.exe':'21e1899f0a44d8a666535e0391b0face83d20690f3e0ff5e1783c1854cf22c9a',
 'linux-x64/GOLD168-1.0-Portable.tar.gz':'6f8198d363193bcc2adf4c42e0954f75e44e7597fb45b787bfa009cc2068e398',
 'linux-x64/installer/GOLD168-1.0-Linux-amd64.deb':'0efd59858f4222638ff9193c4bc02ca410944097bf37a1963b7aabdfea940d2b',
 'macos-arm64/GOLD168-1.0-Portable.tar.gz':'5d52f3c47dae28101ecf83137392c779997eece0dabf6deb0a34fbf53ba4edca',
 'macos-arm64/installer/GOLD168-1.0-macOS-arm64.dmg':'b3729abbbf2151233e9ed6c23e4f815b2ced7d0d76315239ccd2c941fd6f4eef',
 'sdk/g168-sdk-distribution.tar.gz':'d6858461f67d3af223e2cc066e418263cc8efd2bf5b6d814852b022c9ff698e6',
}
links = {
 'windows':'https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50335235733/artifacts/17244760105',
 'linux-x64':'https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50335235733/artifacts/17244068005',
 'macos-arm64':'https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50335235733/artifacts/17243943414',
 'sdk':'https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50331440522/artifacts/17241029630',
}
def digest(p):
 with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
rows=[]
for name,h in files.items():
 p=inputs/name
 actual=digest(p)
 if actual!=h: raise SystemExit(f'hash mismatch: {name} {actual}')
 rows.append({'path':name,'bytes':p.stat().st_size,'sha256':actual,'artifact_url':links[name.split('/')[0]]})
 print('PASS',name,actual)
out.mkdir()
(out/'QUALIFIED-INPUTS.json').write_text(json.dumps({'status':'PASS','source_commit':source,'inputs':rows},indent=2)+'\n')
(out/'QUALIFIED-INPUTS.sha256').write_text(''.join(f'{h}  {name}\n' for name,h in files.items()))
subprocess.run(['git','archive','--format=tar.gz','--prefix=GOLD168-1.0-Prototype/','-o',str(out/'GOLD168-1.0-Prototype-source.tar.gz'),source],check=True)
for p in ['LICENSE','README.md','SECURITY.md','RELEASE-CANDIDATE-QUALIFICATION.md']:
 shutil.copy2(repo/p,out/p)
shutil.copytree(repo/'docs/qualification',out/'qualification')
shutil.copytree(repo/'developer',out/'developer-kit'/'developer')
shutil.copytree(repo/'sdk',out/'developer-kit'/'sdk')
shutil.copy2(repo/'desktop/docs/GOLD168-WHITE-PAPER.pdf',out/'developer-kit'/'GOLD168-WHITE-PAPER.pdf')
shutil.copytree(inputs/'sdk',out/'sdk-qualification')
(out/'START-HERE.md').write_text('''# GOLD168 1.0 Prototype qualification handoff

This is a verified candidate handoff, not an authorised final public binary release.
Source is frozen at commit '''+source+'''.
The six previously qualified application assets and one SDK archive were fetched and verified against their exact expected SHA-256 hashes. Application assets are intentionally not republished here; their genuine temporary Actions artifact addresses are recorded in QUALIFIED-INPUTS.json and README.md.
The SDK folder contains the existing qualified Python wheel/sdist and Linux C static/shared distribution archive and logs. The Go adapter and SDK/developer sources are included.
The remaining signing, independent cryptographic review and redistribution gates are documented in RELEASE-CANDIDATE-QUALIFICATION.md.
''')
manifest=out/'SHA256SUMS.txt'
manifest.write_text(''.join(f'{digest(p)}  {p.relative_to(out).as_posix()}\n' for p in sorted(out.rglob('*')) if p.is_file() and p!=manifest))
print('PASS source and SDK handoff manifest',len(manifest.read_text().splitlines()),'files')
