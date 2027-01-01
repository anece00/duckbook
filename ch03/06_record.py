"""시간·관절·발끝 좌표·목표 거리를 CSV에 기록합니다."""
import argparse
import csv
import hashlib
import json
import platform
from pathlib import Path
import sys

import mujoco
import numpy as np
from duck_state import CSV_FIELDS, MODEL_PATH, TARGET, new_simulation, reset_pose, read_state


def record(output, steps=1000, every=20, hip=-20.0, knee=50.0):
    if steps <= 0 or every <= 0 or steps % every:
        raise ValueError("steps와 every는 양의 정수이며 steps는 every의 배수여야 합니다.")
    model, data = new_simulation()
    reset_pose(model, data, hip, knee)
    rows = [read_state(model, data)]
    for step in range(1, steps + 1):
        mujoco.mj_step(model, data)
        if step % every == 0:
            row = read_state(model, data)
            # 저장할 시각만 정리한다. MuJoCo 내부의 시간과 계산 상태는 바꾸지 않는다.
            row["time_s"] = round(step * float(model.opt.timestep), 6)
            rows.append(row)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    metadata = {
        "chapter": "03", "mode": "passive gravity; no actuator",
        "python": sys.version.split()[0], "mujoco": mujoco.__version__,
        "numpy": np.__version__, "platform": platform.platform(),
        "model_sha256": hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest(),
        "timestep_s": float(model.opt.timestep), "steps": steps, "every_steps": every,
        "sample_interval_s": every * float(model.opt.timestep),
        "time_source": "step index * timestep; rounded to 6 decimal places",
        "rows_including_t0": len(rows), "initial_degrees": {"hip": hip, "knee": knee},
        "target_world_m": TARGET.tolist(), "seed": None,
        "seed_note": "이 기록은 난수를 사용하지 않음", "units": "column suffixes",
    }
    output.with_suffix(".json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "outputs" / "motion.csv")
    parser.add_argument("--steps", type=int, default=1000)
    parser.add_argument("--every", type=int, default=20)
    parser.add_argument("--hip", type=float, default=-20.0)
    parser.add_argument("--knee", type=float, default=50.0)
    args = parser.parse_args()
    try:
        rows = record(args.output, args.steps, args.every, args.hip, args.knee)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(f"CSV: {args.output.resolve()} ({len(rows)} rows, t=0..{rows[-1]['time_s']:.3f} s)")
    print(f"조건: {args.output.with_suffix('.json').resolve()}")


if __name__ == "__main__":
    main()
