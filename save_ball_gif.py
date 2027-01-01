"""선택 미션: 기본 공 실험의 3초를 GIF로 저장한다."""
from pathlib import Path

import mujoco
from PIL import Image

from first_ball import make_model

model = make_model()
data = mujoco.MjData(model)
camera = mujoco.MjvCamera()
camera.lookat[:] = [0.0, 0.0, 0.55]
camera.distance = 3.0
camera.azimuth = 135.0
camera.elevation = -20.0
frames = []

with mujoco.Renderer(model, height=360, width=640) as renderer:
    for frame_index in range(76):
        if frame_index > 0:
            # 0.005초씩 8번 진행하면 다음 촬영 시각은 0.04초 뒤다.
            for _ in range(8):
                mujoco.mj_step(model, data)
        # 화면에 그릴 물체의 위치도 현재 상태에 맞춘다.
        mujoco.mj_forward(model, data)
        renderer.update_scene(data, camera=camera)
        frames.append(Image.fromarray(renderer.render()))

output = Path(__file__).resolve().with_name("my_first_ball.gif")
frames[0].save(
    output,
    save_all=True,
    append_images=frames[1:],
    duration=40,
    loop=0,
)
print(f"저장 완료: {output.name}")
