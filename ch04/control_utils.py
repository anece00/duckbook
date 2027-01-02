"""04장 공통: 03장과 같은 모델·관절 순서로 제어하기.

MuJoCo 문서의 버전과 독자 환경은 README 참고. 위치는 rad, 토크는 N*m.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
from pathlib import Path
import math
import numpy as np
import mujoco

## ------------------------------------------------------------
## 모델 경로와 관절 순서, 시작 자세와 목표
## ------------------------------------------------------------
ROOT = Path(__file__).resolve().parent
MODEL_DIR = ROOT / "models"
JOINTS = ("hip", "knee")
MOTORS = ("hip_motor", "knee_motor")
START_DEG = (-20.0, 50.0)
GOAL_DEG = (-17.64, 8.78)  # 3장 목표의 도달 가능한 반올림 관절 자세
TARGET_WORLD = np.array((0.30, -0.095, 0.25))


## ------------------------------------------------------------
## 함수기능 : 선택한 XML로 시뮬레이션을 준비합니다.
## 함수이름 : open_sim
## 매개변수 : kind(모델 종류)
## 반환결과 : 모델 구조와 초기 상태
## ------------------------------------------------------------
def open_sim(kind="motor"):
    ## 제공된 세 종류의 모델만 허용합니다.
    if kind not in ("base", "motor", "position"):
        raise ValueError("kind는 base, motor, position 중 하나여야 합니다.")

    ## 실행 위치에 영향을 받지 않도록 이 파일을 기준으로 경로를 찾습니다.
    path = MODEL_DIR / f"duck_leg_{kind}.xml"
    model = mujoco.MjModel.from_xml_path(str(path))
    data = mujoco.MjData(model)
    return model, data


## ------------------------------------------------------------
## 함수기능 : 두 관절의 위치와 속도 인덱스를 찾습니다.
## 함수이름 : joint_indices
## 매개변수 : model(모델 구조)
## 반환결과 : 위치 인덱스 배열과 속도 인덱스 배열
## ------------------------------------------------------------
def joint_indices(model):
    ## 회전축이 하나인 관절인지 확인한 뒤 위치와 속도 주소를 따로 저장합니다.
    qidx, vidx = [], []
    for name in JOINTS:
        joint_id = model.joint(name).id
        if model.jnt_type[joint_id] != mujoco.mjtJoint.mjJNT_HINGE:
            raise ValueError(f"{name} is not a hinge joint")
        qidx.append(int(model.jnt_qposadr[joint_id]))
        vidx.append(int(model.jnt_dofadr[joint_id]))
    return np.asarray(qidx, dtype=int), np.asarray(vidx, dtype=int)


## ------------------------------------------------------------
## 함수기능 : 모터 입력 순서를 확인합니다.
## 함수이름 : motor_indices
## 매개변수 : model(모델 구조)
## 반환결과 : 두 모터의 번호 배열
## ------------------------------------------------------------
def motor_indices(model):
    ## XML 나열 순서가 바뀌어도 엉덩이, 무릎 순으로 읽습니다.
    return np.asarray([model.actuator(name).id for name in MOTORS], dtype=int)


## ------------------------------------------------------------
## 함수기능 : 각도 두 개가 올바른 숫자인지 검사합니다.
## 함수이름 : _angles
## 매개변수 : values(각도 두 개)
## 반환결과 : 실수 배열
## ------------------------------------------------------------
def _angles(values):
    ## 값이 빠지거나 무한대가 들어오면 계산을 중지합니다.
    result = np.asarray(values, dtype=float)
    if result.shape != (2,) or not np.all(np.isfinite(result)):
        raise ValueError("hip, knee 각도를 유한한 숫자 2개로 지정하세요.")
    return result


## ------------------------------------------------------------
## 함수기능 : 관절이 움직일 수 있는 범위를 읽습니다.
## 함수이름 : joint_limits_deg
## 매개변수 : model(모델 구조)
## 반환결과 : 최솟값과 최댓값을 담은 2행 2열 배열
## ------------------------------------------------------------
def joint_limits_deg(model):
    ## 모델에 저장된 라디안 범위를 도 단위로 변환합니다.
    return np.rad2deg(np.asarray([model.jnt_range[model.joint(j).id] for j in JOINTS]))


## ------------------------------------------------------------
## 함수기능 : 목표를 관절별 허용 범위로 제한합니다.
## 함수이름 : bounded_target
## 매개변수 : model(모델 구조), angles_deg(요청 각도)
## 반환결과 : 조정한 목표 각도(도)
## ------------------------------------------------------------
def bounded_target(model, angles_deg):
    ## 첫 열은 최솟값, 두 번째 열은 최댓값입니다.
    angles = _angles(angles_deg)
    limits = joint_limits_deg(model)
    return np.clip(angles, limits[:, 0], limits[:, 1])


## ------------------------------------------------------------
## 함수기능 : 시뮬레이션을 지정한 자세로 초기화합니다.
## 함수이름 : reset_pose
## 매개변수 : model(모델 구조), data(현재 상태), angles_deg(시작 각도)
## 반환결과 : 없음 (data를 초기화합니다.)
## ------------------------------------------------------------
def reset_pose(model, data, angles_deg=START_DEG):
    ## 시작 각도가 범위를 벗어나면 입력 오류를 알려 줍니다.
    angles = _angles(angles_deg)
    limits = joint_limits_deg(model)
    if np.any(angles < limits[:, 0]-1e-10) or np.any(angles > limits[:, 1]+1e-10):
        raise ValueError("시작 각도가 관절 범위를 벗어났습니다.")

    ## 시간과 속도를 초기화하고 새 각도에 맞춰 발끝 위치를 계산합니다.
    mujoco.mj_resetData(model, data)
    qidx, _ = joint_indices(model)
    data.qpos[qidx] = np.deg2rad(angles)
    mujoco.mj_forward(model, data)  # 상태 계산. 시간 진행·모터 이동 아님.


## ------------------------------------------------------------
## 함수기능 : 현재 자세와 회전 속도를 읽습니다.
## 함수이름 : read_angles
## 매개변수 : model(모델 구조), data(현재 상태)
## 반환결과 : 각도(도)와 각속도(도/초) 배열
## ------------------------------------------------------------
def read_angles(model, data):
    ## 다음 물리 단계에서 값이 바뀌어도 기록이 남도록 복사합니다.
    qidx, vidx = joint_indices(model)
    return np.rad2deg(data.qpos[qidx].copy()), np.rad2deg(data.qvel[vidx].copy())


## ------------------------------------------------------------
## 함수기능 : 발끝에서 03장의 목표점까지 거리를 구합니다.
## 함수이름 : toe_distance
## 매개변수 : data(현재 상태)
## 반환결과 : 직선거리(m)
## ------------------------------------------------------------
def toe_distance(data):
    ## 두 점을 같은 세계 좌표계에서 빼고 그 벡터의 길이를 구합니다.
    return float(np.linalg.norm(data.site("toe").xpos - TARGET_WORLD))


## ------------------------------------------------------------
## 함수기능 : 각도 오차와 현재 속도로 모터 토크를 정합니다.
## 함수이름 : pd_command
## 매개변수 : model(모델 구조), data(현재 상태), target_deg(목표 각도), kp(비례 계수), kd(미분 계수)
## 반환결과 : 요청 토크와 제한 후 입력 토크(N·m)
## ------------------------------------------------------------
def pd_command(model, data, target_deg, kp=20.0, kd=1.6):
    ## 목표를 관절 범위로 제한하고 제어 계수를 검사합니다.
    target_deg = bounded_target(model, target_deg)
    if not math.isfinite(kp) or not math.isfinite(kd) or kp < 0 or kd < 0:
        raise ValueError("kp, kd는 0 이상의 유한한 숫자여야 합니다.")

    ## P항은 각도 차이를 줄이고 D항은 현재 회전 방향과 반대로 제동합니다.
    qidx, vidx = joint_indices(model)
    aidx = motor_indices(model)
    q_target = np.deg2rad(target_deg)
    requested = kp * (q_target - data.qpos[qidx]) - kd * data.qvel[vidx]

    ## 모터별 허용 범위를 적용하고 제한 전후를 비교할 수 있게 돌려줍니다.
    limits = model.actuator_ctrlrange[aidx]
    bounded = np.clip(requested, limits[:, 0], limits[:, 1])
    data.ctrl[aidx] = bounded
    return requested.copy(), bounded.copy()


## ------------------------------------------------------------
## 함수기능 : 한 제어 주기에 필요한 물리 단계 수를 계산합니다.
## 함수이름 : steps_per_control
## 매개변수 : model(모델 구조), control_ms(제어 주기, ms)
## 반환결과 : 물리 계산 횟수
## ------------------------------------------------------------
def steps_per_control(model, control_ms):
    ## 밀리초를 초로 바꿉니다. 예를 들어 10ms는 2ms짜리 물리 단계 5회입니다.
    if not math.isfinite(control_ms) or control_ms <= 0:
        raise ValueError("제어 주기(ms)는 양수여야 합니다.")
    ratio = (control_ms / 1000.0) / model.opt.timestep
    n = round(ratio)
    if n < 1 or abs(ratio - n) > 1e-8:
        raise ValueError("제어 주기는 물리 timestep의 양의 정수 배여야 합니다.")
    return int(n)


## ------------------------------------------------------------
## 함수기능 : 지정한 횟수만큼 시간을 진행합니다.
## 함수이름 : physics_steps
## 매개변수 : model(모델 구조), data(현재 상태), count(반복 횟수)
## 반환결과 : 없음 (data의 시간과 자세가 바뀝니다.)
## ------------------------------------------------------------
def physics_steps(model, data, count):
    ## 모터 명령을 유지한 채 물리 법칙에 따라 상태를 갱신합니다.
    for _ in range(count):
        mujoco.mj_step(model, data)


## ------------------------------------------------------------
## 함수기능 : 시간, 관절 상태와 발끝 거리를 한 줄로 정리합니다.
## 함수이름 : summary
## 매개변수 : model(모델 구조), data(현재 상태)
## 반환결과 : 터미널에 표시할 문자열
## ------------------------------------------------------------
def summary(model, data):
    ## 각도와 속도는 도 기준으로, 발끝 거리는 cm로 표시합니다.
    angles, velocities = read_angles(model, data)
    return (f"t={data.time:.3f}s  hip={angles[0]:.2f}deg  knee={angles[1]:.2f}deg  "
            f"hip_vel={velocities[0]:.2f}deg/s knee_vel={velocities[1]:.2f}deg/s  "
            f"toe_distance={toe_distance(data)*100:.3f}cm")
