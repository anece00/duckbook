r"""
01-04 · Miniconda 환경 점검
01-04 Windows 11 Miniconda 검증기 v2.0 (Python 3.9 이상).
실습 폴더에서 python .\duckbook_0104_windows.py
다른 이름을 쓸 때 python .\duckbook_0104_windows.py --env duckbook312
실행 중에만 환경을 활성화합니다. 기존 파일과 환경을 삭제하지 않습니다.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime

## ------------------------------------------------------------
## 검증용 명령과 독립 실행 시 생성할 점검 파일
## ------------------------------------------------------------
PY_CHECK = "import sys, struct; print(sys.executable); print(struct.calcsize('P') * 8)"
CHECK = '''"""
예제 01-04
01-04절: 어떤 파이썬에서 MuJoCo를 불러오는지 확인한다.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
import sys
import mujoco


## ------------------------------------------------------------
## 함수기능 : 실행 중인 Python과 경로를 표시합니다.
## 함수이름 : show_python
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def show_python():
    ## 가상환경 폴더의 Python이 선택됐는지 경로를 확인합니다.
    print("Python:", sys.version.split()[0])
    print("실행 파일:", sys.executable)


## ------------------------------------------------------------
## 함수기능 : 불러온 MuJoCo의 버전과 위치를 표시합니다.
## 함수이름 : show_mujoco
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def show_mujoco():
    ## MuJoCo도 위에서 확인한 환경 안에 있어야 합니다.
    print("MuJoCo:", mujoco.__version__)
    print("MuJoCo 위치:", mujoco.__file__)


## ------------------------------------------------------------
## 함수기능 : 두 프로그램이 같은 실습 환경에 있는지 확인합니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def main():
    ## 실행 파일과 패키지 경로를 차례로 비교합니다.
    show_python()
    show_mujoco()


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__ == "__main__":
    main()
