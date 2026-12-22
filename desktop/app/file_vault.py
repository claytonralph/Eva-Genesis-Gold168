"""Explicit single-file authenticated container, separate from frozen fixture adapter."""
import errno, os, stat, struct, tempfile, sys, unicodedata
from pathlib import Path
from .model import Lab, protected_output

MAGIC=b'G168FILE'; VERSION=2
# v2 (written and read): magic, version, profile, scrypt log2(N), r, p, salt, wrap nonce, content nonce prefix, plaintext length.
HEADER=struct.Struct('>8sBBBBB16s12s8sQ')
# v1 (read only): magic, version, profile, salt, wrap nonce, content nonce prefix, plaintext length; scrypt fixed at N=2^16, r=8, p=1.
HEADER_V1=struct.Struct('>8sBB16s12s8sQ')
WRAP_SIZE=58  # 42 bytes wrapped with AES-GCM + 16 byte tag
CHUNK=1024*1024
MAX_SIZE=32*1024**3
PROFILES={12:'G12',20:'G20',24:'G24'}
# scrypt cost written into new files: OWASP minimum N=2^17, r=8, p=1 (128 MiB).
KDF_LOG2N,KDF_R,KDF_P=17,8,1
# Settings accepted when reading v2. Checked before any key derivation, to bound the nominal scrypt memory and work; allocation overhead and concurrent operations are not covered.
KDF_LOG2N_RANGE=range(17,21); KDF_R_RANGE=range(1,17); KDF_P_RANGE=range(1,5); KDF_MAX_MEMORY=1024**3
V1_KDF=(16,8,1)
PAYLOAD_INFO={1:b'GOLD168-FILE-v1/payload',2:b'GOLD168-FILE-v2/payload'}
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

def _password(password, encrypt, *, normalize=True):
    """UTF-8 password bytes. v2 uses Unicode NFC (not the full RFC 8265 OpaqueString profile) so composed and decomposed input give one key; v1 used the raw text."""
    if not isinstance(password,str): raise VaultError('Password must be text.')
    if len(password.encode('utf-8'))>1024: raise VaultError('Password exceeds 1024 UTF-8 bytes.')
    text=unicodedata.normalize('NFC',password) if normalize else password
    b=text.encode('utf-8')
    if not b or len(b)>1024 or (encrypt and len(text)<12):
        raise VaultError('Use a password of at least 12 characters and at most 1024 UTF-8 bytes.' if encrypt else 'Invalid password length.')
    return b

def _kdf_check(log2n,r,p):
    if log2n not in KDF_LOG2N_RANGE or r not in KDF_R_RANGE or p not in KDF_P_RANGE or 128*r*(1<<log2n)>KDF_MAX_MEMORY:
        raise VaultError('Unsupported key-derivation settings in file header.')

def _keys(password,salt,log2n=KDF_LOG2N,r=KDF_R,p=KDF_P):
    _,Scrypt,_,_,_=backend()
    raw=Scrypt(salt=salt,length=64,n=1<<log2n,r=r,p=p).derive(password)
    return raw[:32],raw[32:]

def _payload_key(seed,salt,version=VERSION):
    _,_,HKDF,hashes,_=backend()
    return HKDF(algorithm=hashes.SHA256(),length=32,salt=salt,info=PAYLOAD_INFO[version]).derive(seed)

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

_NO_NOREPLACE={errno.EINVAL,errno.ENOSYS,errno.ENOTSUP,errno.EOPNOTSUPP}
_NO_HARDLINK={errno.EPERM,errno.ENOSYS,errno.ENOTSUP,errno.EOPNOTSUPP}

def _rename_noreplace(src,dst):
    """Atomic rename that refuses to replace dst (Linux renameat2 RENAME_NOREPLACE, macOS renamex_np RENAME_EXCL).
    True when done, False when the OS or file system does not offer it; FileExistsError when dst exists."""
    try:
        import ctypes
        libc=ctypes.CDLL(None,use_errno=True)
        if sys.platform.startswith('linux'):
            fn=getattr(libc,'renameat2',None)
            if fn is None: return False
            fn.argtypes=(ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint); fn.restype=ctypes.c_int
            rc=fn(-100,os.fsencode(src),-100,os.fsencode(dst),1)  # AT_FDCWD, RENAME_NOREPLACE
        elif sys.platform=='darwin':
            fn=getattr(libc,'renamex_np',None)
            if fn is None: return False
            fn.argtypes=(ctypes.c_char_p,ctypes.c_char_p,ctypes.c_uint); fn.restype=ctypes.c_int
            rc=fn(os.fsencode(src),os.fsencode(dst),4)  # RENAME_EXCL
        else: return False
    except (ImportError,OSError,AttributeError): return False
    if rc==0: return True
    err=ctypes.get_errno()
    if err==errno.EEXIST: raise FileExistsError(err,os.strerror(err),str(dst))
    if err in _NO_NOREPLACE: return False
    raise OSError(err,os.strerror(err),str(dst))

