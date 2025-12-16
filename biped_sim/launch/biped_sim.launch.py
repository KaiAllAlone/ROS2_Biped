#!/usr/bin/env python3

import os

from launch import LaunchDescription
from launch.actions import ExecuteProcess, TimerAction
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():

    pkg_dir = get_package_share_directory('biped_sim')

    urdf_file = os.path.join(pkg_dir, 'urdf', 'biped.urdf')
    controller_file = os.path.join(pkg_dir, 'config', 'controllers.yaml')

    # Read URDF
    with open(urdf_file, 'r') as f:
        robot_description = f.read()

    # Robot State Publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[
            {'robot_description': robot_description},
            {'use_sim_time': True}
        ],
        output='screen'
    )
    
    
    # Start Gazebo (ONLY factory plugin)
    gazebo = ExecuteProcess(
        cmd=[
            'gazebo',
            '--verbose',
            '-s', 'libgazebo_ros_factory.so'
        ],
        output='screen'
    )

    # Spawn robot from robot_description
    spawn_robot = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
        '-topic', 'robot_description',
        '-entity', 'biped_robot',
        '-x', '0.0',
        '-y', '0.0',
        '-z', '1.5'
        ],
        output='screen'
    )

    # Load joint state broadcaster
    load_joint_state_broadcaster = ExecuteProcess(
        cmd=[
            'ros2', 'control', 'load_controller',
            '--set-state', 'active',
            'joint_state_broadcaster'
        ],
        output='screen'
    )

    # Load position controller
    load_leg_position_controller = ExecuteProcess(
        cmd=[
            'ros2', 'control', 'load_controller',
            '--set-state', 'active',
            'leg_position_controller'
        ],
        output='screen'
    )

    # Your walking controller node
    walking_controller = Node(
        package='biped_sim',
        executable='biped_controller',
        parameters=[{'use_sim_time': True}],
        output='screen'
    )

    return LaunchDescription([
        gazebo,
        robot_state_publisher,

        TimerAction(period=3.0, actions=[spawn_robot]),
        TimerAction(period=6.0, actions=[load_joint_state_broadcaster]),
        TimerAction(period=8.0, actions=[load_leg_position_controller]),
        TimerAction(period=10.0, actions=[walking_controller]),
    ])

