"""기록 CSV를 읽어 관절 각도와 목표 거리 그래프를 저장합니다."""
import argparse
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from log_io import read_log


def save_plot(csv_path, output):
    rows = read_log(csv_path)
    times = [row["time_s"] for row in rows]
    fig, axes = plt.subplots(2, 1, figsize=(8, 6), sharex=True, constrained_layout=True)
    for name, color in [("hip", "#225ebc"), ("knee", "#b65812")]:
        axes[0].plot(times, [r[name + "_deg"] for r in rows], label=name, color=color)
    axes[0].set_ylabel("Angle (deg)")
    axes[0].legend()
    axes[1].plot(times, [r["distance_m"] for r in rows], color="#193653")
    axes[1].set_ylabel("Target distance (m)")
    axes[1].set_xlabel("Simulation time (s)")
    for axis in axes:
        axis.grid(alpha=0.25)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        fig.savefig(output, dpi=150)
    finally:
        plt.close(fig)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, nargs="?", default=Path(__file__).resolve().parent / "outputs/motion.csv")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output = args.output or args.csv.with_suffix(".png")
    try:
        saved = save_plot(args.csv, output)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(saved.resolve())


if __name__ == "__main__":
    main()
