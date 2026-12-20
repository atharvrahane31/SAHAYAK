# Sahayak Simulation Package

This README documents the current Sahayak mobile-base simulation setup
and the steps required for another team member to reproduce it.

> **Current milestone:** The Sahayak robot model has been spawned in
> Gazebo Harmonic and driven using keyboard teleoperation through ROS 2.
>
> **Scope:** This document covers the simulation environment, package
> structure, model generation, spawning, ROS--Gazebo communication, and
> keyboard control. Mesh/model descriptions are intentionally brief.
> Autonomous navigation, SLAM, Nav2, physical hardware control, and
> sensor validation are not yet documented as completed features.

------------------------------------------------------------------------

## 1. Project overview

Sahayak is a semi-humanoid assistance robot. This package currently
contains the ROS 2 simulation resources for its mobile base and body
model.

The current simulation milestone demonstrates:

-   Loading the Sahayak robot description from Xacro.
-   Converting the Xacro description into URDF.
-   Spawning the robot in Gazebo Harmonic.
-   Using a Gazebo differential-drive system to control the two drive
    wheels.
-   Sending velocity commands from ROS 2 to Gazebo through
    `ros_gz_bridge`.
-   Driving the simulated robot with keyboard teleoperation.

The current keyboard-control test is a simulation test. It does **not**
mean that physical motors, encoders, hardware odometry, SLAM, or
autonomous navigation have been commissioned.

------------------------------------------------------------------------

## 2. Verified software environment

The following versions were verified on the development machine used for
the current working simulation:

  ------------------------------------------------------------------------
  Component                           Version / package
  ----------------------------------- ------------------------------------
  Operating system                    Ubuntu 22.04 LTS (Jammy)

  ROS 2 distribution                  Humble

  Gazebo Sim                          Harmonic, 8.15.0

  ROS--Gazebo integration             `ros-humble-ros-gzharmonic`

  ROS--Gazebo integration package     `0.244.12-3jammy`
  version                             

  Simulation package                  `ros_gz_sim`

  ROS--Gazebo bridge package          `ros_gz_bridge`, supplied by the
                                      Harmonic integration

  Keyboard teleoperation              `ros-humble-teleop-twist-keyboard`
  ------------------------------------------------------------------------

### Important compatibility note

Use the **Harmonic-specific ROS integration** with Gazebo Sim 8. The
standard `ros-humble-ros-gz*` packages previously installed on the
development machine were linked to the older Fortress-era integration
and caused the ROS `create` utility to wait repeatedly for world names
when communicating with Harmonic.

The working machine has the following Harmonic packages installed:

``` text
ros-humble-ros-gzharmonic
ros-humble-ros-gzharmonic-bridge
ros-humble-ros-gzharmonic-image
ros-humble-ros-gzharmonic-interfaces
ros-humble-ros-gzharmonic-sim
ros-humble-ros-gzharmonic-sim-demos
```

Check the installed packages and Gazebo version:

``` bash
dpkg -l | grep -E 'ros-humble-ros-gz|ros-humble-ros-gzharmonic'
gz sim --versions
```

Expected Gazebo version:

``` text
8.15.0
```

Check that the ROS package is available:

``` bash
source /opt/ros/humble/setup.bash
ros2 pkg executables ros_gz_sim
```

The `ros_gz_sim create` executable should be listed.

> Do not install or switch between Fortress and Harmonic ROS integration
> packages casually. If setting up another computer, install the
> Harmonic-compatible integration and verify the package state before
> proceeding.

------------------------------------------------------------------------

## 3. Package location and structure

The package is located inside the ROS 2 workspace:

``` text
~/sahayak/
└── src/
    └── sahayak_sim/
        ├── config/
        ├── launch/
        ├── meshes/
        │   ├── ros/
        │   └── source/
        ├── models/
        │   └── sahayak/
        │       └── meshes/
        ├── resource/
        │   └── sahayak_sim
        ├── rviz/
        ├── sahayak_sim/
        │   └── __init__.py
        ├── test/
        ├── urdf/
        │   ├── robot.urdf.xacro
        │   └── sahayak.urdf.xacro
        ├── worlds/
        │   └── sahayak_world.sdf
        ├── export_meshes.py
        ├── package.xml
        ├── setup.cfg
        └── setup.py
```

Some directories may be empty or may receive additional files as
simulation development continues.

