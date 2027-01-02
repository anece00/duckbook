"""
03장 공통 모듈
3장 공통 함수: 2장 모델 읽기, 시작 자세 지정, 숫자 기록.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
from pathlib import Path
import math

import mujoco
import numpy as np

## ------------------------------------------------------------
## 모델과 기록 기준
## ------------------------------------------------------------
MODEL_PATH = Path(__file__).resolve().parent / "models" / "duck_leg.xml"
JOINT_NAMES = ("hip", "knee")
# 관절 범위 안에서 발끝이 닿을 수 있는 세계 좌표. 지정만으로 제어하지는 않는다.
TARGET = np.array([0.30, -0.095, 0.25], dtype=float)
CSV_FIELDS = (
    "time_s", "hip_rad", "knee_rad", "hip_deg", "knee_deg",
    "hip_rad_s", "knee_rad_s", "toe_x_m", "toe_y_m", "toe_z_m",
    "target_x_m", "target_y_m", "target_z_m", "distance_m",
)


## ------------------------------------------------------------
## 함수기능 : 오리 모델과 독립적인 상태를 준비합니다.
## 함수이름 : new_simulation
## 매개변수 : 없음
## 반환결과 : 모델과 상태
## ------------------------------------------------------------
def new_simulation():
    ## 실험마다 새 상태를 만들어 이전 계산의 영향을 피합니다.
    model = mujoco.MjModel.from_xml_path(str(MODEL_PATH))
    data = mujoco.MjData(model)
    return model, data


## ------------------------------------------------------------
## 함수기능 : 관절 이름으로 각도와 속도의 저장 위치를 찾습니다.
## 함수이름 : joint_addresses
## 매개변수 : model(모델 구조), name(관절 이름)
## 반환결과 : 위치 인덱스와 속도 인덱스
## ------------------------------------------------------------
def joint_addresses(model, name):
    ## 한 축으로 회전하는 관절만 다루므로 관절당 인덱스가 하나씩 필요합니다.
    joint_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, name)
    if joint_id < 0:
        raise ValueError(f"관절 이름을 찾을 수 없습니다: {name}")
    if model.jnt_type[joint_id] != mujoco.mjtJoint.mjJNT_HINGE:
        raise ValueError("이 함수는 이 장의 hinge 관절만 다룹니다.")
    return int(model.jnt_qposadr[joint_id]), int(model.jnt_dofadr[joint_id])


## ------------------------------------------------------------
## 함수기능 : 시간과 속도를 초기화하고 시작 자세를 설정합니다.
## 함수이름 : reset_pose
## 매개변수 : model(모델 구조), data(현재 상태), hip_deg, knee_deg(시작 각도, 도)
## 반환결과 : 없음 (data 갱신)
## ------------------------------------------------------------
def reset_pose(model, data, hip_deg=-20.0, knee_deg=50.0):
    ## 모든 각도를 검사한 후에만 상태를 바꿉니다.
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

    ## 각도를 라디안으로 넣고 시간을 진행하지 않은 채 좌표를 갱신합니다.
    mujoco.mj_resetData(model, data)
    for name, value in values.items():
        qadr, _ = joint_addresses(model, name)
        data.qpos[qadr] = value
    # qvel, time, 적용한 힘 등은 reset에서 기본값으로 돌아간다.
    mujoco.mj_forward(model, data)


## ------------------------------------------------------------
## 함수기능 : 현재 관절과 발끝 위치를 한 행으로 정리합니다.
## 함수이름 : read_state
## 매개변수 : model(모델 구조), data(현재 상태), target(목표 좌표 m)
## 반환결과 : CSV 열 이름에 대응하는 상태 사전
## ------------------------------------------------------------
def read_state(model, data, target=TARGET):
    ## 목표와 발끝은 모두 세계 좌표계를 사용합니다.
    target = np.asarray(target, dtype=float)
    if target.shape != (3,) or not np.all(np.isfinite(target)):
        raise ValueError("목표는 유한한 세계 좌표 [x, y, z] 세 값이어야 합니다.")
    mujoco.mj_forward(model, data)
    toe = data.site("toe").xpos.copy()

    ## 같은 각도를 라디안과 도 단위로 각각 기록합니다.
    result = {"time_s": float(data.time)}
    for name in JOINT_NAMES:
        qadr, vadr = joint_addresses(model, name)
        value = float(data.qpos[qadr])
        result[name + "_rad"] = value
        result[name + "_deg"] = math.degrees(value)
        result[name + "_rad_s"] = float(data.qvel[vadr])

    ## 세 축의 좌표와 직선거리를 m 단위로 저장합니다.
    for i, axis in enumerate("xyz"):
        result[f"toe_{axis}_m"] = float(toe[i])
        result[f"target_{axis}_m"] = float(target[i])
    result["distance_m"] = float(np.linalg.norm(target - toe))
    return result


## ------------------------------------------------------------
## 함수기능 : 실험 시간을 물리 단계 수로 변환합니다.
## 함수이름 : step_count
## 매개변수 : seconds(총 시간), timestep(한 단계의 시간), 단위는 초
## 반환결과 : 정수 단계 수
## ------------------------------------------------------------
def step_count(seconds, timestep):
    ## 반올림으로 총 실험 시간이 달라지는 입력을 거부합니다.
    if not math.isfinite(seconds) or seconds <= 0:
        raise ValueError("기간은 0보다 큰 유한한 초 단위 수여야 합니다.")
    count = round(seconds / timestep)
    if count < 1 or not math.isclose(count * timestep, seconds, abs_tol=1e-10):
        raise ValueError("기간은 timestep의 정수 배로 지정하세요.")
    return count
