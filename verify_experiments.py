"""
선택 실습 01-06
01-06절 선택 점검: 중력·질량·접촉·초기화를 실제 MuJoCo로 검증합니다.

실행 성공 여부는 콘솔의 PASS와 함께 별도로 기록한다.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
import math
import mujoco
from first_ball import make_model


## ------------------------------------------------------------
## 함수기능 : 공을 0.2초간 떨어뜨려 높이를 구합니다.
## 함수이름 : fall_height
## 매개변수 : gravity(중력 m/s²), mass(질량 kg)
## 반환결과 : 공 중심 높이(m)
## ------------------------------------------------------------
def fall_height(gravity, mass=0.2):
    ## 공 중심의 z 좌표를 읽습니다.
    model = make_model(gravity_z=gravity, mass=mass)
    data = mujoco.MjData(model)
    for _ in range(40):
        mujoco.mj_step(model, data)
    return float(data.qpos[2])


## ------------------------------------------------------------
## 함수기능 : 중력과 질량을 바꿔 결과를 비교합니다.
## 함수이름 : check_gravity
## 매개변수 : 없음
## 반환결과 : 지구, 달, 무중력에서의 높이(m)
## ------------------------------------------------------------
def check_gravity():
    ## 한 번에 한 조건만 바꿉니다.
    earth = fall_height(-9.81)
    moon = fall_height(-1.62)
    zero = fall_height(0.0)
    heavy = fall_height(-9.81, 2.0)

    ## 공기 저항이 없어 질량만 바꿨을 때의 높이는 같습니다.
    assert 0.98 < earth < 1.03, earth
    assert 1.15 < moon < 1.19, moon
    assert math.isclose(zero, 1.2, abs_tol=1e-10), zero
    assert math.isclose(earth, heavy, abs_tol=1e-8), (earth, heavy)

    return earth, moon, zero


## ------------------------------------------------------------
## 함수기능 : 시간 간격을 줄였을 때 이론값과의 차이를 확인합니다.
## 함수이름 : check_timestep
## 매개변수 : earth(기본 시간 간격에서 측정한 높이 m)
## 반환결과 : 없음
## ------------------------------------------------------------
def check_timestep(earth):
    ## 시간 간격을 절반으로 줄이고 단계 수를 두 배로 늘립니다.
    exact = 1.2 - 0.5 * 9.81 * 0.2**2
    fine_model = make_model(gravity_z=-9.81, mass=0.2, height=1.2)
    fine_model.opt.timestep = 0.0025
    fine_data = mujoco.MjData(fine_model)
    for _ in range(80):
        mujoco.mj_step(fine_model, fine_data)
    assert abs(float(fine_data.qpos[2]) - exact) < abs(earth - exact)


## ------------------------------------------------------------
## 함수기능 : 바닥 접촉과 초기 상태 복원을 검사합니다.
## 함수이름 : check_contact
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def check_contact():
    ## 0.08m는 바닥에 놓인 공의 중심 높이와 같은 반지름입니다.
    model = make_model()
    data = mujoco.MjData(model)
    contacted = False
    for _ in range(600):
        mujoco.mj_step(model, data)
        contacted |= data.ncon > 0
    assert contacted, "공과 바닥의 접촉이 감지되지 않았습니다"
    assert 0.07 < data.qpos[2] < 0.09, data.qpos[2]

    ## 초기화 후 높이와 시각을 다시 확인합니다.
    mujoco.mj_resetData(model, data)
    mujoco.mj_forward(model, data)
    assert math.isclose(data.time, 0.0, abs_tol=1e-12)
    assert math.isclose(data.qpos[2], 1.2, abs_tol=1e-12)


## ------------------------------------------------------------
## 함수기능 : 공 실험의 검사를 모두 통과하면 결과를 표시합니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def main():
    ## 중력, 계산 간격, 접촉과 초기화를 순서대로 검사합니다.
    earth, moon, zero = check_gravity()
    check_timestep(earth)
    check_contact()

    ## 앞선 조건을 모두 만족해야 여기까지 도달합니다.
    print(f"PASS | MuJoCo {mujoco.__version__}")
    print(f"0.2초 높이: 지구={earth:.6f}, 달={moon:.6f}, 무중력={zero:.6f}")
    print("질량 변경, 바닥 접촉, 초기화 확인 완료")


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__ == "__main__":
    main()
