"""같은 설계도와 서로 다른 두 현재 상태를 비교합니다."""
import math
import mujoco
import numpy as np
from duck_state import MODEL_PATH


def main():
    model = mujoco.MjModel.from_xml_path(str(MODEL_PATH))
    data_a = mujoco.MjData(model)
    data_b = mujoco.MjData(model)
    data_a.joint("hip").qpos[0] = math.radians(-20)
    data_a.joint("knee").qpos[0] = math.radians(50)
    mujoco.mj_forward(model, data_a)
    mujoco.mj_forward(model, data_b)
    print(f"MuJoCo {mujoco.__version__}")
    print(f"njnt={model.njnt}, nq={model.nq}, nv={model.nv}, nu={model.nu}")
    print(f"timestep={model.opt.timestep:.3f} s, gravity={model.opt.gravity}")
    print("A qpos (degree):", np.round(np.rad2deg(data_a.qpos), 3))
    print("B qpos (degree):", np.round(np.rad2deg(data_b.qpos), 3))
    print("A toe (world m):", np.round(data_a.site("toe").xpos, 6))
    print("B toe (world m):", np.round(data_b.site("toe").xpos, 6))
    print(f"A time={data_a.time:.3f}, B time={data_b.time:.3f}")


if __name__ == "__main__":
    main()
