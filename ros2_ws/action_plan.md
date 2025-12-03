# ROS2 Industrial Robot Control AI Agent - Action Plan

## Overview
Create a modular ROS2 package with a modern GUI to control industrial robots through MoveIt, with automatic robot model detection and dual control modes (Cartesian linear and joint-by-joint).

---

## **Phase 1: Project Setup & Robot Model Detection**
  ```

### 1.2 Robot Model Detector Node
- **1.2.1** Subscribe to `/robot_description` topic (URDF string)
- **1.2.2** Parse URDF using `urdfdom_py` to extract:
  - Joint names and types (revolute, prismatic)
  - Joint limits (position, velocity, effort)
  - Link names and kinematic chain
  - End-effector frame names
- **1.2.3** Detect robot family (e.g., UR, FANUC, ABB) based on naming patterns
- **1.2.4** Publish `RobotProfile` message to `/robot_profile` topic containing:
  - Robot model name
  - Number of DOF
  - Joint information array
  - Cartesian move capability flag

---

## **Phase 2: Modern GUI Development (PySide2/Qt)**

### 2.1 GUI Framework Setup
- **2.1.1** Add PySide2 dependency to `package.xml` and `setup.py`
- **2.1.2** Create main GUI node (`gui_node.py`):
  - Initialize Qt Application within rclpy spin
  - Handle ROS2 spin in separate thread or Qt timer
  - Graceful shutdown handling

### 2.2 Main Window Design
- **2.2.1** Create `MainWindow` class (`gui/main_window.py`):
  - Modern dark theme using QSS stylesheet
  - Central widget with QStackedLayout for mode switching
  - Status bar showing: robot model, connection status, current mode
  - Emergency stop button (prominent red)

### 2.3 Control Widgets Implementation
- **2.3.1** Create `CartesianControlWidget`:
  - D-pad with 6 directions (±X, ±Y, ±Z) using QPushButton with icons
  - Step size selector (QComboBox): 1mm, 5mm, 10mm, 50mm, 100mm
  - Speed slider (0-100% of max velocity)
  - Current pose display (readonly labels)
- **2.3.2** Create `JointControlWidget`:
  - Dynamic joint sliders (QSlider) based on robot profile
  - Joint jog buttons (+/-) for fine control
  - Real-time joint position feedback
  - Joint limit indicators (color-coded)
- **2.3.3** Create `ModeSelectorWidget`:
  - Toggle switch (QPushButton with stateful styling)
  - Mode indicator: "Linear Cartesian" vs "Joint Axis"

### 2.4 Styling & Theming
- **2.4.1** Create `modern.qss` stylesheet with:
  - Dark background (#2b2b2b)
  - Accent colors for buttons (blue #2196F3, red #f44336 for E-stop)
  - Rounded corners and hover effects
  - Custom slider and button styling
- **2.4.2** Load stylesheet in GUI initialization

---

## **Phase 3: Motion Control & MoveIt Bridge**

### 3.1 MoveIt Bridge Node
- **3.1.1** Create `moveit_bridge_node.py`:
  - Initialize MoveIt Python interface (`moveit_py`)
  - Subscribe to command topics
  - Service client for robot profile info
- **3.1.2** Implement command validation:
  - Joint limit checking
  - Cartesian workspace boundary checks
  - Collision checking via MoveIt planning scene

### 3.2 Cartesian Motion Handler
- **3.2.1** Subscribe to `/cartesian_command` topic (PoseStamped)
- **3.2.2** Implement pose target planning:
  ```python
  plan = self.move_group.plan(pose_target)
  ```
- **3.2.3** Execute planned trajectory with feedback
- **3.2.4** Publish execution status to `/motion_status`

### 3.3 Joint Motion Handler
- **3.3.1** Subscribe to `/joint_command` topic (JointTrajectory message)
- **3.3.2** Implement joint space planning:
  ```python
  plan = self.move_group.plan(joint_values)
  ```
- **3.3.3** Support both individual joint jogging and full configuration moves

### 3.4 Mode Management Service
- **3.4.1** Create service `/set_control_mode` (SetControlMode.srv)
- **3.4.2** Create service `/get_control_mode` (GetControlMode.srv)
- **3.4.3** Mode state machine: IDLE → CARTESIAN | JOINT → EXECUTING → IDLE

---

## **Phase 4: System Integration**

### 4.1 Message Definitions
- **4.1.1** Create custom messages in `msg/` folder:
  - `CartesianCommand.msg`: `string frame_id`, `float64 step_x`, `float64 step_y`, `float64 step_z`
  - `JointCommand.msg`: `string[] joint_names`, `float64[] positions`
  - `RobotProfile.msg`: `string model_name`, `JointInfo[] joints`
  - `JointInfo.msg`: `string name`, `float64 min_pos`, `float64 max_pos`, `string type`

### 4.2 Inter-Node Communication
- **4.2.1** GUI → Bridge: Publish commands based on active mode
- **4.2.2** Bridge → GUI: Publish `/motion_feedback` (current pose, joint states)
- **4.2.3** Detector → GUI: Publish robot profile for dynamic UI generation

### 4.3 Launch System
- **4.3.1** Create `full_system.launch.py`:
  - Include robot_state_publisher
  - Launch move_group node
  - Launch all three custom nodes
  - Load RViz2 for visualization (optional)
- **4.3.2** Create `standalone_gui.launch.py` for remote GUI operation

---

## **Phase 5: Testing & Documentation**

### 5.1 Unit Testing
- **5.1.1** Test robot URDF parsing with sample models (UR5, FANUC LR Mate)
- **5.1.2** Test GUI widget signal/slot connections
- **5.1.3** Test MoveIt planning with mock commands

### 5.2 Integration Testing
- **5.2.1** Launch full system in simulation (Gazebo/Ignition)
- **5.2.2** Test Cartesian mode: verify pose increments
- **5.2.3** Test Joint mode: verify individual joint movement
- **5.2.4** Test mode switching during execution (should block)

### 5.3 Documentation
- **5.3.1** Write README.md with:
  - Installation: `pip install PySide2`
  - Usage: `ros2 launch industrial_robot_control full_system.launch.py`
  - Configuration guide for new robot models
- **5.3.2** Code documentation (docstrings)
- **5.3.3** Create parameter documentation in `config/`

---

## **Implementation Order & Dependencies**

```mermaid
graph TD
    A[1.1 Package Setup] --> B[1.2 Robot Detector]
    B --> C[4.1 Message Definitions]
    C --> D[2.1 GUI Framework]
    D --> E[2.2 Main Window]
    E --> F[2.3 Control Widgets]
    B --> G[3.1 MoveIt Bridge]
    G --> H[3.2 Cartesian Handler]
    G --> I[3.3 Joint Handler]
    F --> J[4.2 Communication]
    H --> J
    I --> J
    J --> K[4.3 Launch Files]
    K --> L[5.2 Integration Testing]
```

---

## **Deliverables Checklist**

- [ ] ROS2 package builds with `colcon build`
- [ ] Robot detector successfully parses URDF and publishes profile
- [ ] GUI launches with modern styling and no ROS errors
- [ ] Cartesian D-pad sends valid commands
- [ ] Joint sliders dynamically generate based on robot model
- [ ] MoveIt executes plans from both modes
- [ ] Mode switching blocks during motion
- [ ] Launch files work in simulation
- [ ] README with clear instructions

---

## **Optional Enhancements (Post-MVP)**

- **E-stop integration** with hardware safety relay
- **Trajectory recording & playback** widget
- **3D visualization** embedded in GUI (OpenGL)
- **Web-based GUI alternative** using rosbridge_suite
- **Multi-robot support** with robot selector dropdown
- **User authentication** for production environments

This plan ensures each component is independent, testable, and replaceable, following ROS2 best practices for modular design.