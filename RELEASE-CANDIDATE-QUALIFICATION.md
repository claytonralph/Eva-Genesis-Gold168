# GOLD168 1.0 Prototype | release-candidate qualification

Dr. Ralph Clayton · VTM Labs · Apache-2.0 · 18 December 2026

**Functional candidate passed native packaging, public binary publication remains pending.** The original cipher, file format and mathematical reference are unchanged. The previous 46.0.4 backend is a historical control, not the distribution backend. The candidate pins cryptography 51.0.1 and verifies the selected upstream wheel digest and installed payload match.

## Frozen candidate

- Native candidate commit: `f34f2398ae26c9f8ef9f316629e17a6e493bec77`
- Native candidate tree: `645c81322034781b9405d268680f93042d9f5be9`
- Desktop SHA-256 manifest: 205 files; all verified on each native host.
- [Native candidate run](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50331785647)
- [Updated SDK run](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50331440522) (SDK source unchanged afterwards).

| Native target | Source suites | Packaged report | Independently verified payload | Install packaging |
| --- | --- | --- | --- | --- |
| Windows x64 | Unit + 9 GUI passed | 900/900 vectors, 25/25 checks | 1,107 files | Inno Setup compiled |
| Linux x64 (Ubuntu 24.04 runner) | Unit + 9 GUI passed | 900/900 vectors, 25/25 checks on original, relocated, extracted package | 494 files, 572 typed entries | DEB created and extracted payload passed |
| macOS ARM64 | Unit + 9 GUI passed | 900/900 vectors, 25/25 checks on original, relocated, mounted image | 485 files, 575 typed entries | DMG created, verified and mounted payload passed |

Windows and macOS native CPython 3.12.10, Linux CPython 3.12.16; corresponding host Tcl/Tk 8.6. All use cryptography 51.0.1 and PyInstaller 6.16.0. User-facing installer execution, signing/notarisation and clean-machine ordinary-user acceptance are separate from these automated build gates.

## SDK

- Python wheel and sdist with Apache-2.0 metadata and cryptography 51.0.1 requirement. Installed vector replay 900/900, three profiles cross-compatible with desktop in both directions, immutable reference rejection, G20 repeat 300/300.
- Go CLI adapter: `github.com/claytonralph/Eva-Genesis-Gold168/sdk/go`; two integration tests passed. Versioned Go tag and PyPI publication remain pending.
- C SDK: Linux x64 static/shared and relocated CMake consumer tests passed; 1,800 C comparisons. Raw block only, not a file container.

## Artifact hashes

- `Windows installer` SHA-256 `9aa67e10fac2bbaeaed5639dfeca935dc984fae32a487963ca6865f7227e0d9f`
- `Linux DEB` SHA-256 `2291de6058bcf998734f5e7042d7f21c6d8c85cd9a1919bcba5f7166f1d57dbe`
- `macOS DMG` SHA-256 `28e4fa1853812d7cf3fc235fc463ac4f0a9de4f96de22714ec0719a86c8929a3`

## Release gates

1. The old cryptography 46.0.4 control is not for distribution: [upstream wheel advisory GHSA-537c-gmf6-5ccf](https://github.com/pyca/cryptography/security/advisories/GHSA-537c-gmf6-5ccf). The candidate 51.0.1 backend passed forward/reverse cross-version fixture interoperability and all native source suites. This is not a comprehensive advisory clearance.
2. Runtime notice inventory now provides actual CPython, Python-package and upstream OpenSSL 4.1.1 licence texts. Remaining Tcl/Tk, native library notices and platform runtime redistribution must be reconciled before shipping. The frozen Windows/macOS interpreter reports CPython 3.12.10 and stdlib OpenSSL 3.0.16; Linux reports base system OpenSSL 3.0.13. Runtime patch/provenance assessment and possible toolchain rebuild remain required, independent of the cryptography backend 4.1.1.
3. Ordinary-user acceptance, signing/authenticity decision, independent full-cipher and hybrid file-engine review remain open. Reference is not constant-time; known structural/reduced-round limitations remain. No certificate of security is claimed.
4. Physical 32 GiB generated data qualification passed on Linux with a sparse generated input and fully written ciphertext/restored output. Input and restored sizes were 34,359,738,368 bytes; input, restored and post-operation input SHA-256 matched. Encryption 84.812 s and decryption 166.639 s. [Verified generated capacity receipt](docs/qualification/capacity-32gib-candidate.json) ([GitHub artifact](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50331785647/artifacts/17241928620)). This is not a dense-random-input performance benchmark.
5. Lean 4.15.0 toolchain provision succeeded. A targeted diagnostic run [50333100591](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50333100591) captured a stack overflow while elaborating `Gold168.Basic` (Lean exit 134). No formal proof compilation or axiom-audit success is claimed.
6. GitHub Releases, PyPI and Go versions have not been published. CI artifacts are not a release. Do not use confidential data for qualification.
