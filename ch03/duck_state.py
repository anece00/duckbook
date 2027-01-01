"""3장 공통 함수: 2장 모델 읽기, 시작 자세 지정, 숫자 기록."""
from pathlib import Path
import math

import mujoco
import numpy as np

MODEL_PATH = Path(__file__).resolve().parent / "models" / "duck_leg.xml"
JOINT_NAMES = ("hip", "knee")
# 관절 범위 안에서 발끝이 닿을 수 있는 세계 좌표. 지정만으로 제어하지는 않는다.
TARGET = np.array([0.30, -0.095, 0.25], dtype=float)
CSV_FIELDS = (
    "time_s", "hip_rad", "knee_rad", "hip_deg", "knee_deg",
    "hip_rad_s", "knee_rad_s", "toe_x_m", "toe_y_m", "toe_z_m",
    "target_x_m", "target_y_m", "target_z_m", "distance_m",
)


def new_simulation():
    model = mujoco.MjModel.from_xml_path(str(MODEL_PATH))
    data = mujoco.MjData(model)
    return model, data


def joint_addresses(model, name):
    """이 장의 hinge 관절의 qpos / qvel 배열 위치를 이름으로 찾습니다."""
    joint_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, name)
    if joint_id < 0:
        raise ValueError(f"관절 이름을 찾을 수 없습니다: {name}")
    if model.jnt_type[joint_id] != mujoco.mjtJoint.mjJNT_HINGE:
        raise ValueError("이 함수는 이 장의 hinge 관절만 다룹니다.")
    return int(model.jnt_qposadr[joint_id]), int(model.jnt_dofadr[joint_id])


def reset_pose(model, data, hip_deg=-20.0, knee_deg=50.0):
    """기본 상태로 되돌린 뒤 시작 각도(도)를 지정한다. 제어 명령이 아니다."""
    values = {}
    for name, degrees in zip(JOINT_NAMES, (hip_deg, knee_deg)):
        if not math.isfinite(degrees):
            raise ValueError("시작 각도는 유한한 수여야 합니다.")
        jid = model.joint(name).id
        value = math.radians(degrees)
        if model.jnt_limited[jid]:
            low, high = model.jnt_range[jid]
            if not low <= value <= high:
                raise ValueError(f"{name}: XML에 지정한 시작 각도 범위를 확인하세요.")
        values[name] = value
    mujoco.mj_resetData(model, data)
    for name, value in values.items():
        qadr, _ = joint_addresses(model, name)
        data.qpos[qadr] = value
    # qvel, time, 적용한 힘 등은 reset에서 기본값으로 돌아간다.
    mujoco.mj_forward(model, data)


def read_state(model, data, target=TARGET):
    """현재 qpos에 맞춰 좌표를 갱신한 뒤 독립적인 숫자 사전을 반환한다."""
    target = np.asarray(target, dtype=float)
    if target.shape != (3,) or not np.all(np.isfinite(target)):
        raise ValueError("목표는 유한한 세계 좌표 [x, y, z] 세 값이어야 합니다.")
    mujoco.mj_forward(model, data)
    toe = data.site("toe").xpos.copy()
    result = {"time_s": float(data.time)}
    for name in JOINT_NAMES:
        qadr, vadr = joint_addresses(model, name)
        value = float(data.qpos[qadr])
        result[name + "_rad"] = value
        result[name + "_deg"] = math.degrees(value)
        result[name + "_rad_s"] = float(data.qvel[vadr])
    for i, axis in enumerate("xyz"):
        result[f"toe_{axis}_m"] = float(toe[i])
        result[f"target_{axis}_m"] = float(target[i])
    result["distance_m"] = float(np.linalg.norm(target - toe))
    return result


def step_count(seconds, timestep):
    """기간이 timestep의 정수 배일 때만 단계 수를 정한다."""
    if not math.isfinite(seconds) or seconds <= 0:
        raise ValueError("기간은 0보다 큰 유한한 초 단위 수여야 합니다.")
    count = round(seconds / timestep)
    if count < 1 or not math.isclose(count * timestep, seconds, abs_tol=1e-10):
        raise ValueError("기간은 timestep의 정수 배로 지정하세요.")
    return count
