"""04-04: 관절 범위, 제어 입력 제한, 출력 힘 제한을 나누어 봅니다."""
import numpy as np
import mujoco
from control_utils import (open_sim, reset_pose, bounded_target, joint_limits_deg,
                           motor_indices, read_angles, physics_steps)


def main():
    model, data = open_sim("motor")
    reset_pose(model, data)
    limits = joint_limits_deg(model)
    print("관절 한계 (deg) [hip, knee]:", np.round(limits, 3).tolist())
    raw_deg = np.array([80.0, 120.0])
    safe_deg = bounded_target(model, raw_deg)
    print("범위 밖 목표 (deg):", raw_deg, "-> 사용 목표 (deg):", safe_deg)
    mids = motor_indices(model)
    print("ctrlrange (N*m):", model.actuator_ctrlrange[mids].tolist())
    print("forcerange (N*m):", model.actuator_forcerange[mids].tolist())
    # 1) 힘 제한: 요구값 8을 넣어도 구동기 힘은 3에서 잘립니다. (시뮬레이션에서만 하는 실험)
    data.ctrl[mids] = [8.0, -8.0]
    mujoco.mj_forward(model, data)
    print("입력 배열 data.ctrl (N*m):", data.ctrl[mids].copy())
    print("실제 계산 actuator_force (N*m):", data.actuator_force[mids].copy())
    physics_steps(model, data, 1)
    print("관절에 전달된 힘 qfrc_actuator (N*m):", data.qfrc_actuator.copy())
    # 2) 관절 범위: 최대 토크로 3초 동안 위쪽 한계를 향해 밉니다.
    reset_pose(model, data)
    data.ctrl[mids] = [3.0, 3.0]
    farthest = read_angles(model, data)[0]
    for _ in range(1500):  # 0.002초 x 1500 = 3초
        physics_steps(model, data, 1)
        farthest = np.maximum(farthest, read_angles(model, data)[0])
    final = read_angles(model, data)[0]
    print("+3 N*m로 3초 동안 밀기 -> 가장 멀리 간 각도 (deg):", np.round(farthest, 2))
    print("3초 뒤 멈춘 각도 (deg):", np.round(final, 2),
          "| 한계를 넘은 양 (deg):", np.round(final - limits[:, 1], 2))


if __name__ == "__main__":
    main()
