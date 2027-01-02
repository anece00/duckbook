"""
예제 04-05
방향키로 목표 각도를 바꾸고 Home으로 초기 자세를 복원합니다.
--demo 옵션은 창 없이 동작합니다. macOS의 뷰어는 mjpython으로 실행합니다.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
import argparse
import threading
import time
import numpy as np
from control_utils import (open_sim, reset_pose, bounded_target, pd_command,
                           physics_steps, steps_per_control, START_DEG, summary)

## ------------------------------------------------------------
## 조종 키와 제어 주기
## ------------------------------------------------------------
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


## ------------------------------------------------------------
## 함수기능 : 한 제어 주기 동안 같은 토크로 물리 계산을 진행합니다.
## 함수이름 : advance
## 매개변수 : model(모델 구조), data(현재 상태), target(목표 각도), n(물리 단계 수)
## 반환결과 : 없음
## ------------------------------------------------------------
def advance(model, data, target, n):
    ## 먼저 토크를 정하고 다음 제어 시점까지 유지합니다.
    pd_command(model, data, target)
    physics_steps(model, data, n)


## ------------------------------------------------------------
## 함수기능 : 정해진 순서로 목표를 바꿔 창 없이 조종 결과를 확인합니다.
## 함수이름 : demo
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def demo():
    ## 초기 자세에서 시작하고 10ms에 해당하는 물리 단계 수를 구합니다.
    model, data = open_sim("motor")
    reset_pose(model, data)
    n = steps_per_control(model, CONTROL_MS)
    target = np.asarray(START_DEG, dtype=float)

    ## 2초 동안 왼쪽 키 한 번과 아래쪽 키 세 번에 해당하는 변화를 줍니다.
    for tick in range(200):  # 2.0s
        if tick == 50:   # 0.5초: ← 한 번과 같은 목표 변경
            target[0] -= 5
        if tick == 100:  # 1.0초: ↓ 세 번과 같은 목표 변경
            target[1] -= 15
        target = bounded_target(model, target)
        advance(model, data, target, n)

    ## 목표와 실제 자세를 비교합니다.
    print("키보드 입력을 흉내 낸 demo (GUI 아님)")
    print("목표(deg):", target, "결과:", summary(model, data))


## ------------------------------------------------------------
## 함수기능 : 키에 따라 목표를 바꾸거나 초기화를 요청합니다.
## 함수이름 : handle_key
## 매개변수 : code(키 번호), model(모델), state(공유 상태), mutex(동시 접근 방지 잠금)
## 반환결과 : 없음
## ------------------------------------------------------------
def handle_key(code, model, state, mutex):
    ## 한 번에 한 쪽만 공유 상태를 바꾸도록 잠급니다.
    with mutex:
        ## 방향키는 해당 관절만 5도씩 조절합니다.
        if code in KEY_COMMANDS:
            idx, delta = KEY_COMMANDS[code]
            candidate = state["target"].copy()
            candidate[idx] += delta
            state["target"] = bounded_target(model, candidate)
            print("목표(deg):", np.round(state["target"], 2), flush=True)
        elif code == KEY_HOME:
            ## 실제 자세 초기화는 다음 물리 계산 직전에 처리합니다.
            state["reset"] = True
            state["target"] = np.asarray(START_DEG, dtype=float)
            print("초기 자세와 목표 복원", flush=True)


## ------------------------------------------------------------
## 함수기능 : 창을 닫을 때까지 목표를 읽고 움직임을 화면에 반영합니다.
## 함수이름 : run_viewer
## 매개변수 : viewer(뷰어), model(모델), data(상태), state(키 입력 정보), mutex(잠금)
## 반환결과 : 없음
## ------------------------------------------------------------
def run_viewer(viewer, model, data, state, mutex):
    ## 한 번의 화면 갱신에 필요한 물리 단계 수입니다.
    n = steps_per_control(model, CONTROL_MS)

    ## 공유 상태를 복사한 후 잠금을 풀어 다음 키 입력을 받을 수 있게 합니다.
    while viewer.is_running():  # 뷰어 창을 닫으면 반복이 끝납니다.
        tic = time.perf_counter()
        with mutex:
            reset_requested = state["reset"]
            state["reset"] = False
            target = state["target"].copy()
        ## 뷰어가 읽는 물리 상태는 뷰어 전용 잠금 안에서 바꿉니다.
        with viewer.lock():
            if reset_requested:
                reset_pose(model, data)
            advance(model, data, target, n)
        viewer.sync()
        ## 계산과 화면 갱신에 걸린 시간을 빼고 남은 시간만 기다립니다.
        rest = CONTROL_MS / 1000.0 - (time.perf_counter() - tic)
        if rest > 0:
            time.sleep(rest)
    print("뷰어를 닫았습니다.")


## ------------------------------------------------------------
## 함수기능 : 키보드 입력을 뷰어에 연결해 조종을 시작합니다.
## 함수이름 : viewer_mode
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def viewer_mode():
    ## 화면이 필요한 모드에서만 뷰어 모듈을 불러옵니다.
    from functools import partial
    import mujoco.viewer

    ## 오리 다리를 시작 자세에 놓습니다.
    model, data = open_sim("motor")
    reset_pose(model, data)

    ## 키 입력과 시뮬레이션이 같은 목표를 공유합니다.
    state = {"target": np.asarray(START_DEG, dtype=float), "reset": False}
    mutex = threading.Lock()
    print("뷰어 창에 포커스를 두세요. ←/→: hip -5°/+5°, ↑/↓: knee +5°/-5°, "
          "Home: 초기화, 종료: 뷰어 창 닫기")

    ## 뷰어가 키 번호만 넘기도록 나머지 인수를 미리 연결합니다.
    on_key = partial(handle_key, model=model, state=state, mutex=mutex)
    with mujoco.viewer.launch_passive(model, data, key_callback=on_key) as viewer:
        run_viewer(viewer, model, data, state, mutex)


## ------------------------------------------------------------
## 함수기능 : 자동 데모와 직접 조종 중 실행 방식을 선택합니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def main():
    ## 명령 끝에 --demo를 붙였는지 확인합니다.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="GUI 없이 정해진 키 조작 흐름 확인")
    args = parser.parse_args()

    ## 옵션이 없으면 실제 뷰어를 엽니다.
    if args.demo:
        demo()
    else:
        viewer_mode()


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__ == "__main__":
    main()
