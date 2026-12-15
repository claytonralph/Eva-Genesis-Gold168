"""Explicit single-file authenticated container, separate from frozen fixture adapter."""
import os, stat, struct, tempfile, sys
from pathlib import Path
from .model import Lab, protected_output

MAGIC=b'G168FILE'; VERSION=1
HEADER=struct.Struct('>8sBB16s12s8sQ')
WRAP_SIZE=58  # 42 bytes wrapped with AES-GCM + 16 byte tag
CHUNK=1024*1024
MAX_SIZE=32*1024**3
PROFILES={12:'G12',20:'G20',24:'G24'}
class VaultError(ValueError): pass
class Cancelled(VaultError): pass

def backend():
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
        from cryptography.hazmat.primitives.kdf.hkdf import HKDF
        from cryptography.hazmat.primitives import hashes
        from cryptography.exceptions import InvalidTag
    except ImportError as exc:
        raise VaultError('File workspace requires the cryptography package. See FILE_FORMAT.md.') from exc
    return AESGCM,Scrypt,HKDF,hashes,InvalidTag

def _password(password, encrypt):
    if not isinstance(password,str): raise VaultError('Password must be text.')
    b=password.encode('utf-8')
    if not b or len(b)>1024 or (encrypt and len(password)<12):
        raise VaultError('Use a password of at least 12 characters and at most 1024 UTF-8 bytes.' if encrypt else 'Invalid password length.')
    return b

def _keys(password,salt):
    _,Scrypt,_,_,_=backend()
    raw=Scrypt(salt=salt,length=64,n=2**16,r=8,p=1).derive(password)
    return raw[:32],raw[32:]

def _payload_key(seed,salt):
    _,_,HKDF,hashes,_=backend()
    return HKDF(algorithm=hashes.SHA256(),length=32,salt=salt,info=b'GOLD168-FILE-v1/payload').derive(seed)

def _wrap(ref,profile,key,seed,decrypt=False):
    fn=ref.decrypt_block if decrypt else ref.encrypt_block
    return b''.join(fn(PROFILES[profile],key,seed[i:i+21]) for i in (0,21))

def _read(f,n):
    b=f.read(n)
    if len(b)!=n: raise VaultError('Truncated or changed input file.')
    return b

def _paths(src,dst):
    src=Path(src).expanduser().resolve(strict=True)
    raw=Path(dst).expanduser()
    if raw.is_symlink(): raise VaultError('Destination may not be a symbolic link.')
    dst=raw.resolve()
    if protected_output(dst): raise VaultError('Choose an output outside the application and reference directories.')
    if src==dst or dst.exists(): raise VaultError('Choose a new destination. Existing files are never overwritten.')
    if not dst.parent.is_dir(): raise VaultError('Destination folder does not exist.')
    if not src.is_file(): raise VaultError('Select a regular input file.')
    return src,dst

def _check_cancel(cancel):
    if cancel and cancel(): raise Cancelled('Cancelled; no output published.')

def _count(size): return max(1,(size+CHUNK-1)//CHUNK)
def _nonce(prefix,index): return prefix+struct.pack('>I',index)
def _aad(header,wrapped,index): return header+wrapped+struct.pack('>I',index)

def process(source,destination,password,*,decrypt=False,profile=20,progress=None,cancel=None):
    """One explicitly selected regular file; no recursive operation, no overwrite, no source deletion."""
    AESGCM,_,_,_,InvalidTag=backend()
    pw=_password(password,not decrypt)
    src,dst=_paths(source,destination)
    _check_cancel(cancel)
    # Verify canonical source before importing it; no modification of frozen files.
    ref=Lab()._ref
    temp=None
    try:
        with src.open('rb') as inp:
            st=os.fstat(inp.fileno())
            if not stat.S_ISREG(st.st_mode): raise VaultError('Select a regular input file.')
            if decrypt:
                header=_read(inp,HEADER.size)
                magic,version,profile,salt,wn,prefix,size=HEADER.unpack(header)
                if magic!=MAGIC or version!=VERSION or profile not in PROFILES or size>MAX_SIZE: raise VaultError('Unsupported or invalid GOLD168 file header.')
                if st.st_size!=HEADER.size+WRAP_SIZE+size+16*_count(size): raise VaultError('Invalid container length.')
                wrapped=_read(inp,WRAP_SIZE)
                kek,gkey=_keys(pw,salt)
                inner=AESGCM(kek).decrypt(wn,wrapped,header)
                seed=_wrap(ref,profile,gkey,inner,True)
            else:
                size=st.st_size
                if size>MAX_SIZE: raise VaultError('File exceeds the 32 GiB format limit.')
                if profile not in PROFILES: raise VaultError('Unknown GOLD168 profile.')
                salt,wn,prefix,seed=os.urandom(16),os.urandom(12),os.urandom(8),os.urandom(42)
                header=HEADER.pack(MAGIC,VERSION,profile,salt,wn,prefix,size)
                kek,gkey=_keys(pw,salt)
                wrapped=AESGCM(kek).encrypt(wn,_wrap(ref,profile,gkey,seed),header)
            aead=AESGCM(_payload_key(seed,salt))
            _check_cancel(cancel)
            if progress: progress(0,size)
            fd,name=tempfile.mkstemp(prefix='.gold168-part-',dir=dst.parent)
            temp=Path(name)
            with os.fdopen(fd,'wb') as out:
                if not decrypt: out.write(header+wrapped)
                done=0
                for i in range(_count(size)):
                    _check_cancel(cancel)
                    n=min(CHUNK,size-done)
                    if decrypt: result=aead.decrypt(_nonce(prefix,i),_read(inp,n+16),_aad(header,wrapped,i))
                    else: result=aead.encrypt(_nonce(prefix,i),_read(inp,n),_aad(header,wrapped,i))
                    out.write(result); done+=n
                    if progress: progress(done,size)
                if inp.read(1): raise VaultError('Input file changed or contains trailing bytes.')
                end=os.fstat(inp.fileno())
                if (st.st_size,st.st_mtime_ns)!=(end.st_size,end.st_mtime_ns): raise VaultError('Input changed during operation.')
                out.flush(); os.fsync(out.fileno())
        _check_cancel(cancel)
        # Atomic no-clobber publication; if the filesystem lacks hardlinks, fail closed.
        os.link(temp,dst)
        return {'profile':PROFILES[profile],'bytes':size,'output':str(dst),'operation':'decrypt' if decrypt else 'encrypt'}
    except InvalidTag as exc:
        raise VaultError('Authentication failed: incorrect password or altered file.') from exc
    finally:
        if temp is not None: temp.unlink(missing_ok=True)
