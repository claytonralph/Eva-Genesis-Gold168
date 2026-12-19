# GOLD168 Python SDK 1.0
Download the qualified [release wheel](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/gold168-1.0.0-py3-none-any.whl) or [source distribution](https://github.com/claytonralph/Eva-Genesis-Gold168/releases/download/v1.0.0/gold168-1.0.0.tar.gz) from the public GitHub prerelease. The same SHA-256-verified distributions are published on [PyPI](https://pypi.org/project/gold168/1.0.0/). Use Python 3.11+ (requires cryptography 51.0.1).

```bash
python -m pip install gold168==1.0.0
python -m gold168 verify
```

A clean installation from the public registry passed 900/900 fixture vectors and `pip check`. [Publication runner](https://github.com/claytonralph/Eva-Genesis-Gold168/actions/runs/50496674318) · [Verification receipt](../../docs/qualification/python-module-publication-v1.0.0.json). For offline distribution, install the downloaded wheel with `python -m pip install /path/to/gold168-1.0.0-py3-none-any.whl`.

```python
from gold168 import encrypt_file, decrypt_file, verify_vectors
from getpass import getpass
password = getpass('Password: ')
encrypt_file('input.bin', 'input.bin.g168', password, profile=20)
decrypt_file('input.bin.g168', 'restored.bin', password)
assert verify_vectors('G20')['passed'] == 300
```

CLI: `gold168 encrypt input.bin input.g168 --profile 20`, `gold168 decrypt input.g168 restored.bin`, `gold168 verify`. `python -m gold168` is equivalent. The CLI prompts without echo; `--password-stdin` accepts exact UTF-8 bytes via a private pipe. Do not put passwords in command-line arguments. The engine never overwrites an existing destination or removes the original. Progress and cancellation callbacks are optional for the Python API. G168FILE v1 uses GOLD168 key wrapping and AES-256-GCM file contents. See the suite's FILE_FORMAT.md for the complete format.

## Licence

Apache-2.0. See [LICENSE](LICENSE). Third-party dependencies retain their own terms.
