"""Duckbook Windows online installer. Never install into a pre-existing prefix."""
import os
import struct
import subprocess
import sys
import tempfile
import traceback
from datetime import datetime
from pathlib import Path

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


def say(msg):
    print(msg, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        print(msg, file=f)


def environment(py):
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


def run(py, *args):
    cmd = [str(py), "-I", "-X", "utf8", *map(str, args)]
    r = subprocess.run(cmd, cwd=ROOT, env=environment(py), stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
    if r.stdout:
        say(r.stdout.rstrip())
    r.check_returncode()


def valid(py):
    if not py.is_file():
        return False
    try:
        run(py, "-c", "import sys,struct; assert sys.version_info[:2]==(3,12) and struct.calcsize('P')==8;"
            "import mujoco,numpy,matplotlib,PIL; assert (mujoco.__version__,matplotlib.__version__,PIL.__version__)==('3.14.0','3.10.8','13.0.0'); print(sys.executable)")
        run(py, "-m", "pip", "check")
        return True
    except (OSError, subprocess.CalledProcessError):
        return False


def save(py):
    if not valid(py):
        raise RuntimeError("환경 또는 의존성 검사 실패")
    with tempfile.NamedTemporaryFile(dir=STATE, mode="w", encoding="utf-8", delete=False) as f:
        print(py, file=f)
    Path(f.name).replace(POINTER)
    say("선택한 Python: " + str(py))


def install(conda=None):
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
    say("[2/4] Python 3.12 전용 환경 준비")
    if conda:
        roots = [Path(conda).parent.parent / "envs", Path.home() / ".conda/envs"]
        if os.getenv("CONDA_PREFIX"):
            roots.append(Path(os.environ["CONDA_PREFIX"]).parent)
        for root in roots:
            candidate = root / "duckbook/python.exe"
            if (candidate.parent / "conda-meta").is_dir() and valid(candidate):
                return save(candidate)
        prefix = Path(tempfile.mkdtemp(dir=STATE)) / "duckbook"
        say("별도 Conda 환경을 만듭니다. 약관은 직접 확인하세요. 실패 시 독립 설치를 시도합니다.")
        subprocess.run([conda, "create", "--prefix", str(prefix), "python=3.12", "pip", "-y"],
                       check=True, cwd=ROOT, env=ENV)
        py = prefix / "python.exe"
    else:
        if sys.version_info[:2] != (3, 12) or struct.calcsize("P") != 8:
            raise RuntimeError("01 설치 파일에서 실행하세요.")
        if os.path.lexists(local):
            local = Path(tempfile.mkdtemp(dir=STATE)) / "venv"
        local.mkdir()
        run(Path(sys.executable), "-m", "venv", local)
        py = local / exe
    say("[3/4] 01~03장 패키지 설치 중")
    args = ["--require-hashes", "-r", "setup/windows.lock"] if WIN else ["-r", "requirements.txt"]
    run(py, "-m", "pip", "--isolated", "install", "--only-binary=:all:", *args)
    save(py)


def main():
    os.chdir(ROOT)
    action = sys.argv[1]
    if action == "conda":
        return install(sys.argv[2])
    if action == "install" and len(sys.argv) == 2:
        return install()
    py = Path(POINTER.read_text(encoding="utf-8").strip())
    if not valid(py):
        raise RuntimeError("기존 환경을 바꾸지 않았습니다. 새 폴더에서 01을 실행하세요.")
    env = environment(py)
    if action == "terminal":
        env["PROMPT"] = "(" + ("duckbook" if (py.parent / "conda-meta").is_dir() else ".venv") + ") $P$G"
        print("python first_ball.py   |   종료: exit", flush=True)
        return subprocess.call([os.environ["COMSPEC"], "/d", "/k"], env=env)
    say("[4/4] 설치 경로, 물리 계산, 그래프 및 GIF 확인")
    run(py, "setup/verify.py")
    say("설치 검사 PASS | " + str(LOG))
    say("실행 방법: " + ("Windows Anaconda / Miniconda" if (py.parent/"conda-meta").is_dir()
        else "Windows" if py.parent.parent == ROOT/".venv" else "전용 터미널에서 python 명령") + " 사용")
    if "--check-only" not in sys.argv and input("공 낙하 창을 열까요? [Y/N] ").strip().lower() == "y":
        subprocess.run([str(py), "first_ball.py"], env=env, check=True)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        say(traceback.format_exc())
        print("검사 중단. 로그:", LOG)
        sys.exit(1)
