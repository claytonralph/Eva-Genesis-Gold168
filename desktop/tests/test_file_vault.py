import base64, contextlib, errno, os, tempfile, unittest
from pathlib import Path
from unittest import mock
from app import file_vault
from app.file_vault import process, VaultError, Cancelled, HEADER, HEADER_V1, WRAP_SIZE, CHUNK, KDF_LOG2N, KDF_R, KDF_P
from app.model import verify_handover
PW='a long test password 2026'
# Written by the unmodified G168FILE v1 code (commit 1c8abe7, profile G20, password PW).
V1_SAMPLE=base64.b64decode('RzE2OEZJTEUBFBKaWwyGqtnxYrsrOP49YQsR3/ln67FIuZG7bL/mC89oXnW6aQAAAAAAAAApJUMG2VA1D05wt5ziPnw9ebvprohoSXCChlB9PFhJdwdUBusqcYoa0BWtedEv21uGp4DAiTJn95etoj5afTYfxvAbgrSLzp/7DVhxM2OLenmewwU7SjYutdHFZTaR9O54HmlgcdEzfdmT5YKoj9Sff0cQtg==')
V1_PLAIN=b'GOLD168 G168FILE v1 compatibility sample\n'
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
    def test_v2_header_records_kdf(self):
        _,q=self.enc(b'abc',24); h=HEADER.unpack(q.read_bytes()[:HEADER.size])
        self.assertEqual(h[:6],(b'G168FILE',2,24,KDF_LOG2N,KDF_R,KDF_P))
        self.assertGreaterEqual(KDF_LOG2N,17)
    def test_v1_files_still_open(self):
        q=self.d/'old.g168'; q.write_bytes(V1_SAMPLE); out=self.d/'old.txt'
        self.assertEqual(process(q,out,PW,decrypt=True)['profile'],'G20'); self.assertEqual(out.read_bytes(),V1_PLAIN)
        with self.assertRaisesRegex(VaultError,'Authentication failed'): process(q,self.d/'x',PW+'!',decrypt=True)
        self.assertEqual(len(V1_SAMPLE),HEADER_V1.size+WRAP_SIZE+len(V1_PLAIN)+16)
    def test_kdf_settings_bounded_before_derivation(self):
        _,q=self.enc(b'abc'); data=q.read_bytes()
        cases=({10:30},{10:16},{11:0},{11:64},{12:0},{12:9},{10:20,11:16})  # last: 2 GiB, over the memory cap
        with mock.patch.object(file_vault,'_keys',side_effect=AssertionError('key derivation must not run')):
            for case in cases:
                damaged=bytearray(data)
                for offset,value in case.items(): damaged[offset]=value
                q.write_bytes(damaged)
                with self.assertRaisesRegex(VaultError,'key-derivation'): process(q,self.d/'out',PW,decrypt=True)
                self.assertFalse((self.d/'out').exists())
        damaged=bytearray(data); damaged[8]=3; q.write_bytes(damaged)
        with self.assertRaisesRegex(VaultError,'header'): process(q,self.d/'out',PW,decrypt=True)
    def test_unicode_password_normalised(self):
        decomposed='cafe\u0301 long secret phrase'; composed='caf\u00e9 long secret phrase'
        p=self.src(b'data'); q=self.d/'u.g168'; process(p,q,decomposed)
        out=self.d/'u.out'; process(q,out,composed,decrypt=True); self.assertEqual(out.read_bytes(),b'data')
    def test_publish_without_hard_links(self):
        # A modern POSIX no-replace rename or Windows rename must suffice without links.
        if os.name!='nt':
            src=self.d/'probe'; dst=self.d/'probe-out'; src.write_bytes(b'probe')
            if not file_vault._rename_noreplace(src,dst):
                self.skipTest('Host filesystem lacks native no-replace rename')
        data=os.urandom(CHUNK+3)
        with mock.patch.object(file_vault.os,'link',side_effect=OSError(errno.EPERM,'No hard links')):
            p=self.src(data); q=self.d/'fat.g168'; process(p,q,PW); out=self.d/'fat.out'; process(q,out,PW,decrypt=True)
            self.assertEqual(out.read_bytes(),data); self.assertFalse(list(self.d.glob('.gold168-part-*')))
            dest=self.d/'raced'
            def prog(n,t):
                if n:dest.write_bytes(b'keep')
            with self.assertRaises(FileExistsError): process(p,dest,PW,progress=prog)
            self.assertEqual(dest.read_bytes(),b'keep')
    @unittest.skipIf(os.name=='nt','POSIX fallback')
    def test_unsupported_publication_fails_closed(self):
        # Never create or replace a placeholder, and never unlink an unrelated destination.
        with mock.patch.object(file_vault,'_rename_noreplace',return_value=False), mock.patch.object(file_vault.os,'link',side_effect=OSError(errno.EPERM,'No hard links')), mock.patch.object(file_vault.os,'replace',side_effect=AssertionError('unsafe overwrite')):
            p=self.src(b'data'); dest=self.d/'unsupported'
            with self.assertRaisesRegex(VaultError,'safe no-overwrite'): process(p,dest,PW)
            self.assertFalse(dest.exists()); self.assertFalse(list(self.d.glob('.gold168-part-*')))
            def prog(n,t):
                if n:dest.write_bytes(b'keep')
            with self.assertRaisesRegex(VaultError,'safe no-overwrite'): process(p,dest,PW,progress=prog)
            self.assertEqual(dest.read_bytes(),b'keep')
            self.assertFalse(list(self.d.glob('.gold168-part-*')))
    def test_publish_never_replaces(self):
        strategies=[{}]
        if os.name!='nt': strategies+=[{'_rename_noreplace':False}]
        for s in strategies:
            temp=self.d/'temp.part'; dst=self.d/'existing'; temp.write_bytes(b'new'); dst.write_bytes(b'old')
            with mock.patch.object(file_vault,'_rename_noreplace',return_value=False) if s else contextlib.nullcontext():
                with self.assertRaises(FileExistsError): file_vault._publish(temp,dst)
            self.assertEqual(dst.read_bytes(),b'old'); self.assertEqual(temp.read_bytes(),b'new')
            temp.unlink(); dst.unlink()
    def test_v2_version_relabel_rejected(self):
        _,q=self.enc(b'test'); b=bytearray(q.read_bytes()); b[8]=1; q.write_bytes(b)
        with self.assertRaises(VaultError): process(q,self.d/'restore',PW,decrypt=True)
        self.assertFalse((self.d/'restore').exists())
