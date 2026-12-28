"""Pinned publicly distributed education resources; do not regenerate without review."""
from pathlib import Path
import hashlib

SOURCE_COMMIT = "a438e6e60a21a195f31bc6e312cee0ae2cc84632"
DATA_COMMIT = "464a159034467da051ccf66e8d5ebbe299106e43"
FILES = {
    "KNOWLEDGE-CARDS.md": "299761f2e2a2b66b5bc4afca6c167e128d353cb10a3051c6aec3b99c654a5d13",
    "KNOWLEDGE-CARDS-2.md": "2051d2f029c99c9ffd85266bdd5749c9a572fad67d3b58963359fd914354a164",
    "KNOWLEDGE-CARDS-3.md": "ddeb01fdc8d76709e9fa3696b71c052598cd35d41451fa8021ebce20d3170dc2",
    "KNOWLEDGE-CARDS-4.md": "1322b82458d9e5373867470afd370b95bfc720f041a361fa04420e461f72ab98",
    "KNOWLEDGE-CARDS-5-GB.md": "ec9f9161db71286a476b7ebc58b4b99bfce917a6d564640114181789ae6c84d6",
    "KNOWLEDGE-CARDS-6.md": "786cca3d9b2d4450692446bd513436f7f071590f252bacc43235dd88abbfcb58",
    "KNOWLEDGE-CARDS-7.md": "b64075d78a1c2ac689ed3411ef24c228433b259dd994b1e765e343fc4c01e583",
    "KNOWLEDGE-CARDS-8-EU.md": "7dd6970068e1f6eec0f78469c3e9291a7462042b66acc2e660bfd86445069abb",
    "KNOWLEDGE-CARDS-9-EU.md": "fe86be17d651152d9355635a11032932867fb80ea28c9d082c5b3cc2c9bf4cb9",
    "KNOWLEDGE-CARDS-10.md": "35f6ac90fd08460c4b8463a468eddd98ea36e7aa7044f5c3ae1bf40cfe6f9d81",
    "KNOWLEDGE-CARDS-11-CN.md": "7316db3c533c852cd855d99283b11846dd108d7acf9c20209b26784603d3b02f",
    "KNOWLEDGE-CARDS-12-CN-CORE.md": "2363706d11c2180964caa3fe8cc4c8a5142375b1278ab7360b3e5556e9272d9e",
    "card_demo.py": "4c405bb60e1cad075a7f2b280afe9c327eb8ab4f594a3941960f0bf3a5166594",
    "candidate_navigation.py": "d343d81ee2cc416b4949eb9eab294add29eec71b1ed85e4330366389105ee0f4"
}
def verify(directory: Path) -> None:
    # Raw byte digest pins the reviewed upstream snapshot, not arbitrary changed files.
    for name, digest in FILES.items():
        path = directory / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Missing or non-regular fixed education resource: {name}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Fixed education resource checksum mismatch: {name}")
