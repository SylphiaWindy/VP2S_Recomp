"""One extracted asset as a loose file, for a test that reads it (bozo/CMakeLists.txt, resource-publication).

  python3 -I tools/vp2_test_asset.py <extract/assets> <size> <sha256> <out file>

The extraction keeps its files in one store (tools/vp2_asset_store.py), and an asset's name is its place on the disc,
so it differs from disc to disc: it is found by its contents. Without the asset nothing is written and the test that
reads the file fails, as it did without the extraction.
"""
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vp2_asset_store import Assets  # noqa: E402


def find(assets, size, digest):
    for name in assets.names():
        if assets.size(name) == size:
            data = assets.read(name)
            if hashlib.sha256(data).hexdigest() == digest:
                return data
    return None


def main(argv):
    folder, size, digest, out = argv
    data = find(Assets(folder), int(size), digest.lower())
    if data is None:
        print('the asset %s is not under %s: its test will fail' % (digest[:12], folder))
        return 0
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
