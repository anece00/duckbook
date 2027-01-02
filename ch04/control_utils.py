"""04장 공통: 03장과 같은 모델·관절 순서로 제어하기.

MuJoCo 문서의 버전과 독자 환경은 README 참고. 위치는 rad, 토크는 N*m.
"""
from pathlib import Path
import math
import numpy as np
import mujoco

ROOT = Path(__file__).resolve().parent
MODEL_DIR = ROOT / "models"
JOINTS = ("hip", "knee")
MOTORS = ("hip_motor", "knee_motor")
START_DEG = (-20.0, 50.0)
GOAL_DEG = (-17.64, 8.78)  # 3장 목표의 도달 가능한 반올림 관절 자세
TARGET_WORLD = np.array((0.30, -0.095, 0.25))


def open_sim(kind="motor"):
    if kind not in ("base", "motor", "position"):
        raise ValueError("kind는 base, motor, position 중 하나여야 합니다.")
    path = MODEL_DIR / f"duck_leg_{kind}.xml"
    model = mujoco.MjModel.from_xml_path(str(path))
    data = mujoco.MjData(model)
    return model, data


def joint_indices(model):
    """이 모델의 두 hinge 관절이 쓰는 배열 주소를 이름으로 찾는다."""
    qidx, vidx = [], []
    for name in JOINTS:
        joint_id = model.joint(name).id
        if model.jnt_type[joint_id] != mujoco.mjtJoint.mjJNT_HINGE:
            raise ValueError(f"{name} is not a hinge joint")
        qidx.append(int(model.jnt_qposadr[joint_id]))
        vidx.append(int(model.jnt_dofadr[joint_id]))
    return np.asarray(qidx, dtype=int), np.asarray(vidx, dtype=int)


def motor_indices(model):
    return np.asarray([model.actuator(name).id for name in MOTORS], dtype=int)


def _angles(values):
    result = np.asarray(values, dtype=float)
    if result.shape != (2,) or not np.all(np.isfinite(result)):
        raise ValueError("hip, knee 각도를 유한한 숫자 2개로 지정하세요.")
    return result


def joint_limits_deg(model):
    return np.rad2deg(np.asarray([model.jnt_range[model.joint(j).id] for j in JOINTS]))


def bounded_target(model, angles_deg):
    angles = _angles(angles_deg)
    limits = joint_limits_deg(model)
    return np.clip(angles, limits[:, 0], limits[:, 1])


def reset_pose(model, data, angles_deg=START_DEG):
    angles = _angles(angles_deg)
    limits = joint_limits_deg(model)
    if np.any(angles < limits[:, 0]-1e-10) or np.any(angles > limits[:, 1]+1e-10):
        raise ValueError("시작 각도가 관절 범위를 벗어났습니다.")
    mujoco.mj_resetData(model, data)
    qidx, _ = joint_indices(model)
    data.qpos[qidx] = np.deg2rad(angles)
    mujoco.mj_forward(model, data)  # 상태 계산. 시간 진행·모터 이동 아님.


def read_angles(model, data):
    qidx, vidx = joint_indices(model)
    return np.rad2deg(data.qpos[qidx].copy()), np.rad2deg(data.qvel[vidx].copy())


def toe_distance(data):
    return float(np.linalg.norm(data.site("toe").xpos - TARGET_WORLD))


def pd_command(model, data, target_deg, kp=20.0, kd=1.6):
    """수동 PD를 토크 motor에 적용한다. 원요구량과 제한된 ctrl을 구분한다."""
    target_deg = bounded_target(model, target_deg)
    if not math.isfinite(kp) or not math.isfinite(kd) or kp < 0 or kd < 0:
        raise ValueError("kp, kd는 0 이상의 유한한 숫자여야 합니다.")
    qidx, vidx = joint_indices(model)
    aidx = motor_indices(model)
    q_target = np.deg2rad(target_deg)
    requested = kp * (q_target - data.qpos[qidx]) - kd * data.qvel[vidx]
    limits = model.actuator_ctrlrange[aidx]
    bounded = np.clip(requested, limits[:, 0], limits[:, 1])
    data.ctrl[aidx] = bounded
    return requested.copy(), bounded.copy()


def steps_per_control(model, control_ms):
    if not math.isfinite(control_ms) or control_ms <= 0:
        raise ValueError("제어 주기(ms)는 양수여야 합니다.")
    ratio = (control_ms / 1000.0) / model.opt.timestep
    n = round(ratio)
    if n < 1 or abs(ratio - n) > 1e-8:
        raise ValueError("제어 주기는 물리 timestep의 양의 정수 배여야 합니다.")
    return int(n)


def physics_steps(model, data, count):
    for _ in range(count):
        mujoco.mj_step(model, data)


def summary(model, data):
    angles, velocities = read_angles(model, data)
    return (f"t={data.time:.3f}s  hip={angles[0]:.2f}deg  knee={angles[1]:.2f}deg  "
            f"hip_vel={velocities[0]:.2f}deg/s knee_vel={velocities[1]:.2f}deg/s  "
            f"toe_distance={toe_distance(data)*100:.3f}cm")
