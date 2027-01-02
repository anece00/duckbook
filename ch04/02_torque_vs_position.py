"""
예제 04-02
토크를 직접 주는 모터와 목표 각도를 받는 위치 서보를 비교합니다.
"""

## ------------------------------------------------------------
## 모듈 로딩
## ------------------------------------------------------------
import numpy as np
from control_utils import (open_sim, reset_pose, motor_indices, GOAL_DEG,
                           read_angles, physics_steps, toe_distance)


## ------------------------------------------------------------
## 함수기능 : 무릎에 일정한 토크를 주고 1초간 계산합니다.
## 함수이름 : run_motor
## 매개변수 : 없음
## 반환결과 : 모터 모델과 1초 뒤 상태
## ------------------------------------------------------------
def run_motor():
    ## 토크를 입력받는 모델을 불러옵니다.
    motor, mdata = open_sim("motor")

    ## 위치 서보와 같은 자세에서 시작합니다.
    reset_pose(motor, mdata)

    ## 무릎에만 회전력을 줍니다. 음수는 토크의 방향을 뜻합니다.
    motor_ids = motor_indices(motor)
    mdata.ctrl[motor_ids] = [0.0, -0.4]  # 토크 N*m, 목표 각도가 아님

    ## 같은 입력을 500단계 동안 유지합니다.
    physics_steps(motor, mdata, 500)  # 0.002초 x 500 = 1초

    return motor, mdata


## ------------------------------------------------------------
## 함수기능 : 03장에서 찾은 목표 각도로 위치 서보를 움직입니다.
## 함수이름 : run_servo
## 매개변수 : 없음
## 반환결과 : 위치 서보 모델과 1초 뒤 상태
## ------------------------------------------------------------
def run_servo():
    ## 두 관절의 목표 위치를 지정할 수 있는 모델입니다.
    servo, sdata = open_sim("position")

    ## 모터 실험과 같은 자세로 맞춥니다.
    reset_pose(servo, sdata)

    ## 각도 단위를 도에서 라디안으로 바꿔 두 서보에 전달합니다.
    servo_ids = [servo.actuator("hip_servo").id, servo.actuator("knee_servo").id]
    command_rad = np.deg2rad(np.asarray(GOAL_DEG))
    sdata.ctrl[servo_ids] = command_rad

    ## 모터 실험과 같은 1초 동안 계산합니다.
    physics_steps(servo, sdata, 500)

    return servo, sdata


## ------------------------------------------------------------
## 함수기능 : 두 관절의 각도와 속도, 발끝 오차를 비교합니다.
## 함수이름 : show_results
## 매개변수 : motor, servo(두 모델), mdata, sdata(각 모델의 상태)
## 반환결과 : 없음
## ------------------------------------------------------------
def show_results(motor, mdata, servo, sdata):
    ## 같은 관절 순서로 입력값을 읽습니다.
    motor_ids = motor_indices(motor)
    servo_ids = [servo.actuator("hip_servo").id, servo.actuator("knee_servo").id]

    ## 토크를 계속 주면 1초 뒤에도 관절이 움직이는지 속도로 확인합니다.
    motor_deg, motor_speed = read_angles(motor, mdata)
    servo_deg, servo_speed = read_angles(servo, sdata)
    print("motor.ctrl (N*m):", mdata.ctrl[motor_ids])
    print("motor 1초 뒤 각도 (deg):", np.round(motor_deg, 3))
    print("motor 1초 뒤 속도 (deg/s):", np.round(motor_speed, 2) + 0.0)

    ## 서보가 목표 근처에서 멈추는지 확인합니다.
    print("servo.ctrl (rad):", np.round(sdata.ctrl[servo_ids], 5))
    print("servo 1초 뒤 각도 (deg):", np.round(servo_deg, 3))
    print("servo 1초 뒤 속도 (deg/s):", np.round(servo_speed, 2) + 0.0)

    ## 목표 각도와 실제 토크를 확인하고 발끝 거리를 cm로 바꿉니다.
    print("goal (deg):", GOAL_DEG)
    print("servo actuator force (N*m):", np.round(sdata.actuator_force.copy(), 3))
    print(f"servo 발끝-3장 목표 거리 (cm): {toe_distance(sdata) * 100:.3f}")


## ------------------------------------------------------------
## 함수기능 : 두 제어 방식의 1초 뒤 결과를 비교합니다.
## 함수이름 : main
## 매개변수 : 없음
## 반환결과 : 없음
## ------------------------------------------------------------
def main():
    ## 같은 출발 자세에서 각각 다른 명령을 줍니다.
    motor, mdata = run_motor()
    servo, sdata = run_servo()

    ## 입력 단위와 관절의 움직임을 나란히 확인합니다.
    show_results(motor, mdata, servo, sdata)


## ------------------------------------------------------------
## 프로그램 실행
## ------------------------------------------------------------
if __name__ == "__main__":
    main()
