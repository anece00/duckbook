"""
예제 04-04
목표 각도, 모터 입력, 실제 출력에 적용되는 제한을 각각 확인합니다.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
import numpy as np
import mujoco
from control_utils import (open_sim, reset_pose, bounded_target, joint_limits_deg,
                           motor_indices, read_angles, physics_steps)


## ------------------------------------------------------------
## 함수기능 : 범위를 벗어난 각도를 관절별 한계 안으로 조정합니다.
## 함수이름 : check_target
## 매개변수 : model(모터 모델)
## 반환결과 : 두 관절의 최소 및 최대 각도(도)
## ------------------------------------------------------------
def check_target(model):
    ## 각 행은 엉덩이와 무릎, 각 열은 최솟값과 최댓값입니다.
    limits = joint_limits_deg(model)
    print("관절 한계 (deg) [hip, knee]:", np.round(limits, 3).tolist())

    ## 범위 밖의 각도를 요청해 두 관절의 목표가 어떻게 바뀌는지 봅니다.
    raw_deg = np.array([80.0, 120.0])
    safe_deg = bounded_target(model, raw_deg)
    print("범위 밖 목표 (deg):", raw_deg, "-> 사용 목표 (deg):", safe_deg)

    return limits


## ------------------------------------------------------------
## 함수기능 : 과도한 입력과 실제 전달 토크를 비교합니다.
## 함수이름 : check_torque
## 매개변수 : model(모델 구조), data(현재 상태)
## 반환결과 : 없음
## ------------------------------------------------------------
def check_torque(model, data):
    ## 이 실험은 시뮬레이션에서만 수행합니다.
    reset_pose(model, data)

    ## ctrlrange는 입력 범위, forcerange는 구동기 출력 범위입니다.
    mids = motor_indices(model)
    print("ctrlrange (N*m):", model.actuator_ctrlrange[mids].tolist())
    print("forcerange (N*m):", model.actuator_forcerange[mids].tolist())

    ## 시간을 진행하지 않고 힘을 계산해 입력 배열과 출력을 비교합니다.
    data.ctrl[mids] = [8.0, -8.0]
    mujoco.mj_forward(model, data)
    print("입력 배열 data.ctrl (N*m):", data.ctrl[mids].copy())
    print("실제 계산 actuator_force (N*m):", data.actuator_force[mids].copy())

    ## 한 단계 진행한 뒤 관절에 전달된 토크를 확인합니다.
    physics_steps(model, data, 1)
    print("관절에 전달된 힘 qfrc_actuator (N*m):", data.qfrc_actuator.copy())


## ------------------------------------------------------------
## 함수기능 : 3초간 관절을 밀어 최대 각도와 마지막 각도를 비교합니다.
## 함수이름 : push_to_limit
## 매개변수 : model(모델 구조), data(현재 상태), limits(관절별 허용 각도)
## 반환결과 : 없음
## ------------------------------------------------------------
def push_to_limit(model, data, limits):
    ## 앞 실험의 속도와 토크를 지우고 두 모터에 같은 토크를 줍니다.
    reset_pose(model, data)
    data.ctrl[motor_indices(model)] = [3.0, 3.0]

    ## 각 단계에서 관절별로 가장 큰 각도만 남깁니다.
    farthest = read_angles(model, data)[0]
    for _ in range(1500):  # 0.002초 x 1500 = 3초
        physics_steps(model, data, 1)
        farthest = np.maximum(farthest, read_angles(model, data)[0])

    ## 물리 시뮬레이션에서는 관절 각도가 한계를 조금 넘을 수 있습니다.
    final = read_angles(model, data)[0]
    print("+3 N*m로 3초 동안 밀기 -> 가장 멀리 간 각도 (deg):", np.round(farthest, 2))
    print("3초 뒤 멈춘 각도 (deg):", np.round(final, 2),
          "| 한계를 넘은 양 (deg):", np.round(final - limits[:, 1], 2))


## ------------------------------------------------------------
## 함수기능 : 세 가지 제한을 차례로 실험합니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def main():
    ## 목표 각도를 먼저 검사합니다.
    model, data = open_sim("motor")
    limits = check_target(model)

    ## 순간적인 토크 제한과 지속적으로 밀 때의 각도 제한을 구분합니다.
    check_torque(model, data)
    push_to_limit(model, data, limits)


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__ == "__main__":
    main()
