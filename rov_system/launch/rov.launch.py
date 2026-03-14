from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='joy', executable='joy_node', name='joy_node', output='screen'
        ),

        Node(
            package='rov_system', executable='bridge', name='bridge_node', output='screen'
        ),

        Node(
            package='rov_system', executable='vision', name='vision_node', output='screen'
        ),

        Node(
            package='rov_system', executable='qr', name='qr_node', output='screen'
        ),

        Node(
            package='rov_system', executable='dashboard', name='dashboard_node', output='screen'
        ),
    ])