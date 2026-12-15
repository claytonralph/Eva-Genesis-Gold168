"""Persist only two display preferences, never fixture or qualification data."""
import json, os, sys, tempfile
from pathlib import Path

DEFAULTS = {'scale': 'Standard', 'wrap': True}

def config_path():
    if sys.platform == 'win32':
        base = Path(os.environ.get('LOCALAPPDATA') or Path.home() / 'AppData' / 'Local')
    elif sys.platform == 'darwin':
        base = Path.home() / 'Library' / 'Application Support'
    else:
        base = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config')
        if not base.is_absolute(): base = Path.home() / '.config'
    return base / 'VTM Labs' / 'GOLD168' / 'preferences.json'

def load(path):
    try:
        if path.stat().st_size > 4096: return DEFAULTS.copy()
        data = json.loads(path.read_text(encoding='utf-8'))
        if not isinstance(data, dict): return DEFAULTS.copy()
        return {'scale': data.get('scale') if data.get('scale') in ('Standard','Large') else 'Standard',
                'wrap': data.get('wrap') if type(data.get('wrap')) is bool else True}
    except (OSError, ValueError, UnicodeError): return DEFAULTS.copy()

def save(path, scale, wrap):
    if scale not in ('Standard','Large') or type(wrap) is not bool: raise ValueError('Invalid display preferences')
    path.parent.mkdir(parents=True, exist_ok=True)
    name = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as f:
            name=f.name; json.dump({'scale':scale,'wrap':wrap},f,sort_keys=True); f.write('\n'); f.flush(); os.fsync(f.fileno())
        os.replace(name,path)
    finally:
        if name is not None and os.path.exists(name): os.unlink(name)
