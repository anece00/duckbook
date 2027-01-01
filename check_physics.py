"""01-06절: 그래픽 창 없이 설치와 물리 계산을 확인한다."""

import mujoco

from first_ball import make_model


model = make_model()
data = mujoco.MjData(model)

for _ in range(40):
    mujoco.mj_step(model, data)

print("MuJoCo:", mujoco.__version__)
print(f"시뮬레이션 시간: {data.time:.3f} s")
print(f"공 중심 높이: {data.qpos[2]:.3f} m")
