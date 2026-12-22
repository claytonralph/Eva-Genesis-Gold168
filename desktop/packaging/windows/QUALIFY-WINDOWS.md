# Windows native qualification — not yet executed

Run from a pristine extracted package on a real Windows desktop. Use approved local copies of Python 3.11+ with Tk, PyInstaller and Inno Setup; record exact versions and hashes. The build recipe performs no downloads and is not a claim of a reproducible Windows binary. Review dependency licences before redistribution.

Quick option: double-click `BUILD-AND-QUALIFY-WINDOWS.cmd` from the verified extraction. Requires approved local build dependencies, does not download them, and logs the result in your user profile. If PowerShell policy blocks execution, review the script and follow your organisation’s approved local script policy.

1. Verify the source manifest with `py -3 -B scripts/verify_package.py`.
2. Open PowerShell and run `& .\packaging\windows\BUILD-WINDOWS.ps1 -OutputDirectory "$env:USERPROFILE\GOLD168-build"` (choose a new directory outside the source). Retain console logs and build-toolchain.json. This runs model, GUI regression, POLARIS error-path, smoke and polish checks, then attempts an actual packaged GUI qualification, 900 real fixtures, manifest and verified portable ZIP. A PASS does not replace the manual checks below.
3. Launch `dist\GOLD168\GOLD168.exe` from that output folder, with the accompanying `_internal` directory intact. No separate Python should be needed by the target. Confirm this on a clean Windows machine without Python.
4. Run all 900 fixtures in the packaged GUI. Export the JSON outside the app, confirm 900 passed/0 failed, compare it to the Linux export. Repeat the run, stop it, switch pages, confirm run status retained. Check G12/G20/G24 single-fixture and profile runs, all 12 evidence documents, About, persistence after restart, and 1000x770 / 900x600 large-text layout at 100% and 125%/150% display scaling. Record screenshots, Windows version, scaling, and any failures. No network activity is required.
5. Only after portable qualification, use `BUILD-INSTALLER.ps1 -BuildDirectory <build-folder> -InnoCompiler <path-to-ISCC.exe>` (from `packaging/windows`) to verify the bundle and compile the installer. This recipe is not compiled in the Linux qualification host.
6. Install as a standard user, launch from Start and optional desktop shortcut, repeat fixture and export checks, uninstall, check no program files remain. Display preferences are intentionally retained in the user profile. Verify hashes of delivered files and retain installation logs. Repeat build under identical recorded toolchain; compare outputs and document differences. Sign only after licensing and authorisation gates.

Status: Windows EXE, installer and physical native tests PENDING. macOS native qualification PENDING. Public release HOLD.

DISTRIBUTION FINALIS: the build now snapshots the bundle before executable qualification and validates all 900 individual results, reference/corpus digests and unchanged bundle membership before archiving. The installer script reruns the gate before and after compilation. These are integrity checks, not signatures or native execution evidence. Retain `bundle-gate.json` and the pre-run manifest. Use only the gated installer workflow.

File workspace update: install the approved `cryptography` dependency listed in requirements-file.txt on the build host. The packaged report now requires both an actual generated-file roundtrip and wrong-password rejection. During manual native and installer qualification, also encrypt and decrypt a user-created test file via the File encryption page; compare SHA-256, check a wrong password and confirm existing destinations are preserved. Test on a clean Windows NTFS location; the new format relies on atomic no-clobber hard-link publication. Do not use real confidential files for qualification.

## Consolidated build
Double-click `BUILD-COMPLETE-WINDOWS.cmd` to run the portable build and gated installer compilation in sequence. It detects Inno Setup 6 in common local installation paths, or accepts the full `ISCC.exe` path as its first argument. No downloads are performed. A successful build still requires the manual installation and clean-machine checks above. The standalone installer name is `GOLD168-1.1-Prototype-Setup.exe`.

Native builds now run every `tests/gui_*.py` suite via `scripts/qualify_native_source.py`, including the latest review regressions. Retain `source-suites/source-suite-report.json` and individual logs.

The build now records `native-preflight.json` with the actual Python, Tk, cryptography, PyInstaller and dependency metadata, available disk space, and a disposable filesystem hard-link and atomic replacement test. This is a prerequisite check, not a licence clearance.
