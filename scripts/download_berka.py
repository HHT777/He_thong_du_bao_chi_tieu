"""Optionally export the public CTU Financial transaction table to local CSV."""

import csv
import socket
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DESTINATION = ROOT / "data/external/berka/trans.csv"
HOST = "relational.fel.cvut.cz"
PORT = 3306
TIMEOUT_SECONDS = 8


def _manual_help(reason: str) -> None:
    print(f"Không tải được dữ liệu Berka: {reason}")
    print("Tải thủ công bảng trans của CTU Financial rồi đặt tại:")
    print("  data/external/berka/trans.csv hoặc data/external/berka/trans.asc")
    print("Nguồn: https://relational.fel.cvut.cz/dataset/Financial")
    print("Không có dữ liệu thật; chỉ chạy fixture SYNTHETIC_FIXTURE.")


def main() -> int:
    """Try once with bounded network time, then print manual import instructions."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if DESTINATION.is_file() or DESTINATION.with_suffix(".asc").is_file():
        print("Đã có dữ liệu Berka trong data/external/berka; không tải lại.")
        return 0
    try:
        with socket.create_connection((HOST, PORT), timeout=TIMEOUT_SECONDS):
            pass
    except OSError as error:
        _manual_help(f"kết nối {HOST}:{PORT} thất bại trong {TIMEOUT_SECONDS}s ({error})")
        return 0
    try:
        import pymysql
    except ImportError:
        _manual_help("venv chưa có pymysql; không cài gói qua mạng trong sandbox")
        return 0
    temporary = DESTINATION.with_suffix(".csv.tmp")
    try:
        DESTINATION.parent.mkdir(parents=True, exist_ok=True)
        connection = pymysql.connect(
            host=HOST,
            port=PORT,
            user="guest",
            password="ctu-relational",
            database="financial",
            connect_timeout=TIMEOUT_SECONDS,
            read_timeout=30,
            cursorclass=pymysql.cursors.SSCursor,
            charset="utf8mb4",
        )
        try:
            with (
                connection.cursor() as cursor,
                temporary.open("w", newline="", encoding="utf-8-sig") as handle,
            ):
                cursor.execute("SELECT * FROM trans")
                columns = [item[0] for item in cursor.description]
                writer = csv.writer(handle)
                writer.writerow(columns)
                count = 0
                while rows := cursor.fetchmany(10_000):
                    writer.writerows(rows)
                    count += len(rows)
        finally:
            connection.close()
        temporary.replace(DESTINATION)
        print(f"Đã tải bảng trans: {count} dòng vào data/external/berka/trans.csv")
        return 0
    except (OSError, pymysql.MySQLError) as error:
        if temporary.exists():
            temporary.unlink()
        _manual_help(str(error))
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
