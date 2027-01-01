"""1장: 공을 떨어뜨리고 중력과 질량을 바꿔보는 첫 실습."""

import time

import mujoco


GRAVITY_Z = -9.81       # z축 중력 가속도: 지구 -9.81, 달 -1.62, 무중력 0.0
BALL_MASS = 0.2         # 공의 질량, kg
START_HEIGHT = 1.2      # 공 중심의 시작 높이, m
RESET_AFTER = 3.0      # 이만큼의 시뮬레이션 시간이 지나면 처음으로 되돌리기


def make_model(gravity_z=GRAVITY_Z, mass=BALL_MASS, height=START_HEIGHT):
    """숫자로 정한 실험 조건을 MJCF 장면으로 만든다."""
    xml = f"""
    <mujoco model="first_ball">
      <option timestep="0.005" gravity="0 0 {gravity_z}"
              density="0" viscosity="0"/>
      <worldbody>
        <light pos="1 -1 3" dir="-1 1 -3"/>
        <geom name="floor" type="plane" size="3 3 0.1"
              rgba="0.22 0.28 0.34 1"/>
        <body name="ball" pos="0 0 {height}">
          <freejoint name="ball_free"/>
          <geom name="ball_shape" type="sphere" size="0.08"
                mass="{mass}" rgba="1 0.55 0.05 1"/>
        </body>
      </worldbody>
    </mujoco>
    """
    return mujoco.MjModel.from_xml_string(xml)


def main():
    # GUI를 열 때에만 뷰어 모듈을 사용한다.
    import mujoco.viewer

    model = make_model()
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    print(f"MuJoCo {mujoco.__version__} | gravity={GRAVITY_Z} | mass={BALL_MASS}")
    print("3초마다 처음으로 돌아옵니다. 창의 닫기 버튼으로 종료하세요.")

    with mujoco.viewer.launch_passive(model, data) as viewer:
        with viewer.lock():
            viewer.cam.lookat[:] = [0.0, 0.0, 0.55]
            viewer.cam.distance = 3.0
            viewer.cam.azimuth = 135.0
            viewer.cam.elevation = -20.0
        viewer.sync()

        while viewer.is_running():
            started = time.perf_counter()
            with viewer.lock():
                if data.time >= RESET_AFTER:
                    mujoco.mj_resetData(model, data)
                    mujoco.mj_forward(model, data)
                else:
                    mujoco.mj_step(model, data)
            viewer.sync()

            # 물리 시간과 화면 진행이 지나치게 벌어지지 않게 잠시 기다린다.
            remaining = model.opt.timestep - (time.perf_counter() - started)
            if remaining > 0:
                time.sleep(remaining)


if __name__ == "__main__":
    main()
