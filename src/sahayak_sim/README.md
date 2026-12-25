# Sahayak Simulation, SLAM and Nav2 Navigation

This package contains the ROS 2 simulation resources for the Sahayak mobile-base robot, including its Gazebo Harmonic model, custom indoor environment, LiDAR-based SLAM configuration, saved occupancy map, and Nav2 navigation configuration.

These instructions are intended for team members setting up the project on another machine.

## 1. Verified software environment

| Component | Version |
|---|---|
| OS | Ubuntu 22.04 LTS |
| ROS 2 | Humble |
| Gazebo Sim | Harmonic (Gazebo Sim 8; tested with 8.15.0) |
| ROS-Gazebo integration | Harmonic-compatible `ros_gzharmonic` packages |
| SLAM | `slam_toolbox` |
| Navigation | Nav2 |
| Build system | `colcon`, `ament_python` |

> Use the Harmonic-specific ROS-Gazebo integration with Gazebo Sim 8. Avoid mixing Fortress-era ROS-Gazebo packages with the Harmonic installation.

## 2. Package structure

The package is located at `~/sahayak/src/sahayak_sim`.

```text
sahayak/
└── src/
    └── sahayak_sim/
        ├── config/
        │   ├── nav2_params.yaml
        │   ├── sahayak_slam.yaml
        │   └── sahayak_locations.json
        ├── launch/
        │   ├── simulation.launch.py
        │   ├── sahayak_slam.launch.py
        │   └── sahayak_navigation.launch.py
        ├── maps/
        │   ├── sahayak_environment.pgm
        │   └── sahayak_environment.yaml
        ├── meshes/
        ├── models/
        │   └── custom_environment/
        ├── rviz/
        ├── sahayak_sim/
        │   └── gazebo_joint_state_bridge.py
        ├── urdf/
        │   ├── robot.urdf.xacro
        │   └── sahayak.urdf.xacro
        ├── worlds/
        │   └── sahayak_custom_world.sdf
        ├── save_location.py
        ├── package.xml
        ├── setup.cfg
        └── setup.py
```

Additional resources may be present as development continues. Launch and configuration files are the source of truth for the implemented workflows.

## 3. Build the workspace

```bash
source /opt/ros/humble/setup.bash
cd ~/sahayak
colcon build --packages-select sahayak_sim --symlink-install
source ~/sahayak/install/setup.bash
```

Run these source commands in **every new terminal** used for ROS 2:

```bash
source /opt/ros/humble/setup.bash
source ~/sahayak/install/setup.bash
```

Rebuild if package metadata or build configuration changes.

## 4. Gazebo resource and plugin paths

The launch files configure Gazebo paths for their processes. For manual Gazebo commands, or if Gazebo cannot locate resources, set:

```bash
export GZ_SIM_RESOURCE_PATH="$HOME/sahayak/install/sahayak_sim/share:$HOME/sahayak/install/sahayak_sim/share/sahayak_sim/models:$HOME/sahayak/src:$GZ_SIM_RESOURCE_PATH"
export GZ_SIM_SYSTEM_PLUGIN_PATH="/usr/lib/x86_64-linux-gnu/gz-sim-8/plugins:$GZ_SIM_SYSTEM_PLUGIN_PATH"
```

## 5. Launch the simulation

In **Terminal 1**:

```bash
source /opt/ros/humble/setup.bash
source ~/sahayak/install/setup.bash
ros2 launch sahayak_sim simulation.launch.py
```

This launch starts Gazebo with the Sahayak custom world, generates the robot description from Xacro, and spawns Sahayak. Wait for the robot to appear before starting another workflow.

## 6. Run SLAM and create a map

The SLAM launch starts the simulation, ROS-Gazebo bridges, robot state/joint-state publishing, RViz, and SLAM Toolbox using `config/sahayak_slam.yaml`.

In **Terminal 1**:

```bash
source /opt/ros/humble/setup.bash
source ~/sahayak/install/setup.bash
ros2 launch sahayak_sim sahayak_slam.launch.py
```

Wait for Gazebo, RViz, and SLAM Toolbox to start.

### Drive while mapping

In **Terminal 2**, run keyboard teleoperation:

