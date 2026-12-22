"""GOLD168 1.1 Prototype file SDK. Writes G168FILE v2, reads v1 and v2; shared with the desktop."""
# Package immutable data as an archive so wheel installation cannot compile its .py files.
import atexit, hashlib, io, tempfile, zipfile
from pathlib import Path, PurePosixPath
from importlib.resources import files
from ._suite.app import model as _model
_data = files(__package__).joinpath('_suite/reference-data.zip').read_bytes()
if hashlib.sha256(_data).hexdigest() != 'c73eb1dd4f4d004a64196a3ed00bab622862ee3a9468572edd1840dfcc23d14e':
    raise ValueError('GOLD168 SDK reference archive mismatch')
_reference_dir = tempfile.TemporaryDirectory(prefix='gold168-sdk-reference-')
try:
    with zipfile.ZipFile(io.BytesIO(_data)) as _archive:
        _names = _archive.namelist()
        if len(_names) != len(set(_names)) or any(PurePosixPath(n).is_absolute() or '..' in PurePosixPath(n).parts or '\\' in n or ':' in n for n in _names):
            raise ValueError('Invalid SDK reference archive')
        _archive.extractall(_reference_dir.name)
    _model.HANDOVER = Path(_reference_dir.name)
    _model.verify_handover()
except Exception:
    _reference_dir.cleanup()
    raise
atexit.register(_reference_dir.cleanup)
del _data
from ._suite.app.file_vault import process, VaultError, Cancelled, MAX_SIZE
from ._suite.app.model import Lab
__version__ = '1.1.0'

def encrypt_file(source, destination, password, *, profile=20, progress=None, cancel=None):
    """Encrypt one regular file into a new destination. The input is retained."""
    return process(source,destination,password,profile=profile,progress=progress,cancel=cancel)

def decrypt_file(source, destination, password, *, progress=None, cancel=None):
    """Authenticate and restore one file to a new destination. The input is retained."""
    return process(source,destination,password,decrypt=True,progress=progress,cancel=cancel)

def verify_vectors(profile=None):
    """Return fixture qualification metadata; profile is G12, G20, G24 or None."""
    import json
    lab=Lab()
    for fid in lab.ids(profile): lab.run(fid)
    return json.loads(lab.export())
