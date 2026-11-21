"""Verify every immutable legacy source against the recorded SHA-256 digest."""

import hashlib
from pathlib import Path


legacy = Path(__file__).resolve().parents[1] / "legacy"
manifest = legacy / "CHECKSUMS.sha256"
expected = {}
for line in manifest.read_text(encoding="utf-8-sig").splitlines():
    digest, name = line.split("  ", 1)
    expected[name] = digest

actual = {
    p.name for p in legacy.iterdir() if p.is_file() and p.name not in {manifest.name, "README.md"}
}
assert actual == set(expected), f"Danh sách legacy khác checksum: {actual ^ set(expected)}"
for name, digest in expected.items():
    actual_digest = hashlib.sha256((legacy / name).read_bytes()).hexdigest()
    assert actual_digest == digest, f"Checksum không khớp: {name}"
print(f"Verified {len(expected)} legacy files.")
