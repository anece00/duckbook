"""
예제 04-01
같은 자세에서 출발한 두 오리 중 한쪽에만 무릎 토크를 주고 각도를 비교합니다.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
import mujoco
import numpy as np
from control_utils import open_sim, reset_pose, joint_indices, motor_indices, physics_steps


## ------------------------------------------------------------
## 함수기능 : 두 모델의 관절 구조와 모터 개수를 비교합니다.
## 함수이름 : compare_models
## 매개변수 : base(기본 모델), model(모터 모델)
## 반환결과 : 없음
## ------------------------------------------------------------
def compare_models(base, model):
    ## nq는 위치 변수 수, nv는 자유도 수, nu는 제어 입력 수입니다.
    print(f"기존: nq={base.nq}, nv={base.nv}, nu={base.nu}")
    print(f"모터: nq={model.nq}, nv={model.nv}, nu={model.nu}")

    ## 엉덩이와 무릎에 연결된 모터 이름을 읽고 예상한 구성을 확인합니다.
    print("모터 이름:", [mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_ACTUATOR, i)
                       for i in range(model.nu)])
    assert base.nq == model.nq == 2 and base.nu == 0 and model.nu == 2


## ------------------------------------------------------------
## 함수기능 : 같은 시작 자세에서 두 모델을 0.1초 동안 움직입니다.
## 함수이름 : run_experiment
## 매개변수 : base(기본 모델), bdata(기본 상태), model(모터 모델), data(모터 상태)
## 반환결과 : 없음 (bdata와 data가 갱신됩니다.)
## ------------------------------------------------------------
def run_experiment(base, bdata, model, data):
    ## 두 모델의 관절 각도와 속도를 맞춰 출발 조건을 같게 합니다.
    reset_pose(base, bdata)
    reset_pose(model, data)

    ## 입력 순서는 엉덩이, 무릎입니다. 무릎에만 -0.5 N·m를 줍니다.
    data.ctrl[motor_indices(model)] = [0.0, -0.5]

    ## 두 모델 모두 0.002초씩 50번 계산합니다. 기본 모델에도 중력이 작용합니다.
    physics_steps(base, bdata, 50)
    physics_steps(model, data, 50)


## ------------------------------------------------------------
## 함수기능 : 관절 각도와 모터가 낸 토크를 출력합니다.
## 함수이름 : show_results
## 매개변수 : base(기본 모델), bdata(기본 상태), model(모터 모델), data(모터 상태)
## 반환결과 : 없음
## ------------------------------------------------------------
def show_results(base, bdata, model, data):
    ## 각 모델에서 엉덩이와 무릎의 위치를 찾습니다. 속도 인덱스는 쓰지 않습니다.
    qi_base, _ = joint_indices(base)
    qi_motor, _ = joint_indices(model)

    ## MuJoCo가 저장한 라디안 값을 도 단위로 바꿉니다.
    print("구동기 없음 (deg):", np.round(np.rad2deg(bdata.qpos[qi_base]), 4))
    print("구동기 있음 (deg):", np.round(np.rad2deg(data.qpos[qi_motor]), 4))

    ## 입력한 명령과 실제 모터 출력, 시뮬레이션 시간을 확인합니다.
    print("actuator_force (N*m):", np.round(data.actuator_force.copy(), 4))
    print(f"control_inputs={data.ctrl.copy()}, simulated_time={data.time:.3f}s")


## ------------------------------------------------------------
## 함수기능 : 모터 유무에 따라 다리의 움직임이 어떻게 달라지는지 확인합니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def main():
    ## 모델마다 독립된 상태를 준비합니다.
    base, bdata = open_sim("base")
    model, data = open_sim("motor")

    ## 출발 전 구조를 확인하고, 같은 시간 동안 움직인 결과를 비교합니다.
    compare_models(base, model)
    run_experiment(base, bdata, model, data)
    show_results(base, bdata, model, data)


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__ == "__main__":
    main()