def _sync_dir(path):
    """Attempt directory durability on POSIX; unsupported or failed sync is best-effort, not a guarantee."""
    if os.name=='nt': return
    try:
        fd=os.open(path,os.O_RDONLY)
        try: os.fsync(fd)
        finally: os.close(fd)
    except OSError: pass

def _publish(temp,dst):
    """Give the finished temporary file its final name without ever replacing an existing file.
    Raises FileExistsError if dst appeared meanwhile. Filesystems without hard links require native no-replace rename."""
    if os.name=='nt':
        os.rename(temp,dst)  # MoveFileExW without MOVEFILE_REPLACE_EXISTING: FileExistsError if dst exists
    elif not _rename_noreplace(temp,dst):
        try: os.link(temp,dst)
        except FileExistsError: raise
        except OSError as exc:
            if exc.errno not in _NO_HARDLINK: raise
            # A placeholder followed by replace is not atomic no-clobber: another
            # writer can remove/replace the placeholder. Fail closed instead.
            raise VaultError('Destination filesystem does not support safe no-overwrite publication.') from exc
    _sync_dir(Path(dst).parent)

def process(source,destination,password,*,decrypt=False,profile=20,progress=None,cancel=None):
    """One explicitly selected regular file; no recursive operation, no overwrite, no source deletion."""
    AESGCM,_,_,_,InvalidTag=backend()
    pw=_password(password,True) if not decrypt else None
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
                header=_read(inp,HEADER_V1.size)
                if header[:8]!=MAGIC or header[8] not in (1,2): raise VaultError('Unsupported or invalid GOLD168 file header.')
                version=header[8]
                if version==1:
                    _,_,profile,salt,wn,prefix,size=HEADER_V1.unpack(header); kdf=V1_KDF
                    pw=_password(password,False,normalize=False)
                else:
                    header+=_read(inp,HEADER.size-HEADER_V1.size)
                    _,_,profile,log2n,r,p,salt,wn,prefix,size=HEADER.unpack(header); kdf=(log2n,r,p)
                    _kdf_check(*kdf)
                    pw=_password(password,False)
                if profile not in PROFILES or size>MAX_SIZE: raise VaultError('Unsupported or invalid GOLD168 file header.')
                if st.st_size!=len(header)+WRAP_SIZE+size+16*_count(size): raise VaultError('Invalid container length.')
                wrapped=_read(inp,WRAP_SIZE)
                kek,gkey=_keys(pw,salt,*kdf)
                inner=AESGCM(kek).decrypt(wn,wrapped,header)
                seed=_wrap(ref,profile,gkey,inner,True)
            else:
                version=VERSION
                size=st.st_size
                if size>MAX_SIZE: raise VaultError('File exceeds the 32 GiB format limit.')
                if profile not in PROFILES: raise VaultError('Unknown GOLD168 profile.')
                salt,wn,prefix,seed=os.urandom(16),os.urandom(12),os.urandom(8),os.urandom(42)
                header=HEADER.pack(MAGIC,VERSION,profile,KDF_LOG2N,KDF_R,KDF_P,salt,wn,prefix,size)
                kek,gkey=_keys(pw,salt)
                wrapped=AESGCM(kek).encrypt(wn,_wrap(ref,profile,gkey,seed),header)
            aead=AESGCM(_payload_key(seed,salt,version))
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
        # Atomic no-clobber publication; never replaces an existing file.
        _publish(temp,dst)
        return {'profile':PROFILES[profile],'bytes':size,'output':str(dst),'operation':'decrypt' if decrypt else 'encrypt'}
    except InvalidTag as exc:
        raise VaultError('Authentication failed: incorrect password or altered file.') from exc
    finally:
        if temp is not None: temp.unlink(missing_ok=True)
