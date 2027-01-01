r"""01-04 Windows 11 Miniconda 검증기 v2.0 (Python 3.9 이상).
실습 폴더에서 python .\duckbook_0104_windows.py
다른 이름을 쓸 때 python .\duckbook_0104_windows.py --env duckbook312
실행 중에만 환경을 활성화합니다. 기존 파일과 환경을 삭제하지 않습니다.
"""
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

PY_CHECK = "import sys, struct; print(sys.executable); print(struct.calcsize('P') * 8)"
CHECK = '''"""01-04절: 어떤 파이썬에서 MuJoCo를 불러오는지 확인한다."""
import sys
import mujoco
print("Python:", sys.version.split()[0])
print("실행 파일:", sys.executable)
print("MuJoCo:", mujoco.__version__)
print("MuJoCo 위치:", mujoco.__file__)
'''
TITLES = ['편집기 준비', '작업 폴더 열기', 'Conda 확인', '실습용 환경 만들기',
          'MuJoCo 설치 확인', 'MuJoCo 창 열기']


class Hold(Exception):
    pass


def require(condition, message):
    if not condition:
        raise Hold(message)


def find_conda():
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


def locate(paths, name, base):
    matches = {Path(p).resolve() for p in paths if Path(p).name.casefold() == name.casefold()}
    require(len(matches) <= 1 and base not in matches,
            '동명 환경이 여러 개이거나 기본 환경입니다. --env duckbook312 등 다른 이름을 쓰세요.')
    return next(iter(matches), None)


def activated_env(base, name, prefix, env):
    # Conda가 설치한 표준 배치 파일을 호출합니다. 환경 내용은 메모리에서만 전달합니다.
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
    active.pop('BOOK_ACTIVATE', None)
    require(active.get('CONDA_PREFIX') and Path(active['CONDA_PREFIX']).resolve() == prefix,
            '활성화된 환경 경로가 예상과 다릅니다. 설치를 중단했습니다.')
    found = shutil.which('python.exe', path=active.get('PATH',''))
    require(found and Path(found).resolve() == (prefix/'python.exe').resolve(),
            '활성화 후 PATH의 Python이 다릅니다. 설치를 중단했습니다.')
    return active


def save_check(work):
    file = work/'check_install.py'
    if file.exists():
        if file.read_text(encoding='utf-8-sig').strip() == CHECK.strip():
            return work, '기존 check_install.py가 원고와 일치합니다.'
        work = Path(tempfile.mkdtemp(prefix='check_0104_', dir=work))
        file = work/'check_install.py'
    with file.open('x', encoding='utf-8') as out:
        out.write(CHECK)
    return work, '원고의 확인 파일을 저장했습니다. '+str(file)


def validate_output(out, prefix):
    rows = dict(line.split(': ', 1) for line in out.splitlines() if ': ' in line)
    require(rows.get('Python','').startswith('3.12.') and rows.get('MuJoCo') == '3.14.0',
            'Python 또는 MuJoCo 버전 불일치')
    require(Path(rows.get('실행 파일','')).resolve() == (prefix/'python.exe').resolve(),
            '확인 파일의 Python이 선택한 환경과 다릅니다.')
    require((prefix/'Lib'/'site-packages').resolve() in Path(rows.get('MuJoCo 위치','')).resolve().parents,
            'MuJoCo가 선택한 환경의 site-packages 밖에서 로드됐습니다.')


def verify(name, work, log):
    env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8', PYTHONNOUSERSITE='1',
               PIP_DISABLE_PIP_VERSION_CHECK='1')
    for key in ('PYTHONPATH','PYTHONHOME','PIP_TARGET','PIP_PREFIX','PIP_USER','PIP_ROOT'):
        env.pop(key, None)
    def ask(question):
        require(input(question+' [y/N] ').strip().lower() in ('y','yes','네'), question+' 확인 보류')
        log('사용자 확인 · '+question)
    def step(i):
        log(f'\nSTEP {i:02d}  {TITLES[i-1]}')
        log(f'https://wikidocs.net/481257#env-conda-step-{i}')
    def run(exe, *args, folder=work, mode='text'):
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

    step(1)
    ask('VS Code와 Microsoft Python 확장이 설치되어 있나요?')
    step(2)
    log('작업 폴더 '+str(work))
    ask('VS Code에서 이 실습 폴더를 열고 PowerShell 또는 Anaconda Prompt로 실행했나요?')
    step(3)
    conda, base = find_conda()
    log('Conda '+str(conda))
    run(conda,'--version')
    run(conda,'env','list',mode='live')
    def lookup():
        return locate(run(conda,'env','list','--json',mode='json')['envs'],name,base)
    prefix = lookup()
    log('03 PASS · Conda 명령과 환경 목록 확인')
    step(4)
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
    log('> conda activate '+name+' (검증 프로그램 내부)')
    env = activated_env(base,name,prefix,env)
    py = prefix/'python.exe'
    ver = run(py,'--version')
    bits = run(py,'-c',PY_CHECK).splitlines()
    require(ver.startswith('Python 3.12.') and len(bits)>=2 and bits[-1]=='64'
            and Path(bits[-2]).resolve()==py.resolve(),
            'Python 3.12 64비트 환경이 아닙니다. --env duckbook312로 새 환경을 선택하세요.')
    require(not any((prefix/'conda-meta').glob('mujoco-[0-9]*.json')),
            'Conda로 설치된 MuJoCo가 있습니다. 중복 설치를 피하려면 새 환경을 선택하세요.')
    log('04 PASS · Python 3.12 64비트와 실행 경로 확인')
    print('Ctrl+Shift+P → Python: Select Interpreter →',py)
    ask('VS Code에서 위 Python을 선택했나요?')
    step(5)
    if existing:
        ask('기존 '+name+' 환경에서 pip를 업그레이드하고 MuJoCo 3.14.0을 설치해도 될까요?')
    run(py,'-m','pip','install','--upgrade','pip',mode='live')
    run(py,'-m','pip','install','mujoco==3.14.0',mode='live')
    folder, msg = save_check(work)
    log(msg)
    validate_output(run(py,'check_install.py',folder=folder),prefix)
    log('05 PASS · Python 및 MuJoCo 버전과 설치 경로 일치')
    step(6)
    print('별도 창이 열리면 빈 장면이어도 정상입니다. ×로 닫아 주세요.')
    run(py,'-m','mujoco.viewer',mode='live')
    ask('실제 MuJoCo 창이 열리고 정상적으로 닫혔나요?')
    log('06 PASS · 뷰어 정상 종료 및 사용자 확인')


def main():
    parser = argparse.ArgumentParser(description='01-04 Windows Miniconda 실습 검증')
    parser.add_argument('--env',default='duckbook',help='환경 이름 (기본 duckbook)')
    name=parser.parse_args().env
    if not re.fullmatch(r'duckbook[A-Za-z0-9_-]*',name):
        parser.error('duckbook 또는 duckbook312처럼 duckbook으로 시작하는 이름을 사용하세요.')
    if sys.platform!='win32':
        sys.exit('HOLD: Windows 11에서 실행하세요.')
    win=sys.getwindowsversion()
    if win.build<22000 or win.product_type!=1:
        sys.exit('HOLD: Windows 11 클라이언트가 필요합니다.')
    work=Path.cwd()
    path=work/datetime.now().strftime('duckbook_0104_result_%Y%m%d_%H%M%S_%f.txt')
    with path.open('x',encoding='utf-8-sig') as f:
        def log(s):
            print(s,flush=True)
            print(s.replace(str(Path.home()),'<HOME>'),file=f,flush=True)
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


if __name__=='__main__':
    sys.exit(main())
