from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():

    # Path to your slam params file (you should create config/slam_toolbox_params.yaml)
    slam_params = PathJoinSubstitution([
        FindPackageShare('bot'),
        'config',
        'slam_toolbox_params.yaml'
    ])

    return LaunchDescription([
        Node(
            package='slam_toolbox',
            executable='sync_slam_toolbox_node',
            name='slam_toolbox',
            output='screen',
            parameters=[slam_params, {'use_sim_time': True}],
            remappings=[
                ('scan', '/gazebo_ros_laser_controller/out' )
            ]
        )
    ])

