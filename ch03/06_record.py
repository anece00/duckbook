"""
예제 03-06
시간·관절·발끝 좌표·목표 거리를 CSV에 기록합니다.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
import argparse
import csv
import hashlib
import json
import platform
from pathlib import Path
import sys

import mujoco
import numpy as np
from duck_state import CSV_FIELDS, MODEL_PATH, TARGET, new_simulation, reset_pose, read_state


## ------------------------------------------------------------
## 함수기능 : 시작 상태와 지정한 간격의 상태를 모읍니다.
## 함수이름 : collect_rows
## 매개변수 : model(모델 구조), data(현재 상태), steps(전체 단계 수), every(기록 간격, 단계)
## 반환결과 : 시간순 기록 목록
## ------------------------------------------------------------
def collect_rows(model, data, steps, every):
    ## 첫 행은 0초이고 이후 every 단계마다 기록합니다.
    rows = [read_state(model, data)]
    for step in range(1, steps + 1):
        mujoco.mj_step(model, data)
        if step % every == 0:
            row = read_state(model, data)
            # 저장할 시각만 정리한다. MuJoCo 내부의 시간과 계산 상태는 바꾸지 않는다.
            row["time_s"] = round(step * float(model.opt.timestep), 6)
            rows.append(row)

    return rows


## ------------------------------------------------------------
## 함수기능 : 정해진 열 순서대로 기록을 저장합니다.
## 함수이름 : write_csv
## 매개변수 : output(파일 경로), rows(상태 목록)
## 반환결과 : 없음 (CSV 생성)
## ------------------------------------------------------------
def write_csv(output, rows):
    ## 상태 사전의 열 순서를 CSV_FIELDS로 고정합니다.
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


## ------------------------------------------------------------
## 함수기능 : 기록을 재현하는 데 필요한 실험 조건을 저장합니다.
## 함수이름 : write_metadata
## 매개변수 : output(CSV 경로), model(모델), steps, every(단계 수와 간격), hip, knee(시작 각도), rows(기록)
## 반환결과 : 없음 (JSON 생성)
## ------------------------------------------------------------
def write_metadata(output, model, steps, every, hip, knee, rows):
    ## 모델 파일이 바뀌었는지 확인할 수 있도록 해시값을 함께 기록합니다.
    metadata = {
        "chapter": "03", "mode": "passive gravity; no actuator",
        "python": sys.version.split()[0], "mujoco": mujoco.__version__,
        "numpy": np.__version__, "platform": platform.platform(),
        "model_sha256": hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest(),
        "timestep_s": float(model.opt.timestep), "steps": steps, "every_steps": every,
        "sample_interval_s": every * float(model.opt.timestep),
        "time_source": "step index * timestep; rounded to 6 decimal places",
        "rows_including_t0": len(rows), "initial_degrees": {"hip": hip, "knee": knee},
        "target_world_m": TARGET.tolist(), "seed": None,
        "seed_note": "이 기록은 난수를 사용하지 않음", "units": "column suffixes",
    }
    output.with_suffix(".json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


## ------------------------------------------------------------
## 함수기능 : 움직임과 실험 조건을 한 쌍의 파일로 남깁니다.
## 함수이름 : record
## 매개변수 : output(CSV 경로), steps(단계 수), every(간격), hip, knee(시작 각도, 도)
## 반환결과 : 기록된 상태 목록
## ------------------------------------------------------------
def record(output, steps=1000, every=20, hip=-20.0, knee=50.0):
    ## 마지막 단계까지 빠짐없이 기록되는 간격인지 검사합니다.
    if steps <= 0 or every <= 0 or steps % every:
        raise ValueError("steps와 every는 양의 정수이며 steps는 every의 배수여야 합니다.")
    model, data = new_simulation()
    reset_pose(model, data, hip, knee)

    ## 같은 기록으로 CSV와 재현용 JSON을 만듭니다.
    rows = collect_rows(model, data, steps, every)
    output = Path(output)
    write_csv(output, rows)
    write_metadata(output, model, steps, every, hip, knee, rows)
    return rows


## ------------------------------------------------------------
## 함수기능 : 명령줄 옵션으로 기록 파일을 생성합니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def main():
    ## 기본 설정은 1000단계 동안 20단계마다 기록합니다.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "outputs" / "motion.csv")
    parser.add_argument("--steps", type=int, default=1000)
    parser.add_argument("--every", type=int, default=20)
    parser.add_argument("--hip", type=float, default=-20.0)
    parser.add_argument("--knee", type=float, default=50.0)
    args = parser.parse_args()

    ## 0초를 포함해 기본 51행이 저장되는지 확인합니다.
    try:
        rows = record(args.output, args.steps, args.every, args.hip, args.knee)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(f"CSV: {args.output.resolve()} ({len(rows)} rows, t=0..{rows[-1]['time_s']:.3f} s)")
    print(f"조건: {args.output.with_suffix('.json').resolve()}")


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__ == "__main__":
    main()
