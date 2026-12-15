# GOLD168 1.0 Prototype — independent GUI review follow-up

13 December 2026. Source-only correction candidate based on the debugged release. Prior distribution qualification reports and binary packages refer to the preceding source; no new Windows, macOS or Linux runtime distribution was built here.

## Applied corrections
- Validate the existing password policy before starting a worker, using the same helper as the unchanged file engine.
- Show immediate cancellation feedback and disable repeat cancellation; handle `Cancelled` separately, including empty exception messages. Preserve feedback while draining progress updates.
- Restore all saved file and navigation controls when thread creation or startup fails. Retain existing safe close behaviour, using the same cancellation control.
- Suggest a restored filename for `.g168` inputs (existing destinations still rejected by the engine).
- Ignore relative XDG configuration paths and flush/fsync the temporary preferences file before replacing the old file. Directory fsync and absolute power-loss durability are not claimed.

## Existing protections confirmed
`app/file_vault.py` rejects empty/short encryption passwords (12 characters minimum, 1024 UTF-8 bytes maximum), refuses same-file/existing outputs, writes temporary output, fsyncs and publishes using a no-clobber hard link. The existing tests exercise tampering, truncation, chunk reordering, cancellation and destination races. `app/ui.py` already registers WM_DELETE_WINDOW and cancels instead of destroying an active workspace.

G168FILE v1 already applies AES-256-GCM to the two GOLD168-wrapped seed blocks, using a separate scrypt-derived key and the header as associated data. Payload uses a seed-derived HKDF key and authenticated indexed chunks. This observation is not a proof of the composition's security. No change to the cryptographic engine or frozen reference.

## Fresh tests
51 unit tests passed (including 3 new preference tests), 42 checks passed across four real-Tk suites (8 new focused checks; simulated worker failures/cancellation are labelled in the test source). The existing GUI suite ran real file encryption/decryption. All 32 listed frozen handover entries verified. Logs: qualification/review-followup-unit.log and qualification/review-followup-gui.log. Remaining limitations: no fresh native platform build, no independent cryptographic certification, no forced-termination plaintext cleanup solution. The decryption filename suggestion was inspected but not separately exercised by the GUI tests. Original release archives unchanged.
