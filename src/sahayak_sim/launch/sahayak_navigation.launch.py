import os

from launch import LaunchDescription
from launch.actions import (
    IncludeLaunchDescription,
    TimerAction,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution, Command

from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():

    package_share = FindPackageShare('sahayak_sim')

    # Existing Gazebo simulation launch
    simulation_launch = PathJoinSubstitution([
        package_share,
        'launch',
        'simulation.launch.py'
    ])

    # Robot Xacro
    xacro_file = PathJoinSubstitution([
        package_share,
        'urdf',
        'sahayak.urdf.xacro'
    ])

    # Saved map and Nav2 configuration
    map_file = os.path.expanduser(
        '~/sahayak/src/sahayak_sim/maps/sahayak_environment.yaml'
    )

    nav2_config = os.path.expanduser(
        '~/sahayak/src/sahayak_sim/config/nav2_params.yaml'
    )

    # Nav2 Bringup launch file
    nav2_launch = PathJoinSubstitution([
        FindPackageShare('nav2_bringup'),
        'launch',
        'bringup_launch.py'
    ])

    # Start Gazebo simulation
    simulation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(simulation_launch)
    )

    # Robot State Publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[
            {
                'robot_description': ParameterValue(
                    Command(['xacro ', xacro_file]),
                    value_type=str
                ),
                'use_sim_time': True
            }
        ]
    )

    # Gazebo to ROS topic bridge
    topic_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='sahayak_topic_bridge',
        output='screen',
        arguments=[
            '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan',
            '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
            '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'
        ]
    )

    # Gazebo TF bridge
    tf_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='sahayak_tf_bridge',
        output='screen',
        arguments=[
            '/model/sahayak/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V'
        ],
        remappings=[
            ('/model/sahayak/tf', '/tf')
        ]
    )

    # Gazebo Joint State Bridge
    joint_state_bridge = Node(
        package='sahayak_sim',
        executable='gazebo_joint_state_bridge',
        name='gazebo_joint_state_bridge',
        output='screen',
        parameters=[
            {'use_sim_time': True}
        ]
    )

    # RViz
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='sahayak_rviz',
        output='screen'
    )

    # Nav2: Map Server + AMCL + Navigation
    navigation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(nav2_launch),
        launch_arguments={
            'map': map_file,
            'params_file': nav2_config,
            'use_sim_time': 'true',
            'autostart': 'true',
            'slam': 'False'
        }.items()
    )

    # Start ROS nodes after Gazebo initializes
    start_ros_nodes = TimerAction(
        period=12.0,
        actions=[
            robot_state_publisher,
            topic_bridge,
            tf_bridge,
            joint_state_bridge,
            rviz
        ]
    )

    # Start Nav2 after the simulation and bridges
    start_navigation = TimerAction(
        period=18.0,
        actions=[
            navigation
        ]
    )

    return LaunchDescription([
        simulation,
        start_ros_nodes,
        start_navigation
    ])
