#!/usr/bin/env python3
import rclpy
import sys
from rclpy.node import Node
from rclpy.action import ActionClient
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy, HistoryPolicy
from irobot_create_msgs.action import Undock
from irobot_create_msgs.msg import DockStatus

class AutoUndock(Node):
    def __init__(self):
        super().__init__('auto_undock_supervisor')
        
        # --- FIX IS HERE ---
        # The robot publishes status as "Best Effort" (fire and forget).
        # We must match that, or the connection is rejected.
        qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT, # Matches the robot's output
            durability=DurabilityPolicy.VOLATILE,      # Standard for status streams
            history=HistoryPolicy.KEEP_LAST,
            depth=1
        )
        
        self.dock_sub = self.create_subscription(
            DockStatus, 
            '/dock_status', 
            self.dock_status_callback, 
            qos)
            
        self._action_client = ActionClient(self, Undock, '/undock')
        
        self.is_docked = False
        self.process_started = False
        self._retry_timer = None

        self.get_logger().info("Initializing... Waiting for robot to report 'Docked' status.")

    def dock_status_callback(self, msg):
        self.is_docked = msg.is_docked
        
        # Only kick off the process ONCE when we first see the robot is docked
        if self.is_docked and not self.process_started:
            self.get_logger().info("Robot detected on dock. Waiting 3s for physics to settle...")
            self.process_started = True
            
            # Schedule the attempt for 3 seconds from now
            self._retry_timer = self.create_timer(3.0, self.attempt_undock)

    def attempt_undock(self):
        if self._retry_timer:
            self._retry_timer.cancel()

        # 1. Check if Server is ready
        if not self._action_client.wait_for_server(timeout_sec=1.0):
            self.get_logger().warn("Undock Action Server not ready yet. Retrying in 2s...")
            self._retry_timer = self.create_timer(2.0, self.attempt_undock)
            return

        # 2. Send the Goal
        goal_msg = Undock.Goal()
        self._send_goal_future = self._action_client.send_goal_async(goal_msg)
        self._send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        goal_handle = future.result()
        
        if not goal_handle.accepted:
            self.get_logger().error("Undock Goal Rejected by robot. Retrying in 2s...")
            self._retry_timer = self.create_timer(2.0, self.attempt_undock)
            return

        self.get_logger().info("Goal Accepted. Robot is undocking...")
        self._get_result_future = goal_handle.get_result_async()
        self._get_result_future.add_done_callback(self.get_result_callback)

    def get_result_callback(self, future):
        self.get_logger().info("Undock Action Complete.")
        
        print("\n" + "="*60)
        print("      SIMULATION READY FOR STUDENTS  ")
        print("      The robot is undocked and ready for commands.")
        print("="*60 + "\n")
        
        raise SystemExit

def main(args=None):
    rclpy.init(args=args)
    node = AutoUndock()
    try:
        rclpy.spin(node)
    except SystemExit:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()