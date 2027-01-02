"""
예제 03-04
발끝과 목표를 같은 세계 좌표계에서 비교합니다. 목표로 제어하지는 않습니다.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
import argparse
import mujoco
import numpy as np
from duck_state import TARGET, new_simulation, reset_pose


## ------------------------------------------------------------
## 함수기능 : 시작 각도와 목표 좌표를 확인합니다.
## 함수이름 : prepare_pose
## 매개변수 : 없음
## 반환결과 : 모델, 초기 상태, 세계 좌표계의 목표점(m)
## ------------------------------------------------------------
def prepare_pose():
    ## 목표는 x, y, z 세 좌표로 지정합니다.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hip", type=float, default=0.0)
    parser.add_argument("--knee", type=float, default=0.0)
    parser.add_argument("--target", type=float, nargs=3, default=TARGET.tolist(),
                        metavar=("X", "Y", "Z"))
    args = parser.parse_args()
    target = np.array(args.target, dtype=float)
    if not np.all(np.isfinite(target)):
        parser.error("목표에는 유한한 숫자 세 개를 넣으세요.")

    ## 시작 각도가 관절 범위를 벗어나면 입력 오류를 표시합니다.
    model, data = new_simulation()
    try:
        reset_pose(model, data, args.hip, args.knee)
    except ValueError as error:
        parser.error(str(error))

    return model, data, target


## ------------------------------------------------------------
## 함수기능 : 세계 좌표계에서 발끝과 목표의 거리를 구합니다.
## 함수이름 : measure_distance
## 매개변수 : model(모델 구조), data(현재 상태), target(목표 좌표 m)
## 반환결과 : 발끝 좌표, 목표까지 변위, 거리(m)
## ------------------------------------------------------------
def measure_distance(model, data, target):
    ## 목표에서 발끝 좌표를 빼고 벡터의 길이를 구합니다.
    mujoco.mj_forward(model, data)
    toe = data.site("toe").xpos.copy()
    delta = target - toe
    distance = float(np.linalg.norm(delta))

    return toe, delta, distance


## ------------------------------------------------------------
## 함수기능 : 현재 자세에서 발끝이 목표에 얼마나 가까운지 확인합니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def main():
    ## 모터를 구동하지 않고 지정한 자세만 계산합니다.
    model, data, target = prepare_pose()
    toe, delta, distance = measure_distance(model, data, target)

    ## 정강이 기준 좌표와 세계 좌표를 구분합니다. 0.02m는 2cm입니다.
    print("toe local (r_shin m):", model.site("toe").pos)
    print("toe world (m):", np.round(toe, 6))
    print("target world (m):", target)
    print("target - toe (m):", np.round(delta, 6))
    print(f"distance={distance:.6f} m ({distance * 100:.3f} cm)")
    print(f"within_2cm={distance <= 0.02}, simulation_time={data.time:.3f} s")


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__ == "__main__":
    main()
