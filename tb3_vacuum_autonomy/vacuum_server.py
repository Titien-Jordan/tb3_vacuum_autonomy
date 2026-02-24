import os
import math
import yaml

import rclpy
from rclpy.node import Node

from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult

from tb3_vacuum_interfaces.srv import RoomCommand


def yaw_to_quat(yaw: float):
    return (0.0, 0.0, math.sin(yaw / 2.0), math.cos(yaw / 2.0))


class VacuumServer(Node):
    def __init__(self):
        super().__init__("vacuum_server")

        # Parameters
        self.declare_parameter("rooms_yaml", "")
        self.declare_parameter("waypoints_yaml", "")
        self.declare_parameter("frame_id", "map")
        self.declare_parameter("retry_once", True)

        rooms_yaml = self.get_parameter("rooms_yaml").get_parameter_value().string_value
        waypoints_yaml = self.get_parameter("waypoints_yaml").get_parameter_value().string_value
        self.frame_id = self.get_parameter("frame_id").get_parameter_value().string_value
        self.retry_once = self.get_parameter("retry_once").get_parameter_value().bool_value

        if not rooms_yaml or not os.path.exists(rooms_yaml):
            raise RuntimeError(f"rooms_yaml not found: {rooms_yaml}")
        if not waypoints_yaml or not os.path.exists(waypoints_yaml):
            raise RuntimeError(f"waypoints_yaml not found: {waypoints_yaml}")

        self.rooms = self._load_yaml(rooms_yaml).get("rooms", {})
        self.waypoints = self._load_yaml(waypoints_yaml)

        # Nav2 commander
        self.navigator = BasicNavigator()
        self.get_logger().info("Waiting for Nav2 to become active...")
        self.navigator.waitUntilNav2Active()
        self.get_logger().info("Nav2 is active.")

        # Services
        self.srv_goto = self.create_service(RoomCommand, "goto_room", self.handle_goto_room)
        self.srv_clean = self.create_service(RoomCommand, "clean_room", self.handle_clean_room)

        self.get_logger().info("Ready: /goto_room and /clean_room")

    def _load_yaml(self, path: str):
        with open(path, "r") as f:
            return yaml.safe_load(f)

    def _room_centroid(self, room_name: str):
        room = self.rooms.get(room_name)
        if not room:
            return None
        pts = room.get("boundary", [])
        if len(pts) < 4:
            return None
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        return (sum(xs) / len(xs), sum(ys) / len(ys))

    def _make_pose(self, x: float, y: float, yaw: float = 0.0) -> PoseStamped:
        pose = PoseStamped()
        pose.header.frame_id = self.frame_id
        pose.header.stamp = self.get_clock().now().to_msg()
        pose.pose.position.x = float(x)
        pose.pose.position.y = float(y)
        qx, qy, qz, qw = yaw_to_quat(yaw)
        pose.pose.orientation.x = qx
        pose.pose.orientation.y = qy
        pose.pose.orientation.z = qz
        pose.pose.orientation.w = qw
        return pose

    def _go_to_pose(self, pose: PoseStamped) -> bool:
        self.navigator.goToPose(pose)
        result = self.navigator.getResult()
        return result == TaskResult.SUCCEEDED

    def handle_goto_room(self, request, response):
        room = request.room_name.strip()
        centroid = self._room_centroid(room)
        if centroid is None:
            response.success = False
            response.message = f"Unknown/invalid room: {room}"
            return response

        x, y = centroid
        self.get_logger().info(f"goto_room('{room}') -> ({x:.2f}, {y:.2f})")
        ok = self._go_to_pose(self._make_pose(x, y, 0.0))

        response.success = bool(ok)
        response.message = "Reached room" if ok else "Failed to reach room"
        return response

    def handle_clean_room(self, request, response):
        room = request.room_name.strip()
        if room not in self.rooms:
            response.success = False
            response.message = f"Unknown room: {room}"
            return response

        wps = self.waypoints.get(room, [])
        if not wps:
            response.success = False
            response.message = f"No waypoints configured for room: {room}"
            return response

        self.get_logger().info(f"clean_room('{room}') with {len(wps)} waypoints")

        cleaned = 0
        skipped = 0

        for i, (x, y) in enumerate(wps, start=1):
            pose = self._make_pose(x, y, 0.0)
            self.get_logger().info(f"[{room}] Waypoint {i}/{len(wps)} -> ({x:.2f}, {y:.2f})")

            ok = self._go_to_pose(pose)

            if not ok and self.retry_once:
                self.get_logger().warn(f"[{room}] Waypoint {i} failed, retrying once...")
                ok = self._go_to_pose(pose)

            if ok:
                cleaned += 1
            else:
                skipped += 1
                self.get_logger().warn(f"[{room}] Waypoint {i} failed, skipping.")

        response.success = True
        response.message = f"Cleaning done. cleaned={cleaned}, skipped={skipped}"
        return response


def main():
    rclpy.init()
    node = VacuumServer()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
