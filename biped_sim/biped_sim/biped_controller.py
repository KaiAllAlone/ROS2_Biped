#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64MultiArray
import numpy as np
import csv
from datetime import datetime
import os


class BipedWalkingController(Node):
    def __init__(self):
        super().__init__('biped_walking_controller')
        self.stand_pose = np.array([
        0.0,   # left hip
        -0.35, # left knee
        0.18,  # left ankle
        0.0,   # right hip
        -0.35, # right knee
        0.18   # right ankle
       ])
     

        # Publisher: POSITION commands
        self.cmd_pub = self.create_publisher(
            Float64MultiArray,
            '/leg_position_controller/commands',
            10
        )

        # Joint state subscriber
        self.joint_state_sub = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10
        )

        # Joint order MUST match controllers.yaml
        self.joint_names = [
            'left_hip_joint',
            'left_knee_joint',
            'left_ankle_joint',
            'right_hip_joint',
            'right_knee_joint',
            'right_ankle_joint'
        ]

        self.joint_positions = np.zeros(6)
        self.joint_velocities = np.zeros(6)

        self.prev_velocities = np.zeros(6)
        self.prev_time = self.get_clock().now()

        # Walking parameters
        self.time = 0.0
        self.step_frequency = 0.5   # Hz
        self.step_amplitude = 0.5   # radians

        # Logging
        self.setup_logging()

        # Control loop at 100 Hz
        self.control_timer = self.create_timer(0.01, self.control_loop)

        # Log at 10 Hz
        self.log_timer = self.create_timer(0.1, self.log_data)

        self.get_logger().info('Biped position walking controller started')
        self.get_logger().info(f'Logging to: {self.log_filename}')

    def setup_logging(self):
        log_dir = 'biped_logs'
        os.makedirs(log_dir, exist_ok=True)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.log_filename = os.path.join(log_dir, f'biped_data_{timestamp}.csv')

        with open(self.log_filename, 'w', newline='') as f:
            writer = csv.writer(f)
            headers = ['time']
            for j in self.joint_names:
                headers.extend([f'{j}_pos', f'{j}_vel'])
            writer.writerow(headers)

    def joint_state_callback(self, msg):
        for i, name in enumerate(self.joint_names):
            if name in msg.name:
                idx = msg.name.index(name)
                self.joint_positions[i] = msg.position[idx]
                self.joint_velocities[i] = msg.velocity[idx]

    def generate_walking_trajectory(self, t):
        omega = 2 * np.pi * self.step_frequency

        left_hip = self.step_amplitude * np.sin(omega * t)
        right_hip = self.step_amplitude * np.sin(omega * t + np.pi)

        left_knee = -abs(0.8 * self.step_amplitude * np.sin(omega * t))
        right_knee = -abs(0.8 * self.step_amplitude * np.sin(omega * t + np.pi))

        left_ankle = 0.1 * np.sin(omega * t)
        right_ankle = 0.1 * np.sin(omega * t + np.pi)

        return np.array([
            left_hip, left_knee, left_ankle,
            right_hip, right_knee, right_ankle
        ])

    def control_loop(self):
        msg = Float64MultiArray()
        msg.data = self.stand_pose.tolist()
        self.effort_pub.publish(msg)


    def log_data(self):
        t = self.get_clock().now().nanoseconds / 1e9
        row = [t]

        for i in range(6):
            row.append(self.joint_positions[i])
            row.append(self.joint_velocities[i])

        with open(self.log_filename, 'a', newline='') as f:
            csv.writer(f).writerow(row)


def main(args=None):
    rclpy.init(args=args)
    node = BipedWalkingController()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

