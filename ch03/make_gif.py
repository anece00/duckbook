"""
예제 03-06 · 기록 재생
CSV의 자세를 재생해 GIF로 저장합니다. 기록 재생이며 새로 시뮬레이션하지 않습니다.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
import argparse
import hashlib
import json
import math
from pathlib import Path
import warnings

import mujoco
from PIL import Image
from duck_state import MODEL_PATH, joint_addresses, new_simulation
from log_io import read_log


## ------------------------------------------------------------
## 함수기능 : CSV와 JSON의 기록 조건을 확인합니다.
## 함수이름 : load_recording
## 매개변수 : csv_path(CSV 경로)
## 반환결과 : 기록된 상태 목록
## ------------------------------------------------------------
def load_recording(csv_path):
    ## 모델이 다르면 기록된 각도만으로 같은 자세를 재현할 수 없습니다.
    csv_path = Path(csv_path)
    rows = read_log(csv_path)
    metadata = json.loads(csv_path.with_suffix(".json").read_text(encoding="utf-8"))
    if metadata["model_sha256"] != hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest():
        raise ValueError("기록 때와 현재의 모델 파일이 다릅니다.")
    if metadata["mujoco"] != mujoco.__version__:
        warnings.warn("기록 때와 MuJoCo 버전이 다릅니다. 기록 조건을 확인하세요.")

    return rows


## ------------------------------------------------------------
## 함수기능 : 시각 차이를 프레임 표시 시간으로 변환합니다.
## 함수이름 : frame_times
## 매개변수 : rows(상태 목록)
## 반환결과 : 프레임별 표시 시간(ms)
## ------------------------------------------------------------
def frame_times(rows):
    ## GIF의 시간 단위는 10ms입니다. 반올림으로 재생 속도가 바뀌는 경우를 막습니다.
    durations = []
    for a, b in zip(rows, rows[1:]):
        ms = (b["time_s"] - a["time_s"]) * 1000
        quantized = round(ms / 10) * 10
        if quantized < 10 or not math.isclose(ms, quantized, abs_tol=1e-6):
            raise ValueError("GIF는 이 실습에서 10ms 배수의 기록 간격을 사용합니다. 기본 --every 20을 사용하세요.")
        durations.append(quantized)

    return durations


## ------------------------------------------------------------
## 함수기능 : 기록된 자세를 한 장씩 그립니다.
## 함수이름 : render_frames
## 매개변수 : rows(상태 목록), width, height(화면 너비와 높이, 픽셀)
## 반환결과 : 이미지 목록
## ------------------------------------------------------------
def render_frames(rows, width, height):
    ## 02장과 같은 방향으로 카메라를 맞춥니다.
    model, data = new_simulation()
    camera = mujoco.MjvCamera()
    camera.lookat[:] = [-0.08, 0, 0.50]
    camera.distance, camera.azimuth, camera.elevation = 1.75, 135, -15

    ## 물리 시간을 진행하지 않고 기록에서 각도와 속도를 복원합니다.
    frames = []
    with mujoco.Renderer(model, height=height, width=width) as renderer:
        # 마지막 행은 시간 구간의 끝점이다. 앞선 각 행의 자세를 다음 시각까지 표시한다.
        for row in rows[:-1]:
            for name in ("hip", "knee"):
                qadr, vadr = joint_addresses(model, name)
                data.qpos[qadr] = row[name + "_rad"]
                data.qvel[vadr] = row[name + "_rad_s"]
            data.time = row["time_s"]
            mujoco.mj_forward(model, data)
            renderer.update_scene(data, camera=camera)
            frames.append(Image.fromarray(renderer.render().copy()))

    return frames


## ------------------------------------------------------------
## 함수기능 : 기록을 재생한 GIF를 저장합니다.
## 함수이름 : save_gif
## 매개변수 : csv_path(기록 경로), output(저장 경로), width, height(픽셀)
## 반환결과 : 그린 장면 수와 총 재생 시간(ms)
## ------------------------------------------------------------
def save_gif(csv_path, output, width=640, height=360):
    ## 모델과 기록 간격을 검사한 뒤 장면을 그립니다.
    rows = load_recording(csv_path)
    durations = frame_times(rows)
    frames = render_frames(rows, width, height)

    ## 저장에 실패해도 이미지 메모리를 해제합니다.
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        frames[0].save(output, save_all=True, append_images=frames[1:],
                       duration=durations, loop=0, optimize=False, disposal=2)
    finally:
        for frame in frames:
            frame.close()
    return len(frames), sum(durations)


## ------------------------------------------------------------
## 함수기능 : 선택한 기록을 GIF로 변환합니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def main():
    ## 출력 이름을 생략하면 CSV와 같은 이름을 씁니다.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, nargs="?", default=Path(__file__).resolve().parent / "outputs/motion.csv")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output = args.output or args.csv.with_suffix(".gif")

    ## 기록한 구간과 총 재생 시간을 비교합니다.
    try:
        count, duration = save_gif(args.csv, output)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(f"{output.resolve()} | {count} source frames | {duration / 1000:.3f} s")


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__ == "__main__":
    main()
