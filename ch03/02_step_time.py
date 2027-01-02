"""
예제 03-02
시뮬레이션 시간과 컴퓨터에서 실제로 걸린 시간을 구분합니다.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
import argparse
import time
import mujoco
from duck_state import new_simulation, reset_pose, step_count


## ------------------------------------------------------------
## 함수기능 : 물리 계산에 실제로 걸린 시간을 잽니다.
## 함수이름 : measure_time
## 매개변수 : model(모델 구조), data(현재 상태), steps(계산 횟수)
## 반환결과 : 경과 시간(초)
## ------------------------------------------------------------
def measure_time(model, data, steps):
    ## 모델 로딩과 화면 출력 시간은 측정에서 제외합니다.
    wall_start = time.perf_counter()
    for _ in range(steps):
        mujoco.mj_step(model, data)
    elapsed = time.perf_counter() - wall_start

    return elapsed


## ------------------------------------------------------------
## 함수기능 : 요청한 시간에 필요한 계산 횟수를 구합니다.
## 함수이름 : prepare_run
## 매개변수 : 없음
## 반환결과 : 모델, 상태, 물리 단계 수
## ------------------------------------------------------------
def prepare_run():
    ## 시간 단위는 초입니다.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=1.0)
    args = parser.parse_args()
    model, data = new_simulation()
    reset_pose(model, data)

    ## 한 단계보다 짧거나 정수 배가 아닌 시간은 거부합니다.
    try:
        steps = step_count(args.seconds, model.opt.timestep)
    except ValueError as error:
        parser.error(str(error))

    return model, data, steps


## ------------------------------------------------------------
## 함수기능 : 시뮬레이션 시간과 실제 경과 시간을 구분합니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def main():
    ## 준비가 끝난 뒤 물리 계산만 측정합니다.
    model, data, steps = prepare_run()
    elapsed = measure_time(model, data, steps)

    ## simulation_time은 단계 수로 정해지고 wall_time은 실행할 때마다 다릅니다.
    print(f"steps={steps}, timestep={model.opt.timestep:.3f} s")
    print(f"simulation_time={data.time:.6f} s")
    print(f"wall_time={elapsed:.6f} s (PC에 따라 다름)")


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__ == "__main__":
    main()
