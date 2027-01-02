"""
예제 01-05
1장: 공을 떨어뜨리고 중력과 질량을 바꿔보는 첫 실습.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
import time

import mujoco

## ------------------------------------------------------------
## 낙하 조건
## ------------------------------------------------------------
GRAVITY_Z = -9.81       # z축 중력 가속도: 지구 -9.81, 달 -1.62, 무중력 0.0
BALL_MASS = 0.2         # 공의 질량, kg
START_HEIGHT = 1.2      # 공 중심의 시작 높이, m
RESET_AFTER = 3.0      # 이만큼의 시뮬레이션 시간이 지나면 처음으로 되돌리기


## ------------------------------------------------------------
## 함수기능 : 공과 바닥이 있는 장면을 만듭니다.
## 함수이름 : make_model
## 매개변수 : gravity_z(중력 m/s²), mass(질량 kg), height(공 중심 높이 m)
## 반환결과 : MuJoCo 모델
## ------------------------------------------------------------
def make_model(gravity_z=GRAVITY_Z, mass=BALL_MASS, height=START_HEIGHT):
    ## freejoint가 있어야 공이 고정되지 않고 중력에 따라 떨어집니다.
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


## ------------------------------------------------------------
## 함수기능 : 공의 출발점과 바닥이 함께 보이게 합니다.
## 함수이름 : set_camera
## 매개변수 : viewer(뷰어)
## 반환결과 : 없음 (시점 갱신)
## ------------------------------------------------------------
def set_camera(viewer):
    ## 뷰어가 카메라를 읽는 동안 설정이 섞이지 않도록 잠급니다.
    with viewer.lock():
        viewer.cam.lookat[:] = [0.0, 0.0, 0.55]
        viewer.cam.distance = 3.0
        viewer.cam.azimuth = 135.0
        viewer.cam.elevation = -20.0
    viewer.sync()


## ------------------------------------------------------------
## 함수기능 : 창을 닫을 때까지 공을 반복해 떨어뜨립니다.
## 함수이름 : run_viewer
## 매개변수 : viewer(뷰어), model(모델 구조), data(현재 상태)
## 반환결과 : 없음 (상태와 화면 갱신)
## ------------------------------------------------------------
def run_viewer(viewer, model, data):
    ## 시뮬레이션 시간으로 3초가 되면 초기 위치와 속도를 복원합니다.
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


## ------------------------------------------------------------
## 함수기능 : 기본 낙하 모델을 준비해 뷰어로 관찰합니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def main():
    ## 수치 실험에서는 뷰어 모듈이 필요 없으므로 여기서 불러옵니다.
    import mujoco.viewer

    model = make_model()
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    print(f"MuJoCo {mujoco.__version__} | gravity={GRAVITY_Z} | mass={BALL_MASS}")
    print("3초마다 처음으로 돌아옵니다. 창의 닫기 버튼으로 종료하세요.")

    ## 창을 닫으면 뷰어 자원을 자동으로 정리합니다.
    with mujoco.viewer.launch_passive(model, data) as viewer:
        set_camera(viewer)
        run_viewer(viewer, model, data)


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__ == "__main__":
    main()
