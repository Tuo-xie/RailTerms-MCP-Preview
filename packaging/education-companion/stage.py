"""Materialize a verified build tree from the fixed source checkout without modifying it."""
from pathlib import Path
import argparse
import hashlib
import shutil
from railterms_education.manifest import FILES, verify

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
UPSTREAM = {
    "LICENSE": "802231b670597950c9ceac4be97e37331f5cad35f7186eca1926ac58f4c3bd8a",
    "NOTICE": "f90e6c94cb0f503c0b81e0a7d6b14bfec926f27b71dab35ed21e376f4c468b8a",
}

ATTRIBUTION_SHA256 = "febdc6b35e116bf5917ed840f9d4064e7f9242b6abe5d0d3ac90e587b903c6c6"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    # A different directory, created once; never overwrite an existing staged tree.
    if out == ROOT or ROOT in out.parents:
        parser.error("stage outside the source checkout")
    if out.exists():
        parser.error("output already exists")
    source = ROOT / "examples" / "education"
    verify(source)
    for name,digest in UPSTREAM.items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Upstream licensing file changed: {name}")
    attribution = source / "research" / "ATTRIBUTION.md"
    if hashlib.sha256(attribution.read_bytes()).hexdigest() != ATTRIBUTION_SHA256:
        raise ValueError("Upstream attribution file changed")
    out.mkdir(parents=True)
    pkg = out / "railterms_education"
    payload = pkg / "payload"
    payload.mkdir(parents=True)
    for name in ("__init__.py", "cli.py", "manifest.py"):
        shutil.copyfile(HERE / "railterms_education" / name, pkg / name)
    for name in FILES:
        shutil.copyfile(source / name, payload / name)
    for name in ("pyproject.toml", "README.md", "NOTICE", "RIGHTS.md"):
        shutil.copyfile(HERE / name, out / name)
    shutil.copyfile(ROOT / "LICENSE", out / "LICENSE")
    shutil.copyfile(ROOT / "NOTICE", out / "NOTICE.upstream")
    shutil.copyfile(attribution, out / "ATTRIBUTION.md")
    verify(payload)
    print(f"Pinned education build staged at {out}")
if __name__ == "__main__":
    main()
