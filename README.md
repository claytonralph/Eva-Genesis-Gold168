# GOLD168 1.0 Prototype

**EVA-GENESIS · VTM Labs · Designed by Dr. Ralph Clayton**

GOLD168 is an offline desktop file-encryption application with G12, G20 and G24 profiles, authenticated file containers, a test-vector laboratory, and qualification tools. This repository contains source code and reproducibility materials, not a binary release.

## Repository structure

| Path | Contents |
| --- | --- |
| `desktop/` | Frozen desktop source, graphical assets, 900 vectors, specifications, Lean formalisation, white paper, tests and native packaging scripts |
| `sdk/python/` | Python SDK and CLI source, packaging metadata, integration checks |
| `sdk/go/` | Go CLI adapter and integration tests (local module namespace) |
| `sdk/c/` | C reference library, CMake install/export configuration and consumer example |
| `developer/` | Developer guide and known-answer vectors |
| `tools/windows-test-installer/` | Source of the Python-dependent graphical test installer and launcher |
| `tools/windows-acceptance/` | Installed Windows application test runner |
| `tools/dependency-migration/` | Dependency comparison tools and generated public interoperability fixtures |
| `.github/workflows/` | Manually triggered native build and qualification jobs |

## Run from source

Install CPython 3.11 or later with Tcl/Tk. From the repository root:

```sh
python -m pip install -r desktop/requirements-file.txt
python -B desktop/scripts/verify_package.py
python -B desktop/main.py
```

On Windows use `desktop/START-GOLD168.cmd` after installing the dependencies. For Linux and macOS see `desktop/start-gold168.sh`. Keep generated files outside `desktop/`: its SHA-256 manifest covers the entire tree. Do not edit the manifest merely to bypass an integrity failure. Git line-ending conversion is disabled to preserve those hashes.

## Tests and builds

From `desktop/`, run `python -B -m unittest discover -s tests -v`. For the complete GUI and unit suites use `python -B scripts/qualify_native_source.py /path/to/new/external/results` from a graphical session (Xvfb on headless Linux). See [native build instructions](desktop/NATIVE-HOST-CHECKLIST.md). SDK usage is documented in each SDK directory and [developer/README.md](developer/README.md).

GitHub Actions: open **Actions → GOLD168 native qualification → Run workflow** and select jobs. The Windows job builds a frozen standalone application and Inno Setup installer; Linux/macOS jobs build portable native bundles. Other jobs exercise SDKs, the dependency migration pilot and Lean. All outputs are temporary CI artifacts, not published GitHub Releases. No run is triggered automatically on push. Native jobs use the existing 46.0.4 functional control, not a security-cleared backend. The proposed 51.0.1 migration is a separate qualification job. GUI availability, runner storage and toolchain installation can affect results.

## Security and status

GOLD168 has undergone extensive mathematical, functional and implementation testing. No full-round cryptographic break has been identified in testing to date; known structural and reduced-round weaknesses remain. Independent review, dependency clearance and physical 32 GiB filesystem qualification remain open. The C reference is not constant-time. Use generated or non-confidential data for qualification. Functional tests and CI builds do not establish cryptographic security. See [SECURITY.md](SECURITY.md), [file format](desktop/FILE_FORMAT.md) and [scientific claims register](desktop/handover/docs/CLAIMS_REGISTER.md).

The Python-dependent test installer has been reported installed and running on a Windows PC; the standalone frozen installer, macOS build and complete native Windows suite are not yet qualified. No binaries or release assets are distributed here.

## Licensing

Copyright 2026 Dr. Ralph Clayton / VTM Labs. The original GOLD168 source code and project documentation in this distribution are licensed under the Apache License, Version 2.0 (SPDX: Apache-2.0). Third-party materials retain their own applicable licences and notices. Official branding remains reserved; no trademark permission is granted beyond Apache-2.0 section 6. See [LICENSE](LICENSE) and [third-party inventory](desktop/licensing/README.md). No registry publishing is configured. The Go module remains `gold168.local/sdk` until a public module namespace is deliberately adopted.
