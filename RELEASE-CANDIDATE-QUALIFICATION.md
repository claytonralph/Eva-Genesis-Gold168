# GOLD168 1.0 Prototype | release-candidate qualification

## Latest publication status | 19 December 2026

**The owner published [GOLD168 v1.0.0 Prototype](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/tag/v1.0.0) as a public GitHub prerelease** at 2026-12-19T13:36:07Z. The `v1.0.0` Git tag resolves to the exact source archive baseline `1f65d5575e87f80b70cf9243bc2a682229fa13c9`. All 18 release assets are uploaded; their names and all 18 GitHub-reported SHA-256 digests match the locally recalculated hashes of the prepared flat release kit, with no missing or mismatched assets. [Machine-readable publication receipt](docs/qualification/public-release-v1.0.0.json).

The publication decision supersedes earlier HOLD statements **only as a record of what was published**, not as evidence that any gate was resolved. Signing/notarisation, third-party redistribution compliance, independent cryptographic security review and ordinary consumer installation scope remain open. The prerelease assets are unchanged qualified prototype bytes; the in-package checklist and older reports retain their original historical snapshots. Subsequent registry publication passed on 19 December 2026:

| Public package / gate | Verified result |
| --- | --- |
| [Python SDK 1.0.0 (PyPI)](https://pypi.org/project/gold168/1.0.0/) | Both original qualified distribution hashes match; Trusted Publishing, fresh install, `pip check`, 900/900 vectors (300/profile). [Runner](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50496674318) · [Receipt](docs/qualification/python-module-publication-v1.0.0.json) |
| [Go SDK v1.0.0 (pkg.go.dev)](https://pkg.go.dev/github.com/claytonralph/Eva-Genesis-Gold168/sdk/go@v1.0.0) | Exact qualified source tag, public proxy and checksum database verification, clean consumer build. [Runner](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50496449767) · [Receipt](docs/qualification/go-module-publication-v1.0.0.json) |
| Main-branch formalisation | Lean 4.37.0: 17 build jobs; 61/61 named theorems audited (46 standard-kernel-only or no axioms; 15 compiler-native assumptions). [Runner](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50494895437) · [Receipt](docs/qualification/main-lean-audit.json) |

The Go module uses the installed Python CLI. Registry publication and testing do not change the remaining gates.


Dr. Ralph Clayton · VTM Labs · Apache-2.0 · 18 December 2026

**Historical checkpoint: functional candidate passed native packaging; public binary publication was pending at that time.** The original cipher, file format and mathematical reference are unchanged. The previous 46.0.4 backend is a historical control, not the distribution backend. The candidate pins cryptography 51.0.1 and verifies the selected upstream wheel digest and installed payload match.

## Historical frozen CPython 3.12 candidate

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
- Go CLI adapter: `github.com/claytonralph/Eva-Genesis-Gold168/sdk/go`; two integration tests passed. Versioned Go tag and PyPI publication were pending at this historical checkpoint; both have since been verified above.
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
5. Lean 4.15.0 toolchain provision succeeded. A targeted diagnostic run [50333100591](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50333100591) captured a stack overflow while elaborating `Gold168.Basic` (Lean exit 134). This historical Lean 4.15.0 run did not compile. See the successful Lean 4.37.0 successor below.
6. At this historical checkpoint, GitHub Releases, PyPI and Go versions were not yet published (see the current publication status above). CI artifacts alone do not constitute a release. Do not use confidential data for qualification.


## Runtime modernisation | 18 December 2026

The frozen desktop source and cryptography 51.0.1 wheel pins are unchanged. A separate qualification branch uses CPython 3.14.11 and PyInstaller 6.22.3; the original CPython 3.12 artifacts above are historical controls. [Native run 50335235733](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50335235733), commit `44bcdfb7ebd533a384a255eda85f7efb79a4e1a4`.

| Platform | Native and packaged tests | Independently checked archive | Standard-library OpenSSL | Tcl patch level |
| --- | --- | --- | --- | --- |
| Windows x64 | Unit + 9 GUI suites; 900/900 vectors, 25/25 checks; graphical installer compiled | 184 files, every SHA-256 matched | 3.5.10 | 9.0.5 |
| Linux x64 | Unit + 9 GUI suites; 900/900 vectors, 25/25 checks original/relocated/extracted DEB | 495 files, 573 typed entries | 3.0.13 (Ubuntu revision 3.0.13-0ubuntu3.16 in bundled libcrypto compiler string) | 8.6.14 |
| macOS ARM64 | Unit + 9 GUI suites; 900/900 vectors, 25/25 checks original/relocated/mounted DMG | 370 files, 457 typed entries | 3.5.10 | 9.0.5 |

All six downloaded native binary and evidence archives matched their GitHub artifact SHA-256. Portable file manifests, fixture membership and report-to-reference binding were independently verified; each runtime inventory records cryptography OpenSSL 4.1.1. Ubuntu lists [3.0.13-0ubuntu3.16 as its Noble security package](https://packages.ubuntu.com/noble/openssl); this is specific patch provenance, not a comprehensive vulnerability or licence clearance. The Tcl/Tk and linked native component notice reconciliation remains open.

Current installer SHA-256:
- Windows: `21e1899f0a44d8a666535e0391b0face83d20690f3e0ff5e1783c1854cf22c9a`.
- Linux: `0efd59858f4222638ff9193c4bc02ca410944097bf37a1963b7aabdfea940d2b`.
- macOS: `b3729abbbf2151233e9ed6c23e4f815b2ced7d0d76315239ccd2c941fd6f4eef`.

[Graphical Windows acceptance kit](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50336254971/artifacts/17244652347): assembled without recompilation from the exact verified installer and 184-file manifest; the artifact SHA-256, installer SHA-256 and inner manifest SHA-256 were checked. Run on a clean Windows x64 standard-user machine. Do not disable security controls. The user returned installed qualification receipts and confirmed that everything worked. **Installed application acceptance: PASS** (user-operated test, exact installer SHA-256, 184/184 installed payload hashes, 900/900 fixture vectors and 25/25 named installed GUI checks). The installed report was independently validated against the native manifest and expected fixture membership. [Verified summary](docs/qualification/windows-acceptance-runtime314.json). A separate filled-in manual checklist was not returned; standard-user/no-Python environment details and uninstall are not individually documented.

The physical 32 GiB test for this modernised runtime has completed: **PASS**. Input and restored data were both 34,359,738,368 bytes and all three SHA-256 values (original, post-operation source, restored) matched. G20 encryption 168.295 s; decryption 237.208 s. Sparse generated input; fully written encrypted/restored output. [Verified capacity receipt](docs/qualification/capacity-32gib-runtime314.json) ([artifact](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50335235733/artifacts/17245390423)). The earlier runtime retains its separate PASS result.

Lean: [128 MiB stack build](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50335235733), [1 GiB stack attempt](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50335540106), [verbatim prefix diagnostic](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50335947090), [stricter recursion limit diagnostic](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50336415633). Historical legacy-toolchain diagnostic: the full build exited 134 in Gold168.Basic, and the prefix diagnostic captured kernel deep recursion on the first bounded-check definition. No proof statements, tactics, original cipher or frozen source were changed.

At that historical checkpoint, public binary publication remained on HOLD: Windows installed acceptance had passed, but the separately undocumented manual environment/uninstall details, consumer clean-machine scope beyond the now-passed hosted Linux/macOS installation tests, redistribution notice reconciliation, independent cryptographic/security review, signing/authenticity, formalisation and final distribution decisions remain open. The native package artifacts are temporary acceptance candidates; no release tag or package-registry publication is implied.


## Remaining gate runner batch | 18 December 2026

[GitHub Actions run 50396431543](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50396431543), commit `2379197154f34cf659a1113a5738d47dace3da91`: no application rebuilt; exact prior installer, archive and manifest hashes checked before installed acceptance.

- **Linux installed acceptance PASS:** real DEB installation on Ubuntu 24.04, GUI under non-root runner UID, all 900 vectors, 25 installed checks, 495 regular files / 573 typed entries, launcher and icon, removal with dpkg. [Verified summary](docs/qualification/linux-x64-installed-acceptance.json).
- **macOS ARM64 installed acceptance PASS:** verified DMG, copy to user Applications, normal LaunchServices launch, all 900 vectors, 25 installed checks, 370 regular files / 457 typed entries and removal. [Verified summary](docs/qualification/macos-arm64-installed-acceptance.json). Code-sign verification failed (exit 1, unsigned); Gatekeeper rejected the app (exit 3, no usable signature). No security settings were changed. Successful hosted installation does not establish signed/notarised consumer distribution.
- **Python advisory scan:** 12 exact recorded package versions queried against both OSV and version-specific PyPI JSON. No active advisories returned and no release had all files yanked at scan time. [Verified scan](docs/qualification/python-advisories.json). This is not a native dependency audit or independent cryptographic assurance.
- **Linux native notice comparison:** 25 of 27 top-level native shared-library files matched byte-for-byte to installed Ubuntu package files; corresponding 23 unique vendor notices retained under [Linux notice evidence](docs/qualification/linux-native-notices/). Each matching file SHA-256 and notice hash independently checked against the candidate and receipt. The two unmatched items were the CFFI extension and CPython shared library, whose separate Python distribution notices/provenance still require reconciliation. This is evidence collection, not final legal clearance.
- **Lean:** the newer pinned Lean 4.37.0 installed successfully but the first action stopped before proof compilation because the staging Lake manifest was absent. [Isolated retry with an explicit empty dependency manifest](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50396663470) was launched; no proof statements changed. This retry and the subsequent expanded audit passed; see the successor record below.

Independent security review, full platform redistribution notices, signing/authenticity and final public distribution gates remain open. Formalisation was later qualified as recorded below. At that checkpoint, no GitHub release or SDK registry version had been published.


## Full formalisation and runtime provenance | 18 December 2026

- [Unchanged Lean 4.37.0 proof build and initial 25-statement audit](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50396663470): 17 build jobs passed. The exact original proof sources were staged with a dependency-free Lake manifest and modern pinned toolchain; no theorem body was altered.
- [Full 61-theorem audit](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50398004552): all 61 original named theorem declarations compiled and were audited. 46 depend only on standard kernel axioms (or none); 15 depend on compiler-generated native computation axioms. None depend on `sorryAx`. [Machine-readable audit](docs/qualification/lean-437/axioms-all.json), [compiler build log](docs/qualification/lean-437/build.log) and [axiom log](docs/qualification/lean-437/axioms-all.log). This proves the stated formal properties subject to their assumptions, not the security of the complete cipher.
- [Runtime provenance batch](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50397780937): all four jobs passed the evidence collection procedures. Linux: 43 scoped native files exactly match pinned CPython 3.14.11 or dependency-wheel bytes, combined with the 25 Ubuntu host-package matches in the prior report for 68/68 scoped native files. The previously unmatched CFFI extension and libpython are resolved. The scope covers the inventory in the evidence, not all redistribution obligations.
- [Native provenance follow-up](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50398448937): macOS ARM64 50/50 scoped native files matched all file-backed Mach-O section contents against corresponding pinned host/wheel sources; load commands, signatures and packaging metadata are not covered by this comparison and no whole-file identity is claimed. Windows: 26/70 scoped native files match exact bytes; 44 Microsoft runtime components remain unmatched to exact SDK redistributables. The evidence includes Authenticode inspection, which does not establish redistribution rights.
- [Upstream notice provenance](docs/qualification/runtime-provenance/upstream/upstream-notice-provenance.json): seven upstream tagged blobs verified by Git SHA-1, including official CPython 3.14.11, OpenSSL 3.5.10, Tcl 9.0.5 and Tk 9.0.5 licence texts plus CPython build configuration sources. These notices are evidence, not a modification to the frozen candidate or a completed licence clearance. Associated-source obligations, final in-package notice placement and Microsoft redistribution terms still require completion.
- [Native inventory and notices](docs/qualification/runtime-provenance/). The candidate binary hashes remain unchanged. 

**Disposition:** Formalisation gate PASS for the stated 61 theorems and identified assumptions. Linux and macOS scoped native provenance PASS at their respective byte/section levels. Windows Microsoft redistributable byte provenance and distribution rights remain open. Independent cryptographic review, final redistribution compliance, ordinary consumer installation scope and signing/authenticity remain gates; unsigned macOS Gatekeeper rejection is documented. At this historical checkpoint, public release and registry publication were on HOLD; see latest publication status above.

## Consolidated handoff

[Verification run 50399391151](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50399391151) passed. [Source and SDK/developer kit artifact](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50399391151/artifacts/17272087895) has SHA-256 `6ba070473da6e892d6f791690d11f8d51b8edda3a5b1e17b3964157677877cfb`; downloaded artifact ZIP integrity and all 94 internal SHA-256 manifest entries independently checked. All six exact prior desktop packages and the qualified SDK archive were retrieved and rehashed, matching 7/7 expected hashes; [input receipt](docs/qualification/qualified-inputs-handoff.json). Source archive is pinned to `1f65d5575e87f80b70cf9243bc2a682229fa13c9`. Held application binaries were not duplicated. No public release or SDK registry upload was performed in that handoff batch; the owner subsequently published the prototype as recorded above.

## Native SDK completion | 19 December 2026

All three supported platforms now have native functional SDK qualification: Windows x64, Linux x64 and macOS ARM64. The existing immutable Python wheel was installed on the additional targets; all 900 fixture vectors per target and bidirectional interoperability for G12/G20/G24 passed. The two Go adapter integration tests passed on each platform. The C static and shared reference libraries were built, installed, relocated and consumed by independent CMake projects on all three platforms; 1,800 comparisons per platform passed (5,400 total). OpenSSL is an external dependency, not newly bundled in the C SDK.

- [Windows and macOS C SDK qualification](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50489350259)
- [Windows C SDK static/shared package](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50489350259/artifacts/17310532900)
- [macOS ARM64 C SDK static/shared package](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50489350259/artifacts/17310481306)
- [Windows Python and Go acceptance](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50489746685/artifacts/17310626421)
- [macOS Python and Go acceptance](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50489909821/artifacts/17309723883)
- [Machine-readable SDK completion receipt](docs/qualification/full-release-sdk-completion.json)

The first macOS Python/Go job passed its Python tests but lacked a Go executable; a targeted retry provisioned pinned Go 1.26.12 and passed. Application binaries and the published candidate wheel bytes were unchanged. Signing/notarisation, final redistribution compliance and independent cryptographic security review remain open; the full kit was prepared at this checkpoint and the owner subsequently published the prototype prerelease as recorded above.



## Post-release assurance | 19 December 2026

The public v1.0.0 prototype release remains unchanged. These are additional assurance results on the released bytes and frozen implementation; they are not independent certification.

- [Initial assurance run](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50521724871): three exact released portable archives inventoried; 84/84 bundled notice hashes (Windows 29, Linux 27, macOS 28) and 188/188 scoped native file hashes (70, 68, 50 respectively) recorded and checked. [Component inventory](docs/qualification/post-release-assurance/release-component-inventory.json).
- **Windows native byte provenance: 70/70 scoped files.** The 44 previously unmatched Microsoft UCRT components now match exact bytes from official Microsoft Windows SDK NuGet package 10.0.26100.1742; package signature verification exited successfully. [Receipt](docs/qualification/post-release-assurance/windows-ucrt-nuget-provenance.json). This resolves scoped technical provenance, not permission to redistribute.
- **Native dependency advisories: OPEN.** Exact Ubuntu source package versions shipped in the Linux portable release were queried against OSV; 4 of 23 returned findings (expat, gcc-14, libzstd, openssl). [Scan](docs/qualification/post-release-assurance/ubuntu-native-advisories.json). The [targeted triage](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50522074947) identified newer official Ubuntu package candidates for all four; some advisories have no recorded fixed version. [Triage](docs/qualification/post-release-assurance/ubuntu-native-advisory-triage.json). Source-package matching is not a determination of runtime exploitability. The existing public binaries have not been patched. 
- **C and Go implementation checks: PASS on targeted retry.** 205/205 frozen source integrity entries, 3,600 forward/inverse C comparisons including in-place calls, eight rejection checks; AddressSanitizer/UndefinedBehaviorSanitizer reported no failures; Clang static analysis emitted no diagnostics; both Go integration tests passed with the race detector. [Runner](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50522074947), [C log](docs/qualification/post-release-assurance/c-asan-ubsan.log), [Go log](docs/qualification/post-release-assurance/go-race.log). This does not establish constant-time behaviour or security of the cipher.
- **Windows clean, ordinary-user installation: OPEN.** The original hosted retry and alternate profile provisioning attempt could not initialise a fresh standard-user profile, before the actual installation. The existing user-operated Windows installation acceptance remains valid for its documented scope. 
- [Focused remediation candidate](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50522468532): alternate hosted Windows image with a limited account and a Linux-only patched runtime candidate under qualification. This does not change or republish v1.0.0.

**Linux remediation candidate: PASS (unpublished).** The focused run built a new portable archive and Debian package with four updated Ubuntu binary packages. Independently downloaded both artifacts, verified GitHub ZIP SHA-256 values, both binary SHA-256 values, all 495 portable file hashes / 573 typed entries, and all five changed native library hashes against the runner receipt. Nine GUI suites and the unit suite passed; packaged, relocated and extracted installer payload each passed 900/900 vectors and 25/25 checks. Ten OSV advisory IDs remain across three source packages; applicability must be reviewed. [Candidate receipt](docs/qualification/post-release-assurance/linux-runtime-patch-candidate.json), [verification summary](docs/qualification/post-release-assurance/linux-runtime-patch-verification.json). The public v1.0.0 binaries remain unchanged.

Independent cryptographic review, redistribution/associated-source clearance, consumer ordinary-user installation scope, Windows signing and macOS notarisation remain open.
