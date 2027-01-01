# 뒤뚱뒤뚱, 나의 첫 피지컬 AI

[파이썬과 MuJoCo로 만나는 Microduck](https://wikidocs.net/book/21907) · 김소현 CodeReflector · 1~3장 실습

## 처음 실행하기

압축을 풀고 `check_install.py`와 `first_ball.py`가 보이는 폴더를 VS Code에서 엽니다. 이 폴더가 책의 `duckbook`입니다. 모든 명령은 여기에서 실행합니다. 이미 책의 전용 환경을 만들었다면 가상환경 생성은 건너뜁니다.

### Windows 11 · Miniconda

[Miniconda 설정과 1~3장 전체 실행 명령](MINICONDA.md) · [위키독스 환경 선택](https://wikidocs.net/481257#env-conda-step-1)

**검증 프로그램으로 진행하기** · Windows 11에 Miniconda가 있다면 [01-04 검증 프로그램](duckbook_0104_windows.py)을 사용할 수 있습니다. 실습 폴더에서 아래 명령을 실행하고 화면 안내를 따르세요. 환경 생성과 패키지 설치가 포함됩니다. [실행 방법과 결과 확인](MINICONDA.md#verify-0104)을 먼저 읽어 주세요.

```powershell
python .\duckbook_0104_windows.py
```

검증이 끝나면 현재 터미널에서 `conda activate duckbook`을 실행합니다. 그래프와 GIF까지 실습하려면 `python -m pip install -r requirements.txt`를 추가로 실행합니다. 환경을 다시 만들 필요는 없습니다.

**직접 명령을 입력해 진행하기**

기본 Python 버전은 그대로 두고 전용 환경을 사용합니다. 아래에서 환경 생성은 처음 한 번만, 활성화는 새 터미널을 열 때마다 실행합니다. 이미 duckbook이 있으면 먼저 환경과 버전을 확인하세요. 이 방법을 선택했다면 아래의 venv 설치 단계는 건너뜁니다.

```powershell
conda env list
conda create -n duckbook python=3.12 pip
conda activate duckbook
python --version
python -m pip install -r requirements.txt
python -m pip check
python check_install.py
python check_physics.py
```

### Windows 11 · PowerShell (venv)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe check_install.py
.\.venv\Scripts\python.exe check_physics.py
.\.venv\Scripts\python.exe first_ball.py
```

### Linux · WSL2 · macOS

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python check_install.py
.venv/bin/python check_physics.py
```

기본 실습만 진행한다면 설치 명령에서 `requirements.txt` 대신 `ch03/requirements.txt`를 사용하세요. 그래프와 GIF에는 전체 설치가 필요합니다.

아래 표의 명령 앞에 활성화한 Miniconda에서는 `python`, Windows venv에서는 `.\.venv\Scripts\python.exe`, Linux에서는 `.venv/bin/python`을 붙입니다. macOS에서는 GUI를 여는 두 파일에만 `.venv/bin/mjpython`을 사용하고 나머지는 `.venv/bin/python`을 사용합니다.

## [1장 · 실험실 준비](https://wikidocs.net/481257)

| 절 | 파일 | 확인할 내용 |
|---|---|---|
| 01-04 | `check_install.py` | Python 3.12와 MuJoCo 3.14.0 |
| 01-05 | `first_ball.py` | 공 낙하 GUI. 창을 닫으면 종료 |
| 01-05 | `compare_gravity.py` | 지구 중력에서 0.2초 뒤 높이 0.998895 m |
| 01-05 | `save_ball_gif.py` | my_first_ball.gif |
| 01-06 | `check_physics.py` | 창 없이 공의 높이 확인 |

## [2장 · 오리 조립](https://wikidocs.net/482049)

`ch02/view_model.py models/01_box.xml`로 시작합니다. XML 경로는 스크립트 위치를 기준으로 읽습니다. 같은 방법으로 02_shapes.xml, 03_hierarchy.xml, 04_joints.xml, duck_leg.xml을 엽니다.

- 자세 예시 · `ch02/view_model.py models/duck_leg.xml --hip -20 --knee 50`
- 중력 관찰 · `ch02/view_model.py models/04_joints.xml --hip -30 --knee 45 --simulate`
- 화면 없는 검사 · `ch02/check_model.py`

## [3장 · 상태 기록](https://wikidocs.net/482694)

| 절 | 순서대로 실행할 명령 | 확인할 내용 |
|---|---|---|
| 03-01 | `ch03/01_model_data.py` | 하나의 모델과 두 상태 |
| 03-02 | `ch03/02_step_time.py --seconds 1` | 500단계 |
| 03-03 | `ch03/03_read_joints.py` | 각도와 각속도 |
| 03-04 | `ch03/04_toe_distance.py --hip -17.64 --knee 8.78` | 목표 거리 약 0.000027 m |
| 03-05 | `ch03/05_reset_repeat.py` | 같은 초기 자세로 재실행 |
| 03-06 | `ch03/06_record.py` | motion.csv와 motion.json |
| 03-06 | `ch03/plot_log.py` | motion.png |
| 03-06 | `ch03/make_gif.py` | motion.gif |

결과는 `ch03/outputs/`에 저장됩니다. 기본 명령을 반복하면 같은 이름의 결과가 바뀝니다. 별도 기록은 `ch03/06_record.py --hip -10 --knee 40 --output ch03/outputs/pose_b.csv`로 만듭니다. 공통 모듈과 models 폴더를 함께 보관하세요.

## 실행 환경과 점검 범위

GUI는 그래픽 데스크톱이 필요합니다. EGL을 지원하는 Linux 서버에서는 GIF 명령 앞에 `MUJOCO_GL=egl`을 붙일 수 있습니다. 그래픽 초기화가 실패하면 우선 check_physics.py로 물리 계산을 점검하세요.

