# 04장 · 내 손으로 오리 다리 조종하기

**목표**　두 관절의 목표 각도를 바꾸고, 화면 속 오른쪽 다리가 따라오는지 확인합니다. 몸통과 왼쪽 다리는 고정됩니다. 관절은 오리의 오른쪽을 기준으로 합니다.

## 1. 기존 실습 폴더에 추가하기

[실습 ZIP](https://github.com/anece00/duckbook/raw/refs/heads/main/duckbook.zip)을 새 위치에 풀고 안쪽의 `duckbook/ch04` 폴더를 통째로 기존 `duckbook` 아래에 복사합니다. `ch03`과 `ch04`가 나란히 있으면 됩니다. 기존 ch04를 편집했다면 다른 위치에 보관한 뒤 진행하세요. 새로 압축을 푼 폴더에서 처음 시작하는 경우에는 복사하지 않아도 됩니다.

**Windows 11 · 직접 만든 Conda 환경**　Anaconda Prompt에서 아래 두 줄을 실행합니다. 설치 위치에 맞춰 경로를 바꾸세요. PowerShell에서는 두 번째 줄 대신 `Set-Location D:\duckbook`을 사용합니다.

```bat
conda activate duckbook
cd /d D:\duckbook
```

**Windows 자동 설치**　위 두 줄을 생략하고 기존 폴더에서 `03_실습터미널_열기.cmd`를 엽니다.

```bat
python -c "import sys, mujoco, numpy; print(sys.executable); print(sys.version); print(mujoco.__version__)"
```

기준은 Python 3.12와 MuJoCo 3.14.0입니다. 3장까지 실행했다면 추가 설치가 필요 없습니다. 03장의 CSV 파일도 필요 없습니다. 아래 명령은 모두 duckbook 폴더에서 한 줄씩 실행합니다. 가상환경을 활성화하지 않은 경우 Windows는 python 자리에 `.\.venv\Scripts\python.exe`, Linux와 macOS는 `.venv/bin/python`을 씁니다. macOS에서 실제 창을 여는 명령만 `.venv/bin/mjpython ch04/05_keyboard.py`로 실행합니다.

## 2. 계산 먼저 확인하기

```bat
python ch04/01_add_motor.py
python ch04/02_torque_vs_position.py
python ch04/03_pd_hold.py
python ch04/04_limits.py
python ch04/05_keyboard.py --demo
```

| 절 | 확인할 값 |
| --- | --- |
| 04-01 | 구동기 입력 수 nu가 0에서 2로 바뀝니다. |
| 04-02 | 모터 입력 단위는 N·m, 위치 서보는 rad입니다. |
| 04-03 | 기본 설정에서 발끝과 목표점 사이의 최종 거리는 약 0.448 cm입니다. |
| 04-04 | 입력 8, −8에 실제 전달 토크는 3, −3 N·m입니다. |
| 04-05 데모 | 목표가 −25°, 35°가 되고 2초 계산 뒤 실제 각도는 약 −24.51°, 35.07°입니다. |

여기까지는 창이 뜨지 않습니다. 데모는 미리 정한 목표 변경을 계산합니다.

## 3. 방향키로 조종하기

```bat
python ch04/05_keyboard.py
```

뷰어와 터미널을 나란히 놓으세요. 뷰어 가운데 장면을 한 번 클릭한 뒤 키를 한 번씩 짧게 누르고 다리가 움직일 시간을 주세요. Run이나 Control 메뉴를 누를 필요는 없습니다. 아래 각도는 터미널에 표시되는 목표값이며, 실제 관절은 중력의 영향으로 목표와 조금 다를 수 있습니다.

| 누른 순서 | 엉덩이 hip | 무릎 knee | 관찰 |
| --- | ---: | ---: | --- |
| 시작 | −20° | 50° | 초기 자세 |
| ← | −25° | 50° | 넓적다리와 그 아래가 함께 움직입니다. |
| → | −20° | 50° | 엉덩이 목표가 돌아옵니다. |
| ↑ | −20° | 55° | 무릎 아래와 초록색 발끝을 봅니다. |
| ↓ | −20° | 50° | 무릎 목표가 돌아옵니다. |
| ↓ 세 번 더 | −20° | 35° | 발끝 위치가 달라집니다. |
| Home | −20° | 50° | ‘초기 자세와 목표 복원’이 출력됩니다. |

창의 X를 눌러 닫으면 ‘뷰어를 닫았습니다.’가 출력되고 터미널로 돌아옵니다. 목표 변경, 실제 움직임, 초기화, 종료를 모두 확인하세요.

- 창이 없으면 명령 끝의 `--demo`를 확인합니다. 그래픽 오류가 뜨면 같은 환경에서 `python first_ball.py`로 화면 표시를 비교합니다.
- 키를 눌러도 터미널에 변화가 없다면 뷰어를 다시 클릭하세요. 노트북의 Home은 기종에 따라 Fn 키와 함께 사용합니다.
- 목표는 변하는데 움직임이 작다면 Home으로 초기화한 후 ↓를 세 번 누르고 초록색 발끝을 보세요. 관절 한계에 도달하면 같은 방향으로 더 바뀌지 않습니다.
- 파일 오류가 나면 현재 폴더에 ch04가 있고 그 안에 control_utils.py와 models 폴더가 있는지 확인합니다.

## 4. 떨림 비교하기

기존에 같은 이름의 CSV가 있다면 별도 보관하세요. 뷰어를 닫고 다음 두 명령을 차례로 실행합니다.

```bat
python ch04/06_smooth.py --ramp-sec 1 --control-ms 20 --output ch04/outputs/ramp_20ms.csv
python ch04/06_smooth.py --ramp-sec 1 --control-ms 20 --kd 0.8 --output ch04/outputs/ramp_20ms_kd08.csv
```

이 모델의 기준 실행에서 마지막 1초 동안 무릎 각도의 흔들림 폭은 약 0.653°에서 0.000°로 줄었습니다. 두 파일에는 각각 제목을 제외한 150행이 기록됩니다. 제어 주기와 모델이 달라지면 결과도 달라집니다.
