import launch
from launch import LaunchDescription
from launch_ros.substitutions import FindPackageShare
from launch_ros.actions import Node
import os
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
import xacro

def generate_launch_description():

	package_path = FindPackageShare('bot').find('bot')
	bot_urdf_path = os.path.join(package_path,'urdf/bot.urdf.xacro')
	rviz_config_path = PathJoinSubstitution([package_path,'config','config.rviz'])
	
	doc = xacro.process_file(bot_urdf_path)
	rds = doc.toxml()
	params = {'robot_description':rds, 'use_sim_time':True}

	robot_state_publisher_node = Node(
	package = 'robot_state_publisher',
	executable = 'robot_state_publisher',
	output='screen',
	parameters=[params]
	)
	
	joint_state_publisher_node = Node(
	package = 'joint_state_publisher',
	executable = 'joint_state_publisher',
	name = 'joint_state_publisher',
	parameters=[params],
	condition=launch.conditions.UnlessCondition(LaunchConfiguration('gui'))
	)
	
	joint_state_publisher_gui_node = Node(
	package = 'joint_state_publisher_gui',
	executable = 'joint_state_publisher_gui',
	name = 'joint_state_publisher_gui',
	condition=launch.conditions.IfCondition(LaunchConfiguration('gui'))
	)
	
	rviz_node = Node(
	package='rviz2',
	executable='rviz2',
	name='rviz_bot',
	output='screen',
	arguments=['-d',rviz_config_path]
	)

	gazebo_pkg = FindPackageShare('gazebo_ros').find('gazebo_ros')
	gazebo_launch = os.path.join(gazebo_pkg, 'launch', 'gazebo.launch.py')

	gazebo = IncludeLaunchDescription(
    	PythonLaunchDescriptionSource(gazebo_launch),
	)

	spawn_entity = Node(
    package='gazebo_ros',
    executable='spawn_entity.py',
    arguments=[
        '-topic', 'robot_description',
        '-entity', 'chhotu',
        '-x', '0',
        '-y', '0',
        '-z', '1'
    ],
    output='screen'
	)
	
	delayed_spawn = TimerAction(
    	period=3.0,
    	actions=[spawn_entity]
	)	

	
	ld = LaunchDescription()
	ld.add_action(DeclareLaunchArgument(name='gui', default_value='True'))
	ld.add_action(robot_state_publisher_node)
	ld.add_action(rviz_node)
	ld.add_action(gazebo)
	
	ld.add_action(delayed_spawn)
	

	return ld
