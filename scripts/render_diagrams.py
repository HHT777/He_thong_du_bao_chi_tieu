"""Render report PlantUML sources and verify Word-ready PNG dimensions."""

from __future__ import annotations

import argparse
import shutil
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JAR = ROOT / "tools" / "plantuml.jar"
OUTPUT = ROOT / "docs" / "report" / "figures"
SOURCES = sorted((ROOT / "docs" / "report" / "diagrams").glob("*.puml")) + [
    ROOT / "docs" / "report" / "generated" / "erd.puml"
]
PARAMETERS = (
    "skinparam dpi 200",
    "skinparam defaultFontName Arial",
    "skinparam shadowing false",
    "skinparam maxMessageSize 220",
)


def png_width(path: Path) -> int:
    """Read the PNG IHDR width without an image dependency."""
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise ValueError(f"Không phải PNG hợp lệ: {path}")
    return struct.unpack(">I", data[16:20])[0]


def check() -> int:
    """Ensure every source has a fresh PNG at least 1200 pixels wide."""
    failures = []
    for source in SOURCES:
        image = OUTPUT / f"{source.stem}.png"
        if not image.is_file():
            failures.append(f"thiếu ảnh {image.relative_to(ROOT)}")
        elif image.stat().st_mtime < source.stat().st_mtime:
            failures.append(f"ảnh cũ hơn nguồn {source.relative_to(ROOT)}")
        else:
            try:
                width = png_width(image)
            except (OSError, ValueError) as error:
                failures.append(str(error))
            else:
                if width < 1200:
                    failures.append(f"ảnh rộng {width}px (<1200): {image.relative_to(ROOT)}")
    if failures:
        print("Kiểm tra hình thất bại:\n- " + "\n- ".join(failures), file=sys.stderr)
        return 1
    print(f"DIAGRAM_CHECK_OK png={len(SOURCES)} min_width=1200")
    return 0


def render() -> int:
    """Invoke PlantUML separately in each source directory with UTF-8."""
    java = shutil.which("java")
    if not java:
        print("Thiếu Java: cài JRE/JDK và thêm java vào PATH.", file=sys.stderr)
        return 2
    if not JAR.is_file():
        print(f"Thiếu PlantUML JAR: {JAR.relative_to(ROOT)}", file=sys.stderr)
        return 2
    for directory in (ROOT / "docs/report/diagrams", ROOT / "docs/report/generated"):
        names = [source.name for source in SOURCES if source.parent == directory]
        if not names:
            continue
        result = subprocess.run(
            [
                java,
                "-jar",
                str(JAR),
                "-nbthread",
                "1",
                "-tpng",
                "-charset",
                "UTF-8",
                "-o",
                "../figures",
                *names,
            ],
            cwd=directory,
            check=False,
        )
        if result.returncode:
            return result.returncode
    return check()


def main() -> int:
    """Render by default, or validate existing images with --check."""
    parser = argparse.ArgumentParser(description="Render/check PlantUML cho báo cáo")
    parser.add_argument("--check", action="store_true", help="chỉ kiểm tra PNG đã sinh")
    args = parser.parse_args()
    return check() if args.check else render()


if __name__ == "__main__":
    raise SystemExit(main())
