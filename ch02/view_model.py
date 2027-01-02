"""
02장 · 모델 조립과 중력 관찰
2장 조립 확인용 도구. 기본은 정지 화면, --simulate는 중력 관찰.

view_model.py models/duck_leg.xml --hip -20 --knee 50
macOS에서는 python 대신 같은 가상환경의 mjpython을 사용한다.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
import argparse
import math
import time
from pathlib import Path

import mujoco
import mujoco.viewer


## ------------------------------------------------------------
## 함수기능 : XML을 읽고 시작 자세를 설정합니다.
## 함수이름 : load_model
## 매개변수 : filename(XML 경로), hip(엉덩이 각도), knee(무릎 각도), 각도 단위는 도
## 반환결과 : 모델과 초기 상태
## ------------------------------------------------------------
def load_model(filename, hip=0.0, knee=0.0):
    ## 상대 경로는 이 파일이 있는 ch02 폴더에서 찾습니다.
    path = Path(filename)
    if not path.is_absolute():
        path = Path(__file__).resolve().parent / path
    model = mujoco.MjModel.from_xml_path(str(path))
    data = mujoco.MjData(model)

    ## 관절이 없는 도형은 기본 각도 0일 때 건너뜁니다. 지정한 각도는 라디안으로 변환합니다.
    for name, degrees in [("hip", hip), ("knee", knee)]:
        jid = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, name)
        if jid < 0:
            if degrees != 0:
                raise ValueError(f"이 모델에는 {name} 관절이 없습니다.")
            continue
        value = math.radians(degrees)
        if model.jnt_limited[jid] and not model.jnt_range[jid, 0] <= value <= model.jnt_range[jid, 1]:
            raise ValueError(f"{name}: XML의 관절 범위를 확인하세요.")
        data.qpos[model.jnt_qposadr[jid]] = value

    ## 시간은 진행하지 않고 물체 위치를 계산합니다.
    mujoco.mj_forward(model, data)
    return model, data


## ------------------------------------------------------------
## 함수기능 : 보고 싶은 모델과 관찰 방식을 읽습니다.
## 함수이름 : parse_options
## 매개변수 : 없음
## 반환결과 : 실행 설정
## ------------------------------------------------------------
def parse_options():
    ## --simulate를 생략하면 시간이 멈춘 상태로 모델만 관찰합니다.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", default="models/duck_leg.xml")
    parser.add_argument("--hip", type=float, default=0, help="시작 엉덩이 각도, 도")
    parser.add_argument("--knee", type=float, default=0, help="시작 무릎 각도, 도")
    parser.add_argument("--simulate", action="store_true", help="중력에 따른 움직임 관찰")

    return parser.parse_args()


## ------------------------------------------------------------
## 함수기능 : 시점을 맞춘 뒤 조립 상태나 중력에 의한 움직임을 표시합니다.
## 함수이름 : show_model
## 매개변수 : model(모델 구조), data(현재 상태), simulate(시간 진행 여부)
## 반환결과 : 없음
## ------------------------------------------------------------
def show_model(model, data, simulate):
    ## 몸통과 발끝이 한 화면에 보이도록 시점을 맞춥니다.
    with mujoco.viewer.launch_passive(model, data) as viewer:
        with viewer.lock():
            viewer.cam.lookat[:] = [-0.08, 0.0, 0.50]
            viewer.cam.distance = 1.75
            viewer.cam.azimuth = 135
            viewer.cam.elevation = -15
        ## 고정된 상자는 시간이 흘러도 떨어지지 않습니다. Info의 Time을 관찰하세요.
        while viewer.is_running():
            start = time.perf_counter()
            if simulate:
                mujoco.mj_step(model, data)
            viewer.sync()
            interval = model.opt.timestep if simulate else 1 / 30
            time.sleep(max(0.0, interval - (time.perf_counter() - start)))


## ------------------------------------------------------------
## 함수기능 : 모델의 자유도와 관찰 모드를 확인하고 창을 엽니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def main():
    ## 모델을 읽기 전에 옵션부터 해석합니다.
    args = parse_options()

    ## 출력된 관절 수와 구동기 수를 모델별로 비교합니다.
    model, data = load_model(args.model, args.hip, args.knee)
    print("MuJoCo:", mujoco.__version__)
    print("관절:", model.njnt, "자유도:", model.nv, "구동기:", model.nu)
    print("모드:", "중력 관찰" if args.simulate else "조립 확인 (시간 정지)")

    show_model(model, data, args.simulate)


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__ == "__main__":
    main()
