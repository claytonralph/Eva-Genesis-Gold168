"""Fetch only exact owner-published v1.0.0 assets, verified before use."""
import hashlib, json, pathlib, sys, urllib.request, time
ROOT = pathlib.Path(__file__).resolve().parents[2]
MANIFEST = json.loads((ROOT / "docs/qualification/public-release-v1.0.0.json").read_text())
ASSETS = {a["name"]: a for a in MANIFEST["assets"]}
def sha(path):
    with open(path, "rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()
def download(name, dest):
    row = ASSETS[name]
    dest = pathlib.Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    file = dest / name
    if not file.exists():
        for attempt in range(3):
            try:
                req = urllib.request.Request(row["download_url"], headers={"User-Agent":"GOLD168-qualification"})
                with urllib.request.urlopen(req, timeout=90) as response, file.open("wb") as stream:
                    while block := response.read(1024 * 1024):
                        stream.write(block)
                break
            except Exception:
                file.unlink(missing_ok=True)
                if attempt == 2: raise
                time.sleep(3)
    assert file.stat().st_size == row["bytes"] and sha(file) == row["sha256"], name
    print("PASS exact release asset",name,flush=True)
    return file
if __name__ == "__main__":
    for asset in sys.argv[2:]:
        download(asset, sys.argv[1])
