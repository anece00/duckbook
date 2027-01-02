"""04-03: 목표 자세를 PD 방식으로 따라가도록 토크를 계산합니다."""
import argparse
import math
import numpy as np
from control_utils import (open_sim, reset_pose, GOAL_DEG, START_DEG, bounded_target,
                           joint_indices, pd_command, read_angles, physics_steps,
                           summary, toe_distance)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kp", type=float, default=20.0)
    parser.add_argument("--kd", type=float, default=1.6)
    parser.add_argument("--goal", type=float, nargs=2, default=list(GOAL_DEG),
                        metavar=("HIP_DEG", "KNEE_DEG"), help="목표 각도(도)")
    args = parser.parse_args()
    if not math.isfinite(args.kp) or not math.isfinite(args.kd) or args.kp < 0 or args.kd < 0:
        parser.error("kp와 kd는 0 이상의 유한한 수여야 합니다.")
    model, data = open_sim("motor")
    try:
        goal = bounded_target(model, args.goal)
    except ValueError as exc:
        parser.error(str(exc))
    if not np.allclose(np.asarray(args.goal, dtype=float), goal, atol=1e-9, rtol=0):
        print("관절 범위 밖 목표를 제한했습니다:", args.goal, "->", np.round(goal, 2))
    reset_pose(model, data, START_DEG)
    print("start:", summary(model, data))
    for step in range(1000):  # 1000 * 0.002s = 2초
        requested, applied = pd_command(model, data, goal, args.kp, args.kd)
        physics_steps(model, data, 1)
        if step in (0, 49, 249, 499, 999):
            print(f"requested={np.round(requested, 3)} Nm, "
                  f"clipped={np.round(applied, 3)} Nm | {summary(model, data)}")
    print("goal (hip, knee deg):", tuple(round(float(g), 2) for g in goal))
    print("final error (deg):", np.round(goal - read_angles(model, data)[0], 3))
    # 멈춘 자세에서 중력을 버티려면 모터가 내야 하는 토크. PD는 오차가 있어야 이 토크를 낸다.
    _, vidx = joint_indices(model)
    hold_torque = data.qfrc_bias[vidx].copy()
    print("중력을 버티는 토크 (N*m):", np.round(hold_torque, 3))
    if args.kp > 0:
        print("그 토크 / Kp (deg):", np.round(np.rad2deg(hold_torque / args.kp), 3))
    distance_cm = toe_distance(data) * 100
    print(f"발끝-3장 목표 거리 (cm): {distance_cm:.3f} -> 2cm 이내: {distance_cm <= 2.0}")


if __name__ == "__main__":
    main()
