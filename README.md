# EVA-GENESIS | GOLD168

<p align="center">
  <img src="docs/media/gold168-banner.svg" alt="EVA-GENESIS GOLD168 1.0 Prototype — Designed by Dr. Ralph Clayton, VTM Labs" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-c8a65a?style=flat-square" alt="Apache 2.0"></a>
  <a href="#gold168-desktop"><img src="https://img.shields.io/badge/GOLD168-1.0%20Prototype-c8a65a?style=flat-square" alt="1.0 Prototype"></a>
  <a href="#developer-sdk"><img src="https://img.shields.io/badge/SDK-Python%20%7C%20Go%20%7C%20C-263c55?style=flat-square" alt="Python, Go, C SDKs"></a>
  <a href="desktop/docs/GOLD168-WHITE-PAPER.pdf"><img src="https://img.shields.io/badge/White%20paper-PDF-c8a65a?style=flat-square" alt="White paper"></a>
  <a href="https://github.com/claytonralph/Eva-Genesis-Gold168/actions"><img src="https://github.com/claytonralph/Eva-Genesis-Gold168/actions/workflows/native-qualification.yml/badge.svg" alt="Native qualification workflow status"></a>
</p>

<p align="center">
  <a href="#gold168-desktop">Desktop</a> · <a href="#architecture">Technology</a> · <a href="#developer-sdk">SDK</a> · <a href="#scientific-research">Research</a> · <a href="#engineering-evidence">Evidence</a> · <a href="#build-and-qualification">Build</a> · <a href="#vtm-labs-ecosystem">Ecosystem</a> · <a href="#support-vtm-labs">Donate</a>
</p>

**GOLD168 is an experimental symmetric cryptographic architecture and offline desktop file-encryption application, with a 168-bit block permutation, three round profiles and a hybrid authenticated file container.** The project brings together mathematical specifications, reproducible reference implementations, developer SDKs and a graphical application for practical evaluation.

