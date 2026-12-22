# GOLD168 1.1 Prototype (v1.1.0)

This prototype maintenance update introduces G168FILE v2 while preserving the original GOLD168 cipher and frozen reference.

- New files use scrypt N=2^17, r=8, p=1, with explicit bounded KDF parameters in the authenticated header.
- Existing G168FILE v1 files remain readable. **Version 1.0.0 cannot read new v2 files.** Keep original copies and upgrade recipients before exchanging v2 files.
- v2 passwords are NFC-normalised; v1 retains its original password encoding.
- Native exclusive publication avoids overwriting existing destinations and supports filesystems without hard links where the OS provides exclusive rename. Unsupported environments fail closed. POSIX directories are synced on a best-effort basis.
- Includes Windows x64, Linux x64 and macOS ARM64 installer/portable packages, Python SDK 1.1.0 wheel and sdist, Go adapter source, Linux x64 native C SDK distribution and full source.

## Qualification

Exact source: `256da58ac4787cbf57f156552356334fc4ac9eac`.
[Native source checks](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/51000979204) and [native packaging and SDK qualification](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/51002946560) passed. All three native packaged and installed GUI suites passed 900/900 reference vectors and 25/25 named checks. Twelve runner archive SHA-256 digests, six native packages, all portable payload entries and four SDK package hashes were checked. Real Linux FAT32/exFAT mounted filesystem images passed round-trip and no-clobber tests. A 32 GiB generated sparse input was encrypted and restored with fully written output and matching hashes. See RELEASE-VERIFICATION.json and the evidence archive.

## Scope and known limitations

This is a prototype prerelease, not an assurance of cryptographic security. Independent cipher/file-engine review and native dependency advisory applicability and remediation remain open. Linux source-package advisory matches reported for v1.0.0 have not been independently cleared for these 1.1 builds. Third-party native redistribution/associated-source clearance remains open. macOS notarisation and Windows signing are not established. Hosted Windows installation used an administrator-capable runner account, not a separately authenticated ordinary user; macOS acceptance was a direct launch, not Gatekeeper acceptance. Physical USB testing is still pending. Do not disable OS security protections or use the prototype to protect confidential data before the relevant gates are resolved. Project source is Apache-2.0; bundled dependencies retain their respective licences.

Registry publication is separate: the 1.1 SDK downloads here do not imply that PyPI or the Go module registry has been updated. The previous v1.0.0 release remains unchanged.
