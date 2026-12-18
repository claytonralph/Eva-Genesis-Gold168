# Licence and third-party inventory

Copyright 2026 Dr. Ralph Clayton / VTM Labs. The original GOLD168 source code and project documentation in this distribution are licensed under the Apache License, Version 2.0 (SPDX: Apache-2.0). Third-party materials retain their own applicable licences and notices. Official branding remains reserved; no trademark permission is granted beyond Apache-2.0 section 6.

Dependencies: CPython (PSF terms and historical notices), Tcl/Tk (Tcl/Tk licence), cryptography (Apache-2.0/BSD-3-Clause), CFFI (MIT), OpenSSL (Apache-2.0 for OpenSSL 3), PyInstaller (GPL with bootloader exception; build dependency only), Inno Setup (its own licence; build dependency only), Lean 4 (Apache-2.0; proof toolchain not bundled). The Linux runtime includes available system copyright files and the installed cryptography distribution notices. Review actual installed versions and notices on each target platform.

The release candidate uses an exact 51.0.1 backend. Native installers collect notice texts and a runtime identity inventory under `licensing/runtime-notices/` before the bundle manifest is sealed. The upstream 4.1.1 OpenSSL licence and authors file are retained separately. Review any inventory missing entries and platform-specific native library notices before redistribution. This inventory is not licence clearance.
