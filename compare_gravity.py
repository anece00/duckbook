"""같은 시뮬레이션 시간에서 중력과 질량을 비교한다. 창은 열지 않는다."""
import mujoco
from first_ball import make_model

cases = [
    ("earth", -9.81, 0.2),
    ("moon", -1.62, 0.2),
    ("zero", 0.0, 0.2),
    ("heavy", -9.81, 2.0),
]

print(f"MuJoCo {mujoco.__version__}")
print("case   gravity   mass   time   height")
for name, gravity, mass in cases:
    model = make_model(gravity_z=gravity, mass=mass, height=1.2)
    data = mujoco.MjData(model)
    for _ in range(40):
        mujoco.mj_step(model, data)
    print(f"{name:5s} {gravity:8.2f} {mass:6.1f} "
          f"{data.time:6.3f} {data.qpos[2]:8.6f}")
