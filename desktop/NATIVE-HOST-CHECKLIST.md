# GOLD168 1.1 Prototype | native host handoff

Use a clean verified source extraction on a real graphical host. No automatic publication, package installation or signing.

## Windows
1. Use approved local CPython 3.11+ with Tcl/Tk, cryptography==51.0.1 (as pinned in `requirements-file.txt`), PyInstaller and Inno Setup 6. Double-click `BUILD-COMPLETE-WINDOWS.cmd`. Keep its console log and output folder, even if it fails.
2. Record actual manual installation, launch on a clean machine, G12/G20/G24 fixture execution, encrypt/decrypt roundtrip (generated data), wrong-password rejection, overwrite refusal, 100%/125%/150% scaling and uninstall results. See `packaging/windows/QUALIFY-WINDOWS.md`. Record Windows version, filesystem, screenshots and any failure.
3. Required capacity qualification run from verified source in PowerShell, with a new report path on a volume with at least 100 GiB free (sparse allocation is filesystem-dependent):
   `py -3 -B scripts/qualify_capacity.py D:\GOLD168-capacity-32.json --gib 32`
   A SKIP is not a pass. Do not use confidential files. Keep the report and console output.
4. Return the build output and logs (or just the failure log if build fails), capacity JSON if available, and manual evidence. Do not include passwords or private files.

## macOS
Run `sh packaging/unix/BUILD-PORTABLE.sh /new/external/output` on a real macOS host with approved local dependencies. This builds a PyInstaller onedir, not a signed/notarised DMG. Keep the preflight, source suite logs, `POSIX-PORTABLE-MANIFEST.json`, qualification JSONs (original and relocated), `posix-bundle-receipt.json`, `relocated-gate.json`, toolchain record and `GOLD168-1.1-Portable.tar.gz`. The POSIX archive preserves internal symbolic links; extract with a tar implementation that preserves links and executable permissions on a compatible filesystem. Do not convert to an ordinary ZIP. Manually check launch, scaling, file roundtrip, cancellation and permissions. Native packaging and notarisation remain separate gates.

## Gate boundary
Automated tests and checksums establish functional qualification, not cryptographic assurance. Rights clearance, independent file-engine/cipher assessment, native manual tests and remaining capacity qualification are still required. No publication is authorised by a passing host report.
