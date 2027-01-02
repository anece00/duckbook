"""04-01: 원본 구동기 0개와 새 motor 2개를 비교하고 힘을 줍니다."""
import mujoco
import numpy as np
from control_utils import open_sim, reset_pose, joint_indices, motor_indices, physics_steps


def main():
    base, bdata = open_sim("base")
    model, data = open_sim("motor")
    print(f"기존: nq={base.nq}, nv={base.nv}, nu={base.nu}")
    print(f"모터: nq={model.nq}, nv={model.nv}, nu={model.nu}")
    print("모터 이름:", [mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_ACTUATOR, i)
                       for i in range(model.nu)])
    assert base.nq == model.nq == 2 and base.nu == 0 and model.nu == 2
    reset_pose(base, bdata)
    reset_pose(model, data)
    # knee motor에 -0.5 N*m를 0.1초 동안 줍니다. 실제 변화는 시뮬레이션 계산에 따릅니다.
    data.ctrl[motor_indices(model)] = [0.0, -0.5]
    physics_steps(base, bdata, 50)
    physics_steps(model, data, 50)
    qi_base, _ = joint_indices(base)
    qi_motor, _ = joint_indices(model)
    print("구동기 없음 (deg):", np.round(np.rad2deg(bdata.qpos[qi_base]), 4))
    print("구동기 있음 (deg):", np.round(np.rad2deg(data.qpos[qi_motor]), 4))
    print("actuator_force (N*m):", np.round(data.actuator_force.copy(), 4))
    print(f"control_inputs={data.ctrl.copy()}, simulated_time={data.time:.3f}s")


if __name__ == "__main__":
    main()
