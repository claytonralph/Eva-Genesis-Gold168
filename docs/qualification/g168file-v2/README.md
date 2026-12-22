# GOLD168 1.1.0 G168FILE v2 development qualification

Base: main 99b43fcfc1c248c070f4866bc9e2e9466317456d. User-supplied patch targeted 1c8abe7 and applied cleanly to the newer main revision; all previous Windows remediation commits are retained.

Local Linux x86-64, CPython 3.12.16; cryptography 51.0.1 downloaded wheel SHA-256 verified against tools/dependency-migration/pilot.py. Desktop manifest 205/205. 89 desktop tests passed. Candidate wheel and sdist built; installed Python SDK 900 vectors and bidirectional interoperability on G12/G20/G24 passed. Dense generated 1 GiB capacity test passed with source/restored SHA-256 equality. Frozen reference unchanged. See accompanying actual logs.

The original patch's placeholder/replace fallback was removed because it has a race and can leave an empty destination on interruption. Native exclusive rename or hard link is required; unsupported filesystems fail closed. POSIX directory sync is best-effort. On supported filesystems native rename does not require hard links. Physical FAT32/exFAT and native Windows/macOS GUI/packaging still require acceptance. No claim that a 1 GiB nominal scrypt cap is an absolute process-memory cap.

Go test was not run locally: the environment's /usr/bin/go is not the Go language toolchain. Candidate native workflow covers Go, desktop and SDK; results pending. No new release or registry publication performed. Existing v1.0.0 remains untouched; v1.0.0 cannot read v2 produced by this candidate. This is functional qualification, not independent security review.
