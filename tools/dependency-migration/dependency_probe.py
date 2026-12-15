"""Capture actual backend identity; matching receipts are not security approval."""
import argparse
import hashlib
import json
import pathlib
import platform
import ssl
import sys


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def fingerprint(root):
    files = []
    for path in sorted(root.rglob('*')):
        rel = path.relative_to(root)
        if '__pycache__' in rel.parts or path.suffix == '.pyc':
            continue
        if path.is_symlink():
            raise ValueError('Unexpected symlink: ' + str(rel))
        if path.is_file():
            files.append([rel.as_posix(), sha(path)])
    if not files:
        raise ValueError('Empty dependency tree')
    return {'file_count': len(files), 'tree_sha256': hashlib.sha256(json.dumps(files, separators=(',', ':'), ensure_ascii=True).encode()).hexdigest()}


def probe():
    import cryptography
    from cryptography.hazmat.backends.openssl.backend import backend
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    from cryptography.hazmat.primitives import hashes
    from cryptography.exceptions import InvalidTag
    from importlib import metadata
    # Fixed public data only; no user secrets or new format.
    key = Scrypt(salt=bytes(16), length=32, n=2**16, r=8, p=1).derive(b'GOLD168 qualification fixture')
    derived = HKDF(algorithm=hashes.SHA256(), length=32, salt=bytes(16), info=b'qualification').derive(key)
    aes = AESGCM(derived)
    nonce, aad, msg = bytes(12), b'public qualification AAD', b'public qualification message'
    ct = aes.encrypt(nonce, msg, aad)
    if aes.decrypt(nonce, ct, aad) != msg:
        raise ValueError('AEAD roundtrip failed')
    try:
        aes.decrypt(nonce, ct, aad+b' changed')
    except InvalidTag:
        pass
    else:
        raise ValueError('Invalid AAD accepted')
    root = pathlib.Path(cryptography.__file__).resolve().parent
    return {'schema':'gold168.dependency-probe.v1', 'scope':'functional backend identity only; no security approval',
            'identity': {'python':sys.version, 'platform':platform.system(), 'machine':platform.machine(),
            'python_executable_sha256':sha(pathlib.Path(sys.executable).resolve()),
            'cryptography':cryptography.__version__, 'distribution_version':metadata.version('cryptography'),
            'cryptography_files':fingerprint(root), 'backend_openssl':backend.openssl_version_text(), 'stdlib_openssl':ssl.OPENSSL_VERSION},
            'checks':{'scrypt_hkdf_aesgcm_roundtrip':True, 'wrong_aad_rejected':True},
            'qualification_ciphertext_sha256':hashlib.sha256(ct).hexdigest()}


def matches(actual, expected):
    return (actual.get('schema') == expected.get('schema') == 'gold168.dependency-probe.v1'
            and actual.get('identity') == expected.get('identity')
            and actual.get('checks') == expected.get('checks') == {'scrypt_hkdf_aesgcm_roundtrip':True, 'wrong_aad_rejected':True}
            and actual.get('qualification_ciphertext_sha256') == expected.get('qualification_ciphertext_sha256'))


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output', type=pathlib.Path)
    p.add_argument('--compare', type=pathlib.Path, help='previous identity receipt, not a security approval')
    a=p.parse_args()
    result=probe()
    if a.compare:
        result['identity_match']=matches(result,json.loads(a.compare.read_text()))
    with a.output.open('x',encoding='utf-8') as f:
        json.dump(result,f,indent=2,sort_keys=True); f.write('\n')
    sys.exit(1 if result.get('identity_match') is False else 0)
