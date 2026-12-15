import os, tempfile, unittest
from pathlib import Path
from app.file_vault import process, VaultError, Cancelled, HEADER, WRAP_SIZE, CHUNK
from app.model import verify_handover
PW='a long test password 2026'
class FileVaultTests(unittest.TestCase):
    def setUp(self): self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.d=Path(self.tmp.name)
    def src(self,data): p=self.d/'input.bin'; p.write_bytes(data); return p
    def enc(self,data=b'hello',profile=20):
        p=self.src(data); q=self.d/'out.g168'; process(p,q,PW,profile=profile); return p,q
    def test_profiles_empty_and_boundaries(self):
        before=verify_handover()
        for i,(p,data) in enumerate(((12,b''),(20,os.urandom(CHUNK+7)),(24,b'\x00'*21),(20,os.urandom(CHUNK)))):
            a=self.d/f'in{i}'; b=self.d/f'ct{i}'; c=self.d/f'out{i}'; a.write_bytes(data)
            process(a,b,PW,profile=p); result=process(b,c,PW,decrypt=True)
            self.assertEqual(c.read_bytes(),data); self.assertEqual(result['profile'],f'G{p}'); self.assertEqual(a.read_bytes(),data)
        self.assertEqual(before,verify_handover())
    def test_wrong_password(self):
        _,q=self.enc(); out=self.d/'restored'
        with self.assertRaisesRegex(VaultError,'Authentication failed'): process(q,out,'wrong password',decrypt=True)
        self.assertFalse(out.exists()); self.assertFalse(list(self.d.glob('.gold168-part-*')))
    def test_tampering(self):
        _,q=self.enc(os.urandom(CHUNK+20)); data=q.read_bytes()
        for i in (10,HEADER.size,HEADER.size+WRAP_SIZE, len(data)-1):
            damaged=bytearray(data); damaged[i]^=1; q.write_bytes(damaged)
            with self.assertRaises(VaultError):process(q,self.d/'restored',PW,decrypt=True)
            self.assertFalse((self.d/'restored').exists()); self.assertFalse(list(self.d.glob('.gold168-part-*')))
    def test_trailing_truncated(self):
        _,q=self.enc(); data=q.read_bytes()
        for damaged in (data[:-1], data+b'X', data[:5]):
            q.write_bytes(damaged)
            with self.assertRaises(VaultError):process(q,self.d/'restore',PW,decrypt=True)
            self.assertFalse((self.d/'restore').exists())
    def test_no_overwrite(self):
        p,q=self.enc(); original=q.read_bytes()
        with self.assertRaises(VaultError):process(p,q,PW)
        with self.assertRaises(VaultError):process(q,q,PW,decrypt=True)
        self.assertEqual(q.read_bytes(),original)
    def test_randomization(self):
        p,q=self.enc(); r=self.d/'other'; process(p,r,PW); self.assertNotEqual(q.read_bytes(),r.read_bytes())
    def test_cancel(self):
        p=self.src(os.urandom(CHUNK+10)); dest=self.d/'out'; cancel=[False]
        def prog(n,t):
            if n:cancel[0]=True
        with self.assertRaises(Cancelled):process(p,dest,PW,progress=prog,cancel=lambda:cancel[0])
        self.assertFalse(dest.exists()); self.assertFalse(list(self.d.glob('.gold168-part-*')))
    def test_password_policy(self):
        p=self.src(b'x')
        with self.assertRaises(VaultError):process(p,self.d/'out','short')
    def test_race_no_clobber(self):
        p=self.src(b'x'); dest=self.d/'out'
        def prog(n,t):
            if n:dest.write_bytes(b'keep')
        with self.assertRaises(FileExistsError):process(p,dest,PW,progress=prog)
        self.assertEqual(dest.read_bytes(),b'keep')
        self.assertFalse(list(self.d.glob('.gold168-part-*')))
    def test_reordered_chunks(self):
        _,q=self.enc(os.urandom(CHUNK*2)); b=q.read_bytes(); h=HEADER.size+WRAP_SIZE; n=CHUNK+16
        q.write_bytes(b[:h]+b[h+n:h+2*n]+b[h:h+n]); out=self.d/'out'
        with self.assertRaises(VaultError):process(q,out,PW,decrypt=True)
        self.assertFalse(out.exists())
