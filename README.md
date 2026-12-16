# SAHAYAK - Autonomous Semi-Humanoid Assistance Robot

## Project Overview

SAHAYAK is an autonomous semi-humanoid assistance
robot developed using ROS 2.

## Software Architecture

- Ubuntu 24.04
- ROS 2 Jazzy
- Gazebo Simulation
- Raspberry Pi 5
- Arduino Mega
- Arduino Nano

## Repository Structure

- src/sahayak_description: Robot description
- src/sahayak_simulation: Simulation
- src/sahayak_navigation: Navigation and SLAM
- src/sahayak_base: Mobile base control
- src/sahayak_hardware: Hardware integration
- src/sahayak_voice: Voice interaction
- src/sahayak_bringup: Robot launch files

## Installation

Clone the repository:

    git clone <repository-url>

Navigate to the workspace:

    cd sahayak

Source ROS 2:

    source /opt/ros/jazzy/setup.bash

Build:

    rosdep install --from-paths src --ignore-src -r -y

    colcon build --symlink-install

Source the workspace:

    source install/setup.bash

## Development Guidelines

All contributors should work on separate branches.

Changes must be submitted through Pull Requests.

The main branch is maintained by the project lead.
