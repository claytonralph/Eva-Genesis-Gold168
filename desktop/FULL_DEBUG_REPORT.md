# GOLD168 1.0 Prototype — full debug report

## Fresh findings and fixes

| ID | Finding | Resolution |
|---|---|---|
| DEBUG-01 | Linux bundled runtime output guard excluded sibling runtime files (reproduced) | Protect whole runtime bundle. |
| DEBUG-02 | SDK output guard excluded extracted immutable reference (reproduced) | Protect the current reference directory in addition to application root. |
| DEBUG-03 | Distribution gate accepted incomplete, unnamed GUI checks (reproduced) | Require the exact 25 named successful checks, no duplicates. |
| DEBUG-04 | File workspace controls could change while a file worker ran (source inspection) | Lock all form fields and browse buttons until completion, restore states. |
| DEBUG-05 | Go adapter passed option-like filenames as options (source inspection) | Pass options before the positional separator; tested real hyphen-leading paths. |
| DEBUG-06 | SDK import and reference loading changed the host interpreter's bytecode policy (source inspection) | Compile verified reference in memory without a global policy change. |
| DEBUG-07 | Source manifest verifier ignored nonregular entries (source inspection) | Reject FIFO and other nonregular entries, links and junctions. |

## Fresh execution

Linux x86-64: 48 unit tests, 130 GUI checks (including 22 smoke checks and two new targeted GUI checks), 25 automated source application checks with all 900 vectors. Installed Python SDK: 900 vectors, two-way desktop interoperability for each of G12/G20/G24, protected output rejection and repeat verification. Go integration: 2 tests, including option-like filenames. Supplied native C shared library: 1,800 comparisons; fresh CMake build and example passed. Fresh 1 GiB random file roundtrip: source and restored SHA-256 identical; encryption 4.505 s, decryption 3.957 s. Original frozen data and assets unchanged. See execution logs. Prior 10 GiB result remains historical.

The changes are application and distribution hardening, not a change to G168FILE v1 bytes or the frozen cipher. The report gate verifies local record completeness and bundle integrity, not authenticity. GUI simulation is used only for the targeted form locking check. Windows/macOS native binaries and installer execution, full 32 GiB roundtrip, independent cryptographic review, Lean compilation and rights clearance remain outstanding. No external publication was performed. The product remains GOLD168 1.0 Prototype.
