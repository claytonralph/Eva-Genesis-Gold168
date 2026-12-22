# EVA-GENESIS | GOLD168

<p align="center">
  <img src="docs/media/gold168-banner.svg" alt="EVA-GENESIS GOLD168 1.0 Prototype — Designed by Dr. Ralph Clayton, VTM Labs" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-c8a65a?style=flat-square" alt="Apache 2.0"></a>
  <a href="https://github.com/claytonralph/Eva-Genesis-Gold168/releases/tag/v1.0.0"><img src="https://img.shields.io/badge/Release-v1.0.0%20Prototype-c8a65a?style=flat-square" alt="Public v1.0.0 prototype prerelease"></a>
  <a href="#developer-sdk"><img src="https://img.shields.io/badge/SDK-Python%20%7C%20Go%20%7C%20C-263c55?style=flat-square" alt="Python, Go, C SDKs"></a>
  <a href="https://pypi.org/project/gold168/1.0.0/"><img src="https://img.shields.io/badge/PyPI-1.0.0-263c55?style=flat-square" alt="GOLD168 Python 1.0.0 on PyPI"></a>
  <a href="https://pkg.go.dev/github.com/claytonralph/Eva-Genesis-Gold168/sdk/go@v1.0.0"><img src="https://img.shields.io/badge/Go-v1.0.0-263c55?style=flat-square" alt="GOLD168 Go v1.0.0 on pkg.go.dev"></a>
  <a href="desktop/docs/GOLD168-WHITE-PAPER.pdf"><img src="https://img.shields.io/badge/White%20paper-PDF-c8a65a?style=flat-square" alt="White paper"></a>
  <a href="https://github.com/claytonralph/Eva-Genesis-Gold168/actions"><img src="https://github.com/claytonralph/Eva-Genesis-Gold168/actions/workflows/native-qualification.yml/badge.svg?branch=main" alt="Native qualification workflow status"></a>
</p>

<p align="center">
  <a href="#downloads">Downloads</a> · <a href="#gold168-desktop">Desktop</a> · <a href="#architecture">Technology</a> · <a href="#developer-sdk">SDK</a> · <a href="#scientific-research">Research</a> · <a href="#engineering-evidence">Evidence</a> · <a href="#build-and-qualification">Build</a> · <a href="#vtm-labs-ecosystem">Ecosystem</a> · <a href="#support-vtm-labs">Donate</a>
</p>

**GOLD168 is an experimental symmetric cryptographic architecture and offline desktop file-encryption application, with a 168-bit block permutation, three round profiles and a hybrid authenticated file container.** The project brings together mathematical specifications, reproducible reference implementations, developer SDKs and a graphical application for practical evaluation.

