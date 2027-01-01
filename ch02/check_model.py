"""2장 완성 모델 점검. 화면이 없어도 실행할 수 있다."""
import argparse
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np
import mujoco
from view_model import load_model


def check(filename="models/duck_leg.xml"):
    model, data = load_model(filename)
    path = Path(filename)
    if not path.is_absolute():
        path = Path(__file__).resolve().parent / path
    source = ET.parse(path).getroot()
    assert len(source.findall(".//joint")) == 2, "관절 태그는 두 개여야 합니다."
    assert model.njnt == model.nq == model.nv == 2, "두 hinge 관절인지 확인하세요."
    assert model.nu == 0, "2장에서는 구동기를 추가하지 않습니다."
    assert source.find(".//freejoint") is None, "몸통에 freejoint를 넣지 않습니다."
    for name in ["torso", "l_thigh", "l_shin"]:
        body = model.body(name)
        assert body.jntnum[0] == 0, f"{name}은 관절이 없어야 합니다."
    assert np.isfinite(model.body_mass).all() and np.isfinite(model.body_inertia).all()
    for name in ["r_thigh", "r_shin"]:
        body = model.body(name)
        assert body.mass[0] > 0 and np.all(body.inertia > 0), f"{name} 질량·관성 확인"
    assert model.site("toe").bodyid[0] == model.body("r_shin").id
    assert np.allclose(data.site("toe").xpos, [0.235, -0.095, 0.205]), "기준 자세 발끝 좌표 확인"
    assert np.all(model.geom_contype == 0) and np.all(model.geom_conaffinity == 0)
    fixed_names = ["torso", "l_thigh", "l_shin"]
    fixed = {name: data.body(name).xpos.copy() for name in fixed_names}
    for hip, knee in [(0, 45), (-20, 50), (35, 95)]:
        _, pose = load_model(filename, hip, knee)
        for name in fixed_names:
            assert np.allclose(pose.body(name).xpos, fixed[name]), f"{name} 위치 변경"
        assert abs(pose.site("toe").xpos[1] + 0.095) < 1e-9, "발끝 운동 평면 확인"
    model, data = load_model(filename, -20, 50)
    for _ in range(round(5.0 / model.opt.timestep)):
        mujoco.mj_step(model, data)
        assert np.isfinite(data.qpos).all() and np.isfinite(data.qvel).all()
        assert data.ncon == 0
    mujoco.mj_forward(model, data)
    for name in fixed_names:
        assert np.allclose(data.body(name).xpos, fixed[name])
    assert all(int(w.number) == 0 for w in data.warning), "MuJoCo 경고 확인"
    print(f"PASS | MuJoCo {mujoco.__version__} | joints=2 | dof=2 | actuators=0")
    print("PASS | fixed torso/left leg | toe=(0.235, -0.095, 0.205) at zero pose")
    print("PASS | finite mass/inertia | 5-second simulation | contacts=0")
    print("이 검사는 외형 겹침, 모든 자세, 모든 운영체제의 화면을 보증하지 않습니다.")
    return model, data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", default="models/duck_leg.xml")
    check(parser.parse_args().model)
