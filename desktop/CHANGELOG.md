# GOLD168 1.1.0 development candidate

- G168FILE v2 writes explicit, bounded scrypt settings; default N=2^17, r=8, p=1. Retains raw-password v1 decryption and introduces NFC for v2 only.
- Publish completed files using native atomic no-overwrite rename or hard links; fail closed if neither works. Attempt POSIX directory sync. Actual USB and platform-specific acceptance are pending.
- Align dependency documentation with cryptography 51.0.1. Python SDK and desktop share identical source.
- Incompatible with old readers for newly written v2 files. Published v1.0.0 tags and artifacts remain unchanged.

# GOLD168 1.0 Prototype
- Official 1.0 Prototype branding and unchanged emblem assets.
- File encryption/decryption and full desktop test-vector tools.
- Specification 1.1 documentation and revised white paper integrated.
- Curated documentation library; historical private campaign records excluded.
- Python SDK and CLI, Go local adapter, C reference kit and reproducible build recipes supplied separately.

## Full debug revision
- Protect bundled runtime and SDK reference directories.
- Require all named GUI qualification checks.
- Lock file operation controls during active work.
- Avoid global SDK bytecode policy changes; handle option-like Go paths.
- Reject nonregular package entries; add regression tests.

## Final GUI review follow-up
- Reject malformed backend completion results without false success or stranded controls.
- Exercise actual combobox events and preserve decrypt-only disabled controls.
- Add a concise security statement to About and README.
- Preserve non-daemon workers and cooperative window-close cancellation.
