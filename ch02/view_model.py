"""2장 조립 확인용 도구. 기본은 정지 화면, --simulate는 중력 관찰.

view_model.py models/duck_leg.xml --hip -20 --knee 50
macOS에서는 python 대신 같은 가상환경의 mjpython을 사용한다.
"""
import argparse
import math
import time
from pathlib import Path

import mujoco
import mujoco.viewer


def load_model(filename, hip=0.0, knee=0.0):
    path = Path(filename)
    if not path.is_absolute():
        path = Path(__file__).resolve().parent / path
    model = mujoco.MjModel.from_xml_path(str(path))
    data = mujoco.MjData(model)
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
    mujoco.mj_forward(model, data)
    return model, data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", default="models/duck_leg.xml")
    parser.add_argument("--hip", type=float, default=0, help="시작 엉덩이 각도, 도")
    parser.add_argument("--knee", type=float, default=0, help="시작 무릎 각도, 도")
    parser.add_argument("--simulate", action="store_true", help="중력에 따른 움직임 관찰")
    args = parser.parse_args()
    model, data = load_model(args.model, args.hip, args.knee)
    print("MuJoCo:", mujoco.__version__)
    print("관절:", model.njnt, "자유도:", model.nv, "구동기:", model.nu)
    print("모드:", "중력 관찰" if args.simulate else "조립 확인 (시간 정지)")
    with mujoco.viewer.launch_passive(model, data) as viewer:
        with viewer.lock():
            viewer.cam.lookat[:] = [-0.08, 0.0, 0.50]
            viewer.cam.distance = 1.75
            viewer.cam.azimuth = 135
            viewer.cam.elevation = -15
        while viewer.is_running():
            start = time.perf_counter()
            if args.simulate:
                mujoco.mj_step(model, data)
            viewer.sync()
            interval = model.opt.timestep if args.simulate else 1 / 30
            time.sleep(max(0.0, interval - (time.perf_counter() - start)))


if __name__ == "__main__":
    main()
