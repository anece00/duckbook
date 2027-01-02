# 뒤뚱뒤뚱, 나의 첫 피지컬 AI

[파이썬과 MuJoCo로 만나는 Microduck](https://wikidocs.net/book/21907) · 김소현 CodeReflector · 1~4장 실습

## r36 · 처음 읽는 순서

**필수** · 1장에서 공을 관찰하고 2장에서 오른쪽 두 관절을 조립한 다음 3장에서 발끝의 움직임을 기록합니다. 4장에서는 모터를 연결해 방향키로 오른쪽 다리를 조종합니다. ZIP에는 ch02, ch03, ch04가 이미 있습니다. 폴더명을 바꾸거나 같은 파일을 새로 만들 필요가 없습니다.

**선택** · 전체 코드를 직접 작성하거나 비교 모델을 바꿀 때는 복사본을 사용하세요. 01-06의 verify_experiments.py는 첫 공의 기본 설정에서 실행합니다.

**이미 3장까지 실습했다면** 새 ZIP을 다른 곳에 풀고 `ch04` 폴더만 기존 `duckbook` 아래에 복사하세요. [4장 실습 순서와 키보드 확인표](ch04/README.md)를 열어 보세요.

## Windows 11 x64 · 처음이라면 여기서 시작하세요

[실습 ZIP 받기](https://github.com/anece00/duckbook/raw/refs/heads/main/duckbook.zip) · [01-04 개발환경 구성](https://wikidocs.net/481257#01-04)

1. **모두 압축 풀기**로 짧은 로컬 경로에 풉니다. 예를 들어 `D:\duckbook`을 열었을 때 `first_ball.py`와 `setup`이 함께 있어야 합니다. 기존 작업 폴더에는 덮어쓰지 마세요.
2. 인터넷에 연결하고 **01_실습환경_설치.cmd**를 더블클릭합니다. 일반 사용자로 실행합니다. 처음에는 다운로드에 몇 분 걸릴 수 있습니다. Conda 약관이 나타나면 직접 읽고 결정하세요.
3. **설치 검사 PASS**와 0.200초, 0.998895m를 확인합니다. Y와 Enter를 누르면 공이 떨어집니다. 약 3초마다 다시 떨어지면 창을 닫습니다. 그래픽 장치에 따라 드라이버 업데이트가 필요할 수 있습니다.
4. 이후에는 **03_실습터미널_열기.cmd**를 엽니다. 아래 명령을 한 줄씩 실행합니다. 위키독스에서 **Windows 자동 설치**를 선택합니다. 이 창은 환경과 폴더가 이미 선택되어 있으므로 conda activate를 다시 실행하지 마세요. 종료는 `exit`입니다.

```bat
python first_ball.py
python ch02/view_model.py models/01_box.xml
python ch03/01_model_data.py
```

**02_실습환경_검사.cmd**는 재설치 없이 패키지, 공의 높이와 메모리에서 만든 PNG 및 두 프레임 GIF를 검사합니다. 실제 3D 창은 Y로 따로 확인하세요. 결과는 `logs`에 남습니다. 로그 공유 전 개인 경로를 가리세요. 다운로드 단계에서 실패하면 화면의 오류를 확인하세요.

### 어떤 환경을 쓰나요?

- 전용 터미널에서 `python -c "import sys; print(sys.executable)"`로 확인할 수 있습니다. VS Code는 선택 사항입니다. 인터프리터로 이 경로를 지정하세요.
- 호환되는 기존 .venv나 감지된 Conda duckbook은 검사 후 재사용합니다. 새 Conda 환경은 실습 폴더의 `.duckbook` 아래에 별도 경로로 만듭니다. 전용 터미널을 사용하세요. 이름으로 활성화하면 기존 동명 환경이 열릴 수 있습니다. 위키독스에서는 **Windows 자동 설치**를 선택합니다.
- Conda가 없거나 생성에 실패하면 Python 3.12 x64로 .venv를 만듭니다. 기존 .venv가 맞지 않으면 별도 경로를 씁니다. 이 경우 전용 터미널에서 위 세 줄처럼 python으로 실행합니다. 일반 .venv는 위키독스 **Windows** 명령도 사용할 수 있습니다.
- 3.12가 없으면 PyPI에서 [uv](https://docs.astral.sh/uv/) Windows x64 실행 파일을 담은 휠을 받아 SHA-256 검사 후 관리형 CPython을 준비합니다. Windows의 기본 Python과 영구 PATH는 변경하지 않습니다. 새 환경의 패키지는 `setup/windows.lock`의 해시로 검증합니다.
- 자동 설치 후 아래 수동 설치나 검증기 v2.0을 중복 실행하지 마세요. 패키지 버전은 01~04장 공통 설정을 따릅니다. 폴더 이동이 필요하면 새 위치에 ZIP을 다시 풀고 설치하세요. 설치 오류 시 인터넷, 쓰기 권한, 조직의 실행 정책을 확인하세요. 보안 설정은 해제하지 마세요.

## 직접 구성하려는 독자만 아래에서 한 가지 방법을 선택하세요


압축을 풀고 `check_install.py`와 `first_ball.py`가 보이는 폴더를 VS Code에서 엽니다. 이 폴더가 책의 `duckbook`입니다. 모든 명령은 여기에서 실행합니다. 이미 책의 전용 환경을 만들었다면 가상환경 생성은 건너뜁니다.

### Windows 11 · Anaconda / Miniconda

[Miniconda 설정과 1~4장 전체 실행 명령](MINICONDA.md) · [위키독스 환경 선택](https://wikidocs.net/481257#env-conda-step-1)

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
| 01-06 선택 | `verify_experiments.py` | 중력, 질량, 접촉, 초기화 검증 |
| 01-06 | `check_physics.py` | 창 없이 공의 높이 확인 |

## [2장 · 오리 조립](https://wikidocs.net/482049)

`ch02/view_model.py models/01_box.xml`로 시작합니다. XML 경로는 스크립트 위치를 기준으로 읽습니다. 같은 방법으로 02_shapes.xml, 03_hierarchy.xml, 04_joints.xml, duck_leg.xml을 엽니다.

- 02-01 선택 실험 · `ch02/view_model.py models/box_fall.xml --simulate`로 착지를 보고 `box_zero.xml`과 비교합니다.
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

기록과 그래프까지 먼저 확인하세요. GIF 재생은 선택입니다. 자동 설치 또는 전체 패키지 설치를 마쳤다면 Pillow 13.0.0을 다시 설치하지 않아도 됩니다.

결과는 `ch03/outputs/`에 저장됩니다. 기본 명령을 반복하면 같은 이름의 결과가 바뀝니다. 별도 기록은 `ch03/06_record.py --hip -10 --knee 40 --output ch03/outputs/pose_b.csv`로 만듭니다. 공통 모듈과 models 폴더를 함께 보관하세요.

## 4장 · 내 손으로 오리 다리 조종하기

[실습 안내와 키별 예상 결과](ch04/README.md) · [실습 코드](ch04/)

3장의 환경을 그대로 씁니다. 04-01~04는 터미널에서 계산 결과를 읽습니다. 04-05에서만 실제 뷰어를 열고, 04-06에서 제어 주기에 따른 떨림을 CSV로 비교합니다.

## 실행 환경과 점검 범위

GUI는 그래픽 데스크톱이 필요합니다. EGL을 지원하는 Linux 서버에서는 GIF 명령 앞에 `MUJOCO_GL=egl`을 붙일 수 있습니다. 그래픽 초기화가 실패하면 우선 check_physics.py로 물리 계산을 점검하세요.

