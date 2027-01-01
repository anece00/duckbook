"""관절 이름으로 각도와 각속도를 읽고 관절 ID와 배열 위치를 구분합니다."""
import mujoco
from duck_state import JOINT_NAMES, joint_addresses, new_simulation, reset_pose, read_state


def main():
    model, data = new_simulation()
    reset_pose(model, data)
    for name in JOINT_NAMES:
        print(name, "joint id=", model.joint(name).id,
              "qpos/qvel address=", joint_addresses(model, name))
    print("time_s, hip_deg, knee_deg, hip_rad_s, knee_rad_s")
    for sample in range(6):
        state = read_state(model, data)
        print(
            f"{state['time_s']:.3f}, {state['hip_deg']:.6f}, "
            f"{state['knee_deg']:.6f}, {state['hip_rad_s']:.6f}, "
            f"{state['knee_rad_s']:.6f}"
        )
        if sample < 5:
            for _ in range(100):
                mujoco.mj_step(model, data)


if __name__ == "__main__":
    main()
