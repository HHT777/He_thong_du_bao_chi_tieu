"""Check that every source BR has a test or an explicit P0 N/A."""

import re
from pathlib import Path


root = Path(__file__).resolve().parents[1]
br_text = (root / "docs/rules/BR.md").read_text(encoding="utf-8")
ids = re.findall(r"^\| (BR\d{2}) \|", br_text, re.MULTILINE)
assert ids == [f"BR{i:02}" for i in range(1, 20)], "Thiếu hoặc lặp mã BR"
uc_text = (root / "docs/rules/UC.md").read_text(encoding="utf-8")
uc_ids = re.findall(r"^\| (UC\d{2}) \|", uc_text, re.MULTILINE)
assert uc_ids == [f"UC{i:02}" for i in range(1, 11)], "Thiếu hoặc lặp mã UC"
trace = (root / "docs/traceability.md").read_text(encoding="utf-8")
tests = "\n".join(p.read_text(encoding="utf-8") for p in (root / "tests").glob("test_*.py"))
for code in ids:
    rows = re.findall(rf"^\| {code} \|([^\n]+)$", trace, re.MULTILINE)
    assert len(rows) == 1, f"Thiếu hoặc lặp dòng truy vết {code}"
    row = rows[0]
    test_name = f"test_{code.lower()}_"
    assert "N/A" in row or (test_name in row and test_name in tests), code
print("Verified 19 BR, 10 UC, and P0 traceability.")