Original architecture, invention and development: **Dr. Ralph Clayton | [VTM Labs](https://vtmlabs.top/)**.

## Downloads

**[GOLD168 1.0 Prototype (v1.0.0)](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/tag/v1.0.0) is publicly available on GitHub**, released on 19 December 2026 as a prototype prerelease. All 18 uploaded release assets match the prepared distribution byte-for-byte according to GitHub's SHA-256 digests and the locally calculated hashes. The Python and Go SDKs are also publicly available from their respective package registries.

**Development branch: 1.1.0 candidate (not published).** Current source writes G168FILE v2 (stronger default scrypt, explicit bounded KDF fields, NFC passwords and native atomic no-overwrite publication), and reads v1 and v2. The public 1.0.0 installers and SDK write/read v1 only and cannot decrypt v2. The links and completed qualification counts below describe the immutable 1.0.0 release; they do not qualify the new candidate. See [current format](desktop/FILE_FORMAT.md) and [candidate changes](desktop/CHANGELOG.md). Retain originals and use matching versions for interoperability.

**Install SDKs:** [PyPI / Python 1.0.0](https://pypi.org/project/gold168/1.0.0/) · [Go package documentation / v1.0.0](https://pkg.go.dev/github.com/claytonralph/Eva-Genesis-Gold168/sdk/go@v1.0.0)

| Platform | Installer | Portable application |
| --- | --- | --- |
| Windows x64 | [Graphical installer (.exe)](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/GOLD168-1.0-Windows-x64-Setup.exe) | [Portable ZIP](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/GOLD168-1.0-Windows-x64-Portable.zip) |
| Linux x86-64 | [Debian package (.deb)](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/GOLD168-1.0-Linux-amd64.deb) | [Portable tar.gz](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/GOLD168-1.0-Linux-x64-Portable.tar.gz) |
| macOS ARM64 (Apple Silicon) | [Disk image (.dmg)](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/GOLD168-1.0-macOS-arm64.dmg) | [Portable tar.gz](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/GOLD168-1.0-macOS-arm64-Portable.tar.gz) |

| Developer and research downloads | Contents |
| --- | --- |
| [Complete SDK package](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/GOLD168-1.0-SDK.zip) | Python, Go and native C SDKs for the supported targets |
| [Developer kit](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/GOLD168-1.0-Developer-Kit.zip) | SDK source, reference vectors, integration guides, examples and white paper |
| [Python wheel](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/gold168-1.0.0-py3-none-any.whl) · [Python sdist](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/gold168-1.0.0.tar.gz) | Python SDK and CLI 1.0.0 |
| [Go module source](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/gold168-go-v1.0.0-source.zip) | Go adapter for the installed Python SDK |
| [Complete source archive](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/GOLD168-1.0-Prototype-source.tar.gz) | Immutable release source at tag `v1.0.0` |
| [Documentation and qualification evidence](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/GOLD168-1.0-Documentation-and-Qualification.zip) | White paper, receipts, runtime notices and test records |
| [SHA-256 checksums](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/SHA256SUMS.txt) | Integrity hashes for the 17 other release assets |

[Release notes](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/RELEASE-NOTES.md) · [All 18 release assets](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/tag/v1.0.0) · [Published release verification record](docs/qualification/public-release-v1.0.0.json)

The downloads are the exact functionally qualified prototype binaries. Windows signing and macOS notarisation remain open; the unsigned macOS candidate was rejected by Gatekeeper. The public prerelease does not establish independent cryptographic security or complete third-party redistribution clearance. See [SECURITY.md](SECURITY.md).

## GOLD168 desktop

<p align="center">
  <a href="desktop/qualification/files-linux.png"><img src="desktop/qualification/files-linux.png" alt="Actual GOLD168 file encryption workspace on Linux" width="100%"></a>
</p>

<p align="center"><em>Recorded GOLD168 desktop application capture.</em></p>

| Capability | Description |
| --- | --- |
| File encryption and decryption | Offline single-file workflow using the authenticated G168FILE v1 container (published 1.0.0); v2 in development source |
| Profiles | G12, G20 and G24, with G20 as the interface default |
| Password protection | scrypt key derivation, random per-file seed and authenticated wrapping |
| File handling | Progress, cancellation, no-clobber output publication and a 32 GiB format limit |
| Fixture laboratory | 900 recorded known-answer vectors with reference comparisons |
| Qualification and evidence | Built-in checks, report export, evidence library and settings |

<table>
<tr><td width="50%"><a href="desktop/qualification/fixtures-linux.png"><img src="desktop/qualification/fixtures-linux.png" alt="Actual fixture laboratory"></a></td><td width="50%"><a href="desktop/qualification/qualification-linux.png"><img src="desktop/qualification/qualification-linux.png" alt="Actual qualification workspace"></a></td></tr>
<tr><td align="center"><b>Fixture laboratory</b></td><td align="center"><b>Qualification workspace</b></td></tr>
</table>

### Platform qualification

Native applications were built on standard public GitHub-hosted runners with CPython 3.14.11, PyInstaller 6.22.3 and the hash-pinned cryptography 51.0.1 backend. The released installers and portable archives preserve those exact qualified bytes.

| Platform | Functional qualification |
| --- | --- |
| Windows x64 | 900/900 vectors, 25/25 installed checks, 184/184 installed file hashes; user-confirmed graphical installation and operation |
| Linux x64 | 900/900 vectors, 25/25 installed checks, relocated and installed DEB qualification; launcher and uninstall passed |
| macOS ARM64 | 900/900 vectors, 25/25 installed checks, mounted DMG, user Applications installation, LaunchServices and removal passed; unsigned |
| SDKs | Python, Go and C native functional qualification passed on Windows x64, Linux x64 and macOS ARM64 |

The [native build run](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50335235733), [Windows acceptance kit](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50336254971/artifacts/17244652347) and [consolidated source/SDK handoff](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50399391151/artifacts/17272087895) remain historical qualification evidence. GitHub Actions artifacts may expire; use the [published release downloads](#downloads) for distribution.

[Complete qualification record](RELEASE-CANDIDATE-QUALIFICATION.md) · [Publication verification](docs/qualification/public-release-v1.0.0.json)

<p align="center">
  <a href="#run-from-source"><img src="https://img.shields.io/badge/Run-from%20source-c8a65a?style=for-the-badge" alt="Run from source"></a>
  <a href="https://github.com/claytonralph/Eva-Genesis-Gold168/actions"><img src="https://img.shields.io/badge/Native-builds-263c55?style=for-the-badge" alt="Native builds"></a>
  <a href="https://github.com/claytonralph/Eva-Genesis-Gold168/releases"><img src="https://img.shields.io/badge/Releases-GitHub-263c55?style=for-the-badge" alt="GitHub releases"></a>
</p>

[Desktop guide](desktop/README.md) · [File format](desktop/FILE_FORMAT.md) · [Native host checklist](desktop/NATIVE-HOST-CHECKLIST.md)

## Architecture

<p align="center">
  <img src="docs/media/gold168-architecture.svg" alt="GOLD168 block permutation components and hybrid file protection architecture" width="100%">
</p>

| Parameter | Specification |
| --- | --- |
| Block size | 168 bits (21 bytes) |
| Master key | 256 bits (32 bytes) |
| State | 24 seven-bit words arranged in a 4 × 6 grid |
| Algebraic field | GF(2⁷), polynomial x⁷ + x + 1 |
| Nonlinear layer | Cubic power map |
| Diffusion | Alternating row and column transformations |
| Key expansion | Domain-separated SHAKE256 |
| Profiles | G12 (12 rounds), G20 (20 rounds), G24 (24 rounds) |

The desktop file container uses GOLD168 as part of the authenticated seed-wrapping construction. File payloads are encrypted with AES-256-GCM; this is not a pure GOLD168 payload mode. scrypt and HKDF-SHA256 provide key derivation. The raw block permutation is separate from the authenticated file format.

[Specification 1.1](desktop/handover/docs/SPECIFICATION_1.1.md) · [Original reference specification](desktop/handover/reference/SPECIFICATION.md) · [G168FILE v1/v2 specification](desktop/FILE_FORMAT.md)

## Developer SDK

| Module | Purpose | Documentation |
| --- | --- | --- |
| Python | File-encryption SDK, command-line interface and package source | [PyPI v1.0.0](https://pypi.org/project/gold168/1.0.0/) · [Python SDK](sdk/python/README.md) |
| Go | CLI-backed integration adapter | [pkg.go.dev v1.0.0](https://pkg.go.dev/github.com/claytonralph/Eva-Genesis-Gold168/sdk/go@v1.0.0) · [Go SDK](sdk/go/README.md) |
| C | Raw-block reference library, static/shared CMake package | [C SDK](sdk/c/README.md) |
| Developer kit | Integration guide and generated known-answer vectors | [Developer guide](developer/README.md) |

### Python

Install the [public GOLD168 Python package on PyPI](https://pypi.org/project/gold168/1.0.0/) with CPython 3.11 or later:

```sh
python -m pip install gold168==1.0.0
python -m gold168 verify
```

For development from the repository root, use `python -m pip install ./sdk/python`.

The qualified [Python wheel](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/gold168-1.0.0-py3-none-any.whl) and [source distribution](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/gold168-1.0.0.tar.gz) are downloadable from GitHub Releases. After downloading the wheel, install it with:

```sh
python -m pip install ./gold168-1.0.0-py3-none-any.whl
python -m gold168 --help
```

**Published and verified:** PyPI Trusted Publishing accepted both exact qualified distributions, with SHA-256 digests matching the GitHub release assets. A fresh install from PyPI passed `pip check` and all 900 fixture vectors (300 per profile, zero failures). [Publication runner](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50496674318) · [Verification receipt](docs/qualification/python-module-publication-v1.0.0.json).

### Go

Install the Python SDK and set `GOLD168_PYTHON` to that interpreter. From `sdk/go`:

```sh
go test -v ./...
```

The Go adapter uses the Python CLI, not an independent cipher implementation. [Public Go documentation](https://pkg.go.dev/github.com/claytonralph/Eva-Genesis-Gold168/sdk/go@v1.0.0) is now indexed and the versioned module is available at `github.com/claytonralph/Eva-Genesis-Gold168/sdk/go`:

```bash
go get github.com/claytonralph/Eva-Genesis-Gold168/sdk/go@v1.0.0
```

The immutable `sdk/go/v1.0.0` tag points to the exact qualified prototype release commit. Public Go proxy download, checksum verification and a clean consumer build all passed in the [publication runner](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50496449767). [Verification receipt](docs/qualification/go-module-publication-v1.0.0.json) · [Go documentation](https://pkg.go.dev/github.com/claytonralph/Eva-Genesis-Gold168/sdk/go@v1.0.0) · [Download the Go source package](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/gold168-go-v1.0.0-source.zip).

### C / CMake

With CMake and OpenSSL development headers:

```sh
cmake -S sdk/c -B /path/to/build -DCMAKE_BUILD_TYPE=Release
cmake --build /path/to/build
ctest --test-dir /path/to/build --output-on-failure
```

The C module implements the raw-block reference; it is not the authenticated file container. See the [C SDK guide](sdk/c/README.md) for shared/static installation and external consumer builds. The [published SDK bundle](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/GOLD168-1.0-SDK.zip) contains the qualified native C packages for all three target platforms; compatible external OpenSSL libraries are required.

## Scientific research

**EVA-GENESIS GOLD168 — Experimental Symmetric Cryptographic Architecture**  
Dr. Ralph Clayton · VTM Labs · 2026

<p align="center">
  <a href="desktop/docs/GOLD168-WHITE-PAPER.pdf"><img src="https://img.shields.io/badge/Read%20the-Scientific%20White%20Paper-c8a65a?style=for-the-badge" alt="Read the scientific white paper PDF"></a>
</p>

| Resource | Access |
| --- | --- |
| Scientific white paper | [PDF](desktop/docs/GOLD168-WHITE-PAPER.pdf) · [Source text](desktop/docs/white_paper/WHITE_PAPER.md) |
| Mathematical specification | [Specification 1.1](desktop/handover/docs/SPECIFICATION_1.1.md) |
| Formal proof documentation | [Proofs](desktop/handover/docs/FORMAL_PROOFS.md) · [Lean status](desktop/handover/docs/LEAN_STATUS.md) |
| Scientific claims and limitations | [Claims register](desktop/handover/docs/CLAIMS_REGISTER.md) |
| Provenance and bibliography | [Mathematical provenance](desktop/handover/docs/MATHEMATICAL_PROVENANCE.md) · [Bibliography](desktop/handover/docs/BIBLIOGRAPHY.md) |

<p align="center">
  <a href="desktop/docs/white_paper/figures/fig2_grid.png"><img src="desktop/docs/white_paper/figures/fig2_grid.png" alt="Grid diffusion figure from the GOLD168 white paper" width="85%"></a>
</p>

## Engineering evidence

[Remaining gate runner batch](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50396431543): hosted Linux and macOS installation/removal passed; 12 exact recorded Python package versions returned no active advisories from PyPI or OSV. [Linux native notices](docs/qualification/linux-native-notices/linux-native-notices.json) matched 25/27 top-level native shared-library files; macOS is unsigned and Gatekeeper rejected it. Independent cryptographic review and complete distribution clearance remain open. Subsequent provenance and formalisation results are below.

<p align="center">
  <img src="docs/media/gold168-evidence.svg" alt="Native candidate qualification: three platforms, 900 vectors per packaged build, 25 named checks, 1800 C comparisons" width="100%">
</p>

The hosted qualification evidence for the released prototype is shown above. The [CPython 3.14.11 / PyInstaller 6.22.3 modernisation run](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50335235733) passed all three automated native package builds, independently verified portable manifests and the same GUI/vector gates. Windows/macOS now report stdlib OpenSSL 3.5.10; bundled Linux OpenSSL identifies Ubuntu source package revision 3.0.13-0ubuntu3.16. Windows installed acceptance now has a [verified receipt summary](docs/qualification/windows-acceptance-runtime314.json); the separately undocumented manual environment/uninstall details, consumer clean-machine scope beyond the hosted installs, signing, runtime notices and independent security review remain open. The upgraded runtime also passed the [physical 32 GiB generated-file qualification](docs/qualification/capacity-32gib-runtime314.json). Hosted control builds also passed: [Windows native run](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/49627517687) (nine GUI suites, 900 vectors, 25 packaged checks, 1,069 portable files); [Linux/macOS native and SDK run](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50330221901) (both native builds, Python SDK interoperability, two Go tests, four CMake tests and 1,800 C comparisons). The latter run also successfully tested the candidate cryptography 51.0.1 backend on original source. Lean setup failed before compilation. The upgraded 51.0.1 candidate then passed the native application build and packaging jobs for all three target platforms, and the updated SDK qualification. The [physical 32 GiB Linux generated-file test](docs/qualification/capacity-32gib-candidate.json) passed (sparse input, fully written ciphertext and restored output; source and restored SHA-256 matched). Dedicated Lean diagnostics identified kernel deep recursion at the initial bounded-check definitions and a stack overflow in `Gold168.Basic`, even with increased stack and a stricter recursion limit; the legacy compiler attempts were superseded by the successful Lean 4.37.0 full proof build and 61-theorem axiom audit. These are functional, not security, results. See the [repository validation record](REPOSITORY-VALIDATION.md), [desktop qualification report](desktop/QUALIFICATION_REPORT.md) and [GUI qualification](desktop/GUI_FINAL_QUALIFICATION.md) for scope and historical evidence.

## Native SDK completion | 19 December 2026

All three supported platforms now have native functional SDK qualification: Windows x64, Linux x64 and macOS ARM64. The existing immutable Python wheel was installed on the additional targets; all 900 fixture vectors per target and bidirectional interoperability for G12/G20/G24 passed. The two Go adapter integration tests passed on each platform. The C static and shared reference libraries were built, installed, relocated and consumed by independent CMake projects on all three platforms; 1,800 comparisons per platform passed (5,400 total). OpenSSL is an external dependency, not newly bundled in the C SDK.

- [Windows and macOS C SDK qualification](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50489350259)
- [Windows C SDK static/shared package](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50489350259/artifacts/17310532900)
- [macOS ARM64 C SDK static/shared package](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50489350259/artifacts/17310481306)
- [Windows Python and Go acceptance](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50489746685/artifacts/17310626421)
- [macOS Python and Go acceptance](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50489909821/artifacts/17309723883)
- [Machine-readable SDK completion receipt](docs/qualification/full-release-sdk-completion.json)

The first macOS Python/Go job passed its Python tests but lacked a Go executable; a targeted retry provisioned pinned Go 1.26.12 and passed. Application binaries and the published candidate wheel bytes were unchanged. Signing/notarisation, final redistribution compliance and independent cryptographic security review remain open. The owner published the prototype prerelease on 19 December 2026; the release asset verification is recorded separately.

### Latest formalisation and runtime provenance

- [Lean 4.37.0 main-branch qualification](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50494895437): **PASS**; 17 Lean build jobs completed and all 61 original named theorems passed audit. Of these, 46 use only standard kernel axioms (or no axioms), and 15 use compiler-dependent native computation. No `sorryAx`. [Verified main CI receipt](docs/qualification/main-lean-audit.json) · [Original isolated audit](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50398004552).
- [Runtime provenance](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50397780937) and [native follow-up](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50398448937): 68/68 scoped Linux native files match the pinned Python/wheel or Ubuntu provider bytes; 50/50 scoped macOS ARM64 native files match all file-backed Mach-O section contents (not whole-file identity); Windows initially 26/70 full-byte matches; the subsequent post-release assurance now verifies all 70/70 scoped files (see below).
- [Upstream notices](docs/qualification/runtime-provenance/): verified upstream OpenSSL 3.5.10, Tcl/Tk 9.0.5 and CPython 3.14.11 licence text provenance. Final bundled notice placement, corresponding-source obligations and Microsoft redistribution rights remain open. Signing, independent cryptographic review and complete third-party redistribution clearance remain open; the public prototype prerelease is not final production clearance.

### Post-release assurance | 19 December 2026

The public v1.0.0 prototype release remains unchanged. These are additional assurance results on the released bytes and frozen implementation; they are not independent certification.

- [Initial assurance run](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50521724871): three exact released portable archives inventoried; 84/84 bundled notice hashes (Windows 29, Linux 27, macOS 28) and 188/188 scoped native file hashes (70, 68, 50 respectively) recorded and checked. [Component inventory](docs/qualification/post-release-assurance/release-component-inventory.json).
- **Windows native byte provenance: 70/70 scoped files.** The 44 previously unmatched Microsoft UCRT components now match exact bytes from official Microsoft Windows SDK NuGet package 10.0.26100.1742; package signature verification exited successfully. [Receipt](docs/qualification/post-release-assurance/windows-ucrt-nuget-provenance.json). This resolves scoped technical provenance, not permission to redistribute.
- **Native dependency advisories: OPEN.** Exact Ubuntu source package versions shipped in the Linux portable release were queried against OSV; 4 of 23 returned findings (expat, gcc-14, libzstd, openssl). [Scan](docs/qualification/post-release-assurance/ubuntu-native-advisories.json). The [targeted triage](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50522074947) identified newer official Ubuntu package candidates for all four; some advisories have no recorded fixed version. [Triage](docs/qualification/post-release-assurance/ubuntu-native-advisory-triage.json). Source-package matching is not a determination of runtime exploitability. The existing public binaries have not been patched. 
- **C and Go implementation checks: PASS on targeted retry.** 205/205 frozen source integrity entries, 3,600 forward/inverse C comparisons including in-place calls, eight rejection checks; AddressSanitizer/UndefinedBehaviorSanitizer reported no failures; Clang static analysis emitted no diagnostics; both Go integration tests passed with the race detector. [Runner](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50522074947), [C log](docs/qualification/post-release-assurance/c-asan-ubsan.log), [Go log](docs/qualification/post-release-assurance/go-race.log). This does not establish constant-time behaviour or security of the cipher.
- **Windows clean, ordinary-user installation: OPEN.** The original hosted retry and alternate profile provisioning attempt could not initialise a fresh standard-user profile, before the actual installation. The existing user-operated Windows installation acceptance remains valid for its documented scope. 
- [Focused remediation candidate](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50522468532): alternate hosted Windows image with a limited account and a Linux-only patched runtime candidate under qualification. This does not change or republish v1.0.0.

**Linux remediation candidate: PASS (unpublished).** The focused run built a new portable archive and Debian package with four updated Ubuntu binary packages. Independently downloaded both artifacts, verified GitHub ZIP SHA-256 values, both binary SHA-256 values, all 495 portable file hashes / 573 typed entries, and all five changed native library hashes against the runner receipt. Nine GUI suites and the unit suite passed; packaged, relocated and extracted installer payload each passed 900/900 vectors and 25/25 checks. Ten OSV advisory IDs remain across three source packages; applicability must be reviewed. [Candidate receipt](docs/qualification/post-release-assurance/linux-runtime-patch-candidate.json), [verification summary](docs/qualification/post-release-assurance/linux-runtime-patch-verification.json). The public v1.0.0 binaries remain unchanged.

Independent cryptographic review, redistribution/associated-source clearance, consumer ordinary-user installation scope, Windows signing and macOS notarisation remain open.

### Security and research scope

GOLD168 has undergone extensive mathematical, functional and implementation testing. No full-round cryptographic break has been identified in testing to date; known structural and reduced-round weaknesses remain. Independent review and runtime dependency clearance remain open. The 32 GiB physical filesystem qualification has passed on the Linux candidate. The C reference is not constant-time. Use generated or non-confidential data for qualification. Functional tests and CI builds do not establish cryptographic security. See [SECURITY.md](SECURITY.md) and the [claims register](desktop/handover/docs/CLAIMS_REGISTER.md).

## Build and qualification

### Run from source

Install CPython 3.11 or later with Tcl/Tk. From the repository root:

```sh
python -m pip install -r desktop/requirements-file.txt
python -B desktop/scripts/verify_package.py
python -B desktop/main.py
```

On Windows use `desktop/START-GOLD168.cmd` after installing the dependencies. For Linux and macOS see `desktop/start-gold168.sh`. Keep generated files outside `desktop/`: its SHA-256 manifest covers the entire tree. Do not edit the manifest merely to bypass an integrity failure. Git line-ending conversion is disabled to preserve those hashes.

### Tests and native builds

From `desktop/`, run `python -B -m unittest discover -s tests -v`. For complete GUI and unit suites use `python -B scripts/qualify_native_source.py /path/to/new/external/results` from a graphical session (Xvfb on headless Linux).

Open [GitHub Actions](https://github.com/claytonralph/Eva-Genesis-Gold168/actions) → **GOLD168 native qualification** → **Run workflow** and select jobs.

| Job | Purpose |
| --- | --- |
| Windows | Frozen standalone application and Inno Setup installer |
| Linux | Native portable bundle, DEB and physical capacity test |
| macOS | ARM64 native portable bundle and disk image |
| SDK | Python, Go and C integration checks |
| Dependency | Updated backend migration pilot |
| Lean | Mathematical formalisation compilation |

Workflow outputs are temporary CI artifacts. The owner-published v1.0.0 prototype prerelease contains the separately verified distribution assets. The release-candidate jobs pin and verify cryptography 51.0.1. The historical dependency pilot replays against the earlier source. Native builds remain manually dispatched; choose needed jobs explicitly. Changes to the main qualification workflow or its Lean audit helper automatically run the focused Lean gate, without rebuilding desktop packages. The workflow badge reflects the latest selected CI job set (the full release qualification evidence is linked above). Native jobs use CPython 3.14.11 and PyInstaller 6.22.3 on standard public runners; historical SDK and dependency paths keep their qualified toolchains. GUI availability, runner storage and toolchain installation can affect results.

### Repository structure

| Path | Contents |
| --- | --- |
| `desktop/` | Frozen application source, branding, specifications, Lean formalisation, white paper, tests and packaging scripts |
| `sdk/python/` | Python SDK, CLI and packaging metadata |
| `sdk/go/` | Go CLI adapter and integration tests |
| `sdk/c/` | C reference library, CMake install/export configuration and consumer example |
| `developer/` | Developer guide and known-answer vectors |
| `tools/windows-test-installer/` | Python-dependent graphical test installer and launcher source |
| `tools/windows-acceptance/` | Installed Windows application test runner |
| `tools/dependency-migration/` | Dependency comparison tools and generated public interoperability fixtures |
| `.github/workflows/` | Manually triggered native build and qualification jobs |

## VTM Labs ecosystem

<p align="center">
  <a href="https://vtmlabs.top/"><img src="https://img.shields.io/badge/Official%20website-VTM%20Labs-c8a65a?style=for-the-badge" alt="VTM Labs official website"></a>
  <a href="https://github.com/claytonralph"><img src="https://img.shields.io/badge/GitHub-Dr.%20Ralph%20Clayton-263c55?style=for-the-badge" alt="Dr. Ralph Clayton GitHub"></a>
</p>

| Project | Focus |
| --- | --- |
| [EVA-GENESIS GOLD168](https://github.com/claytonralph/Eva-Genesis-Gold168) | Symmetric architecture, file encryption and reference SDKs |
| [EVA-GALAXY GUARDIAN / FK-1](https://github.com/claytonralph/Eva-Galaxy) | Continuously renewed hybrid secure channels |
| [FK-1 Developer SDK](https://github.com/claytonralph/Eva-Galaxy-FK01) | Go library and Python integration |
| [EVA-GALAXY KEYFORGE](https://github.com/claytonralph/Eva-Galaxy-KEYFORGE) | Cryptographic randomness and entropy engineering |
| [EVA-GALAXY VAULT](https://github.com/claytonralph/EVA-Galaxy--VAULT) | Offline encrypted archives |
| [EVA-GALAXY FK1-Hyper](https://github.com/claytonralph/Eva-Galaxy-FK1-Hyper) | Related communications project |

Related FK-1 scientific publications: [Technical white paper on Zenodo](https://zenodo.org/records/24844622) · [Consolidated scientific research](https://zenodo.org/records/24853925). These publications concern FK-1, not GOLD168.

## Support VTM Labs

Support independent scientific research, open-source development and laboratory hardware acquisition.

<p align="center">
  <a href="#support-vtm-labs"><img src="https://img.shields.io/badge/Donate-Zcash%20%7C%20Bitcoin%20%7C%20Litecoin-c8a65a?style=for-the-badge" alt="Support VTM Labs"></a>
</p>

| Cryptocurrency | Donation address |
| --- | --- |
| Zcash (ZEC) | `t1g4FKjmc4jxvVKZVRYesgHjzryFJx7SwPE` |
| Bitcoin (BTC) | `bc1qtwyqjs53ea3hfhnwer49zag5w6wnqezf3rljxp` |
| Litecoin (LTC) | `ltc1qhsjqh3lt6uvg6h7upx959rkml070yk7ul99f9m` |

These are the donation addresses published by [EVA-GALAXY](https://github.com/claytonralph/Eva-Galaxy#support-vtm-labs). Use the corresponding native cryptocurrency network and verify the address before sending. Contributions are voluntary.

## Licence

Copyright 2026 Dr. Ralph Clayton / VTM Labs. The original GOLD168 source code and project documentation in this distribution are licensed under the [Apache License, Version 2.0](LICENSE) (SPDX: Apache-2.0). Third-party materials retain their own applicable licences and notices. Official branding remains reserved; no trademark permission is granted beyond Apache-2.0 section 6. See the [third-party inventory](desktop/licensing/README.md).

<p align="center">
  <img src="desktop/assets/gold168-mark-112.png" width="72" alt="GOLD168 official emblem"><br>
  <b>EVA-GENESIS · GOLD168</b><br>
  <a href="https://vtmlabs.top/">VTM Labs</a> · <a href="https://github.com/claytonralph/Eva-Galaxy">EVA-GALAXY</a> · <a href="https://github.com/claytonralph/Eva-Genesis-Gold168">GOLD168</a><br>
  © 2026 Dr. Ralph Clayton
</p>
