"""01-04절: 어떤 파이썬에서 MuJoCo를 불러오는지 확인한다."""
import sys
import mujoco
print("Python:", sys.version.split()[0])
print("실행 파일:", sys.executable)
print("MuJoCo:", mujoco.__version__)
print("MuJoCo 위치:", mujoco.__file__)