```bash
source /opt/ros/humble/setup.bash
source ~/sahayak/install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

If it is not installed:

```bash
sudo apt update
sudo apt install ros-humble-teleop-twist-keyboard
```

Use the movement keys displayed in the teleoperation terminal. Drive slowly and cover the environment with overlapping LiDAR observations. Avoid abrupt turns and excessive speed.

### Save the map

When mapping is complete, open another terminal:

```bash
source /opt/ros/humble/setup.bash
source ~/sahayak/install/setup.bash
cd ~/sahayak/src/sahayak_sim/maps
ros2 run nav2_map_server map_saver_cli -f sahayak_environment
```

This creates or updates:

- `sahayak_environment.pgm` — occupancy-grid image.
- `sahayak_environment.yaml` — map metadata, including resolution and origin.

The repository already contains a saved map with these filenames. Saving with the same name overwrites the existing files. Check the result in RViz before committing an updated map.

## 7. Run Nav2 autonomous navigation

Nav2 uses the saved map and starts map localization (AMCL) and the navigation stack. This is separate from the SLAM mapping workflow.

**Stop the SLAM launch and teleoperation process before starting Nav2.** Do not run SLAM Toolbox and AMCL localization together: both may try to publish the `map -> odom` transform.

In **Terminal 1**:

```bash
source /opt/ros/humble/setup.bash
source ~/sahayak/install/setup.bash
ros2 launch sahayak_sim sahayak_navigation.launch.py
```

Wait for Gazebo, RViz, AMCL, and Nav2 to finish starting.

### Set the initial pose

Set the initial robot pose after every fresh Nav2 launch:

1. In RViz, ensure the **Fixed Frame** is `map`.
2. Select **2D Pose Estimate** from the toolbar.
3. Click the robot's approximate position on the map and drag in the direction the robot is facing.
4. Wait for AMCL to converge and for the robot pose/scan to align with the map.

If the robot is misplaced, repeat the initial-pose estimate. Confirm that the saved map matches the current Gazebo world.

### Send a navigation goal

1. Select **Nav2 Goal** in RViz.
2. Click the destination on the map.
3. Drag to set the desired final orientation.
4. Nav2 should plan a path and command the simulated robot toward the goal.

The configured global and local costmaps use LiDAR observations for obstacle marking and clearing. Navigation depends on localization, map quality, sensor data, transforms, and costmap configuration.

## 8. Named location data

The package includes `save_location.py` and `config/sahayak_locations.json`. The JSON file stores named destination coordinates and orientation values; it is separate from the occupancy map.

The current location-saver workflow expects a localized pose from `/amcl_pose`. Run Nav2, set the initial pose, and wait for AMCL to converge before using it.

## 9. Important topics and frames

| Interface | Purpose |
|---|---|
| `/cmd_vel` | Velocity commands for the simulated differential drive |
| `/odom` | Simulated wheel odometry |
| `/scan` | LiDAR laser scan |
| `/clock` | Gazebo simulation clock |
| `/joint_states` | Joint states converted from Gazebo |
| `/tf`, `/tf_static` | Robot and navigation transforms |
| `map` | Occupancy-map / SLAM frame |
| `odom` | Odometry frame |
| `base_link` | Robot base frame |
| `lidar_link` | LiDAR sensor frame |

Useful checks:

```bash
ros2 topic list
ros2 topic info /scan
ros2 topic echo /odom
ros2 topic echo /joint_states
ros2 run tf2_tools view_frames
```

## 10. Troubleshooting

### Gazebo cannot find the world or meshes

- Confirm the package built successfully.
- Source ROS 2 Humble and the workspace overlay.
- Check `GZ_SIM_RESOURCE_PATH`.
- Confirm the world and model assets exist under `src/sahayak_sim`.

### The robot does not move

- Confirm the simulation is running.
- Confirm teleoperation publishes to `/cmd_vel`.
- Check that the ROS-Gazebo bridge is active.
- Check the differential-drive joint names and plugin configuration in `urdf/sahayak.urdf.xacro`.

### SLAM starts but no map appears

- Confirm `/scan` is publishing.
- Confirm `lidar_link` is connected to `base_link` through TF.
- Confirm `/clock` is available and simulation time is enabled.
- Check the SLAM Toolbox terminal for scan or transform errors.
- Drive slowly to provide overlapping scans.

### Nav2 starts but the robot does not localize

- Confirm both map files exist and the YAML image filename is correct.
- Set **2D Pose Estimate** after every fresh Nav2 launch.
- Confirm the robot is within the saved map and the estimated heading is approximately correct.
- Check `/scan`, `/odom`, `/tf`, and AMCL/Nav2 logs.

### Nav2 cannot plan a path

- Confirm AMCL has converged.
- Check that the goal is in free, reachable space.
- Inspect the global and local costmaps in RViz.
- Confirm LiDAR data reaches the costmap obstacle layers.

### TF timestamp or transform errors

- Confirm simulation-related nodes use `use_sim_time: true`.
- Confirm Gazebo `/clock` is bridged.
- Inspect the TF tree with `ros2 run tf2_tools view_frames`.
- Check that fixed sensor and wheel transforms are being published.

## 11. Available workflows

| Workflow | Launch file | Purpose |
|---|---|---|
| Simulation | `simulation.launch.py` | Start Gazebo and spawn Sahayak |
| SLAM mapping | `sahayak_slam.launch.py` | Build a map while manually driving |
| Nav2 navigation | `sahayak_navigation.launch.py` | Localize on the saved map and navigate to RViz goals |

**SLAM mapping and saved-map Nav2 localization are separate launch modes in this version.** The combined online-SLAM-plus-Nav2 launch/configuration is not part of this documented workflow. To update the saved map, run SLAM, save the map, stop the SLAM workflow, and then launch Nav2 using the updated map.

Gazebo simulation does not by itself validate physical motors, encoders, hardware odometry, or real-world navigation performance.

## 12. Notes for team members

1. Use Ubuntu 22.04, ROS 2 Humble, and Gazebo Harmonic for the tested setup.
2. Build from the workspace root (`~/sahayak`).
3. Source ROS 2 and the workspace in every new terminal.
4. Run either SLAM mapping or AMCL localization at a time.
5. Set the AMCL initial pose in RViz after each fresh Nav2 launch.
6. Save updated map files under `src/sahayak_sim/maps/`.
7. Do not commit build/install/log directories, access tokens, passwords, or other credentials.

---

For troubleshooting, share the exact terminal error output and indicate which launch workflow was running.
