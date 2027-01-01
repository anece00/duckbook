"""이 장에서 기록한 CSV를 읽습니다."""
import csv
import math
from pathlib import Path
from duck_state import CSV_FIELDS


def read_log(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != list(CSV_FIELDS):
            raise ValueError("03-06에서 생성한 CSV 열과 순서를 확인하세요.")
        rows = [{key: float(row[key]) for key in CSV_FIELDS} for row in reader]
    if len(rows) < 2:
        raise ValueError("최소 두 개의 기록 행이 필요합니다.")
    if not all(math.isfinite(value) for row in rows for value in row.values()):
        raise ValueError("CSV에 유한하지 않은 숫자가 있습니다.")
    if any(b["time_s"] <= a["time_s"] for a, b in zip(rows, rows[1:])):
        raise ValueError("기록 시각은 순서대로 증가해야 합니다.")
    return rows
