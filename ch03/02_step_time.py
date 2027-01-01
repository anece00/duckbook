"""시뮬레이션 시간과 컴퓨터에서 실제로 걸린 시간을 구분합니다."""
import argparse
import time
import mujoco
from duck_state import new_simulation, reset_pose, step_count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=1.0)
    args = parser.parse_args()
    model, data = new_simulation()
    reset_pose(model, data)
    try:
        steps = step_count(args.seconds, model.opt.timestep)
    except ValueError as error:
        parser.error(str(error))
    wall_start = time.perf_counter()
    for _ in range(steps):
        mujoco.mj_step(model, data)
    elapsed = time.perf_counter() - wall_start
    print(f"steps={steps}, timestep={model.opt.timestep:.3f} s")
    print(f"simulation_time={data.time:.6f} s")
    print(f"wall_time={elapsed:.6f} s (PC에 따라 다름)")


if __name__ == "__main__":
    main()
