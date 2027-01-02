"""04-02: 직접 토크(motor)와 위치 목표(position servo)는 ctrl의 단위부터 다릅니다."""
import numpy as np
from control_utils import (open_sim, reset_pose, motor_indices, GOAL_DEG,
                           read_angles, physics_steps, toe_distance)


def main():
    motor, mdata = open_sim("motor")
    servo, sdata = open_sim("position")
    reset_pose(motor, mdata)
    reset_pose(servo, sdata)
    motor_ids = motor_indices(motor)
    mdata.ctrl[motor_ids] = [0.0, -0.4]  # 토크 N*m, 목표 각도가 아님
    # position servo는 각도를 라디안으로 받는다. XML의 ctrlrange도 라디안 값이다.
    servo_ids = [servo.actuator("hip_servo").id, servo.actuator("knee_servo").id]
    command_rad = np.deg2rad(np.asarray(GOAL_DEG))
    sdata.ctrl[servo_ids] = command_rad
    physics_steps(motor, mdata, 500)  # 0.002초 x 500 = 1초
    physics_steps(servo, sdata, 500)
    motor_deg, motor_speed = read_angles(motor, mdata)
    servo_deg, servo_speed = read_angles(servo, sdata)
    print("motor.ctrl (N*m):", mdata.ctrl[motor_ids])
    print("motor 1초 뒤 각도 (deg):", np.round(motor_deg, 3))
    print("motor 1초 뒤 속도 (deg/s):", np.round(motor_speed, 2) + 0.0)
    print("servo.ctrl (rad):", np.round(sdata.ctrl[servo_ids], 5))
    print("servo 1초 뒤 각도 (deg):", np.round(servo_deg, 3))
    print("servo 1초 뒤 속도 (deg/s):", np.round(servo_speed, 2) + 0.0)
    print("goal (deg):", GOAL_DEG)
    print("servo actuator force (N*m):", np.round(sdata.actuator_force.copy(), 3))
    print(f"servo 발끝-3장 목표 거리 (cm): {toe_distance(sdata) * 100:.3f}")


if __name__ == "__main__":
    main()
