# Windows 11에서 Miniconda로 1~3장 실습하기

[01-04 환경 선택](https://wikidocs.net/481257#env-conda-step-1)에서 **Windows Miniconda**를 선택합니다. 웹페이지의 선택은 표시와 복사 명령만 바꿉니다. PC에서는 아래 명령으로 환경을 직접 활성화하세요.

## 1. VS Code와 실습 폴더

1. VS Code에서 Microsoft의 Python 확장을 설치합니다.
2. [실습 ZIP](https://github.com/anece00/duckbook/raw/refs/heads/main/duckbook.zip)을 풀고 `check_install.py`, `ch02`, `ch03`가 함께 있는 폴더를 엽니다.
3. VS Code의 터미널에서 PowerShell을 엽니다. 3장까지 모든 명령을 이 폴더에서 한 줄씩 실행합니다.

## 2. Conda 확인

```powershell
conda --version
conda env list
```

명령을 찾지 못하거나 활성화가 안 되면 Windows 시작 메뉴에서 Miniconda의 Anaconda Prompt를 엽니다. 이 창에서 `cd /d "실습 폴더의 전체 경로"`의 따옴표 안을 실제 경로로 바꿔 이동한 뒤 다시 확인합니다.

## 3. Python 3.12 환경 만들기

기본 환경이 Python 3.13이어도 그대로 둡니다. 목록에 duckbook이 없을 때만 다음 명령을 실행합니다. 설치 내용을 확인하고 진행하려면 y를 입력합니다.

```powershell
conda create -n duckbook python=3.12 pip
```

새 터미널을 열 때마다 아래 명령으로 환경을 활성화하고 확인합니다.

```powershell
conda activate duckbook
python --version
python -c "import sys, struct; print(sys.executable); print(struct.calcsize('P') * 8)"
python -m pip --version
```

Python 3.12.x와 64가 표시되고 Python과 pip 경로가 모두 환경 목록의 duckbook 폴더 아래에 있어야 합니다. 기존 환경의 버전이 다르거나 다른 작업에 쓰는 환경이면 삭제하지 말고 duckbook312 등 새 이름을 생성과 활성화에 동일하게 사용합니다.

VS Code에서 Ctrl+Shift+P를 누르고 **Python: Select Interpreter**에서 같은 환경을 고릅니다. 목록에 없으면 **Enter interpreter path**에 위에서 확인한 python.exe 경로를 지정합니다. 별도 Python 설치, py 실행기, .venv 생성은 필요 없습니다.

## 4. MuJoCo와 실습 패키지 설치

[Conda의 혼용 지침](https://docs.conda.io/projects/conda/en/latest/user-guide/tasks/manage-environments.html#using-pip-in-an-environment)에 따라 전용 환경에 Python과 pip를 먼저 준비했습니다. [MuJoCo 3.14.0 공식 안내](https://mujoco.readthedocs.io/en/3.14.0/python.html#installation)는 엔진을 포함한 PyPI 패키지를 권장합니다. 활성화한 Python으로 pip를 실행해 다른 환경에 설치되는 실수를 줄입니다. 같은 환경에 MuJoCo를 두 방식으로 중복 설치하거나 pip에 --user를 붙이지 마세요.

**1~3장 전체 설치**는 아래 명령 한 번으로 진행합니다. MuJoCo 3.14.0, NumPy, Matplotlib 3.10.8, Pillow 13.0.0이 포함됩니다.

```powershell
python -m pip install -r requirements.txt
python -m pip check
python check_install.py
```

**01-04만 먼저 진행할 때**는 전체 설치 대신 `python -m pip install mujoco==3.14.0`을 실행합니다. 위키독스의 pip 업그레이드는 이미 호환되는 pip가 있다면 생략할 수 있습니다. 그래프나 GIF를 만들기 전에는 전체 설치를 진행하세요. 1장 선택 실습의 Pillow 11.3.0을 이미 설치했다면 전체 설치 시 3장 기준으로 변경됩니다. 전체 설치 후에는 1장의 Pillow 설치 단계는 건너뜁니다.

## 5. 장별 실행

### [1장 · 공 낙하 실험](https://wikidocs.net/481257)

check_install.py에서 Python 3.12.x, MuJoCo 3.14.0과 두 설치 경로를 확인하세요. check_physics.py는 그래픽 창 없이 계산합니다. 뷰어와 first_ball.py는 각각 창을 닫아야 다음 명령을 입력할 수 있습니다.

```powershell
python check_physics.py
python -m mujoco.viewer
python first_ball.py
python compare_gravity.py
python save_ball_gif.py
```

### [2장 · 모델 확인](https://wikidocs.net/482049)

XML 경로는 view_model.py가 있는 ch02를 기준으로 읽습니다. 아래 첫 명령은 화면 없이 실행됩니다.

```powershell
python ch02/check_model.py
python ch02/view_model.py models/01_box.xml
python ch02/view_model.py models/duck_leg.xml --hip -20 --knee 50
```

### [3장 · 관절과 상태 기록](https://wikidocs.net/482694)

```powershell
python ch03/01_model_data.py
python ch03/02_step_time.py --seconds 1
python ch03/03_read_joints.py
python ch03/04_toe_distance.py --hip -17.64 --knee 8.78
python ch03/05_reset_repeat.py
python ch03/06_record.py
python ch03/plot_log.py
python ch03/make_gif.py
```

ch03/outputs 폴더에서 motion.csv, motion.json, motion.png, motion.gif를 확인하세요. 다시 실행하면 같은 이름의 결과를 덮어쓰므로 보관할 파일은 먼저 복사합니다. GIF 생성에는 OpenGL을 사용할 수 있는 환경이 필요합니다.

## 6. 실습을 마칠 때

```powershell
conda deactivate
```

다음 실습 때는 실습 폴더에서 `conda activate duckbook`만 다시 실행하면 됩니다. `No module named 'mujoco'`가 나오면 설치를 반복하기 전에 3단계의 Python 및 pip 경로를 확인합니다. `Unknown option: -3`이 나오면 환경을 활성화하고 명령을 `python`으로 시작하세요. Conda 방식에서는 `python -3.12`나 `.\.venv\Scripts\python.exe`를 사용하지 않습니다.
