"""
예제 03-05
시작 각도를 다시 지정하여 재실행하고, seed의 역할을 구분합니다.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
import argparse
import mujoco
import numpy as np
from duck_state import new_simulation, reset_pose


## ------------------------------------------------------------
## 함수기능 : 시작 상태부터 각 단계의 각도와 속도를 기록합니다.
## 함수이름 : trajectory
## 매개변수 : model(모델 구조), data(현재 상태), hip, knee(시작 각도, 도), steps(단계 수)
## 반환결과 : 시간순 상태 배열
## ------------------------------------------------------------
def trajectory(model, data, hip, knee, steps=500):
    ## 다음 계산에서 값이 바뀌지 않도록 복사본을 남깁니다.
    reset_pose(model, data, hip, knee)
    states = [np.concatenate((data.qpos.copy(), data.qvel.copy()))]
    for _ in range(steps):
        mujoco.mj_step(model, data)
        states.append(np.concatenate((data.qpos.copy(), data.qvel.copy())))
    return np.array(states)


## ------------------------------------------------------------
## 함수기능 : 난수로 두 관절의 시작 자세를 정합니다.
## 함수이름 : random_start
## 매개변수 : seed(난수 생성기의 초기값)
## 반환결과 : 두 관절의 각도(도)
## ------------------------------------------------------------
def random_start(seed):
    ## 같은 초기값으로 생성기를 새로 만들면 같은 순서로 값이 나옵니다.
    rng = np.random.default_rng(seed)
    return np.array([rng.uniform(-30, -10), rng.uniform(30, 70)])


## ------------------------------------------------------------
## 함수기능 : 같은 자세에서 시작한 두 궤적을 비교합니다.
## 함수이름 : compare_runs
## 매개변수 : model(모델 구조), data(현재 상태)
## 반환결과 : 없음
## ------------------------------------------------------------
def compare_runs(model, data):
    ## 가장 큰 차이가 수치 오차 허용치 이내인지 확인합니다.
    first = trajectory(model, data, -20, 50)
    second = trajectory(model, data, -20, 50)
    error = float(np.max(np.abs(first - second)))
    print(f"fixed_start_max_abs_difference={error:.3e}")
    print("fixed_start_equal_at_1e-12=", np.allclose(first, second, rtol=0, atol=1e-12))


## ------------------------------------------------------------
## 함수기능 : 난수 생성기를 새로 만들 때와 이어 쓸 때를 비교합니다.
## 함수이름 : compare_seeds
## 매개변수 : seed(난수 초기값)
## 반환결과 : 없음
## ------------------------------------------------------------
def compare_seeds(seed):
    ## 같은 초기값으로 두 번 시작합니다.
    start_a = random_start(seed)
    start_b = random_start(seed)
    print("same_seed_start_A_deg=", start_a)
    print("same_seed_start_B_deg=", start_b)

    ## 하나의 생성기에서 연속으로 뽑으면 다음 값이 나옵니다.
    rng = np.random.default_rng(seed)
    sequence = [rng.uniform(-30, -10) for _ in range(3)]
    print("one_generator_three_hip_angles_deg=", sequence)


## ------------------------------------------------------------
## 함수기능 : 시작 자세와 난수 초기값의 역할을 살펴봅니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def main():
    ## 실험을 재현할 수 있도록 초기값을 정합니다.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=2026)
    args = parser.parse_args()
    if args.seed < 0:
        parser.error("seed는 0 이상의 정수입니다.")
    model, data = new_simulation()

    compare_runs(model, data)
    compare_seeds(args.seed)

    ## 기본 초기화만 하면 XML의 기준 자세로 돌아갑니다.
    mujoco.mj_resetData(model, data)
    mujoco.mj_forward(model, data)
    print("plain_reset_qpos_deg=", np.rad2deg(data.qpos), "time=", data.time)


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__ == "__main__":
    main()
