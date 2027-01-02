"""
예제 03-03
관절 이름으로 각도와 각속도를 읽고 관절 ID와 배열 위치를 구분합니다.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
import mujoco
from duck_state import JOINT_NAMES, joint_addresses, new_simulation, reset_pose, read_state


## ------------------------------------------------------------
## 함수기능 : 관절 ID와 배열 위치를 나란히 표시합니다.
## 함수이름 : show_addresses
## 매개변수 : model(모델 구조)
## 반환결과 : 없음
## ------------------------------------------------------------
def show_addresses(model):
    ## 관절 ID를 배열 위치로 가정하지 않고 이름으로 찾습니다.
    for name in JOINT_NAMES:
        print(name, "joint id=", model.joint(name).id,
              "qpos/qvel address=", joint_addresses(model, name))


## ------------------------------------------------------------
## 함수기능 : 시작 자세를 포함한 여섯 시점의 상태를 읽습니다.
## 함수이름 : sample_joints
## 매개변수 : model(모델 구조), data(현재 상태)
## 반환결과 : 없음
## ------------------------------------------------------------
def sample_joints(model, data):
    ## 100단계마다 한 번씩 기록합니다. 각도는 도, 각속도는 라디안/초입니다.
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


## ------------------------------------------------------------
## 함수기능 : 두 관절의 위치와 속도를 확인합니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def main():
    ## 다른 실습과 같은 초기 자세로 맞춥니다.
    model, data = new_simulation()
    reset_pose(model, data)

    show_addresses(model)
    sample_joints(model, data)


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__ == "__main__":
    main()
