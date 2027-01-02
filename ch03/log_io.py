"""
03-06 공통 모듈
이 장에서 기록한 CSV를 읽습니다.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
import csv
import math
from pathlib import Path
from duck_state import CSV_FIELDS


## ------------------------------------------------------------
## 함수기능 : 기록을 읽고 열 순서와 시각을 검사합니다.
## 함수이름 : read_log
## 매개변수 : path(CSV 경로)
## 반환결과 : 숫자로 변환한 기록 목록
## ------------------------------------------------------------
def read_log(path):
    ## 열 이름이 맞을 때만 문자열을 숫자로 바꿉니다.
    with Path(path).open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != list(CSV_FIELDS):
            raise ValueError("03-06에서 생성한 CSV 열과 순서를 확인하세요.")
        rows = [{key: float(row[key]) for key in CSV_FIELDS} for row in reader]

    ## 연속된 두 행이 있어야 재생 간격을 계산할 수 있습니다.
    if len(rows) < 2:
        raise ValueError("최소 두 개의 기록 행이 필요합니다.")
    if not all(math.isfinite(value) for row in rows for value in row.values()):
        raise ValueError("CSV에 유한하지 않은 숫자가 있습니다.")
    if any(b["time_s"] <= a["time_s"] for a, b in zip(rows, rows[1:])):
        raise ValueError("기록 시각은 순서대로 증가해야 합니다.")
    return rows
