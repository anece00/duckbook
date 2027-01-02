# 자동 설치 구성

상위 폴더의 01, 02, 03 파일로 실행합니다. [독자용 안내](../README.md)

- start.cmd · 호환되는 Python 또는 Conda를 찾고 필요하면 해시를 확인한 uv로 CPython 3.12를 준비합니다.
- install.py · 기존 환경은 검사만 하고 새 환경에만 설치합니다.
- windows.lock · Windows x64와 CPython 3.12용 패키지 20개의 버전과 SHA-256입니다.
- verify.py · 물리 계산과 PNG, GIF 생성을 검사합니다. 실제 3D 화면은 별도로 확인합니다.
