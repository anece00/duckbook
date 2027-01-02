"""
예제 03-06 · 그래프
기록 CSV를 읽어 관절 각도와 목표 거리 그래프를 저장합니다.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
import argparse
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from log_io import read_log


## ------------------------------------------------------------
## 함수기능 : 같은 시간축에 각도와 거리를 표시합니다.
## 함수이름 : draw_plot
## 매개변수 : rows(기록 목록)
## 반환결과 : 그래프 객체
## ------------------------------------------------------------
def draw_plot(rows):
    ## 위 그래프에서 두 관절의 움직임을 비교합니다.
    times = [row["time_s"] for row in rows]
    fig, axes = plt.subplots(2, 1, figsize=(8, 6), sharex=True, constrained_layout=True)
    for name, color in [("hip", "#225ebc"), ("knee", "#b65812")]:
        axes[0].plot(times, [r[name + "_deg"] for r in rows], label=name, color=color)
    axes[0].set_ylabel("Angle (deg)")
    axes[0].legend()

    ## 아래 그래프에서 같은 시각의 발끝 거리를 확인합니다.
    axes[1].plot(times, [r["distance_m"] for r in rows], color="#193653")
    axes[1].set_ylabel("Target distance (m)")
    axes[1].set_xlabel("Simulation time (s)")
    for axis in axes:
        axis.grid(alpha=0.25)

    return fig


## ------------------------------------------------------------
## 함수기능 : 기록을 그래프로 그려 파일에 저장합니다.
## 함수이름 : save_plot
## 매개변수 : csv_path(기록 경로), output(저장 경로)
## 반환결과 : 저장한 파일 경로
## ------------------------------------------------------------
def save_plot(csv_path, output):
    ## 검사를 통과한 행만 그래프로 그립니다.
    fig = draw_plot(read_log(csv_path))

    ## 저장 후 그래프를 닫아 메모리를 반환합니다.
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        fig.savefig(output, dpi=150)
    finally:
        plt.close(fig)
    return output


## ------------------------------------------------------------
## 함수기능 : 명령줄에서 그래프 파일을 생성합니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def main():
    ## 입력 경로를 생략하면 기본 실습 결과를 읽습니다.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, nargs="?", default=Path(__file__).resolve().parent / "outputs/motion.csv")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output = args.output or args.csv.with_suffix(".png")

    ## 파일을 찾을 수 있도록 전체 경로를 표시합니다.
    try:
        saved = save_plot(args.csv, output)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(saved.resolve())


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__ == "__main__":
    main()
