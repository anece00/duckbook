"""01-06절 선택 점검: 중력·질량·접촉·초기화를 실제 MuJoCo로 검증합니다.

실행 성공 여부는 콘솔의 PASS와 함께 별도로 기록한다.
"""

import math
import mujoco
from first_ball import make_model


def fall_height(gravity, mass=0.2):
    model = make_model(gravity_z=gravity, mass=mass)
    data = mujoco.MjData(model)
    for _ in range(40):
        mujoco.mj_step(model, data)
    return float(data.qpos[2])


def main():
    earth = fall_height(-9.81)
    moon = fall_height(-1.62)
    zero = fall_height(0.0)
    heavy = fall_height(-9.81, 2.0)
    assert 0.98 < earth < 1.03, earth
    assert 1.15 < moon < 1.19, moon
    assert math.isclose(zero, 1.2, abs_tol=1e-10), zero
    assert math.isclose(earth, heavy, abs_tol=1e-8), (earth, heavy)
    # 연속시간의 자유낙하 해와 비교하고, 시간 간격을 줄였을 때 오차를 확인한다.
    exact = 1.2 - 0.5 * 9.81 * 0.2**2
    fine_model = make_model(gravity_z=-9.81, mass=0.2, height=1.2)
    fine_model.opt.timestep = 0.0025
    fine_data = mujoco.MjData(fine_model)
    for _ in range(80):
        mujoco.mj_step(fine_model, fine_data)
    assert abs(float(fine_data.qpos[2]) - exact) < abs(earth - exact)
    model = make_model()
    data = mujoco.MjData(model)
    contacted = False
    for _ in range(600):
        mujoco.mj_step(model, data)
        contacted |= data.ncon > 0
    assert contacted, "공과 바닥의 접촉이 감지되지 않았습니다"
    assert 0.07 < data.qpos[2] < 0.09, data.qpos[2]
    mujoco.mj_resetData(model, data)
    mujoco.mj_forward(model, data)
    assert math.isclose(data.time, 0.0, abs_tol=1e-12)
    assert math.isclose(data.qpos[2], 1.2, abs_tol=1e-12)
    print(f"PASS | MuJoCo {mujoco.__version__}")
    print(f"0.2초 높이: 지구={earth:.6f}, 달={moon:.6f}, 무중력={zero:.6f}")
    print("질량 변경, 바닥 접촉, 초기화 확인 완료")
if __name__ == "__main__":
    main()
