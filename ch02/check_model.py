"""
02장 · 완성 모델 검증
2장 완성 모델 점검. 화면이 없어도 실행할 수 있다.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
import argparse
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np
import mujoco
from view_model import load_model


## ------------------------------------------------------------
## 함수기능 : 관절과 고정 부위, 질량, 발끝 위치를 검사합니다.
## 함수이름 : check_structure
## 매개변수 : filename(XML 경로), model(모델 구조), data(현재 상태)
## 반환결과 : 없음
## ------------------------------------------------------------
def check_structure(filename, model, data):
    ## XML과 실제로 읽어 들인 관절 수를 비교합니다.
    path = Path(filename)
    if not path.is_absolute():
        path = Path(__file__).resolve().parent / path
    source = ET.parse(path).getroot()
    assert len(source.findall(".//joint")) == 2, "관절 태그는 두 개여야 합니다."
    assert model.njnt == model.nq == model.nv == 2, "두 hinge 관절인지 확인하세요."
    assert model.nu == 0, "2장에서는 구동기를 추가하지 않습니다."
    assert source.find(".//freejoint") is None, "몸통에 freejoint를 넣지 않습니다."

    ## 몸통과 왼쪽 다리는 고정되고 오른쪽 두 부위에는 질량과 관성이 있어야 합니다.
    for name in ["torso", "l_thigh", "l_shin"]:
        body = model.body(name)
        assert body.jntnum[0] == 0, f"{name}은 관절이 없어야 합니다."
    assert np.isfinite(model.body_mass).all() and np.isfinite(model.body_inertia).all()
    for name in ["r_thigh", "r_shin"]:
        body = model.body(name)
        assert body.mass[0] > 0 and np.all(body.inertia > 0), f"{name} 질량·관성 확인"

    ## 발끝의 소속과 좌표, 충돌 비활성 설정을 확인합니다.
    assert model.site("toe").bodyid[0] == model.body("r_shin").id
    assert np.allclose(data.site("toe").xpos, [0.235, -0.095, 0.205]), "기준 자세 발끝 좌표 확인"
    assert np.all(model.geom_contype == 0) and np.all(model.geom_conaffinity == 0)


## ------------------------------------------------------------
## 함수기능 : 세 자세에서 고정 부위와 발끝의 운동 평면을 확인합니다.
## 함수이름 : check_poses
## 매개변수 : filename(XML 경로), data(기준 자세)
## 반환결과 : 고정 부위별 기준 좌표
## ------------------------------------------------------------
def check_poses(filename, data):
    ## 오른쪽 다리가 움직여도 왼쪽 다리와 몸통의 위치는 변하지 않습니다.
    fixed_names = ["torso", "l_thigh", "l_shin"]
    fixed = {name: data.body(name).xpos.copy() for name in fixed_names}
    for hip, knee in [(0, 45), (-20, 50), (35, 95)]:
        _, pose = load_model(filename, hip, knee)
        for name in fixed_names:
            assert np.allclose(pose.body(name).xpos, fixed[name]), f"{name} 위치 변경"
        assert abs(pose.site("toe").xpos[1] + 0.095) < 1e-9, "발끝 운동 평면 확인"

    return fixed


## ------------------------------------------------------------
## 함수기능 : 5초 동안 물리 계산과 경고 발생 여부를 검사합니다.
## 함수이름 : check_motion
## 매개변수 : filename(XML 경로), fixed(기준 좌표)
## 반환결과 : 모델과 최종 상태
## ------------------------------------------------------------
def check_motion(filename, fixed):
    ## 각도와 속도에 계산할 수 없는 값이 생기지 않는지 살핍니다.
    model, data = load_model(filename, -20, 50)
    for _ in range(round(5.0 / model.opt.timestep)):
        mujoco.mj_step(model, data)
        assert np.isfinite(data.qpos).all() and np.isfinite(data.qvel).all()
        assert data.ncon == 0

    ## 최종 좌표와 경고 횟수를 확인합니다.
    mujoco.mj_forward(model, data)
    for name in fixed:
        assert np.allclose(data.body(name).xpos, fixed[name])
    assert all(int(w.number) == 0 for w in data.warning), "MuJoCo 경고 확인"

    return model, data


## ------------------------------------------------------------
## 함수기능 : 02장 완성 모델의 구조와 동작을 점검합니다.
## 함수이름 : check
## 매개변수 : filename(XML 경로)
## 반환결과 : 모델과 최종 상태
## ------------------------------------------------------------
def check(filename="models/duck_leg.xml"):
    ## 기준 자세에서 시작합니다.
    model, data = load_model(filename)

    check_structure(filename, model, data)
    fixed = check_poses(filename, data)
    model, data = check_motion(filename, fixed)

    ## 통과한 검사와 별도 확인이 필요한 항목을 구분합니다.
    print(f"PASS | MuJoCo {mujoco.__version__} | joints=2 | dof=2 | actuators=0")
    print("PASS | fixed torso/left leg | toe=(0.235, -0.095, 0.205) at zero pose")
    print("PASS | finite mass/inertia | 5-second simulation | contacts=0")
    print("이 검사는 외형 겹침, 모든 자세, 모든 운영체제의 화면을 보증하지 않습니다.")
    return model, data


## ------------------------------------------------------------
## 함수기능 : 명령줄에서 지정한 모델을 검사합니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def main():
    ## 경로를 생략하면 완성된 오리 다리를 검사합니다.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", default="models/duck_leg.xml")
    check(parser.parse_args().model)


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__ == "__main__":
    main()
