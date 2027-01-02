"""
예제 04-03
각도 오차와 회전 속도로 토크를 계산해 목표 자세를 유지합니다.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
import argparse
import math
import numpy as np
from control_utils import (open_sim, reset_pose, GOAL_DEG, START_DEG, bounded_target,
                           joint_indices, pd_command, read_angles, physics_steps,
                           summary, toe_distance)


## ------------------------------------------------------------
## 함수기능 : PD 계수와 관절 목표를 읽고 범위를 검사합니다.
## 함수이름 : parse_options
## 매개변수 : model(관절 한계가 정의된 모델)
## 반환결과 : kp, kd, 허용 범위 안의 목표 각도(도)
## ------------------------------------------------------------
def parse_options(model):
    ## kp는 각도 오차에 반응하는 크기, kd는 움직임을 줄이는 제동의 크기입니다.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kp", type=float, default=20.0)
    parser.add_argument("--kd", type=float, default=1.6)
    parser.add_argument("--goal", type=float, nargs=2, default=list(GOAL_DEG),
                        metavar=("HIP_DEG", "KNEE_DEG"), help="목표 각도(도)")
    args = parser.parse_args()

    ## 잘못된 계수를 입력하면 실행 전에 이유를 알려 줍니다.
    if not math.isfinite(args.kp) or not math.isfinite(args.kd) or args.kp < 0 or args.kd < 0:
        parser.error("kp와 kd는 0 이상의 유한한 수여야 합니다.")

    ## 도달할 수 없는 목표는 관절 한계 안으로 조정합니다.
    try:
        goal = bounded_target(model, args.goal)
    except ValueError as exc:
        parser.error(str(exc))
    if not np.allclose(np.asarray(args.goal, dtype=float), goal, atol=1e-9, rtol=0):
        print("관절 범위 밖 목표를 제한했습니다:", args.goal, "->", np.round(goal, 2))

    return args.kp, args.kd, goal


## ------------------------------------------------------------
## 함수기능 : 2초 동안 자세를 읽고 필요한 토크를 매 단계 다시 계산합니다.
## 함수이름 : hold_pose
## 매개변수 : model(모델 구조), data(현재 상태), goal(목표 각도), kp(비례 계수), kd(미분 계수)
## 반환결과 : 없음 (data에 마지막 자세가 남습니다.)
## ------------------------------------------------------------
def hold_pose(model, data, goal, kp, kd):
    ## 시간을 0으로 되돌리고 시작 자세를 기록합니다.
    reset_pose(model, data, START_DEG)
    print("start:", summary(model, data))

    ## 2ms마다 명령을 바꿉니다. 출력은 다섯 시점만 골라서 읽습니다.
    for step in range(1000):  # 1000 * 0.002s = 2초
        requested, applied = pd_command(model, data, goal, kp, kd)
        physics_steps(model, data, 1)
        ## requested는 계산값, clipped는 모터 범위 안으로 제한한 값입니다.
        if step in (0, 49, 249, 499, 999):
            print(f"requested={np.round(requested, 3)} Nm, "
                  f"clipped={np.round(applied, 3)} Nm | {summary(model, data)}")


## ------------------------------------------------------------
## 함수기능 : 각도 오차와 자세 유지 토크, 발끝 거리를 확인합니다.
## 함수이름 : show_results
## 매개변수 : model(모델 구조), data(현재 상태), goal(목표 각도), kp(비례 계수)
## 반환결과 : 없음
## ------------------------------------------------------------
def show_results(model, data, goal, kp):
    ## 목표에서 실제 각도를 빼면 오차의 방향도 알 수 있습니다.
    print("goal (hip, knee deg):", tuple(round(float(g), 2) for g in goal))
    print("final error (deg):", np.round(goal - read_angles(model, data)[0], 3))

    ## 거의 정지했을 때 중력을 버티는 토크를 kp로 나눠 남는 오차를 추정합니다.
    _, vidx = joint_indices(model)
    hold_torque = data.qfrc_bias[vidx].copy()
    print("중력을 버티는 토크 (N*m):", np.round(hold_torque, 3))
    if kp > 0:
        print("그 토크 / Kp (deg):", np.round(np.rad2deg(hold_torque / kp), 3))

    ## 03장의 성공 기준인 2cm 이내인지 확인합니다.
    distance_cm = toe_distance(data) * 100
    print(f"발끝-3장 목표 거리 (cm): {distance_cm:.3f} -> 2cm 이내: {distance_cm <= 2.0}")


## ------------------------------------------------------------
## 함수기능 : 목표 자세를 정하고 PD 제어 결과를 확인합니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def main():
    ## 모델에 설정된 관절 범위로 목표를 검사합니다.
    model, data = open_sim("motor")
    kp, kd, goal = parse_options(model)

    ## 제어가 끝난 뒤 마지막 자세를 평가합니다.
    hold_pose(model, data, goal, kp, kd)
    show_results(model, data, goal, kp)


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__ == "__main__":
    main()
