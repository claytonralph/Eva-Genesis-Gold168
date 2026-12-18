# Native dependency integration candidate

The frozen mathematical reference, app source, file format and SDK APIs are unchanged. This release candidate pins `cryptography==51.0.1` after a successful interoperability pilot. The previous 46.0.4 build is retained as functional control evidence, not for public redistribution. Upgrading the backend does not certify the cipher or replace runtime advisory and licensing review.

## Linux wheel runtime (local build)
Use a native Linux x64 CPython 3.11+ environment with Tk, cryptography, cffi and pycparser installed from reviewed wheels. The builder requires wheel metadata, validates hashed installed RECORD entries, checks for unrecorded package files and copies the corresponding licence files. It does not accept a Debian package without wheel metadata. Outputs must be outside this verified source tree.

```
python -B scripts/native_preflight.py /external/preflight.json /external --runtime-only
python -B packaging/unix/build_local_runtime.py /external/build
sh /external/build/GOLD168/START-GOLD168.sh --qualification-report /external/qualification.json
python -B scripts/bundle_gate.py verify /external/build/GOLD168 /external/build/PORTABLE-SHA256SUMS.txt /external/qualification.json --kind bundled-runtime --receipt /external/gate.json
```

A separately obtained wheel may be checked against its independently trusted SHA-256 using `python -B scripts/wheel_provenance.py /external/provenance.json --wheel /path/to/cryptography.whl --sha256 HASH`. Without a pinned upstream archive this is installed RECORD consistency, not origin attestation. The checker supports the selected ordinary site-packages cryptography wheel layout; unsupported archive layouts fail closed. It does not approve dependencies or replace a supply-chain review.

## Native Windows and Unix frozen builds
Set `GOLD168_PYTHON` to the full path of the intended virtual environment Python executable before building. Windows PowerShell scripts also accept `-PythonExecutable`. The complete Windows workflow forwards that exact path to portable and installer stages; fallback discovery is only used when no interpreter was specified. The Unix shell script likewise selects one interpreter. Its native frozen onedir workflow uses a separate typed manifest and tar.gz archive to preserve internal symbolic links and executable permissions. The Windows ZIP and strict regular-file Linux runtime gates are unchanged. PyInstaller and Inno Setup must already be installed where required. No package download is performed.

## Candidate 51.0.1 migration sequence
Use the separate Dependency Migration Pilot to obtain the official hash-pinned wheel and test the actual newer backend against the original pinned source and public cross-version fixtures. Use the provenance checker here to compare installed wheel bytes against the independently pinned archive. Review dependencies/advisories/rights. Only then create a new source and SDK candidate with a reviewed version requirement, adjust version-policy tests, and run source, packaged runtime, installed SDK and native qualification. Do not edit the existing released artifacts or bypass version checks. Native Windows/macOS, full 32 GiB capacity, independent crypto review, Lean and licensing/publication remain separate gates.
