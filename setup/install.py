"""
01-04 Windows 설치 · 전용 환경 준비와 실행 검사
Duckbook Windows online installer. Never install into a pre-existing prefix.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
import os
import struct
import subprocess
import sys
import tempfile
import traceback
from datetime import datetime
from pathlib import Path

## ------------------------------------------------------------
## 작업 폴더와 설치 전용 환경 변수
## ------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / ".duckbook"
POINTER = STATE / "python.txt"
WIN = os.name == "nt"
LOGS = ROOT / "logs"
LOGS.mkdir(exist_ok=True)
LOG = LOGS / datetime.now().strftime("setup-%Y%m%d-%H%M%S-%f.txt")
ENV = dict(os.environ, PYTHONUTF8="1", PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1")
for key in ("PYTHONPATH", "PYTHONHOME", "PIP_TARGET", "PIP_PREFIX", "PIP_USER", "VIRTUAL_ENV"):
    ENV.pop(key, None)
ENV["PIP_CONFIG_FILE"] = os.devnull


## ------------------------------------------------------------
## 함수기능 : 설치 상황을 기록합니다.
## 함수이름 : say
## 매개변수 : msg(메시지)
## 반환결과 : 없음
## ------------------------------------------------------------
def say(msg):
    ## 화면과 로그에 같은 내용을 남깁니다.
    print(msg, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        print(msg, file=f)


## ------------------------------------------------------------
## 함수기능 : 자식 프로세스의 실행 경로를 구성합니다.
## 함수이름 : environment
## 매개변수 : py(Python 실행 파일 경로)
## 반환결과 : 환경 변수 사전
## ------------------------------------------------------------
def environment(py):
    ## Conda의 라이브러리와 일반 가상환경의 실행 경로를 구분합니다.
    env = ENV.copy()
    prefix = py.parent if py.parent.name.lower() not in ("scripts", "bin") else py.parent.parent
    paths = [py.parent]
    if (prefix / "conda-meta").is_dir():
        paths += [prefix / "Library/bin", prefix / "Scripts", prefix / "Library/usr/bin"]
        env["CONDA_PREFIX"] = str(prefix)
        env["CONDA_DEFAULT_ENV"] = prefix.name
    else:
        env.pop("CONDA_PREFIX", None)
        env.pop("CONDA_DEFAULT_ENV", None)
        env["VIRTUAL_ENV"] = str(prefix)
    env["PATH"] = os.pathsep.join(map(str, paths + [env.get("PATH", "")]))
    return env


## ------------------------------------------------------------
## 함수기능 : 선택한 환경에서 명령을 실행합니다.
## 함수이름 : run
## 매개변수 : py(Python 실행 파일 경로), args(실행 인수)
## 반환결과 : 없음
## ------------------------------------------------------------
def run(py, *args):
    ## 외부 Python 설정의 간섭을 줄이고 오류를 기록합니다.
    cmd = [str(py), "-I", "-X", "utf8", *map(str, args)]
    r = subprocess.run(cmd, cwd=ROOT, env=environment(py), stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
    if r.stdout:
        say(r.stdout.rstrip())
    r.check_returncode()


## ------------------------------------------------------------
## 함수기능 : 버전과 패키지 의존성을 검사합니다.
## 함수이름 : valid
## 매개변수 : py(Python 실행 파일 경로)
## 반환결과 : 사용 가능 여부
## ------------------------------------------------------------
def valid(py):
    ## 각 패키지의 버전과 pip check 결과를 함께 확인합니다.
    if not py.is_file():
        return False
    try:
        run(py, "-c", "import sys,struct; assert sys.version_info[:2]==(3,12) and struct.calcsize('P')==8;"
            "import mujoco,numpy,matplotlib,PIL; assert (mujoco.__version__,matplotlib.__version__,PIL.__version__)==('3.14.0','3.10.8','13.0.0'); print(sys.executable)")
        run(py, "-m", "pip", "check")
        return True
    except (OSError, subprocess.CalledProcessError):
        return False


## ------------------------------------------------------------
## 함수기능 : 검사한 환경 경로를 저장합니다.
## 함수이름 : save
## 매개변수 : py(Python 실행 파일 경로)
## 반환결과 : 없음
## ------------------------------------------------------------
def save(py):
    ## 검증에 성공한 경우에만 임시 파일로 기존 경로 기록을 교체합니다.
    if not valid(py):
        raise RuntimeError("환경 또는 의존성 검사 실패")
    with tempfile.NamedTemporaryFile(dir=STATE, mode="w", encoding="utf-8", delete=False) as f:
        print(py, file=f)
    Path(f.name).replace(POINTER)
    say("선택한 Python: " + str(py))


## ------------------------------------------------------------
## 함수기능 : 재사용할 수 있는 duckbook 환경을 찾습니다.
## 함수이름 : find_conda_python
## 매개변수 : conda(Conda 실행 파일 경로)
## 반환결과 : 검사한 Python 경로 또는 None
## ------------------------------------------------------------
def find_conda_python(conda):
    ## 기존 환경에 패키지를 추가하지 않고 버전만 검사합니다.
    roots = [Path(conda).parent.parent / "envs", Path.home() / ".conda/envs"]
    if os.getenv("CONDA_PREFIX"):
        roots.append(Path(os.environ["CONDA_PREFIX"]).parent)
    for root in roots:
        candidate = root / "duckbook/python.exe"
        if (candidate.parent / "conda-meta").is_dir() and valid(candidate):
            return candidate

    return None


## ------------------------------------------------------------
## 함수기능 : 새 경로에 별도 Conda 환경을 만듭니다.
## 함수이름 : create_conda
## 매개변수 : conda(Conda 실행 파일 경로)
## 반환결과 : 새 Python 경로
## ------------------------------------------------------------
def create_conda(conda):
    ## 기존 환경 이름과 겹치지 않도록 임시 폴더 아래에 만듭니다.
    prefix = Path(tempfile.mkdtemp(dir=STATE)) / "duckbook"
    say("별도 Conda 환경을 만듭니다. 약관은 직접 확인하세요. 실패 시 독립 설치를 시도합니다.")
    subprocess.run([conda, "create", "--prefix", str(prefix), "python=3.12", "pip", "-y"],
                   check=True, cwd=ROOT, env=ENV)
    py = prefix / "python.exe"

    return py


## ------------------------------------------------------------
## 함수기능 : Python 3.12로 가상환경을 만듭니다.
## 함수이름 : create_venv
## 매개변수 : local(기본 폴더), exe(상대 실행 경로)
## 반환결과 : 새 Python 경로
## ------------------------------------------------------------
def create_venv(local, exe):
    ## 기존 폴더가 있으면 빈 경로를 새로 선택합니다.
    if sys.version_info[:2] != (3, 12) or struct.calcsize("P") != 8:
        raise RuntimeError("01 설치 파일에서 실행하세요.")
    if os.path.lexists(local):
        local = Path(tempfile.mkdtemp(dir=STATE)) / "venv"
    local.mkdir()
    run(Path(sys.executable), "-m", "venv", local)
    py = local / exe

    return py


## ------------------------------------------------------------
## 함수기능 : 기존 환경을 우선 확인하고 필요할 때만 설치합니다.
## 함수이름 : install
## 매개변수 : conda(선택한 Conda 실행 파일 경로 또는 None)
## 반환결과 : 없음
## ------------------------------------------------------------
def install(conda=None):
    ## 검사에 실패한 기존 환경은 수정하지 않습니다.
    STATE.mkdir(exist_ok=True)
    if POINTER.exists():
        old = Path(POINTER.read_text(encoding="utf-8").strip())
        if old.is_file():
            if valid(old):
                say("기존 환경 재사용")
                return
            raise RuntimeError("기존 환경을 보존했습니다. 새 폴더에 ZIP을 풀어 실행하세요.")
    local = ROOT / ".venv"
    exe = Path("Scripts/python.exe" if WIN else "bin/python")
    if valid(local / exe):
        return save(local / exe)

    ## 새 환경을 만들기 전에 사용 가능한 Conda 환경도 확인합니다.
    say("[2/4] Python 3.12 전용 환경 준비")
    if conda:
        existing = find_conda_python(conda)
        if existing:
            return save(existing)
        py = create_conda(conda)
    else:
        py = create_venv(local, exe)

    ## 새로 만든 환경에만 검증된 패키지를 설치합니다.
    say("[3/4] 01~04장 패키지 설치 중")
    args = ["--require-hashes", "-r", "setup/windows.lock"] if WIN else ["-r", "requirements.txt"]
    run(py, "-m", "pip", "--isolated", "install", "--only-binary=:all:", *args)
    save(py)


## ------------------------------------------------------------
## 함수기능 : 선택된 환경에서 터미널을 열거나 설치 결과를 검사합니다.
## 함수이름 : check_or_open
## 매개변수 : action(실행 모드)
## 반환결과 : 터미널 종료 코드 또는 None
## ------------------------------------------------------------
def check_or_open(action):
    ## 선택한 Python을 다시 확인한 후 전용 터미널을 엽니다.
    py = Path(POINTER.read_text(encoding="utf-8").strip())
    if not valid(py):
        raise RuntimeError("기존 환경을 바꾸지 않았습니다. 새 폴더에서 01을 실행하세요.")
    env = environment(py)
    if action == "terminal":
        env["PROMPT"] = "(" + ("duckbook" if (py.parent / "conda-meta").is_dir() else ".venv") + ") $P$G"
        print("python first_ball.py   |   종료: exit", flush=True)
        return subprocess.call([os.environ["COMSPEC"], "/d", "/k"], env=env)

    ## 자동 검사는 GUI를 생략하고 대화형 실행에서만 창을 제안합니다.
    say("[4/4] 설치 경로, 물리 계산, 그래프 및 GIF 확인")
    run(py, "setup/verify.py")
    say("설치 검사 PASS | " + str(LOG))
    say("실행 방법: " + ("Windows Anaconda / Miniconda" if (py.parent/"conda-meta").is_dir()
        else "Windows" if py.parent.parent == ROOT/".venv" else "전용 터미널에서 python 명령") + " 사용")
    if "--check-only" not in sys.argv and input("공 낙하 창을 열까요? [Y/N] ").strip().lower() == "y":
        subprocess.run([str(py), "first_ball.py"], env=env, check=True)


## ------------------------------------------------------------
## 함수기능 : 설치, 검사, 터미널 실행을 구분합니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 종료 코드 또는 None
## ------------------------------------------------------------
def main():
    ## 설치 명령은 환경이 없는 상태에서도 실행할 수 있습니다.
    os.chdir(ROOT)
    action = sys.argv[1]
    if action == "conda":
        return install(sys.argv[2])
    if action == "install" and len(sys.argv) == 2:
        return install()

    return check_or_open(action)


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        say(traceback.format_exc())
        print("검사 중단. 로그:", LOG)
        sys.exit(1)
