# Post-release assurance

This batch checks additional, scoped technical gates against the unchanged v1.0.0 Prototype release. It does not publish new binaries or claim an independent cryptographic certificate.

- Fresh Windows local standard-user silent installation, exact 184-file payload, Start Menu shortcut, installed automated qualification, and uninstall/removal.
- Public portable archives: archived notice and scoped native file hashes, retained Linux notice evidence, and exact Ubuntu source package OSV queries.
- Archived official Microsoft SDK NuGet package inspection, with signature verification and byte matching only; no legacy SDK installer is executed or proprietary SDK package republished.
- C AddressSanitizer / UndefinedBehaviorSanitizer instrumented public vectors (forward/inverse, normal and in-place), invalid-input contract checks, Clang static analysis and Go race-detector integration checks.

A successful workflow means the specified technical procedures completed, not that legal coverage, signing, independent cryptanalysis, side-channel resistance, or production certification have been established. Advisory findings and unmatched components remain open until triaged; a hosted silent install cannot substitute for a physical consumer GUI acceptance test.
