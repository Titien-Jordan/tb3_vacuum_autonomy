import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    pkg_share = get_package_share_directory("tb3_vacuum_autonomy")
    rooms = os.path.join(pkg_share, "config", "rooms.yaml")
    wps = os.path.join(pkg_share, "config", "cleaning_waypoints.yaml")

    return LaunchDescription([
        Node(
            package="tb3_vacuum_autonomy",
            executable="vacuum_server",
            name="vacuum_server",
            output="screen",
            parameters=[
                {"rooms_yaml": rooms},
                {"waypoints_yaml": wps},
                {"frame_id": "map"},
                {"retry_once": True},
            ],
        )
    ])

