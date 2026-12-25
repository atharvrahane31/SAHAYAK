import os

from launch import LaunchDescription
from launch.actions import (
    ExecuteProcess,
    RegisterEventHandler,
    TimerAction,
    SetEnvironmentVariable,
)
from launch.event_handlers import OnProcessExit
from launch_ros.actions import Node
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():

    package_share = FindPackageShare('sahayak_sim')

    world_file = PathJoinSubstitution([
        package_share,
        'worlds',
        'sahayak_custom_world.sdf'
    ])

    xacro_file = PathJoinSubstitution([
        package_share,
        'urdf',
        'sahayak.urdf.xacro'
    ])

    # Gazebo resource paths
    resource_path = os.pathsep.join([
    os.path.expanduser(
        '~/sahayak/install/sahayak_sim/share'
    ),
    os.path.expanduser(
        '~/sahayak/install/sahayak_sim/share/sahayak_sim/models'
    ),
    os.path.expanduser(
        '~/sahayak/src'
    ),
    os.environ.get('GZ_SIM_RESOURCE_PATH', '')
])
    plugin_path = '/usr/lib/x86_64-linux-gnu/gz-sim-8/plugins'

    set_resource_path = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=resource_path
    )

    set_plugin_path = SetEnvironmentVariable(
        name='GZ_SIM_SYSTEM_PLUGIN_PATH',
        value=plugin_path
    )

    # Start Gazebo Harmonic
    gazebo = ExecuteProcess(
        cmd=[
            'gz', 'sim', '-r', '-v', '4',
            world_file
        ],
        output='screen'
    )

    # Generate the latest robot URDF from Xacro
    generate_urdf = ExecuteProcess(
        cmd=[
            'xacro',
            xacro_file,
            '-o',
            '/tmp/sahayak.urdf'
        ],
        output='screen'
    )

    # Spawn Sahayak after Gazebo has started
    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-world', 'sahayak_custom_world',
            '-name', 'sahayak',
            '-file', '/tmp/sahayak.urdf',
            '-x', '0',
            '-y', '0',
            '-z', '0.15'
        ],
        output='screen'
    )

    spawn_after_xacro = RegisterEventHandler(
        OnProcessExit(
            target_action=generate_urdf,
            on_exit=[
                TimerAction(
                    period=8.0,
                    actions=[spawn_robot]
                )
            ]
        )
    )

    return LaunchDescription([
        set_resource_path,
        set_plugin_path,
        gazebo,
        generate_urdf,
        spawn_after_xacro
    ])
