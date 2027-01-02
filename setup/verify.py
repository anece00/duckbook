"""Verify physics and image generation without overwriting reader results."""
import io
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mujoco
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from first_ball import make_model

model = make_model(-9.81, 0.2, 1.2)
data = mujoco.MjData(model)
mujoco.mj_step(model, data, nstep=40)
if abs(data.time - .2) > 1e-7 or abs(data.qpos[2] - .998895) > 1e-6:
    raise ValueError("기본 공의 시간 또는 높이가 다릅니다.")
print("MuJoCo", mujoco.__version__, "PASS | 0.200 s | 0.998895 m")
images = []
for height in [1.2, data.qpos[2]]:
    fig, ax = plt.subplots(figsize=(2, 2))
    ax.set_ylim(0, 1.5)
    ax.plot([0], [height], "o")
    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    images.append(Image.open(buf).convert("RGB"))
gif = io.BytesIO()
images[0].save(gif, "GIF", save_all=True, append_images=images[1:], duration=100)
if Image.open(gif).n_frames != 2:
    raise ValueError("GIF 검사 실패")
print("PNG + GIF PASS | 실제 OpenGL 화면은 공 낙하 창에서 확인하세요.")
