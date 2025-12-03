from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='robot_control_system',
            executable='control',
            name='moveit_controller',
            output='screen',
        ),
        Node(
            package='robot_control_system',
            executable='gui',
            name='joint_control_gui',
            output='screen',
        ),
    ])
