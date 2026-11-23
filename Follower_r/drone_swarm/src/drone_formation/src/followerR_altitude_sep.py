#!/usr/bin/env python3
"""
follower_r_node.py

Formation follower for the RIGHT wing position, tracking /leader.
Run this as its own process/container on followerR's companion computer.
(followerL should run the mirrored version with side_offset sign flipped
 -- see formation_follower_node.py / follower_L.yaml for the reusable
 generic node if you'd rather not maintain two standalone scripts.)

Topics (mavros standard namespacing):
    Subscribes:
        /leader/state                (mavros_msgs/State)
        /leader/local_position/pose  (geometry_msgs/PoseStamped)
        /followerR/state             (mavros_msgs/State)
    Publishes:
        /followerR/setpoint_position/local (geometry_msgs/PoseStamped)
"""
import math
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.duration import Duration
from geometry_msgs.msg import PoseStamped
from mavros_msgs.msg import State


def euler_from_quaternion(x, y, z, w):
    """Convert a quaternion into euler angles (roll, pitch, yaw)."""
    t0 = 2.0 * (w * x + y * z)
    t1 = 1.0 - 2.0 * (x * x + y * y)
    roll_x = math.atan2(t0, t1)

    t2 = 2.0 * (w * y - z * x)
    t2 = max(-1.0, min(1.0, t2))
    pitch_y = math.asin(t2)

    t3 = 2.0 * (w * z + x * y)
    t4 = 1.0 - 2.0 * (y * y + z * z)
    yaw_z = math.atan2(t3, t4)
    return roll_x, pitch_y, yaw_z


