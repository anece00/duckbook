"""발끝과 목표를 같은 세계 좌표계에서 비교합니다. 목표로 제어하지는 않습니다."""
import argparse
import mujoco
import numpy as np
from duck_state import TARGET, new_simulation, reset_pose


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hip", type=float, default=0.0)
    parser.add_argument("--knee", type=float, default=0.0)
    parser.add_argument("--target", type=float, nargs=3, default=TARGET.tolist(),
                        metavar=("X", "Y", "Z"))
    args = parser.parse_args()
    target = np.array(args.target, dtype=float)
    if not np.all(np.isfinite(target)):
        parser.error("목표에는 유한한 숫자 세 개를 넣으세요.")
    model, data = new_simulation()
    try:
        reset_pose(model, data, args.hip, args.knee)
    except ValueError as error:
        parser.error(str(error))
    mujoco.mj_forward(model, data)
    toe = data.site("toe").xpos.copy()
    delta = target - toe
    distance = float(np.linalg.norm(delta))
    print("toe local (r_shin m):", model.site("toe").pos)
    print("toe world (m):", np.round(toe, 6))
    print("target world (m):", target)
    print("target - toe (m):", np.round(delta, 6))
    print(f"distance={distance:.6f} m ({distance * 100:.3f} cm)")
    print(f"within_2cm={distance <= 0.02}, simulation_time={data.time:.3f} s")


if __name__ == "__main__":
    main()
