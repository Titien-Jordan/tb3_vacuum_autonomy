# TurtleBot3 Vacuum Autonomy

## Overview
This project implements a ROS2-based autonomous vacuum system using Nav2 and a custom room-based navigation service.

The robot:
- Navigates to a selected room
- Computes room centroid
- Sends goal to Nav2
- Executes cleaning behavior

---
## Repository structure
- `tb3_vacuum_autonomy/` : main package (nodes, launch, config)
- `tb3_vacuum_interfaces/` : custom service definitions (RoomCommand)

## Prerequisites
- Ubuntu 22.04
- ROS 2 Humble
- TurtleBot3 packages installed
- `colcon` workspace

## Build
```bash
cd ~/ros2_ws
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash
