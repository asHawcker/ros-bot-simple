#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from visualization_msgs.msg import Marker
import math
import numpy as np

topics = {
    'scan': '/gazebo_ros_laser_controller/out',
    'cmd_vel': 'cmd_vel',
    'marker': '/visualization_marker'
}

class FollowerNode(Node):
    def __init__(self):
        super().__init__('Follower_Node')
        self.sub = self.create_subscription(LaserScan, topics['scan'], self.sub_callback, 10)
        self.pub = self.create_publisher(Twist, topics['cmd_vel'], 10)
        self.marker_pub = self.create_publisher(Marker, topics['marker'], 10)

    def sub_callback(self, msg: LaserScan):
        ranges = np.array(msg.ranges)
        ranges = np.where(np.isinf(ranges), msg.range_max, ranges)

        min_idx = np.argmin(ranges)
        min_dist = ranges[min_idx]
        angle_to_min = msg.angle_min + min_idx * msg.angle_increment

        twist = Twist()

        if 3.1 > abs(angle_to_min) > 0.05:
            twist.angular.z = 1 * angle_to_min
            twist.linear.x = 0.0
        else:
            twist.angular.z = 0.0

        if abs(angle_to_min) < 0.075:
            if min_dist != msg.range_max:
                if min_dist > 2.5:
                    twist.linear.x = 0.5
                elif min_dist < 1:
                    twist.linear.x = -0.5

        if abs(angle_to_min) > 0.09:
            twist.linear.x = 0.0

        self.pub.publish(twist)
        self.publish_marker(angle_to_min, min_dist)

        self.get_logger().info(f"Angle: {angle_to_min:.2f}, Distance: {min_dist:.2f}")

    def publish_marker(self, angle, dist):
        x = dist * math.cos(angle)
        y = dist * math.sin(angle)

        marker = Marker()
        marker.header.frame_id = "base_link"
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.ns = "closest_object"
        marker.id = 0
        marker.type = Marker.SPHERE
        marker.action = Marker.ADD
        marker.pose.position.x = x
        marker.pose.position.y = y
        marker.pose.position.z = 0.1
        marker.pose.orientation.w = 1.0
        marker.scale.x = 0.2
        marker.scale.y = 0.2
        marker.scale.z = 0.2
        marker.color.r = 0.0
        marker.color.g = 0.0
        marker.color.b = 1.0
        marker.color.a = 1.0
        marker.lifetime.sec = 0  # persists until replaced

        self.marker_pub.publish(marker)

def main(args=None):
    rclpy.init(args=args)
    node = FollowerNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

main()

