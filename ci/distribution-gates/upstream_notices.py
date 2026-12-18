"""Retrieve exact official upstream notice and build provenance blobs; no source execution."""
import hashlib,json,pathlib,sys,urllib.request
out=pathlib.Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
entries=[
("openssl","openssl/openssl","openssl-3.5.10","LICENSE.txt","49cc83d2ee29d13453188217f0e4edd70c7f842f"),
("tcl","tcltk/tcl","core-9-0-5","license.terms","d8049cd9e7ca055f7e584a76f88861a294b30c9c"),
("tk","tcltk/tk","core-9-0-5","license.terms","01264352c87ca7e34771bd1ee18bed5201ef139f"),
("cpython","python/cpython","v3.14.11","LICENSE","20cf39097c68baa17cc566b64e76d34ebf034044"),
("cpython-windows-build","python/cpython","v3.14.11","PCbuild/get_externals.bat","76e18b7cbf1a44e61fb5e6ded663c394991cd46a"),
("cpython-macos-build","python/cpython","v3.14.11","Mac/BuildScript/build-installer.py","f57b2c2c953bef81f00df82db89df3c798937318"),
("cpython-windows-properties","python/cpython","v3.14.11","PCbuild/python.props","f60cf9c07195dbee245cadeb328af119a046ef8e"),
]
rows=[]
for label,repo,ref,path,pin in entries:
    url=f"https://raw.githubusercontent.com/{repo}/{ref}/{path}"
    with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"GOLD168-runtime-qualification"}),timeout=45) as stream: b=stream.read()
    blob=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
    assert blob==pin,(label,blob,pin)
    fname=label+"-"+path.rsplit("/",1)[-1]+".txt"
    (out/fname).write_bytes(b)
    rows.append({"label":label,"repository":repo,"ref":ref,"upstream_path":path,"git_blob_sha1":pin,"sha256":hashlib.sha256(b).hexdigest(),"file":fname})
(out/"upstream-notice-provenance.json").write_text(json.dumps({"scope":"Verified upstream source blobs, not legal clearance or all downstream patches","status":"PASS","files":rows},indent=2,sort_keys=True)+"\n")
