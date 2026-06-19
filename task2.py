#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient

from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped


class PatrolNode(Node):

    def __init__(self):
        super().__init__('patrol_node')

        self.client = ActionClient(
            self,
            NavigateToPose,
            'navigate_to_pose'
        )

        self.get_logger().info(
            'Waiting for Nav2 Action Server...'
        )

        self.client.wait_for_server()

        # แก้พิกัดตามแผนที่ของคุณ
        self.station_names = [
            "Station A",
            "Station B",
            "Station C"
        ]

        self.waypoints = [
        self.create_pose(4.633, 2.711, 0.460),   # Point A
        self.create_pose(6.420, 4.012, -1.348),   # Point B
        self.create_pose(6.739, 1.507, -0.186),   # Point C
        ]

        self.current_goal = 0
        self.completed_goals = 0

        # A→B→C→A→B→C = 6 จุด = 2 รอบ
        self.max_goals = 6

        self.send_goal()

    def create_pose(self, x, y, w):

        pose = PoseStamped()

        pose.header.frame_id = "map"

        pose.pose.position.x = x
        pose.pose.position.y = y
        pose.pose.position.z = 0.0

        pose.pose.orientation.x = 0.0
        pose.pose.orientation.y = 0.0
        pose.pose.orientation.z = 0.0
        pose.pose.orientation.w = w

        return pose

    def send_goal(self):

        station = self.station_names[self.current_goal]

        self.get_logger().info(
            f"Heading to {station}..."
        )

        goal_msg = NavigateToPose.Goal()

        pose = self.waypoints[self.current_goal]
        pose.header.stamp = self.get_clock().now().to_msg()

        goal_msg.pose = pose

        future = self.client.send_goal_async(goal_msg)

        future.add_done_callback(
            self.goal_response_callback
        )

    def goal_response_callback(self, future):

        goal_handle = future.result()

        if not goal_handle.accepted:
            self.get_logger().error(
                "Goal Rejected!"
            )
            return

        result_future = goal_handle.get_result_async()

        result_future.add_done_callback(
            self.result_callback
        )

    def result_callback(self, future):

        station = self.station_names[self.current_goal]

        self.get_logger().info(
            f"Arrived at {station}!"
        )

        self.completed_goals += 1

        if self.completed_goals >= self.max_goals:
            self.get_logger().info(
                "Completed 2 patrol loops."
            )

            rclpy.shutdown()
            return

        self.current_goal = (
            self.current_goal + 1
        ) % len(self.waypoints)

        self.send_goal()


def main(args=None):

    rclpy.init(args=args)

    node = PatrolNode()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    node.destroy_node()


if __name__ == '__main__':
    main()