### Brief model/mesh description

-   `meshes/source/`: source 3D model asset.
-   `meshes/ros/`: mesh files used by the ROS robot description.
-   `models/sahayak/meshes/`: Gazebo model mesh resources.
-   `urdf/`: robot description files.
-   `worlds/`: custom Gazebo world files.

The detailed geometry and mechanical design are maintained in the model
and Xacro files, not duplicated in this README.

------------------------------------------------------------------------

## 4. Workspace setup

The workspace root is:

``` bash
~/sahayak
```

Open a terminal and source ROS 2 Humble:

``` bash
source /opt/ros/humble/setup.bash
```

Move to the workspace:

``` bash
cd ~/sahayak
```

Build the simulation package:

``` bash
colcon build --packages-select sahayak_sim --symlink-install
```

After a successful build, source the workspace overlay:

``` bash
source ~/sahayak/install/setup.bash
```

For a new terminal, source both environments again:

``` bash
source /opt/ros/humble/setup.bash
source ~/sahayak/install/setup.bash
```

### Why `--symlink-install` is used

The package is developed using `ament_python`. The `--symlink-install`
option makes development changes to installed package resources easier
to test without copying every resource into the install tree on each
build. Rebuild when package metadata, setup configuration, or other
build-relevant files change.

------------------------------------------------------------------------

## 5. Gazebo resource and plugin paths

Before launching Gazebo, configure the resource and system-plugin paths
in the same terminal.

``` bash
export GZ_SIM_RESOURCE_PATH=$HOME/sahayak/install/sahayak_sim/share:$GZ_SIM_RESOURCE_PATH

export GZ_SIM_SYSTEM_PLUGIN_PATH=/usr/lib/x86_64-linux-gnu/gz-sim-8/plugins
```

### `GZ_SIM_RESOURCE_PATH`

This allows Gazebo to find installed package resources, including model
meshes.

### `GZ_SIM_SYSTEM_PLUGIN_PATH`

This points Gazebo Harmonic to its system plugin directory, where
systems such as the differential-drive plugin are installed.

These `export` commands affect the current terminal session. Run them
again in a new terminal if that terminal needs to launch Gazebo or
resolve Gazebo resources.

------------------------------------------------------------------------

## 6. Generate the URDF from Xacro

The main robot description used for this workflow is:

``` text
src/sahayak_sim/urdf/sahayak.urdf.xacro
```

Generate a URDF file:

``` bash
cd ~/sahayak

xacro src/sahayak_sim/urdf/sahayak.urdf.xacro -o /tmp/sahayak.urdf
```

Check that the output exists:

``` bash
ls -lh /tmp/sahayak.urdf
```

The generated file is placed in `/tmp`, so it is a temporary generated
artifact and is not the source robot description. If the Xacro file
changes, regenerate the URDF before spawning the robot.

------------------------------------------------------------------------

## 7. Launch Gazebo Harmonic

Start a Gazebo session using the ROS 2 launch file.

In **Terminal 1**:

``` bash
source /opt/ros/humble/setup.bash
source ~/sahayak/install/setup.bash

export GZ_SIM_RESOURCE_PATH=$HOME/sahayak/install/sahayak_sim/share:$GZ_SIM_RESOURCE_PATH
export GZ_SIM_SYSTEM_PLUGIN_PATH=/usr/lib/x86_64-linux-gnu/gz-sim-8/plugins

ros2 launch ros_gz_sim gz_sim.launch.py gz_version:=8 gz_args:="-r empty.sdf"
```

This command:

-   Launches Gazebo through the ROS 2 `ros_gz_sim` package.
-   Selects Gazebo major version 8 (Harmonic).
-   Loads the built-in `empty.sdf` world.
-   Uses `-r` to start simulation running immediately.

Keep Terminal 1 open while using the simulation.

> The current verified keyboard-driving workflow uses `empty.sdf`. The
> package also contains `worlds/sahayak_world.sdf`, but this README does
> not claim that the custom world is part of the verified launch
> workflow.

------------------------------------------------------------------------

## 8. Spawn Sahayak into Gazebo

In **Terminal 2**, source the ROS and workspace environments, generate
the URDF, and spawn the robot:

``` bash
source /opt/ros/humble/setup.bash
source ~/sahayak/install/setup.bash

cd ~/sahayak

xacro src/sahayak_sim/urdf/sahayak.urdf.xacro -o /tmp/sahayak.urdf

ros2 run ros_gz_sim create -world empty -name sahayak -file /tmp/sahayak.urdf -x 0 -y 0 -z 0.1
```