Original architecture, invention and development: **Dr. Ralph Clayton | [VTM Labs](https://vtmlabs.top/)**.

## GOLD168 desktop

<p align="center">
  <a href="desktop/qualification/files-linux.png"><img src="desktop/qualification/files-linux.png" alt="Actual GOLD168 file encryption workspace on Linux" width="100%"></a>
</p>

<p align="center"><em>Recorded GOLD168 desktop application capture.</em></p>

| Capability | Description |
| --- | --- |
| File encryption and decryption | Offline single-file workflow using the authenticated G168FILE v1 container |
| Profiles | G12, G20 and G24, with G20 as the interface default |
| Password protection | scrypt key derivation, random per-file seed and authenticated wrapping |
| File handling | Progress, cancellation, no-clobber output publication and a 32 GiB format limit |
| Fixture laboratory | 900 recorded known-answer vectors with reference comparisons |
| Qualification and evidence | Built-in checks, report export, evidence library and settings |

<table>
<tr><td width="50%"><a href="desktop/qualification/fixtures-linux.png"><img src="desktop/qualification/fixtures-linux.png" alt="Actual fixture laboratory"></a></td><td width="50%"><a href="desktop/qualification/qualification-linux.png"><img src="desktop/qualification/qualification-linux.png" alt="Actual qualification workspace"></a></td></tr>
<tr><td align="center"><b>Fixture laboratory</b></td><td align="center"><b>Qualification workspace</b></td></tr>
</table>

### Availability

This is the public **source repository** for GOLD168 1.0 Prototype. Native release-candidate applications were rebuilt on standard public GitHub-hosted runners with CPython 3.14.11, PyInstaller 6.22.3 and the hash-pinned cryptography 51.0.1 backend. The Windows graphical installer and portable bundle, Linux DEB and portable bundle, and macOS ARM64 DMG and portable bundle passed automated functional qualification. The artifacts below are genuine, temporary GitHub Actions outputs for acceptance testing, **not a published release**.

| Platform | Candidate artifact | Qualification |
| --- | --- | --- |
| Windows x64 | [Graphical installer + portable ZIP](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50335235733/artifacts/17244760105) | Native and installed GUI: 900/900 vectors, 25/25 checks; 184/184 installed file hashes |
| Linux x64 | [DEB + portable tar.gz](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50335235733/artifacts/17244068005) | Native, relocated and installed DEB qualification; launcher and uninstall passed |
| macOS ARM64 | [DMG + portable tar.gz](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50335235733/artifacts/17243943414) | Native, mounted and user Applications installation; LaunchServices and removal passed (unsigned) |
| SDKs | [Python wheel/sdist and Linux C distribution evidence](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50331440522/artifacts/17241029630) | Python desktop interoperability, Go adapter tests and C static/shared consumer tests |

[Windows graphical installer acceptance kit](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50336254971/artifacts/17244652347) (download and extract; use a clean standard-user test machine; unsigned candidate, not a release).

[Consolidated source and SDK/developer-kit candidate handoff](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50399391151/artifacts/17272087895) (SHA-256 verified; 94/94 internal files checked, all six application assets and SDK archive independently rehashed; application files remain at the platform links above).

[Exact candidate qualification record](RELEASE-CANDIDATE-QUALIFICATION.md). GitHub Actions artifacts expire and may require a signed-in GitHub account. Windows installed acceptance passed with user confirmation and verified receipts; Linux and macOS also passed hosted installation/removal; consumer signing, remaining runtime security and redistribution review remain release gates.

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

[Specification 1.1](desktop/handover/docs/SPECIFICATION_1.1.md) · [Original reference specification](desktop/handover/reference/SPECIFICATION.md) · [G168FILE v1](desktop/FILE_FORMAT.md)

## Developer SDK

| Module | Purpose | Documentation |
| --- | --- | --- |
| Python | File-encryption SDK, command-line interface and package source | [Python SDK](sdk/python/README.md) |
| Go | CLI-backed integration adapter | [Go SDK](sdk/go/README.md) |
| C | Raw-block reference library, static/shared CMake package | [C SDK](sdk/c/README.md) |
| Developer kit | Integration guide and generated known-answer vectors | [Developer guide](developer/README.md) |

### Python

From the repository root, with CPython 3.11 or later:

```sh
python -m pip install ./sdk/python
python -m gold168 --help
```

The Python SDK is available here as source. Registry publication is not configured.

### Go

Install the Python SDK and set `GOLD168_PYTHON` to that interpreter. From `sdk/go`:

```sh
go test -v ./...
```

The Go adapter uses the Python CLI, not an independent cipher implementation. The repository module namespace is `github.com/claytonralph/Eva-Genesis-Gold168/sdk/go`. A versioned Go module requires a verified `sdk/go/v1.0.0` tag; registry availability is not yet claimed.

### C / CMake

With CMake and OpenSSL development headers:

```sh
cmake -S sdk/c -B /path/to/build -DCMAKE_BUILD_TYPE=Release
cmake --build /path/to/build
ctest --test-dir /path/to/build --output-on-failure
```

The C module implements the raw-block reference; it is not the authenticated file container. See the [C SDK guide](sdk/c/README.md) for shared/static installation and external consumer builds.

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

The current hosted candidate qualification is shown above. The [CPython 3.14.11 / PyInstaller 6.22.3 modernisation run](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50335235733) passed all three automated native package builds, independently verified portable manifests and the same GUI/vector gates. Windows/macOS now report stdlib OpenSSL 3.5.10; bundled Linux OpenSSL identifies Ubuntu source package revision 3.0.13-0ubuntu3.16. Windows installed acceptance now has a [verified receipt summary](docs/qualification/windows-acceptance-runtime314.json); the separately undocumented manual environment/uninstall details, consumer clean-machine scope beyond the hosted installs, signing, runtime notices and independent security review remain open. The upgraded runtime also passed the [physical 32 GiB generated-file qualification](docs/qualification/capacity-32gib-runtime314.json). Hosted control builds also passed: [Windows native run](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/49627517687) (nine GUI suites, 900 vectors, 25 packaged checks, 1,069 portable files); [Linux/macOS native and SDK run](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50330221901) (both native builds, Python SDK interoperability, two Go tests, four CMake tests and 1,800 C comparisons). The latter run also successfully tested the candidate cryptography 51.0.1 backend on original source. Lean setup failed before compilation. The upgraded 51.0.1 candidate then passed the native application build and packaging jobs for all three target platforms, and the updated SDK qualification. The [physical 32 GiB Linux generated-file test](docs/qualification/capacity-32gib-candidate.json) passed (sparse input, fully written ciphertext and restored output; source and restored SHA-256 matched). Dedicated Lean diagnostics identified kernel deep recursion at the initial bounded-check definitions and a stack overflow in `Gold168.Basic`, even with increased stack and a stricter recursion limit; the legacy compiler attempts were superseded by the successful Lean 4.37.0 full proof build and 61-theorem axiom audit. These are functional, not security, results. See the [repository validation record](REPOSITORY-VALIDATION.md), [desktop qualification report](desktop/QUALIFICATION_REPORT.md) and [GUI qualification](desktop/GUI_FINAL_QUALIFICATION.md) for scope and historical evidence.

## Native SDK completion | 19 December 2026

All three supported platforms now have native functional SDK qualification: Windows x64, Linux x64 and macOS ARM64. The existing immutable Python wheel was installed on the additional targets; all 900 fixture vectors per target and bidirectional interoperability for G12/G20/G24 passed. The two Go adapter integration tests passed on each platform. The C static and shared reference libraries were built, installed, relocated and consumed by independent CMake projects on all three platforms; 1,800 comparisons per platform passed (5,400 total). OpenSSL is an external dependency, not newly bundled in the C SDK.

- [Windows and macOS C SDK qualification](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50489350259)
- [Windows C SDK static/shared package](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50489350259/artifacts/17310532900)
- [macOS ARM64 C SDK static/shared package](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50489350259/artifacts/17310481306)
- [Windows Python and Go acceptance](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50489746685/artifacts/17310626421)
- [macOS Python and Go acceptance](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50489909821/artifacts/17309723883)
- [Machine-readable SDK completion receipt](docs/qualification/full-release-sdk-completion.json)

The first macOS Python/Go job passed its Python tests but lacked a Go executable; a targeted retry provisioned pinned Go 1.26.12 and passed. Application binaries and the published candidate wheel bytes were unchanged. Signing/notarisation, final redistribution compliance and independent cryptographic security review remain open; the full release kit is prepared, not permanent public release publication.

### Latest formalisation and runtime provenance

- [Lean 4.37.0 full axiom audit](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50398004552): all 61 original named theorems compiled and passed audit; 46 use only standard kernel axioms, 15 use compiler-dependent native computation. No `sorryAx`. [Audit evidence](docs/qualification/lean-437/axioms-all.json).
- [Runtime provenance](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50397780937) and [native follow-up](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50398448937): 68/68 scoped Linux native files match the pinned Python/wheel or Ubuntu provider bytes; 50/50 scoped macOS ARM64 native files match all file-backed Mach-O section contents (not whole-file identity); Windows 26/70 full-byte matches, with 44 Microsoft runtime files not yet matched to exact redistribution sources.
- [Upstream notices](docs/qualification/runtime-provenance/): verified upstream OpenSSL 3.5.10, Tcl/Tk 9.0.5 and CPython 3.14.11 licence text provenance. Final bundled notice placement, corresponding-source obligations and Microsoft redistribution rights remain open. Signing, independent cryptographic review and final publication remain on hold.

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

All outputs are temporary CI artifacts, not published GitHub Releases. The release-candidate jobs pin and verify cryptography 51.0.1. The historical dependency pilot replays against the earlier source. Main is manually dispatched only; choose needed jobs explicitly. Native jobs use CPython 3.14.11 and PyInstaller 6.22.3 on standard public runners; historical SDK and dependency paths keep their qualified toolchains. GUI availability, runner storage and toolchain installation can affect results.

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
