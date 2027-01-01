"""시작 각도를 다시 지정하여 재실행하고, seed의 역할을 구분합니다."""
import argparse
import mujoco
import numpy as np
from duck_state import new_simulation, reset_pose


def trajectory(model, data, hip, knee, steps=500):
    reset_pose(model, data, hip, knee)
    states = [np.concatenate((data.qpos.copy(), data.qvel.copy()))]
    for _ in range(steps):
        mujoco.mj_step(model, data)
        states.append(np.concatenate((data.qpos.copy(), data.qvel.copy())))
    return np.array(states)


def random_start(seed):
    rng = np.random.default_rng(seed)
    return np.array([rng.uniform(-30, -10), rng.uniform(30, 70)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=2026)
    args = parser.parse_args()
    if args.seed < 0:
        parser.error("seed는 0 이상의 정수입니다.")
    model, data = new_simulation()
    first = trajectory(model, data, -20, 50)
    second = trajectory(model, data, -20, 50)
    error = float(np.max(np.abs(first - second)))
    print(f"fixed_start_max_abs_difference={error:.3e}")
    print("fixed_start_equal_at_1e-12=", np.allclose(first, second, rtol=0, atol=1e-12))
    start_a = random_start(args.seed)
    start_b = random_start(args.seed)
    print("same_seed_start_A_deg=", start_a)
    print("same_seed_start_B_deg=", start_b)
    rng = np.random.default_rng(args.seed)
    sequence = [rng.uniform(-30, -10) for _ in range(3)]
    print("one_generator_three_hip_angles_deg=", sequence)
    mujoco.mj_resetData(model, data)
    mujoco.mj_forward(model, data)
    print("plain_reset_qpos_deg=", np.rad2deg(data.qpos), "time=", data.time)


if __name__ == "__main__":
    main()
