"""
예제 01-05 · 선택 실습
선택 미션: 기본 공 실험의 3초를 GIF로 저장한다.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
from pathlib import Path

import mujoco
from PIL import Image

from first_ball import make_model


## ------------------------------------------------------------
## 함수기능 : 공의 낙하 장면을 담을 시점을 정합니다.
## 함수이름 : make_camera
## 매개변수 : 없음
## 반환결과 : 설정한 카메라
## ------------------------------------------------------------
def make_camera():
    ## 뷰어와 같은 방향에서 바라보도록 맞춥니다.
    camera = mujoco.MjvCamera()
    camera.lookat[:] = [0.0, 0.0, 0.55]
    camera.distance = 3.0
    camera.azimuth = 135.0
    camera.elevation = -20.0

    return camera


## ------------------------------------------------------------
## 함수기능 : 3초 동안 0.04초 간격으로 장면을 그립니다.
## 함수이름 : capture_frames
## 매개변수 : model(모델 구조), data(현재 상태), camera(촬영 시점)
## 반환결과 : 시간순 이미지 목록
## ------------------------------------------------------------
def capture_frames(model, data, camera):
    ## 시작과 끝을 포함해 76개 시점에서 장면을 그립니다.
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

    return frames


## ------------------------------------------------------------
## 함수기능 : 여러 장의 이미지를 반복 재생하는 GIF로 저장합니다.
## 함수이름 : save_gif
## 매개변수 : frames(시간순 이미지 목록)
## 반환결과 : 없음 (my_first_ball.gif 생성)
## ------------------------------------------------------------
def save_gif(frames):
    ## 첫 프레임에 나머지를 붙이고 한 장당 40ms로 지정합니다.
    output = Path(__file__).resolve().with_name("my_first_ball.gif")
    frames[0].save(
        output,
        save_all=True,
        append_images=frames[1:],
        duration=40,
        loop=0,
    )
    print(f"저장 완료: {output.name}")


## ------------------------------------------------------------
## 함수기능 : 공의 낙하를 기록한 뒤 GIF로 저장합니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def main():
    ## 기본 공 모델을 그대로 사용합니다.
    model = make_model()
    data = mujoco.MjData(model)

    ## 물리 계산과 파일 저장을 분리합니다.
    frames = capture_frames(model, data, make_camera())
    save_gif(frames)


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__ == "__main__":
    main()