class FollowerRNode(Node):
    def __init__(self):
        super().__init__('follower_r_node')

        # ---- Parameters ----
        self.declare_parameter('leader_state_topic', '/leader/state')
        self.declare_parameter('leader_pose_topic', '/leader/local_position/pose')
        self.declare_parameter('follower_state_topic', '/followerR/state')
        self.declare_parameter('setpoint_topic', '/followerR/setpoint_position/local')

        # -- Formation geometry: two equivalent ways to configure it --
        # Preferred (industry-standard V-formation description): sweep
        # angle off the leader's centerline + straight-line slant
        # distance to that wing position. Set use_angle_config=True and
        # tune formation_angle_deg / formation_distance.
        #
        # Alternate (manual override): directly set distance_behind /
        # side_offset if you want an asymmetric or non-V layout. Set
        # use_angle_config=False to use these instead.
        self.declare_parameter('use_angle_config', True)
        self.declare_parameter('formation_angle_deg', 45.0)   # sweep off centerline
        self.declare_parameter('formation_distance', 4.5)     # slant distance to wing pos
        self.declare_parameter('formation_side', 'right')     # 'right' or 'left'

        self.declare_parameter('distance_behind', 3.0)
        self.declare_parameter('side_offset', -3.0)   # negative = right wing

        # Vertical separation from leader. Negative = fly below leader
        # (also keeps followers clear of leader's downwash). This is a
        # real collision-risk reducer: even if lateral tracking lags or
        # overshoots briefly, staggered altitude keeps a vertical buffer
        # between drones instead of relying on lateral spacing alone.
        self.declare_parameter('altitude_offset', 2.0)

        self.declare_parameter('match_leader_yaw', True)
        self.declare_parameter('publish_rate_hz', 20.0)
        self.declare_parameter('leader_timeout_sec', 1.0)

        leader_state_topic = self.get_parameter('leader_state_topic').value
        leader_pose_topic = self.get_parameter('leader_pose_topic').value
        follower_state_topic = self.get_parameter('follower_state_topic').value
        setpoint_topic = self.get_parameter('setpoint_topic').value

        use_angle_config = self.get_parameter('use_angle_config').value
        if use_angle_config:
            angle_deg = self.get_parameter('formation_angle_deg').value
            slant = self.get_parameter('formation_distance').value
            side = self.get_parameter('formation_side').value.lower()
            angle_rad = math.radians(angle_deg)
            # behind = slant * cos(angle), side = slant * sin(angle)
            # side sign follows 'formation_side' (right = negative y-offset)
            sign = -1.0 if side == 'right' else 1.0
            self.d_behind = slant * math.cos(angle_rad)
            self.d_side = sign * slant * math.sin(angle_rad)
        else:
            self.d_behind = self.get_parameter('distance_behind').value
            self.d_side = self.get_parameter('side_offset').value

        self.d_alt = self.get_parameter('altitude_offset').value
        self.match_yaw = self.get_parameter('match_leader_yaw').value
        rate_hz = self.get_parameter('publish_rate_hz').value
        self.leader_timeout = Duration(
            seconds=self.get_parameter('leader_timeout_sec').value)

        # ---- State ----
        self._last_leader_pose = None
        self._last_leader_stamp = None
        self._last_setpoint = None
        self._leader_stale_warned = False

        self._leader_connected = False
        self._follower_connected = False
        self._gating_warned = False

        # ---- Subscriptions ----
        self.create_subscription(
            State, leader_state_topic, self._leader_state_cb, 10)
        self.create_subscription(
            State, follower_state_topic, self._follower_state_cb, 10)
        self.create_subscription(
            PoseStamped, leader_pose_topic, self._leader_pose_cb,
            qos_profile_sensor_data)

        # ---- Publisher ----
        self.pub_setpoint = self.create_publisher(
            PoseStamped, setpoint_topic, qos_profile_sensor_data)

        # ---- Timer ----
        period = 1.0 / rate_hz
        self._timer = self.create_timer(period, self._publish_setpoint)

        self.get_logger().info(
            f'[followerR] started. behind={self.d_behind:.2f}m '
            f'side_offset={self.d_side:.2f}m altitude_offset={self.d_alt:.2f}m '
            f'rate={rate_hz}Hz leader_pose={leader_pose_topic} '
            f'setpoint={setpoint_topic}')

    # ---- Callbacks ----
    def _leader_state_cb(self, msg: State):
        self._leader_connected = msg.connected

    def _follower_state_cb(self, msg: State):
        self._follower_connected = msg.connected

    def _leader_pose_cb(self, msg: PoseStamped):
        self._last_leader_pose = msg
        self._last_leader_stamp = self.get_clock().now()
        self._leader_stale_warned = False

    # ---- Core logic ----
    def _compute_setpoint(self, leader_msg: PoseStamped) -> PoseStamped:
        lx = leader_msg.pose.position.x
        ly = leader_msg.pose.position.y
        lz = leader_msg.pose.position.z

        q = leader_msg.pose.orientation
        _, _, yaw = euler_from_quaternion(q.x, q.y, q.z, q.w)

        sp = PoseStamped()
        sp.header.stamp = self.get_clock().now().to_msg()
        sp.header.frame_id = leader_msg.header.frame_id or 'map'

        sp.pose.position.x = lx - self.d_behind * math.cos(yaw) - self.d_side * math.sin(yaw)
        sp.pose.position.y = ly - self.d_behind * math.sin(yaw) + self.d_side * math.cos(yaw)
        sp.pose.position.z = lz + self.d_alt

        if self.match_yaw:
            sp.pose.orientation = leader_msg.pose.orientation
        else:
            sp.pose.orientation.w = 1.0

        return sp

    def _publish_setpoint(self):
        # Gate: don't stream setpoints until both FCUs are actually
        # talking to mavros. Publishing into a disconnected link is
        # meaningless and hides real connectivity problems.
        if not (self._leader_connected and self._follower_connected):
            if not self._gating_warned:
                self.get_logger().warn(
                    f'[followerR] Waiting for mavros connection '
                    f'(leader_connected={self._leader_connected}, '
                    f'follower_connected={self._follower_connected})',
                    throttle_duration_sec=5.0)
                self._gating_warned = True
            return
        self._gating_warned = False

        if self._last_leader_pose is None:
            self.get_logger().warn(
                '[followerR] Connected, waiting for first leader pose...',
                throttle_duration_sec=5.0)
            return

        now = self.get_clock().now()
        age = now - self._last_leader_stamp

        if age > self.leader_timeout:
            if not self._leader_stale_warned:
                self.get_logger().warn(
                    f'[followerR] Leader pose stale '
                    f'({age.nanoseconds / 1e9:.2f}s). Holding last setpoint.')
                self._leader_stale_warned = True
            if self._last_setpoint is not None:
                self._last_setpoint.header.stamp = now.to_msg()
                self.pub_setpoint.publish(self._last_setpoint)
            return

        setpoint = self._compute_setpoint(self._last_leader_pose)
        self._last_setpoint = setpoint
        self.pub_setpoint.publish(setpoint)


def main(args=None):
    rclpy.init(args=args)
    node = FollowerRNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()