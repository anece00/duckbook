# Windows 11에서 Miniconda로 1~4장 실습하기

[01-04 환경 선택](https://wikidocs.net/481257#env-conda-step-1)에서 **Windows Anaconda / Miniconda**를 선택합니다. 웹페이지의 선택은 표시와 복사 명령만 바꿉니다. PC에서는 아래 명령으로 환경을 직접 활성화하세요.

자동 설치를 마쳤다면 [전용 터미널 사용법](README.md)을 따르세요. 아래 수동 설정은 생략합니다.

## 1. VS Code와 실습 폴더

1. VS Code에서 Microsoft의 Python 확장을 설치합니다.
2. [실습 ZIP](https://github.com/anece00/duckbook/raw/refs/heads/main/duckbook.zip)을 풀고 `check_install.py`, `ch02`, `ch03`, `ch04`가 함께 있는 폴더를 엽니다.
3. VS Code의 터미널에서 PowerShell을 엽니다. 4장까지 모든 명령을 이 폴더에서 한 줄씩 실행합니다.

<a id="verify-0104"></a>
## 선택 실습 · 01-04 검증 프로그램으로 진행하기

Windows 11과 Miniconda가 설치된 PC에서 [검증 프로그램 v2.0](duckbook_0104_windows.py)을 사용하면 아래의 환경 준비와 설치 명령을 일일이 입력하지 않아도 됩니다. **검사 중 Conda 환경을 만들고 pip를 업데이트하며 MuJoCo 3.14.0을 설치합니다.** 직접 진행하려면 이 상자를 건너뛰고 다음 절로 이동하세요.

1. [위키독스 2단계](https://wikidocs.net/481257#env-conda-step-2)처럼 압축을 풀고 검증 프로그램과 check_install.py가 있는 폴더를 엽니다.
2. Miniconda의 Python 3.9 이상으로 아래 명령을 실행합니다. PowerShell에서 python이나 conda를 찾지 못하면 Miniconda의 Anaconda Prompt에서 같은 폴더로 이동해 실행하세요.

```powershell
python .\duckbook_0104_windows.py
```

3. VS Code, Python 확장과 작업 폴더를 확인한 뒤 해당 질문에 y로 답합니다. 프로그램이 Conda와 환경 목록을 확인하고 duckbook이 없으면 새로 만듭니다. 설치 목록을 읽고 진행하려면 y를 입력하세요.
4. 표시된 Python 3.12 64비트 경로를 VS Code에서 선택합니다. 기존 환경을 쓰는 경우 패키지 변경에 동의할 때만 y를 입력합니다. 기존 환경을 보존하려면 사용하지 않는 이름을 지정해 처음부터 실행하세요.

```powershell
python .\duckbook_0104_windows.py --env duckbook312
```

5. 설치 후 check_install.py로 버전과 경로를 확인합니다. 기존 파일이 원고와 다르면 별도 check_0104_ 폴더를 만들어 검사합니다.
6. MuJoCo 창이 열리면 ×로 닫습니다. 실제로 창을 확인했을 때만 y를 입력합니다. 실습 폴더의 최신 `duckbook_0104_result_*.txt` 마지막 판정을 확인하세요.

| 판정 | 의미와 다음 행동 |
|---|---|
| PASS | 명령과 사용자 화면 확인을 마쳤습니다. 아래의 활성화 명령으로 다음 실습을 시작합니다. |
| HOLD | 확인을 보류했거나 환경 조건이 맞지 않습니다. 마지막 안내를 확인합니다. |
| FAIL | 설치·실행 중 오류가 발생했습니다. 마지막 명령과 터미널 오류를 함께 확인합니다. |

Windows 11 확인 전에 중단되면 결과 파일이 생기지 않을 수 있습니다. 결과 파일을 공유하기 전에는 경로와 사용자 정보가 있는지 확인하세요.

프로그램 안에서 활성화한 환경은 종료 후 현재 터미널에 적용되지 않습니다. 다음 실습 전에 직접 활성화하세요. 다른 이름을 사용했다면 아래 이름도 바꿉니다.

```powershell
conda activate duckbook
```

검증 프로그램의 설치 범위는 01-04입니다. 그래프와 GIF를 포함한 전체 실습은 아래 4절의 전체 설치 명령을 사용합니다.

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

**1~4장 전체 설치**는 아래 명령 한 번으로 진행합니다. MuJoCo 3.14.0, NumPy, Matplotlib 3.10.8, Pillow 13.0.0이 포함됩니다.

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

### 4장 · 내 손으로 오리 다리 조종하기

기존 환경에서 [4장 실습 안내](ch04/README.md)를 따라 하세요. 처음 네 명령과 데모는 창 없이 끝납니다. 마지막 명령이 뷰어를 엽니다.

```powershell
python ch04/01_add_motor.py
python ch04/02_torque_vs_position.py
python ch04/03_pd_hold.py
python ch04/04_limits.py
python ch04/05_keyboard.py --demo
python ch04/05_keyboard.py
```

뷰어에서 방향키와 Home을 확인하고 창을 닫은 다음 04-06을 실행하세요. 기본 결과 파일은 `ch04/outputs/smooth.csv`입니다.

```powershell
python ch04/06_smooth.py
```

## 6. 실습을 마칠 때

```powershell
conda deactivate
```

다음 실습 때는 실습 폴더에서 `conda activate duckbook`만 다시 실행하면 됩니다. `No module named 'mujoco'`가 나오면 설치를 반복하기 전에 3단계의 Python 및 pip 경로를 확인합니다. `Unknown option: -3`이 나오면 환경을 활성화하고 명령을 `python`으로 시작하세요. Conda 방식에서는 `python -3.12`나 `.\.venv\Scripts\python.exe`를 사용하지 않습니다.
