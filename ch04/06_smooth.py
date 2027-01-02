"""
예제 04-06
목표 변경 속도와 제어 주기에 따른 흔들림을 비교하고 CSV로 기록합니다.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
import argparse
import csv
import math
from pathlib import Path
import numpy as np
from control_utils import (open_sim, reset_pose, START_DEG, GOAL_DEG,
                           pd_command, physics_steps, steps_per_control,
                           read_angles, toe_distance)


## ------------------------------------------------------------
## 함수기능 : 현재 시각에 따라 두 관절의 목표를 계산합니다.
## 함수이름 : desired
## 매개변수 : t(초), start(시작 각도), goal(최종 각도), ramp_seconds(전환 시간)
## 반환결과 : 현재 시점의 목표 각도(도)
## ------------------------------------------------------------
def desired(t, start, goal, ramp_seconds):
    ## 처음 0.2초는 자세를 유지합니다. 전환 시간이 0이면 즉시 목표를 바꿉니다.
    if t < 0.2:
        return start.copy()
    if ramp_seconds <= 0:
        return goal.copy()  # 계단형 목표

    ## 진행률을 0에서 1 사이로 제한해 목표를 지나치지 않게 합니다.
    alpha = np.clip((t - 0.2) / ramp_seconds, 0.0, 1.0)
    return (1 - alpha) * start + alpha * goal


## ------------------------------------------------------------
## 함수기능 : 토크의 방향이 바뀐 횟수를 셉니다.
## 함수이름 : count_torque_sign_changes
## 매개변수 : values(토크 기록), zero_tolerance(0으로 볼 크기)
## 반환결과 : 부호 전환 횟수(이 실습의 떨림 판단 지표)
## ------------------------------------------------------------
def count_torque_sign_changes(values, zero_tolerance=1e-10):
    ## 0에 가까운 수치 오차를 제외하고 이웃한 두 부호가 다른지 봅니다.
    arr = np.asarray(values, dtype=float)
    signs = np.sign(arr[np.abs(arr) > zero_tolerance])
    return int(np.count_nonzero(np.diff(signs))) if signs.size > 1 else 0


## ------------------------------------------------------------
## 함수기능 : 계수와 제어 주기, 전환 시간, CSV 경로를 읽습니다.
## 함수이름 : parse_options
## 매개변수 : 없음
## 반환결과 : 오류 안내용 파서와 실행 설정
## ------------------------------------------------------------
def parse_options():
    ## 옵션을 생략하면 10ms마다 제어하고 1초에 걸쳐 목표를 바꿉니다.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kp", type=float, default=20.0)
    parser.add_argument("--kd", type=float, default=1.6)
    parser.add_argument("--control-ms", type=float, default=10.0)
    parser.add_argument("--ramp-sec", type=float, default=1.0)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "outputs" / "smooth.csv")
    options = parser.parse_args()

    ## 처음 0.2초와 마지막 1초를 제외한 1.8초 안에 전환을 끝냅니다.
    if not math.isfinite(options.ramp_sec) or options.ramp_sec < 0:
        parser.error("ramp-sec는 0 이상의 유한한 수여야 합니다.")
    if options.ramp_sec > 1.8:
        parser.error("ramp-sec는 1.8 이하여야 합니다. 3초 중 마지막 1초는 목표를 고정해 두고 관찰합니다.")
    if not math.isfinite(options.kp) or not math.isfinite(options.kd) or options.kp < 0 or options.kd < 0:
        parser.error("kp와 kd는 0 이상의 유한한 수여야 합니다.")

    return parser, options


## ------------------------------------------------------------
## 함수기능 : 제어 주기당 물리 단계 수와 제어 횟수를 정합니다.
## 함수이름 : control_schedule
## 매개변수 : model(모델), parser(파서), options(실행 설정)
## 반환결과 : 제어당 물리 단계 수, 주기(초), 제어 횟수
## ------------------------------------------------------------
def control_schedule(model, parser, options):
    ## 제어 한 번에 물리 계산이 몇 번 들어가는지 검사합니다.
    try:
        steps = steps_per_control(model, options.control_ms)
    except ValueError as exc:
        parser.error(str(exc))

    ## 3초를 제어 주기로 정확히 나눌 수 있는지 확인합니다.
    total = 3.0  # 3초의 가상 시간 (독자 PC에서 걸리는 실제 시간과 구분)
    period = steps * model.opt.timestep
    ticks = round(total / period)
    if abs(ticks * period - total) > 1e-9:
        parser.error("3초가 제어 주기의 정수 배가 아닙니다.")

    return steps, period, ticks


## ------------------------------------------------------------
## 함수기능 : 목표를 바꾸면서 실제 관절 상태와 토크를 기록합니다.
## 함수이름 : record_motion
## 매개변수 : model(모델 구조), data(현재 상태), options(설정), steps(물리 단계 수), ticks(제어 횟수)
## 반환결과 : 기록 행 목록과 토크 제한 횟수
## ------------------------------------------------------------
def record_motion(model, data, options, steps, ticks):
    ## 같은 출발 자세에서 03장의 목표로 이동합니다.
    reset_pose(model, data)
    start, goal = np.asarray(START_DEG), np.asarray(GOAL_DEG)

    ## 한쪽이라도 토크가 제한되면 해당 제어 시점을 한 번 셉니다.
    rows, n_saturated = [], 0
    for _ in range(ticks):
        target = desired(data.time, start, goal, options.ramp_sec)
        requested, applied = pd_command(model, data, target, options.kp, options.kd)
        n_saturated += int(np.any(np.abs(requested - applied) > 1e-10))
        physics_steps(model, data, steps)
        ## 제어가 끝난 시점의 각도, 속도, 발끝 거리를 한 행에 담습니다.
        angles, speed_deg_s = read_angles(model, data)
        rows.append([round(data.time, 6), *target, *angles, *speed_deg_s,
                     *applied, round(toe_distance(data), 6)])

    return rows, n_saturated


## ------------------------------------------------------------
## 함수기능 : 실험 결과를 열 이름과 함께 저장합니다.
## 함수이름 : save_csv
## 매개변수 : output(CSV 경로), rows(기록 행 목록)
## 반환결과 : 없음
## ------------------------------------------------------------
def save_csv(output, rows):
    ## 폴더를 만들고 Windows에서 한글을 읽을 수 있게 UTF-8 BOM을 사용합니다.
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["time_s", "hip_target_deg", "knee_target_deg",
                    "hip_deg", "knee_deg", "hip_deg_s", "knee_deg_s",
                    "hip_torque_Nm", "knee_torque_Nm", "toe_distance_m"])
        writer.writerows(rows)


## ------------------------------------------------------------
## 함수기능 : 마지막 1초의 흔들림과 토크 방향 변화를 계산합니다.
## 함수이름 : measure_shake
## 매개변수 : table(CSV와 같은 열 순서의 배열)
## 반환결과 : 두 관절의 흔들림 폭(도)과 최대 방향 전환 횟수
## ------------------------------------------------------------
def measure_shake(table):
    ## 3초 중 마지막 1초 동안의 실제 각도와 토크만 비교합니다.
    total = 3.0

    ## 각도는 최대와 최소의 차이를, 토크는 부호 전환이 더 잦은 쪽을 봅니다.
    last = table[table[:, 0] > total - 1.0 + 1e-9]  # 마지막 1초
    swing = last[:, 3:5].max(axis=0) - last[:, 3:5].min(axis=0)
    flips = max(count_torque_sign_changes(last[:, 7]),
                count_torque_sign_changes(last[:, 8]))  # 두 관절 중 더 큰 횟수

    return swing, flips


## ------------------------------------------------------------
## 함수기능 : 실험 조건과 흔들림, 목표 도달 여부를 출력합니다.
## 함수이름 : show_results
## 매개변수 : model(모델 구조), data(현재 상태), options(설정), rows(기록), n_saturated(제한 횟수), period(주기)
## 반환결과 : 없음
## ------------------------------------------------------------
def show_results(model, data, options, rows, n_saturated, period):
    ## 기록의 마지막 행에서 실제 각도를 읽습니다.
    table = np.asarray(rows, dtype=float)
    angles = table[-1, 3:5]
    goal = np.asarray(GOAL_DEG)
    ticks = len(rows)
    swing, flips = measure_shake(table)

    ## 전체 기록에서 가장 빠른 속도와 가장 큰 토크를 찾습니다.
    distance_cm = toe_distance(data) * 100
    print("파일:", options.output)
    print(f"조건: Kp={options.kp:g} Kd={options.kd:g} 제어 주기={options.control_ms:g}ms ramp={options.ramp_sec:g}s")
    print("물리 timestep(s):", model.opt.timestep, "제어 주기(s):", period, "제어 갱신 횟수:", ticks)
    print("최종 목표 오차(deg):", np.round(goal - angles, 3))
    print("최고 각속도(deg/s):", np.round(np.abs(table[:, 5:7]).max(axis=0), 1))
    print("최대 토크 명령(N*m):", np.round(np.abs(table[:, 7:9]).max(axis=0), 3))
    print(f"토크 제한 발생 제어 횟수: {n_saturated} / {ticks}")

    ## 이 예제에서는 마지막 1초에 10번 이상 방향이 바뀌면 떨림으로 표시합니다.
    print("마지막 1초 흔들림 폭(deg):", np.round(swing, 3))
    print(f"마지막 1초 토크 부호 바뀜: {flips}회 -> 떨림: {'있음' if flips >= 10 else '없음'}")
    print(f"발끝-3장 목표 거리(cm): {distance_cm:.3f} -> 2cm 이내: {distance_cm <= 2.0}")


## ------------------------------------------------------------
## 함수기능 : 제어 조건에 따라 움직임을 기록하고 평가합니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def main():
    ## 실험 조건을 준비합니다.
    parser, options = parse_options()
    model, data = open_sim("motor")
    steps, period, ticks = control_schedule(model, parser, options)

    ## 한 번의 실험 기록으로 파일과 화면 요약을 모두 만듭니다.
    rows, limited = record_motion(model, data, options, steps, ticks)
    save_csv(options.output, rows)
    show_results(model, data, options, rows, limited, period)


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__ == "__main__":
    main()
