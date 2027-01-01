"""CSV의 자세를 재생해 GIF로 저장합니다. 기록 재생이며 새로 시뮬레이션하지 않습니다."""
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


def save_gif(csv_path, output, width=640, height=360):
    csv_path = Path(csv_path)
    rows = read_log(csv_path)
    metadata = json.loads(csv_path.with_suffix(".json").read_text(encoding="utf-8"))
    if metadata["model_sha256"] != hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest():
        raise ValueError("기록 때와 현재의 모델 파일이 다릅니다.")
    if metadata["mujoco"] != mujoco.__version__:
        warnings.warn("기록 때와 MuJoCo 버전이 다릅니다. 기록 조건을 확인하세요.")
    durations = []
    for a, b in zip(rows, rows[1:]):
        ms = (b["time_s"] - a["time_s"]) * 1000
        quantized = round(ms / 10) * 10
        if quantized < 10 or not math.isclose(ms, quantized, abs_tol=1e-6):
            raise ValueError("GIF는 이 실습에서 10ms 배수의 기록 간격을 사용합니다. 기본 --every 20을 사용하세요.")
        durations.append(quantized)
    model, data = new_simulation()
    camera = mujoco.MjvCamera()
    camera.lookat[:] = [-0.08, 0, 0.50]
    camera.distance, camera.azimuth, camera.elevation = 1.75, 135, -15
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
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        frames[0].save(output, save_all=True, append_images=frames[1:],
                       duration=durations, loop=0, optimize=False, disposal=2)
    finally:
        for frame in frames:
            frame.close()
    return len(frames), sum(durations)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, nargs="?", default=Path(__file__).resolve().parent / "outputs/motion.csv")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output = args.output or args.csv.with_suffix(".gif")
    try:
        count, duration = save_gif(args.csv, output)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(f"{output.resolve()} | {count} source frames | {duration / 1000:.3f} s")


if __name__ == "__main__":
    main()
