# ROS 2 Nodes & Interfaces

Comprehensive reference for all nodes, topics, parameters, and coordination logic comprising the autonomous drone swarm stack.

---

## Formation Follower Nodes

The formation tracking logic is implemented in the `drone_formation` ROS 2 package. Two node variants are available:

### 1. `followerL_script_v.py` and `followerR_script_v.py` (Planar V-Formation)
The baseline field-tested nodes used in `docker-compose.yaml`. They configure fixed Cartesian offsets in the horizontal plane at matching altitude.

- **Node Name**: `follower_l_node` / `follower_r_node`
- **Publish Frequency**: 20 Hz
- **Subscriptions**:
  - `/leader/state` (`mavros_msgs/msg/State`): Monitors MAVROS connection status of Leader FCU.
  - `/leader/local_position/pose` (`geometry_msgs/msg/PoseStamped`, SensorData QoS): Streams leader Cartesian pose.
  - `/followerX/state` (`mavros_msgs/msg/State`): Monitors local MAVROS connection status.
- **Publications**:
  - `/followerX/setpoint_position/local` (`geometry_msgs/msg/PoseStamped`, SensorData QoS): Local Cartesian position setpoint sent to MAVROS.

### 2. `followerL_altitude_sep.py` and `followerR_altitude_sep.py` (Staggered V-Formation)
Enhanced node variants supporting dynamic polar angle-distance parameterization and vertical altitude staggering.

---

## Node Coordination Logic

```mermaid
flowchart TD
    A[Timer Callback @ 20 Hz] --> B{FCU Connections Ready?}
    B -- No --> C[Suppress Publishing & Log Warning]
    B -- Yes --> D{First Leader Pose Received?}
    D -- No --> E[Wait for Leader Pose Stream]
    D -- Yes --> F{Pose Age > leader_timeout_sec?}
    F -- Yes --> G[Hold Last Valid Setpoint Position]
    F -- No --> H[Compute Body-Relative V-Offset]
    H --> I[Rotate Offset by Leader Yaw]
    I --> J[Apply Altitude Offset Buffer]
    J --> K[Publish to /followerX/setpoint_position/local]
```

---

## Detailed Parameter Reference

| Parameter | Type | Default | Description |
| :--- | :---: | :---: | :--- |
| `use_angle_config` | bool | `true` | When true, computes geometry via sweep angle and slant distance. |
| `formation_angle_deg` | double | `45.0` | Sweep angle in degrees off the negative longitudinal axis of the leader. |
| `formation_distance` | double | `4.5` | Straight-line slant distance in meters from leader to wing position. |
| `formation_side` | string | `left` / `right` | Designates wing assignment (inverts lateral offset sign). |
| `distance_behind` | double | `3.0` (alt_sep) / `5.0` (script_v) | Cartesian longitudinal distance behind leader (meters). Used if `use_angle_config=false`. |
| `side_offset` | double | `3.0` / `-3.0` | Cartesian lateral offset (positive = left, negative = right). Used if `use_angle_config=false`. |
| `altitude_offset` | double | `-2.0` (L) / `+2.0` (R) | Vertical offset from leader in meters (negative = below). |
| `publish_rate_hz` | double | `20.0` | Setpoint publishing frequency to MAVROS (Hz). |
| `leader_timeout_sec` | double | `1.0` | Maximum allowable time before leader pose is marked stale, triggering position hold. |
| `match_leader_yaw` | bool | `true` | When true, copies leader quaternion orientation to setpoint. |

---

## Safety Gating Mechanisms

The follower node enforces two critical safety gates:

1. **Connection Gating**:
   ```python
   if not (self._leader_connected and self._follower_connected):
       # Suppress setpoints until both flight controllers are communicating
       return
   ```
   Publishing setpoints into an unestablished link is suppressed, preventing command buildup or sudden jumps upon link establishment.

2. **Stale Pose Timeout**:
   ```python
   age = now - self._last_leader_stamp
   if age > self.leader_timeout:
       # Hold last known setpoint instead of computing with stale data
       self.pub_setpoint.publish(self._last_setpoint)
       return
   ```
   If telemetry packets are lost in transit over Wi-Fi, the follower freezes at its current position rather than extrapolating into unknown airspace.

---

<div align="center">

| [Previous: **03 - Software Setup**](README.md) | [**Documentation Roadmap**](../../README.md#documentation-roadmap) | [Next: **05 - Configuration Reference**](config.md) |
| :--- | :---: | ---: |

</div>

