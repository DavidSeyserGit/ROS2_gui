#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
import tkinter as tk
from tkinter import ttk
import threading


class JointControlGUI(Node):
    def __init__(self):
        super().__init__('joint_control_gui')
        self.publisher = self.create_publisher(JointState, 'joint_commands', 10)
        self.get_logger().info('GUI node started')

    def publish_values(self, joint_positions):
        msg = JointState()
        msg.name = ['joint_1', 'joint_2', 'joint_3', 'joint_4', 'joint_5', 'joint_6']
        msg.position = joint_positions
        self.publisher.publish(msg)
        self.get_logger().info(f'Published: {joint_positions}')


def main(args=None):
    rclpy.init(args=args)
    node = JointControlGUI()

    # Run ROS2 spinning in a separate thread
    spin_thread = threading.Thread(target=rclpy.spin, args=(node,), daemon=True)
    spin_thread.start()

    # Create GUI
    root = tk.Tk()
    root.title("Joint Control")
    root.geometry("550x350")

    # Store sliders
    sliders = []
    value_labels = []
    
    joint_limits = [
        (-2.0, 2.0),  # joint_1
        (-1.1, 1.1),  # joint_2
        (-2.0, 2.0),  # joint_3
        (-2.0, 2.0),  # joint_4
        (-2.0, 2.0),  # joint_5
        (-2.0, 2.0),  # joint_6
    ]

    # Create main frame for grid layout
    grid_frame = ttk.Frame(root)
    grid_frame.pack(pady=10, padx=10)

    # Create sliders in 3x2 grid (3 rows, 2 columns)
    for i in range(6):
        row = i // 2
        col = i % 2
        
        frame = ttk.Frame(grid_frame)
        frame.grid(row=row, column=col, padx=10, pady=5)
        
        value_var = tk.StringVar(value="0.00")
        value_labels.append(value_var)
        
        slider = tk.Scale(
            frame,
            from_=joint_limits[i][0],
            to=joint_limits[i][1],
            resolution=0.01,
            orient=tk.HORIZONTAL,
            length=200,
            label=f"Joint {i+1}",
            command=lambda v, idx=i: value_labels[idx].set(f"{float(v):.2f}")
        )
        slider.set(0.0)
        slider.pack(side=tk.LEFT)
        sliders.append(slider)
        
        # Value display
        value_label = ttk.Label(frame, textvariable=value_var, width=6)
        value_label.pack(side=tk.LEFT, padx=5)

    # Publish button
    def on_publish():
        joint_positions = [slider.get() for slider in sliders]
        node.publish_values(joint_positions)

    publish_btn = ttk.Button(root, text="Publish All Joints", command=on_publish)
    publish_btn.pack(pady=20)

    # Handle window close
    def on_closing():
        node.destroy_node()
        rclpy.shutdown()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()


if __name__ == '__main__':
    main()