The create command specifies:

  Argument                    Purpose
  --------------------------- -----------------------------
  `-world empty`              Target world name
  `-name sahayak`             Entity name in Gazebo
  `-file /tmp/sahayak.urdf`   Generated robot description
  `-x 0 -y 0`                 Initial horizontal position
  `-z 0.1`                    Initial spawn height

The robot should appear in the Gazebo window. Keep Gazebo running.

If the robot does not appear, check the terminal output first. Confirm
that Gazebo is running, that the world is named `empty`, and that
`/tmp/sahayak.urdf` exists.

------------------------------------------------------------------------

## 9. Differential-drive configuration

The converted robot description contains a Gazebo differential-drive
system. Its configured parameters are:

  Parameter                         Configured value
  ---------------------------- ---------------------
  Left wheel joint                `left_wheel_joint`
  Right wheel joint              `right_wheel_joint`
  Wheel separation                         `0.400 m`
  Wheel radius                             `0.050 m`
  Velocity command topic                  `/cmd_vel`
  Odometry topic                             `/odom`
  Odometry frame                              `odom`
  Child frame                            `base_link`
  Odometry publish frequency                 `50 Hz`
  Maximum linear velocity                  `0.5 m/s`
  Maximum angular velocity               `1.5 rad/s`

The plugin is responsible for converting linear and angular velocity
commands into the corresponding left- and right-wheel motion in the
simulation.

These are the parameters currently present in the robot description;
verify them in the Xacro/SDF if they are changed later.

------------------------------------------------------------------------

## 10. Bridge ROS 2 velocity commands to Gazebo

Gazebo Transport and ROS 2 use different communication systems.
`ros_gz_bridge` connects the velocity command topic between them.

In **Terminal 3**:

``` bash
source /opt/ros/humble/setup.bash

ros2 run ros_gz_bridge parameter_bridge /cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist
```

This configures a ROS-to-Gazebo bridge:

``` text
ROS 2 /cmd_vel
geometry_msgs/msg/Twist
        |
        | ROS -> Gazebo
        v
Gazebo /cmd_vel
gz.msgs.Twist
        |
        v
Differential-drive system
```

Keep this bridge process running while driving the robot.

The `]` in the bridge type expression indicates the ROS-to-Gazebo
direction.

------------------------------------------------------------------------

## 11. Keyboard teleoperation

Install the keyboard teleoperation package if it is not already
installed:

``` bash
sudo apt update
sudo apt install ros-humble-teleop-twist-keyboard
```

In **Terminal 4**:

``` bash
source /opt/ros/humble/setup.bash

ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

The node publishes `geometry_msgs/msg/Twist` messages to `/cmd_vel`. The
bridge forwards those commands to Gazebo, and the differential-drive
system moves the robot.

Use the key instructions displayed by the teleoperation node. Keep the
terminal focused while pressing the movement keys.

------------------------------------------------------------------------

## 12. Terminal arrangement for the working simulation

Run the following processes in separate terminals:

  Terminal     Process
  ------------ -------------------------------------
  Terminal 1   Gazebo Harmonic launch
  Terminal 2   Xacro generation and robot spawning
  Terminal 3   ROS--Gazebo `/cmd_vel` bridge
  Terminal 4   Keyboard teleoperation

All four processes must remain running for keyboard driving to work.

### Quick-start command summary

**Terminal 1 --- Gazebo:**

``` bash
source /opt/ros/humble/setup.bash
source ~/sahayak/install/setup.bash
export GZ_SIM_RESOURCE_PATH=$HOME/sahayak/install/sahayak_sim/share:$GZ_SIM_RESOURCE_PATH
export GZ_SIM_SYSTEM_PLUGIN_PATH=/usr/lib/x86_64-linux-gnu/gz-sim-8/plugins
ros2 launch ros_gz_sim gz_sim.launch.py gz_version:=8 gz_args:="-r empty.sdf"
```

**Terminal 2 --- Generate and spawn:**

``` bash
source /opt/ros/humble/setup.bash
source ~/sahayak/install/setup.bash
cd ~/sahayak
xacro src/sahayak_sim/urdf/sahayak.urdf.xacro -o /tmp/sahayak.urdf
ros2 run ros_gz_sim create -world empty -name sahayak -file /tmp/sahayak.urdf -x 0 -y 0 -z 0.1
```

**Terminal 3 --- Bridge:**

``` bash
source /opt/ros/humble/setup.bash
ros2 run ros_gz_bridge parameter_bridge /cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist
```

**Terminal 4 --- Keyboard:**

``` bash
source /opt/ros/humble/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

