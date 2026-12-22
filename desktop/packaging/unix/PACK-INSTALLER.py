"""Create native Linux DEB / macOS DMG from a qualified onedir; verify relocated payload."""
import hashlib, json, os, pathlib, platform, plistlib, shutil, subprocess, sys, tempfile
sys.dont_write_bytecode = True
ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from scripts.posix_bundle import check, verify_archive

def verify(bundle,manifest,report,archive):
    verify_archive(archive,check(bundle,manifest,report))


def run(args, **kwargs):
    subprocess.run([str(a) for a in args],check=True,timeout=180,**kwargs)


def main(build):
    build=pathlib.Path(build).resolve()
    bundle=build/'dist/GOLD168'; manifest=build/'POSIX-PORTABLE-MANIFEST.json'
    original=build/'GOLD168-1.1-Portable.tar.gz'; report=build/'packaged-qualification.json'
    verify(bundle,manifest,report,original)
    destination=build/'installer'
    destination.mkdir(exist_ok=False)
    acceptance=build/'installer-payload-qualification.json'
    system=platform.system(); machine=platform.machine()
    with tempfile.TemporaryDirectory(prefix='g168-install-stage-',dir=build) as tmp:
        stage=pathlib.Path(tmp)
        if system=='Linux' and machine=='x86_64':
            root=stage/'deb'; payload=root/'opt/gold168'
            shutil.copytree(bundle,payload,symlinks=True)
            debian=root/'DEBIAN'; debian.mkdir(); (debian/'control').write_text('Package: gold168\nVersion: 1.1.0\nArchitecture: amd64\nMaintainer: VTM Labs\nSection: utils\nPriority: optional\nDepends: libc6 (>= 2.39), libx11-6, libxext6, libxrender1, libfontconfig1\nDescription: GOLD168 1.1 Prototype desktop application\n Offline experimental authenticated file container and reference laboratory.\n',encoding='utf-8')
            apps=root/'usr/share/applications'; apps.mkdir(parents=True)
            (apps/'gold168.desktop').write_text('[Desktop Entry]\nName=GOLD168 1.1 Prototype\nExec=/opt/gold168/GOLD168\nIcon=gold168\nType=Application\nTerminal=false\nCategories=Utility;Security;\n',encoding='utf-8')
            icons=root/'usr/share/pixmaps'; icons.mkdir(parents=True); shutil.copy2(ROOT/'assets/gold168.png',icons/'gold168.png')
            package=destination/'GOLD168-1.1-Linux-amd64.deb'
            run(['dpkg-deb','--root-owner-group','--build',root,package]); extracted=stage/'extracted'; run(['dpkg-deb','--extract',package,extracted]); relocated=extracted/'opt/gold168'
            run([relocated/'GOLD168','--qualification-report',acceptance]); verify(relocated,manifest,acceptance,original)
        elif system=='Darwin' and machine=='arm64':
            image=stage/'image'; app=image/'GOLD168.app'; contents=app/'Contents'; mac=contents/'MacOS'; res=contents/'Resources'; mac.mkdir(parents=True); res.mkdir()
            shutil.copytree(bundle,res/'GOLD168',symlinks=True); shutil.copy2(ROOT/'assets/gold168.png',res/'gold168.png')
            launcher=mac/'GOLD168'; launcher.write_text('#!/bin/sh\nset -eu\nhere=$(CDPATH=\'\' cd -- "$(dirname -- "$0")" && pwd)\nexec "$here/../Resources/GOLD168/GOLD168" "$@"\n',encoding='utf-8'); launcher.chmod(0o755)
            (contents/'Info.plist').write_bytes(plistlib.dumps({'CFBundleExecutable':'GOLD168','CFBundleIdentifier':'top.vtmlabs.gold168','CFBundleName':'GOLD168','CFBundleDisplayName':'GOLD168 1.1 Prototype','CFBundlePackageType':'APPL','CFBundleVersion':'1.1.0','CFBundleShortVersionString':'1.1.0','CFBundleIconFile':'gold168.png','LSMinimumSystemVersion':'11.0'}))
            os.symlink('/Applications',image/'Applications'); package=destination/'GOLD168-1.1-macOS-arm64.dmg'; run(['hdiutil','create','-volname','GOLD168','-srcfolder',image,'-format','UDZO','-ov',package]); run(['hdiutil','verify',package]); mount=stage/'mounted'; mount.mkdir()
            run(['hdiutil','attach','-readonly','-nobrowse','-mountpoint',mount,package]);
            try:
                installed=mount/'GOLD168.app/Contents'; run([installed/'MacOS/GOLD168','--qualification-report',acceptance]); verify(installed/'Resources/GOLD168',manifest,acceptance,original)
            finally: run(['hdiutil','detach',mount])
        else: raise ValueError(f'Unsupported installer platform {system} {machine}')
    with package.open('rb') as stream: package_hash=hashlib.file_digest(stream,'sha256').hexdigest()
    receipt={'status':'PASS','platform':system,'machine':machine,'package':package.name,'sha256':package_hash,'scope':'native package creation, extracted payload integrity and functional GUI; manual install, signing and redistribution gate remain'}
    (build/'installer-payload-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n'); print(json.dumps(receipt))

if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit('Usage: PACK-INSTALLER.py /qualified/build')
    main(sys.argv[1])
