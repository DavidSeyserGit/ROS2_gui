#!/usr/bin/env python3
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import Constraints, JointConstraint
from sensor_msgs.msg import JointState

class MoveItActionClient(Node):
    def __init__(self):
        super().__init__('moveit_client')
        self._action_client = ActionClient(self, MoveGroup, 'move_action')
        self._action_client.wait_for_server()
        self.get_logger().info('Connected to MoveIt server')

        self.subscription = self.create_subscription(
            JointState,
            'joint_commands',
            self.joint_callback,
            10
        )

        self.target_joints = {
            'joint_1': 0.0,
            'joint_2': 0.5,
            'joint_3': 0.5,
            'joint_4': 0.0,
            'joint_5': 1.5,
            'joint_6': 0.0,
        }
        self.is_executing = False

    def joint_callback(self, msg):
        # Update target joints from the message
        for i, joint_name in enumerate(msg.name):
            if joint_name in self.target_joints and i < len(msg.position):
                # Clamp values (adjust limits per joint as needed)
                clamped_value = max(-2.0, min(2.0, msg.position[i]))
                self.target_joints[joint_name] = clamped_value
        
        self.get_logger().info(f'Received joint commands: {self.target_joints}')
        
        if self.is_executing:
            self.get_logger().warn('Already executing, ignoring new command')
            return
        
        self.send_goal()

    def send_goal(self):
        """Send goal with current joint positions"""
        self.is_executing = True

        goal_msg = MoveGroup.Goal()
        
        constraints = Constraints()
        for joint_name, position in self.target_joints.items():
            jc = JointConstraint()
            jc.joint_name = joint_name
            jc.position = position
            jc.tolerance_above = 0.01
            jc.tolerance_below = 0.01
            jc.weight = 1.0
            constraints.joint_constraints.append(jc)
        
        goal_msg.request.group_name = 'igus_rebel_arm'
        goal_msg.request.goal_constraints.append(constraints)
        goal_msg.request.num_planning_attempts = 10
        goal_msg.request.allowed_planning_time = 5.0
        goal_msg.request.max_velocity_scaling_factor = 0.5
        goal_msg.request.max_acceleration_scaling_factor = 0.5
        goal_msg.planning_options.plan_only = False

        self.get_logger().info('Sending goal...')
        future = self._action_client.send_goal_async(goal_msg)
        future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().error('Goal rejected!')
            self.is_executing = False
            return
        
        self.get_logger().info('Goal accepted - executing...')
        result_future = goal_handle.get_result_async()
        result_future.add_done_callback(self.result_callback)

    def result_callback(self, future):
        status = future.result().status
        if status == 4:  # SUCCEEDED
            self.get_logger().info('Motion completed!')
        else:
            self.get_logger().error(f'Motion failed with status: {status}')
        
        self.is_executing = False

def main(args=None):
    rclpy.init(args=args)
    client = MoveItActionClient()
    rclpy.spin(client)
    rclpy.shutdown()

if __name__ == '__main__':
    main()