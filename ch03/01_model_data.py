"""
예제 03-01
같은 설계도와 서로 다른 두 현재 상태를 비교합니다.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
import math
import mujoco
import numpy as np
from duck_state import MODEL_PATH


## ------------------------------------------------------------
## 함수기능 : 하나의 설계도로 두 자세를 준비합니다.
## 함수이름 : make_states
## 매개변수 : model(모델 구조)
## 반환결과 : 서로 독립된 상태 A와 B
## ------------------------------------------------------------
def make_states(model):
    ## A의 관절만 바꾸고 B는 초기값을 유지합니다.
    data_a = mujoco.MjData(model)
    data_b = mujoco.MjData(model)
    data_a.joint("hip").qpos[0] = math.radians(-20)
    data_a.joint("knee").qpos[0] = math.radians(50)

    ## 시간을 진행하지 않고 좌표를 갱신합니다.
    mujoco.mj_forward(model, data_a)
    mujoco.mj_forward(model, data_b)

    return data_a, data_b


## ------------------------------------------------------------
## 함수기능 : 두 상태의 각도, 발끝 좌표와 시각을 비교합니다.
## 함수이름 : compare_states
## 매개변수 : model(모델 구조), data_a(바꾼 자세), data_b(기본 자세)
## 반환결과 : 없음
## ------------------------------------------------------------
def compare_states(model, data_a, data_b):
    ## 모델에 공통으로 정의된 설정입니다.
    print(f"MuJoCo {mujoco.__version__}")
    print(f"njnt={model.njnt}, nq={model.nq}, nv={model.nv}, nu={model.nu}")
    print(f"timestep={model.opt.timestep:.3f} s, gravity={model.opt.gravity}")

    ## 같은 시각에도 두 상태의 발끝 좌표는 다를 수 있습니다.
    print("A qpos (degree):", np.round(np.rad2deg(data_a.qpos), 3))
    print("B qpos (degree):", np.round(np.rad2deg(data_b.qpos), 3))
    print("A toe (world m):", np.round(data_a.site("toe").xpos, 6))
    print("B toe (world m):", np.round(data_b.site("toe").xpos, 6))
    print(f"A time={data_a.time:.3f}, B time={data_b.time:.3f}")


## ------------------------------------------------------------
## 함수기능 : 모델과 현재 상태의 차이를 확인합니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def main():
    ## 모델은 한 번만 읽습니다.
    model = mujoco.MjModel.from_xml_path(str(MODEL_PATH))

    data_a, data_b = make_states(model)
    compare_states(model, data_a, data_b)


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__ == "__main__":
    main()
