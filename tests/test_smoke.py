from pathlib import Path


def test_smoke_project_layout() -> None:
    root = Path(__file__).resolve().parents[1]
    assert (root / "pyproject.toml").is_file()
    assert (root / "legacy" / "CHECKSUMS.sha256").is_file()