'''
TITLES = ['편집기 준비', '작업 폴더 열기', 'Conda 확인', '실습용 환경 만들기',
          'MuJoCo 설치 확인', 'MuJoCo 창 열기']


## ------------------------------------------------------------
## 클래스기능 : 사용자 확인이 필요할 때 검사를 보류합니다.
## 클래스이름 : Hold (Exception 상속)
## 주요 속성 : args(상속한 예외 인수), 직접 정의한 속성 없음
## 메서드 : Exception의 기본 동작을 상속하며 직접 정의한 메서드 없음
## ------------------------------------------------------------
class Hold(Exception):
    pass


## ------------------------------------------------------------
## 함수기능 : 조건을 만족하지 않으면 확인 사유를 알립니다.
## 함수이름 : require
## 매개변수 : condition(검사 조건), message(보류 이유)
## 반환결과 : 없음
## ------------------------------------------------------------
def require(condition, message):
    ## 실행 오류와 확인 보류를 구분합니다.
    if not condition:
        raise Hold(message)


## ------------------------------------------------------------
## 함수기능 : Conda가 설치된 위치를 찾습니다.
## 함수이름 : find_conda
## 매개변수 : 없음
## 반환결과 : 실행 파일과 기본 폴더
## ------------------------------------------------------------
def find_conda():
    ## 파일 이름뿐 아니라 활성화 배치 파일과 설치 정보도 확인합니다.
    candidates = [os.getenv('CONDA_EXE'), str(Path(sys.base_prefix)/'Scripts'/'conda.exe'),
                  shutil.which('conda.exe'), str(Path.home()/'miniconda3'/'Scripts'/'conda.exe')]
    for raw in candidates:
        if not raw:
            continue
        exe = Path(raw).resolve()
        root = exe.parent.parent
        if exe.is_file() and (root/'condabin'/'conda.bat').is_file() and (root/'conda-meta').is_dir():
            return exe, root
    raise Hold('Miniconda를 찾지 못했습니다. Miniconda의 Anaconda Prompt에서 다시 실행하세요.')


## ------------------------------------------------------------
## 함수기능 : 이름이 일치하는 전용 환경을 찾습니다.
## 함수이름 : locate
## 매개변수 : paths(후보 경로), name(환경 이름), base(기본 경로)
## 반환결과 : 전용 환경 경로 또는 None
## ------------------------------------------------------------
def locate(paths, name, base):
    ## 여러 경로가 일치하면 임의로 고르지 않습니다.
    matches = {Path(p).resolve() for p in paths if Path(p).name.casefold() == name.casefold()}
    require(len(matches) <= 1 and base not in matches,
            '동명 환경이 여러 개이거나 기본 환경입니다. --env duckbook312 등 다른 이름을 쓰세요.')
    return next(iter(matches), None)


## ------------------------------------------------------------
## 함수기능 : 선택한 환경을 검증기 안에서 활성화합니다.
## 함수이름 : activated_env
## 매개변수 : base(설치 폴더), name(환경 이름), prefix(환경 경로), env(환경 변수)
## 반환결과 : 실행에 사용할 환경 변수
## ------------------------------------------------------------
def activated_env(base, name, prefix, env):
    ## 임시 배치 파일에서 공식 활성화 명령을 실행합니다.
    require(re.fullmatch(r'duckbook[A-Za-z0-9_-]*', name), '환경 이름을 확인하세요.')
    with tempfile.TemporaryDirectory(prefix='duckbook-') as tmp:
        bat = Path(tmp)/'activate_book.cmd'
        bat.write_text('@echo off\ncall "%BOOK_ACTIVATE%" activate '+name+'\n'
                       'if errorlevel 1 exit /b 1\n'
                       'python -I -c "import os,json;print(json.dumps(dict(os.environ)))"\n',
                       encoding='ascii')
        local = dict(env, BOOK_ACTIVATE=str(base/'condabin'/'conda.bat'))
        cmd = Path(os.environ['SystemRoot'])/'System32'/'cmd.exe'
        result = subprocess.run([str(cmd), '/d', '/v:off', '/c', bat.name], cwd=tmp,
                                env=local, stdout=subprocess.PIPE)
        require(result.returncode == 0 and result.stdout.strip(),
                'Conda 활성화 실패. Anaconda Prompt에서 conda activate '+name+'을 확인하세요.')
        active = json.loads(result.stdout.splitlines()[-1].decode('ascii'))

    ## 선택한 환경과 실제로 실행될 Python이 같은지 확인합니다.
    active.pop('BOOK_ACTIVATE', None)
    require(active.get('CONDA_PREFIX') and Path(active['CONDA_PREFIX']).resolve() == prefix,
            '활성화된 환경 경로가 예상과 다릅니다. 설치를 중단했습니다.')
    found = shutil.which('python.exe', path=active.get('PATH',''))
    require(found and Path(found).resolve() == (prefix/'python.exe').resolve(),
            '활성화 후 PATH의 Python이 다릅니다. 설치를 중단했습니다.')
    return active


## ------------------------------------------------------------
## 함수기능 : 점검용 Python 파일을 준비합니다.
## 함수이름 : save_check
## 매개변수 : work(작업 폴더)
## 반환결과 : 점검 폴더와 처리 안내
## ------------------------------------------------------------
def save_check(work):
    ## 편집한 파일이 있으면 새 폴더를 사용해 원본을 보존합니다.
    file = work/'check_install.py'
    if file.exists():
        if file.read_text(encoding='utf-8-sig').strip() == CHECK.strip():
            return work, '기존 check_install.py가 원고와 일치합니다.'
        work = Path(tempfile.mkdtemp(prefix='check_0104_', dir=work))
        file = work/'check_install.py'
    with file.open('x', encoding='utf-8') as out:
        out.write(CHECK)
    return work, '원고의 확인 파일을 저장했습니다. '+str(file)


## ------------------------------------------------------------
## 함수기능 : 패키지의 버전과 설치 위치를 확인합니다.
## 함수이름 : validate_output
## 매개변수 : out(점검 출력), prefix(환경 경로)
## 반환결과 : 없음
## ------------------------------------------------------------
def validate_output(out, prefix):
    ## 다른 가상환경의 MuJoCo를 읽지 않았는지 검사합니다.
    rows = dict(line.split(': ', 1) for line in out.splitlines() if ': ' in line)
    require(rows.get('Python','').startswith('3.12.') and rows.get('MuJoCo') == '3.14.0',
            'Python 또는 MuJoCo 버전 불일치')
    require(Path(rows.get('실행 파일','')).resolve() == (prefix/'python.exe').resolve(),
            '확인 파일의 Python이 선택한 환경과 다릅니다.')
    require((prefix/'Lib'/'site-packages').resolve() in Path(rows.get('MuJoCo 위치','')).resolve().parents,
            'MuJoCo가 선택한 환경의 site-packages 밖에서 로드됐습니다.')


## ------------------------------------------------------------
## 함수기능 : 버전과 비트 수, 중복 설치 여부를 확인합니다.
## 함수이름 : check_python
## 매개변수 : py(실행 경로), prefix(환경 폴더), run(실행 함수)
## 반환결과 : 없음
## ------------------------------------------------------------
def check_python(py, prefix, run):
    ## Python 3.12 64비트인지와 기존 Conda 패키지를 확인합니다.
    ver = run(py,'--version')
    bits = run(py,'-c',PY_CHECK).splitlines()
    require(ver.startswith('Python 3.12.') and len(bits)>=2 and bits[-1]=='64'
            and Path(bits[-2]).resolve()==py.resolve(),
            'Python 3.12 64비트 환경이 아닙니다. --env duckbook312로 새 환경을 선택하세요.')
    require(not any((prefix/'conda-meta').glob('mujoco-[0-9]*.json')),
            'Conda로 설치된 MuJoCo가 있습니다. 중복 설치를 피하려면 새 환경을 선택하세요.')


## ------------------------------------------------------------
## 함수기능 : 기존 환경을 찾고 없을 때만 생성합니다.
## 함수이름 : prepare_env
## 매개변수 : name(환경 이름), base(설치 폴더), conda(실행 경로), run(실행 함수), log(기록 함수)
## 반환결과 : 환경 경로와 기존 환경 여부
## ------------------------------------------------------------
def prepare_env(name, base, conda, run, log):
    ## 생성 전후에 같은 이름으로 실제 경로를 조회합니다.
    ## ------------------------------------------------------------
    ## 함수기능 : 전용 환경의 경로를 조회합니다.
    ## 함수이름 : lookup
    ## 매개변수 : 없음
    ## 반환결과 : 환경 경로 또는 None
    ## ------------------------------------------------------------
    def lookup():
        ## 목록의 경로에서 전용 환경을 찾습니다.
        return locate(run(conda,'env','list','--json',mode='json')['envs'],name,base)
    prefix = lookup()
    log('03 PASS · Conda 명령과 환경 목록 확인')
    log_step(4, log)
    existing = prefix is not None
    if not existing:
        info = run(conda,'info','--json',mode='json')
        require(not any((Path(d)/name).exists() for d in info['envs_dirs']),
                '같은 이름의 폴더가 이미 있습니다. 다른 이름을 사용하세요.')
        print('설치 목록을 읽고 진행하려면 y를 입력하세요.')
        run(conda,'create','-n',name,'python=3.12','pip',mode='live')
        prefix = lookup()
    else:
        log('기존 환경을 재사용합니다. '+str(prefix))
    require(prefix and prefix!=base and (prefix/'conda-meta').is_dir()
            and (prefix/'python.exe').is_file(), '전용 Conda 환경에서 Python을 찾지 못했습니다.')

    return prefix, existing


## ------------------------------------------------------------
## 함수기능 : 단계 번호에 맞는 원고 링크를 기록합니다.
## 함수이름 : log_step
## 매개변수 : i(단계 번호), log(기록 함수)
## 반환결과 : 없음
## ------------------------------------------------------------
def log_step(i, log):
    ## 단계 번호는 1에서 시작하고 목록 인덱스는 0부터 시작합니다.
    log(f'\nSTEP {i:02d}  {TITLES[i-1]}')
    log(f'https://wikidocs.net/481257#env-conda-step-{i}')


## ------------------------------------------------------------
## 함수기능 : 설치 동의 후 패키지를 준비하고 점검합니다.
## 함수이름 : install_and_check
## 매개변수 : name(이름), existing(기존 여부), py(실행 경로), prefix(환경 경로), work(폴더), ask, run, log(확인·실행·기록 함수)
## 반환결과 : 없음
## ------------------------------------------------------------
def install_and_check(name, existing, py, prefix, work, ask, run, log):
    ## 재사용하는 환경은 변경 전에 사용자에게 확인합니다.
    if existing:
        ask('기존 '+name+' 환경에서 pip를 업그레이드하고 MuJoCo 3.14.0을 설치해도 될까요?')
    run(py,'-m','pip','install','--upgrade','pip',mode='live')
    run(py,'-m','pip','install','mujoco==3.14.0',mode='live')

    ## 점검 파일을 실제 선택한 Python으로 실행합니다.
    folder, msg = save_check(work)
    log(msg)
    validate_output(run(py,'check_install.py',folder=folder),prefix)
    log('05 PASS · Python 및 MuJoCo 버전과 설치 경로 일치')


## ------------------------------------------------------------
## 함수기능 : 원고의 순서대로 여섯 단계를 진행합니다.
## 함수이름 : verify
## 매개변수 : name(환경 이름), work(작업 폴더), log(기록 함수)
## 반환결과 : 없음
## ------------------------------------------------------------
def verify(name, work, log):
    ## 외부 환경 설정이 실습에 섞이지 않도록 복사본에서 제거합니다.
    env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8', PYTHONNOUSERSITE='1',
               PIP_DISABLE_PIP_VERSION_CHECK='1')
    for key in ('PYTHONPATH','PYTHONHOME','PIP_TARGET','PIP_PREFIX','PIP_USER','PIP_ROOT'):
        env.pop(key, None)

    ## ------------------------------------------------------------
    ## 함수기능 : 사용자가 점검한 단계를 확인합니다.
    ## 함수이름 : ask
    ## 매개변수 : question(확인할 내용)
    ## 반환결과 : 없음
    ## ------------------------------------------------------------
    def ask(question):
        ## 명시적인 긍정 입력만 다음 단계로 이어집니다.
        require(input(question+' [y/N] ').strip().lower() in ('y','yes','네'), question+' 확인 보류')
        log('사용자 확인 · '+question)

    ## ------------------------------------------------------------
    ## 함수기능 : 현재 환경으로 외부 명령을 실행합니다.
    ## 함수이름 : run
    ## 매개변수 : exe(경로), args(인수), folder(작업 위치), mode(출력 방식)
    ## 반환결과 : 출력 문자열 또는 JSON 해석 결과
    ## ------------------------------------------------------------
    def run(exe, *args, folder=work, mode='text'):
        ## 실행 시점에 선택된 환경을 사용합니다.
        display = 'conda' if exe == conda else 'python'
        log('> '+subprocess.list2cmdline([display,*args]))
        # 설치 및 GUI 출력은 터미널로 직접 보냅니다. 비공개 채널 주소는 결과 파일에 저장하지 않습니다.
        opts = {} if mode=='live' else dict(stdout=subprocess.PIPE,encoding='utf-8',errors='replace')
        p = subprocess.run([str(exe), *args], cwd=folder, env=env, **opts)
        log('종료 코드 '+str(p.returncode))
        if p.returncode:
            raise RuntimeError('명령 실패. 터미널의 오류를 확인하세요.')
        if mode == 'live':
            return ''
        if mode == 'json':
            return json.loads(p.stdout)
        log(p.stdout.strip())
        return p.stdout.strip()

    ## 편집기, 작업 폴더, Conda를 차례로 확인합니다.
    log_step(1, log)
    ask('VS Code와 Microsoft Python 확장이 설치되어 있나요?')
    log_step(2, log)
    log('작업 폴더 '+str(work))
    ask('VS Code에서 이 실습 폴더를 열고 PowerShell 또는 Anaconda Prompt로 실행했나요?')
    log_step(3, log)
    conda, base = find_conda()
    log('Conda '+str(conda))
    run(conda,'--version')
    run(conda,'env','list',mode='live')

    prefix, existing = prepare_env(name, base, conda, run, log)

    ## 활성화한 환경 안에서만 검사와 설치를 수행합니다.
    log('> conda activate '+name+' (검증 프로그램 내부)')
    env = activated_env(base,name,prefix,env)
    py = prefix/'python.exe'

    check_python(py, prefix, run)

    ## 편집기에서도 같은 실행 파일을 선택합니다.
    log('04 PASS · Python 3.12 64비트와 실행 경로 확인')
    print('Ctrl+Shift+P → Python: Select Interpreter →',py)
    ask('VS Code에서 위 Python을 선택했나요?')
    log_step(5, log)

    install_and_check(name, existing, py, prefix, work, ask, run, log)

    ## 그래픽 창이 정상적으로 열렸는지는 사용자가 직접 확인합니다.
    log_step(6, log)
    print('별도 창이 열리면 빈 장면이어도 정상입니다. ×로 닫아 주세요.')
    run(py,'-m','mujoco.viewer',mode='live')
    ask('실제 MuJoCo 창이 열리고 정상적으로 닫혔나요?')
    log('06 PASS · 뷰어 정상 종료 및 사용자 확인')


## ------------------------------------------------------------
## 함수기능 : 환경 이름과 Windows 버전을 검사합니다.
## 함수이름 : check_windows
## 매개변수 : 없음
## 반환결과 : 환경 이름과 Windows 버전 정보
## ------------------------------------------------------------
def check_windows():
    ## 이 도서에 사용하는 환경 이름으로 범위를 제한합니다.
    parser = argparse.ArgumentParser(description='01-04 Windows Miniconda 실습 검증')
    parser.add_argument('--env',default='duckbook',help='환경 이름 (기본 duckbook)')
    name=parser.parse_args().env
    if not re.fullmatch(r'duckbook[A-Za-z0-9_-]*',name):
        parser.error('duckbook 또는 duckbook312처럼 duckbook으로 시작하는 이름을 사용하세요.')

    ## Windows 11 클라이언트에서만 진행합니다.
    if sys.platform!='win32':
        sys.exit('HOLD: Windows 11에서 실행하세요.')
    win=sys.getwindowsversion()
    if win.build<22000 or win.product_type!=1:
        sys.exit('HOLD: Windows 11 클라이언트가 필요합니다.')

    return name, win


## ------------------------------------------------------------
## 함수기능 : 검사를 실행하고 결과를 로그 파일에 남깁니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 정상 0, 실패 1, 보류 2
## ------------------------------------------------------------
def main():
    ## 지원 환경인지 확인한 뒤 기록을 시작합니다.
    name, win = check_windows()
    work=Path.cwd()
    path=work/datetime.now().strftime('duckbook_0104_result_%Y%m%d_%H%M%S_%f.txt')
    with path.open('x',encoding='utf-8-sig') as f:
        ## ------------------------------------------------------------
        ## 함수기능 : 안내 문구를 화면과 파일에 출력합니다.
        ## 함수이름 : log
        ## 매개변수 : s(메시지)
        ## 반환결과 : 없음
        ## ------------------------------------------------------------
        def log(s):
            ## 저장할 때는 홈 경로를 가립니다.
            print(s,flush=True)
            print(s.replace(str(Path.home()),'<HOME>'),file=f,flush=True)

        ## 예외 유형에 따라 종료 코드를 구분합니다.
        try:
            log(f'01-04 v2.0 | {datetime.now().astimezone().isoformat()} | Windows {win.build} | {name}')
            verify(name,work,log)
            log('PASS · 명령 실행과 사용자 화면 확인 완료')
            return 0
        except (Hold,EOFError,KeyboardInterrupt) as e:
            log('HOLD · '+(str(e) or '입력 중단'))
            return 2
        except (RuntimeError,OSError,ValueError,KeyError) as e:
            log('FAIL · '+str(e))
            return 1
        finally:
            print('결과 파일:',path)
            print('다음 실습 전 터미널에서 실행: conda activate '+name)


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__=='__main__':
    sys.exit(main())
