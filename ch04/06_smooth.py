"""04-06: 목표 연결 방법, 제어 주기, 이득을 하나씩 바꾸어 기록하고 비교합니다."""
import argparse
import csv
import math
from pathlib import Path
import numpy as np
from control_utils import (open_sim, reset_pose, START_DEG, GOAL_DEG,
                           pd_command, physics_steps, steps_per_control,
                           read_angles, toe_distance)


def desired(t, start, goal, ramp_seconds):
    if t < 0.2:
        return start.copy()
    if ramp_seconds <= 0:
        return goal.copy()  # 계단형 목표
    alpha = np.clip((t - 0.2) / ramp_seconds, 0.0, 1.0)
    return (1 - alpha) * start + alpha * goal


def count_torque_sign_changes(values, zero_tolerance=1e-10):
    """0 근처 샘플을 제외한 양/음 방향 전환 수(진동의 보편적 정의가 아님)."""
    arr = np.asarray(values, dtype=float)
    signs = np.sign(arr[np.abs(arr) > zero_tolerance])
    return int(np.count_nonzero(np.diff(signs))) if signs.size > 1 else 0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kp", type=float, default=20.0)
    p.add_argument("--kd", type=float, default=1.6)
    p.add_argument("--control-ms", type=float, default=10.0)
    p.add_argument("--ramp-sec", type=float, default=1.0)
    p.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "outputs" / "smooth.csv")
    a = p.parse_args()
    if not math.isfinite(a.ramp_sec) or a.ramp_sec < 0:
        p.error("ramp-sec는 0 이상의 유한한 수여야 합니다.")
    if a.ramp_sec > 1.8:
        p.error("ramp-sec는 1.8 이하여야 합니다. 3초 중 마지막 1초는 목표를 고정해 두고 관찰합니다.")
    if not math.isfinite(a.kp) or not math.isfinite(a.kd) or a.kp < 0 or a.kd < 0:
        p.error("kp와 kd는 0 이상의 유한한 수여야 합니다.")
    model, data = open_sim("motor")
    try:
        n = steps_per_control(model, a.control_ms)
    except ValueError as exc:
        p.error(str(exc))
    reset_pose(model, data)
    start, goal = np.asarray(START_DEG), np.asarray(GOAL_DEG)
    total = 3.0  # 3초의 가상 시간 (독자 PC에서 걸리는 실제 시간과 구분)
    period = n * model.opt.timestep
    ticks = round(total / period)
    if abs(ticks * period - total) > 1e-9:
        p.error("3초가 제어 주기의 정수 배가 아닙니다.")
    rows, n_saturated = [], 0
    for _ in range(ticks):
        target = desired(data.time, start, goal, a.ramp_sec)
        requested, applied = pd_command(model, data, target, a.kp, a.kd)
        n_saturated += int(np.any(np.abs(requested - applied) > 1e-10))
        physics_steps(model, data, n)
        angles, speed_deg_s = read_angles(model, data)
        rows.append([round(data.time, 6), *target, *angles, *speed_deg_s,
                     *applied, round(toe_distance(data), 6)])
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["time_s", "hip_target_deg", "knee_target_deg",
                    "hip_deg", "knee_deg", "hip_deg_s", "knee_deg_s",
                    "hip_torque_Nm", "knee_torque_Nm", "toe_distance_m"])
        w.writerows(rows)

    # 기록을 숫자 몇 개로 요약합니다. 열 순서는 위의 CSV 머리글과 같습니다.
    table = np.asarray(rows, dtype=float)
    last = table[table[:, 0] > total - 1.0 + 1e-9]  # 마지막 1초
    swing = last[:, 3:5].max(axis=0) - last[:, 3:5].min(axis=0)
    flips = max(count_torque_sign_changes(last[:, 7]),
                count_torque_sign_changes(last[:, 8]))  # 두 관절 중 더 큰 횟수
    distance_cm = toe_distance(data) * 100
    print("파일:", a.output)
    print(f"조건: Kp={a.kp:g} Kd={a.kd:g} 제어 주기={a.control_ms:g}ms ramp={a.ramp_sec:g}s")
    print("물리 timestep(s):", model.opt.timestep, "제어 주기(s):", period, "제어 갱신 횟수:", ticks)
    print("최종 목표 오차(deg):", np.round(goal - angles, 3))
    print("최고 각속도(deg/s):", np.round(np.abs(table[:, 5:7]).max(axis=0), 1))
    print("최대 토크 명령(N*m):", np.round(np.abs(table[:, 7:9]).max(axis=0), 3))
    print(f"토크 제한 발생 제어 횟수: {n_saturated} / {ticks}")
    print("마지막 1초 흔들림 폭(deg):", np.round(swing, 3))
    print(f"마지막 1초 토크 부호 바뀜: {flips}회 -> 떨림: {'있음' if flips >= 10 else '없음'}")
    print(f"발끝-3장 목표 거리(cm): {distance_cm:.3f} -> 2cm 이내: {distance_cm <= 2.0}")


if __name__ == "__main__":
    main()
