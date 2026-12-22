# GOLD168 1.1 Prototype (development candidate)

The published v1.0.0 release writes/reads v1 only. This candidate writes v2 and reads v1/v2; v2 files cannot be opened by v1.0.0. Previous qualification reports describe previous builds, not this candidate.
**EVA-GENESIS · VTM Labs · Designed by Dr. Ralph Clayton**

GOLD168 is an offline desktop file-encryption suite with a modern navy and gold interface, G12/G20/G24 profiles, a test-vector laboratory, qualification dashboard and searchable documentation. No account or activation is required.

## Security statement
GOLD168 has undergone extensive mathematical, functional and implementation testing. No full-round cryptographic break has been identified in our testing to date. We welcome independent third-party review of the cryptographic architecture and source code.

## Start
- Windows source edition: extract the complete folder; install Python 3.11+ with Tcl/Tk and `py -3 -m pip install -r requirements-file.txt`, then double-click `START-GOLD168.cmd`.
- Linux/macOS source edition: install Python 3.11+, Tcl/Tk and `python3 -m pip install -r requirements-file.txt`; run `sh start-gold168.sh`.
- Linux x64 runtime: extract the separate Linux archive and run `sh START-GOLD168.sh`; compatible host libraries and Tcl/Tk are needed, but an installed Python is not.

## File workspace
Choose Encrypt or Decrypt, select an input file and a new destination, enter the password and start. Encryption requires a password of at least 12 characters. The original file is retained and existing outputs are not overwritten. G168FILE v2 uses GOLD168 key wrapping and AES-256-GCM for authenticated file data and records its scrypt settings in the header; v1 files from v1.0.0 still decrypt. The designed per-file limit is 32 GiB; 12 GiB was qualified using a generated sparse input (all logical bytes processed). See `FILE_FORMAT.md` for the exact format.

## Tools
- Browse 900 recorded test vectors and verify forward, inverse and expanded-key values.
- Run full or profile-specific qualification; export JSON and CSV.
- View specification 1.0, documentation-only revision 1.1, proofs and qualification records.
- Set display preferences, search documents and copy selected documentation.
- The companion Developer Kit provides a Python wheel/CLI, Go process adapter, C reference module, source examples and SDK qualification.

## Build and verify
`python -B scripts/verify_package.py` checks source package membership and SHA-256. `python -B -m unittest discover -s tests -v` runs unit tests. The GUI requires a graphical session; `python -B main.py --qualification-report /external/new.json` runs the desktop checks. Windows builders: `BUILD-COMPLETE-WINDOWS.cmd` with CPython, Tk, cryptography, PyInstaller and Inno Setup installed. Native Windows and macOS binaries are not in this candidate. See `packaging/windows/QUALIFY-WINDOWS.md` and `packaging/unix/` for instructions. Keep generated outputs outside the source tree.

## Documentation
`docs/GOLD168-WHITE-PAPER.pdf` is the updated paper. `handover/reference/` contains the unchanged reference and `handover/docs/` contains selected specification 1.1 materials; `docs/lean/` contains uncompiled formalisation sources. `RELEASE_RECORD.md` records actual qualification, licence status and outstanding platform work. The original archive is retained separately; this curated distribution does not include private campaign histories.
