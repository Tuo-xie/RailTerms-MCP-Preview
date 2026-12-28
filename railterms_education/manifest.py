"""Pinned, independently source-verified terminology resources."""
from pathlib import Path
import hashlib

SOURCE_COMMIT = "bfd0b4ac06c0a713872b254dfd081979f8a5cd50"
DATA_COMMIT = "bfd0b4ac06c0a713872b254dfd081979f8a5cd50"
FILES = {
    "KNOWLEDGE-CARDS-10.md": "35f6ac90fd08460c4b8463a468eddd98ea36e7aa7044f5c3ae1bf40cfe6f9d81",
    "KNOWLEDGE-CARDS-11-CN.md": "7316db3c533c852cd855d99283b11846dd108d7acf9c20209b26784603d3b02f",
    "KNOWLEDGE-CARDS-12-CN-CORE.md": "2363706d11c2180964caa3fe8cc4c8a5142375b1278ab7360b3e5556e9272d9e",
    "KNOWLEDGE-CARDS-13-CN-INFO.md": "68e8c6a38d3be1c0ff6c546b0e9bc963b3716c0dfff39e835743d28ebadad4d4",
    "KNOWLEDGE-CARDS-14-CN-VEH-STAT.md": "bcad2e7a00f78e625efecaf8f3795fa4ae2ee3b7af82681d283348e8f1927750",
    "KNOWLEDGE-CARDS-15-CN-INFRA-BT-LOG.md": "22240ac0dbdcbb65d1e62f223534a7b58a95a61d54138288f5b9337787c071f6",
    "KNOWLEDGE-CARDS-2.md": "2051d2f029c99c9ffd85266bdd5749c9a572fad67d3b58963359fd914354a164",
    "KNOWLEDGE-CARDS-3.md": "ddeb01fdc8d76709e9fa3696b71c052598cd35d41451fa8021ebce20d3170dc2",
    "KNOWLEDGE-CARDS-4.md": "1322b82458d9e5373867470afd370b95bfc720f041a361fa04420e461f72ab98",
    "KNOWLEDGE-CARDS-5-GB.md": "ec9f9161db71286a476b7ebc58b4b99bfce917a6d564640114181789ae6c84d6",
    "KNOWLEDGE-CARDS-6.md": "786cca3d9b2d4450692446bd513436f7f071590f252bacc43235dd88abbfcb58",
    "KNOWLEDGE-CARDS-7.md": "b64075d78a1c2ac689ed3411ef24c228433b259dd994b1e765e343fc4c01e583",
    "KNOWLEDGE-CARDS-8-EU.md": "7dd6970068e1f6eec0f78469c3e9291a7462042b66acc2e660bfd86445069abb",
    "KNOWLEDGE-CARDS-9-EU.md": "fe86be17d651152d9355635a11032932867fb80ea28c9d082c5b3cc2c9bf4cb9",
    "KNOWLEDGE-CARDS.md": "299761f2e2a2b66b5bc4afca6c167e128d353cb10a3051c6aec3b99c654a5d13",
    "KNOWLEDGE-CARDS-16-EXTENDED.json": "ace765fb05b2ed99a6291c14572505dd06c50f3f14822e51978e3d6b3fa59543",
    "KNOWLEDGE-CARDS-17-EXTENDED.json": "1c85f0a85e74def3fb6411ec33046a9a723c43a322521c36c25a8338c03b8790",
    "ENGLISH-RESEARCH-EVIDENCE.json": "24da9f7addc0624b18f9b166ec78757f167aa49827c0b6646af2977c37e7227b",
    "KNOWLEDGE-CARDS-18-EXTENDED.json": "3f2f794fa63bd966803ffd174530c9b9aab658731380b5d38423e01044f1502e",
    "KNOWLEDGE-CARDS-19-EXTENDED.json": "e5b253f8e6c8cdc2c96e70031adc13deda28e59ff61affc613722623d7f2918d",
    "candidate_navigation.py": "e7208874b1a194fd4b14137c149ed9d375d7aed13ee1311caa8444691c0c8f9d",
    "card_demo.py": "c602c36235291143b254fcbac3dc14c2581d7e8d405a8697d2e5541e62e020b4"
}
def verify(directory: Path) -> None:
    # Raw byte digest pins the reviewed upstream snapshot, not arbitrary changed files.
    for name, digest in FILES.items():
        path = directory / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Missing or non-regular fixed education resource: {name}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Fixed education resource checksum mismatch: {name}")
