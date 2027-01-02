"""
01-04 설치 검사 · 화면 없이 물리 계산과 이미지 저장 확인
Verify physics and image generation without overwriting reader results.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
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


## ------------------------------------------------------------
## 함수기능 : 0.2초 뒤 높이를 기준값과 비교합니다.
## 함수이름 : check_ball
## 매개변수 : 없음
## 반환결과 : 공 중심의 높이(m)
## ------------------------------------------------------------
def check_ball():
    ## 같은 40단계로 시간과 높이를 함께 검증합니다.
    model = make_model(-9.81, 0.2, 1.2)
    data = mujoco.MjData(model)
    mujoco.mj_step(model, data, nstep=40)
    if abs(data.time - .2) > 1e-7 or abs(data.qpos[2] - .998895) > 1e-6:
        raise ValueError("기본 공의 시간 또는 높이가 다릅니다.")
    print("MuJoCo", mujoco.__version__, "PASS | 0.200 s | 0.998895 m")

    return data.qpos[2]


## ------------------------------------------------------------
## 함수기능 : 두 높이의 PNG로 GIF 생성을 검사합니다.
## 함수이름 : check_images
## 매개변수 : final_height(낙하 후 높이 m)
## 반환결과 : 없음
## ------------------------------------------------------------
def check_images(final_height):
    ## 독자가 만든 결과 파일을 덮어쓰지 않도록 메모리에 그립니다.
    images = []
    for height in [1.2, final_height]:
        fig, ax = plt.subplots(figsize=(2, 2))
        ax.set_ylim(0, 1.5)
        ax.plot([0], [height], "o")
        buf = io.BytesIO()
        fig.savefig(buf, format="png")
        plt.close(fig)
        images.append(Image.open(buf).convert("RGB"))

    ## 두 프레임이 구분되어 저장됐는지 확인합니다.
    gif = io.BytesIO()
    images[0].save(gif, "GIF", save_all=True, append_images=images[1:], duration=100)
    if Image.open(gif).n_frames != 2:
        raise ValueError("GIF 검사 실패")
    print("PNG + GIF PASS | 실제 OpenGL 화면은 공 낙하 창에서 확인하세요.")


## ------------------------------------------------------------
## 함수기능 : 설치 환경의 물리 계산과 그래픽 패키지를 확인합니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def main():
    ## 낙하 결과를 이미지 검사에도 사용합니다.
    height = check_ball()
    check_images(height)


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__ == "__main__":
    main()
