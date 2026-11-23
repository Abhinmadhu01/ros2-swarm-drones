# Formation Tuning Guide

Guide to calculating, tuning, and adjusting V-formation geometry and tracking parameters.

---

## Coordinate Frames and Geometry

The formation is defined in the body frame of the Leader vehicle. As the leader turns, the follower positions rotate about the leader's Z-axis to maintain the V-geometry.

```
                    Leader Heading (X_body)
                             ^
                             |
                            (o) Leader
                           /   \
                          /     \
                         /       \
                        /  angle  \
                       /           \
                      /             \
               (o) Follower L     (o) Follower R
               (Left Wing)        (Right Wing)
```

---

## Available Formation Node Variants

Inside `drone_formation/src/`, two node implementations are provided:

1. **`followerX_script_v.py` (Planar V-Formation)**:
   - Configures fixed Cartesian horizontal offsets (`distance_behind = 5.0m`, `side_offset = ±5.0m`).
   - Keeps both followers at the exact same altitude as the leader (`altitude_offset = 0.0m`).
   - Used as the baseline field-tested launch script in `docker-compose.yaml`.

2. **`followerX_altitude_sep.py` (Staggered V-Formation with Angle Parameterization)**:
   - Introduces angle-based sweep geometry (`formation_angle_deg = 45.0°`, `formation_distance = 4.5m`).
   - Adds vertical altitude separation (`altitude_offset = -2.0m` for Left wing, `+2.0m` for Right wing).
   - Recommended for high-speed dynamic tracking to prevent downwash turbulence and provide a vertical collision safety cushion.

---

## Configuration Modes

### 1. Angle and Slant Distance Mode (Recommended)

Set `use_angle_config=true` (default):

- `formation_angle_deg`: Sweep angle in degrees measured from the negative longitudinal axis. Default: `45.0`.
- `formation_distance`: Direct slant distance in meters from leader to follower position. Default: `4.5`.
- `formation_side`: `'left'` or `'right'`.

Equations evaluated by the node:
```
distance_behind = formation_distance * cos(formation_angle_rad)
side_offset     = sign * formation_distance * sin(formation_angle_rad)
```
Where `sign = +1.0` for left wing, and `-1.0` for right wing.

### 2. Explicit Cartesian Offset Mode

Set `use_angle_config=false`:

- `distance_behind`: Positive scalar distance behind the leader (meters).
- `side_offset`: Signed lateral offset (positive = left, negative = right).

---

## Altitude Buffer

- `altitude_offset`: Vertical offset in meters relative to the leader altitude.
  - Follower L default: `-2.0` m (2 meters below leader).
  - Follower R default: `+2.0` m (2 meters above leader).

> Staggered altitude provides a safety layer during dynamic maneuvers, preventing physical mid-air collisions if lateral tracking bandwidth is momentarily exceeded.

---

## Safety and Tracking Limits

| Parameter | Default | Description |
|-----------|---------|-------------|
| `publish_rate_hz` | `20.0` | Setpoint publishing frequency to MAVROS |
| `leader_timeout_sec` | `1.0` | Maximum time allowed before leader pose is marked stale |
| `match_leader_yaw` | `true` | When true, followers align their heading to match leader yaw |

---

## Tracking Lag Analysis and Performance Notes

During flight testing, a visible tracking lag occurs between the Leader vehicle's movements and the Follower response. 

### Why the Lag Occurs
1. **Position-Only Control Loop**:
   - The current formation node publishes pure position targets (`/followerX/setpoint_position/local`).
   - In ArduPilot's GUIDED mode controller, position error is converted to velocity demands via proportional position gain (`PSC_POSXY_P`). Without feedforward velocity, the position controller inherently trails a continuously moving target by a tracking distance proportional to velocity.
2. **Telemetry Pipeline Latency**:
   - Leader EKF estimation -> Leader MAVROS serialization -> DDS Discovery Server UDP transit -> Follower ROS 2 subscriber -> Setpoint calculation (20 Hz) -> Follower MAVROS -> FCU serial UART link (921600 baud).
   - This cumulative latency contributes a minor delay (estimated 50-100 ms).

### Recommended Future Optimizations
1. **Velocity Feedforward**:
   - Subscribe to the leader velocity (`/leader/local_position/velocity_local` or `mavros_msgs/PositionTarget`).
   - Publish both position setpoint and leader velocity feedforward into `/followerX/setpoint_raw/local`.
   - Velocity feedforward enables the flight controller to anticipate motion and reduces tracking lag close to zero.
2. **Trajectory Prediction**:
   - Use a simple kinematic motion model (constant velocity or Kalman extrapolation) to project the leader's pose forward in time by the estimated round-trip communication delay.
3. **Smooth Cornering**:
   - Avoid aggressive high-speed yaw reversals; fly curved or loiter transitions to allow followers to maintain geometric alignment smoothly.
