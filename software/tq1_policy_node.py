#!/usr/bin/env python3
"""
Standalone ROS2 policy node for TQ1. Depends only on rclpy + onnxruntime +
numpy -- NOT on isaaclab/omniverse. Runs identically against real hardware
later by swapping the joint_states/imu subscriptions and joint_command
publisher for your real driver's topics.

Pipeline:
    /joy                  -> velocity command (vx, vy, wz)
    /joint_states          -> joint pos/vel (name-indexed, remapped to training order)
    /imu                   -> base angular velocity + orientation (for projected gravity)
    -> builds obs vector in TRAINING order -> ONNX policy -> /joint_command

*** VERIFY BEFORE TRUSTING ***
JOINT_ORDER and OBS_TERMS below are Isaac Lab's standard locomotion-velocity
defaults. Run the diagnostic script (Isaac Lab, one-time) and if it disagrees
with what's below, fix these constants -- do not guess.
"""

import numpy as np
import onnxruntime as ort
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from sensor_msgs.msg import Joy, JointState, Imu

# =================== VERIFY / EDIT THESE ===================
POLICY_ONNX_PATH = "/home/nikhil/tq1_policy.onnx"   # copy from exported/policy.onnx

# Training-time joint order (from robot.joint_names, CONFIRMED via diagnostic
# dump on 2026-07-15). NOTE: grouped by joint TYPE, not by leg.
JOINT_ORDER = [
    "FL_hip_joint", "FR_hip_joint", "RL_hip_joint", "RR_hip_joint",
    "FL_thigh_joint", "FR_thigh_joint", "RL_thigh_joint", "RR_thigh_joint",
    "FL_calf_joint", "FR_calf_joint", "RL_calf_joint", "RR_calf_joint",
]
NUM_JOINTS = len(JOINT_ORDER)

# Default joint positions at the baked "standing" pose (all zero, per our URDF
# design -- the stand angle is baked into the joint zero-reference already).
DEFAULT_JOINT_POS = np.zeros(NUM_JOINTS, dtype=np.float32)

ACTION_SCALE = 0.25          # matches self.actions.joint_pos.scale in rough_env_cfg.py
CONTROL_HZ = 50.0            # CONFIRMED: env.step_dt = 0.02s -> 50Hz
GRAVITY_VEC = np.array([0.0, 0.0, -1.0], dtype=np.float32)

# Joystick axis mapping -- edit to match your controller (run `ros2 topic echo
# /joy` and wiggle sticks to find the right indices).
AXIS_VX = 1       # left stick vertical
AXIS_VY = 0       # left stick horizontal
AXIS_WZ = 3       # right stick horizontal
MAX_VX, MAX_VY, MAX_WZ = 0.4, 0.25, 0.8   # keep within training command ranges
# =============================================================


def quat_rotate_inverse(q_wxyz: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Rotate world-frame vector v into the body frame defined by quat q (w,x,y,z)."""
    w, x, y, z = q_wxyz
    q_vec = np.array([x, y, z])
    a = v * (2.0 * w * w - 1.0)
    b = np.cross(q_vec, v) * (2.0 * w)
    c = q_vec * (np.dot(q_vec, v) * 2.0)
    return a - b + c


class PolicyNode(Node):
    def __init__(self):
        super().__init__("tq1_policy_node")

        self.session = ort.InferenceSession(POLICY_ONNX_PATH, providers=["CPUExecutionProvider"])
        self.input_name = self.session.get_inputs()[0].name
        self.get_logger().info(f"Loaded policy: {POLICY_ONNX_PATH} (input={self.input_name})")

        self.joint_pos = np.zeros(NUM_JOINTS, dtype=np.float32)
        self.joint_vel = np.zeros(NUM_JOINTS, dtype=np.float32)
        self.last_action = np.zeros(NUM_JOINTS, dtype=np.float32)
        self.base_ang_vel = np.zeros(3, dtype=np.float32)
        self.base_lin_vel = np.zeros(3, dtype=np.float32)  # from IMU if available, else 0
        self.quat_wxyz = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32)
        self.cmd = np.zeros(3, dtype=np.float32)
        self._have_joints = False

        qos = QoSProfile(reliability=ReliabilityPolicy.BEST_EFFORT,
                          history=HistoryPolicy.KEEP_LAST, depth=1)

        self.create_subscription(Joy, "/joy", self._on_joy, 10)
        self.create_subscription(JointState, "/joint_states", self._on_joint_state, qos)
        self.create_subscription(Imu, "/imu", self._on_imu, qos)
        self.cmd_pub = self.create_publisher(JointState, "/joint_command", 10)

        self.timer = self.create_timer(1.0 / CONTROL_HZ, self._step)
        self.get_logger().info("tq1_policy_node ready.")

    # ---------------- callbacks ----------------
    def _on_joy(self, msg: Joy):
        vx = msg.axes[AXIS_VX] * MAX_VX if len(msg.axes) > AXIS_VX else 0.0
        vy = msg.axes[AXIS_VY] * MAX_VY if len(msg.axes) > AXIS_VY else 0.0
        wz = msg.axes[AXIS_WZ] * MAX_WZ if len(msg.axes) > AXIS_WZ else 0.0
        self.cmd = np.array([vx, vy, wz], dtype=np.float32)

    def _on_joint_state(self, msg: JointState):
        # name-indexed remap -- do NOT assume positional order matches training
        name_to_idx = {n: i for i, n in enumerate(msg.name)}
        for i, jn in enumerate(JOINT_ORDER):
            if jn in name_to_idx:
                src = name_to_idx[jn]
                if msg.position:
                    self.joint_pos[i] = msg.position[src]
                if msg.velocity:
                    self.joint_vel[i] = msg.velocity[src]
        self._have_joints = True

    def _on_imu(self, msg: Imu):
        self.base_ang_vel = np.array(
            [msg.angular_velocity.x, msg.angular_velocity.y, msg.angular_velocity.z],
            dtype=np.float32,
        )
        self.quat_wxyz = np.array(
            [msg.orientation.w, msg.orientation.x, msg.orientation.y, msg.orientation.z],
            dtype=np.float32,
        )

    # ---------------- control step ----------------
    def _step(self):
        if not self._have_joints:
            return  # wait for first joint_states message

        projected_gravity = quat_rotate_inverse(self.quat_wxyz, GRAVITY_VEC)
        joint_pos_rel = self.joint_pos - DEFAULT_JOINT_POS

        obs = np.concatenate([
            self.base_lin_vel,        # 3  (0 if no velocity estimate available)
            self.base_ang_vel,        # 3
            projected_gravity,        # 3
            self.cmd,                 # 3
            joint_pos_rel,            # 12
            self.joint_vel,           # 12
            self.last_action,         # 12
        ]).astype(np.float32).reshape(1, -1)

        raw_action = self.session.run(None, {self.input_name: obs})[0].reshape(-1)
        self.last_action = raw_action.copy()

        joint_target = DEFAULT_JOINT_POS + ACTION_SCALE * raw_action

        out = JointState()
        out.header.stamp = self.get_clock().now().to_msg()
        out.name = JOINT_ORDER
        out.position = joint_target.tolist()
        self.cmd_pub.publish(out)


def main():
    rclpy.init()
    node = PolicyNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