------------------------------------------------------------------------

## 13. Useful verification and troubleshooting commands

### Check ROS package availability

``` bash
source /opt/ros/humble/setup.bash
ros2 pkg executables ros_gz_sim
```

### Check Gazebo version

``` bash
gz sim --versions
```

### Check Gazebo topics

``` bash
gz topic -l
```

### Check Gazebo world services

``` bash
gz service -l | grep /world/empty
```

### Check ROS topics

``` bash
ros2 topic list
```

### Check velocity topic information

``` bash
ros2 topic info /cmd_vel
```

### Check whether ROS is receiving odometry

``` bash
ros2 topic echo /odom
```

Note: the differential-drive plugin is configured to publish `/odom` in
Gazebo. The current verified bridge command only bridges `/cmd_vel`;
Gazebo odometry will not automatically become a ROS 2 topic unless an
odometry bridge is also started.

### Common issues

**1. The robot does not spawn and the terminal repeatedly says it is
requesting world names.**

-   Confirm Gazebo Harmonic is running.
-   Confirm the Harmonic-specific ROS integration is installed.
-   Check that the Gazebo world name is `empty`.
-   Check that the create command uses `-world empty`.
-   Avoid mixing the older Fortress ROS integration with Gazebo
    Harmonic.

**2. Gazebo cannot find meshes.**

-   Source the workspace.
-   Set `GZ_SIM_RESOURCE_PATH` in the Gazebo launch terminal.
-   Confirm that the package has been built and that the installed share
    directory exists.

**3. Sahayak spawns but does not move.**

Check the following:

-   The differential-drive system is loaded.
-   The bridge process is running.
-   Keyboard teleoperation is publishing on `/cmd_vel`.
-   The topic names and message types match.
-   The left and right wheel joint names in the plugin match the robot
    description.

**4. A new terminal cannot find ROS packages.**

Run:

``` bash
source /opt/ros/humble/setup.bash
source ~/sahayak/install/setup.bash
```

------------------------------------------------------------------------

## 14. Current development status

### Completed and demonstrated

-   Sahayak simulation package created inside the workspace `src`
    directory.
-   Robot Xacro converted to URDF.
-   Robot spawned in Gazebo Harmonic.
-   ROS 2 Humble and Gazebo Harmonic integration configured.
-   Differential-drive system used for simulated wheel control.
-   ROS-to-Gazebo velocity bridge started.
-   Keyboard teleoperation successfully used to drive the simulated
    mobile base.

### Not yet established by this milestone

The following should be treated as future work unless separately
implemented and tested:

-   Physical motor and encoder integration.
-   Hardware odometry validation.
-   LiDAR-based mapping.
-   SLAM Toolbox configuration and mapping tests.
-   Nav2 autonomous navigation.
-   Autonomous obstacle avoidance.
-   Full sensor and TF integration.
-   Custom indoor environment validation.
-   Integration of the complete robot hardware.

------------------------------------------------------------------------

## 15. Notes for team members

1.  Use Ubuntu 22.04, ROS 2 Humble, and Gazebo Harmonic for the
    currently verified setup.
2.  Use the Harmonic-specific ROS integration packages.
3.  Build from the workspace root (`~/sahayak`), not from inside the
    package directory.
4.  Source ROS 2 and the workspace in every new terminal.
5.  Set the Gazebo resource path before launching Gazebo.
6.  Generate the URDF from the Xacro source before spawning the robot.
7.  Start Gazebo first, then spawn the robot, then start the bridge and
    keyboard teleoperation.
8.  Do not edit wheel geometry or plugin parameters without checking the
    existing robot description and testing the result.
9.  The generated URDF in `/tmp` is temporary; the Xacro files in this
    package are the source of truth.
10. Do not commit access tokens, passwords, or other credentials to the
    repository.

This README describes the working simulation workflow established for
the current Sahayak mobile-base milestone. Update it as the simulation
architecture, package dependencies, launch files, or tested features
evolve.
