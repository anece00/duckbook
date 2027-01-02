"""04-05: MuJoCo 뷰어에서 방향키로 목표 각도를 조절합니다.

--demo 는 창 없이 동일한 제어 루프를 확인하는 검증 경로입니다.
macOS에서 뷰어를 열 때는 mjpython으로 실행합니다.
"""
import argparse
import threading
import time
import numpy as np
from control_utils import (open_sim, reset_pose, bounded_target, pd_command,
                           physics_steps, steps_per_control, START_DEG, summary)

STEP_DEG = 5.0
CONTROL_MS = 10.0

# 뷰어가 key_callback에 넘기는 키 번호(GLFW 키 코드). 운영체제와 무관하게 같은 값입니다.
# 글자 키(A~Z)는 뷰어의 화면 표시 단축키로 쓰이므로 조종에 쓰지 않습니다.
KEY_RIGHT, KEY_LEFT, KEY_DOWN, KEY_UP, KEY_HOME = 262, 263, 264, 265, 268
# 키 -> (관절 순서, 목표 각도 변화). 관절 순서 0은 hip, 1은 knee입니다.
KEY_COMMANDS = {
    KEY_LEFT: (0, -STEP_DEG),
    KEY_RIGHT: (0, +STEP_DEG),
    KEY_UP: (1, +STEP_DEG),
    KEY_DOWN: (1, -STEP_DEG),
}


def demo():
    model, data = open_sim("motor")
    reset_pose(model, data)
    n = steps_per_control(model, CONTROL_MS)
    target = np.asarray(START_DEG, dtype=float)
    for tick in range(200):  # 2.0s
        if tick == 50:   # 0.5초: ← 한 번과 같은 목표 변경
            target[0] -= 5
        if tick == 100:  # 1.0초: ↓ 세 번과 같은 목표 변경
            target[1] -= 15
        target = bounded_target(model, target)
        pd_command(model, data, target)
        physics_steps(model, data, n)
    print("키보드 입력을 흉내 낸 demo (GUI 아님)")
    print("목표(deg):", target, "결과:", summary(model, data))


def viewer_mode():
    import mujoco
    import mujoco.viewer
    model, data = open_sim("motor")
    reset_pose(model, data)
    n = steps_per_control(model, CONTROL_MS)
    state = {"target": np.asarray(START_DEG, dtype=float), "reset": False}
    mutex = threading.Lock()
    print("뷰어 창에 포커스를 두세요. ←/→: hip -5°/+5°, ↑/↓: knee +5°/-5°, "
          "Home: 초기화, 종료: 뷰어 창 닫기")

    def on_key(code):
        with mutex:
            if code in KEY_COMMANDS:
                idx, delta = KEY_COMMANDS[code]
                candidate = state["target"].copy()
                candidate[idx] += delta
                state["target"] = bounded_target(model, candidate)
                print("목표(deg):", np.round(state["target"], 2), flush=True)
            elif code == KEY_HOME:
                state["reset"] = True
                state["target"] = np.asarray(START_DEG, dtype=float)
                print("초기 자세와 목표 복원", flush=True)

    with mujoco.viewer.launch_passive(model, data, key_callback=on_key) as viewer:
        while viewer.is_running():  # 뷰어 창을 닫으면 반복이 끝납니다.
            tic = time.perf_counter()
            with mutex:
                reset_requested = state["reset"]
                state["reset"] = False
                target = state["target"].copy()
            with viewer.lock():
                if reset_requested:
                    reset_pose(model, data)
                pd_command(model, data, target)
                physics_steps(model, data, n)
            viewer.sync()
            rest = CONTROL_MS / 1000.0 - (time.perf_counter() - tic)
            if rest > 0:
                time.sleep(rest)
    print("뷰어를 닫았습니다.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="GUI 없이 정해진 키 조작 흐름 확인")
    args = parser.parse_args()
    if args.demo:
        demo()
    else:
        viewer_mode()


if __name__ == "__main__":
    main()
