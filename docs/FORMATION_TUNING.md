# Formation Tuning Guide

How to adjust the V-formation shape, spacing, and behaviour.

## Formation Geometry

The formation is defined relative to the leader's body frame. Each follower computes its position as an offset from the leader, rotated by the leader's yaw heading.

### Method 1: Angle + Distance (Recommended)

Set `use_angle_config=True` (default) and configure:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `formation_angle_deg` | Sweep angle off the leader's forward axis | 45.0° |
| `formation_distance` | Straight-line distance from leader to wing position | 4.5 m |
| `formation_side` | `'left'` or `'right'` | Depends on follower |

The node computes:
- `distance_behind = formation_distance × cos(angle)`
- `side_offset = formation_distance × sin(angle)`

```
              Leader heading →
                 (•)
                / | \
              /   |   \
         angle°   |   angle°
           /      |      \
         (•)   distance  (•)
        Left              Right
```

### Method 2: Manual X/Y Offsets

Set `use_angle_config=False` and configure:

| Parameter | Description | Default (L / R) |
|-----------|-------------|-----------------|
| `distance_behind` | Meters behind the leader (body-frame X) | 3.0 |
| `side_offset` | Meters to the side (positive = left, negative = right) | +3.0 / -3.0 |

## Altitude Separation

| Parameter | Description | Default (L / R) |
|-----------|-------------|-----------------|
| `altitude_offset` | Vertical offset from leader in meters | -2.0 / +2.0 |

- **Negative** = fly below leader (recommended for left wing to avoid downwash)
- **Positive** = fly above leader
- Staggered altitude is a **safety feature** — it maintains a vertical buffer even if lateral tracking overshoots

## Timing Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `publish_rate_hz` | 20.0 | Setpoint update rate. Higher = smoother tracking, more CPU. |
| `leader_timeout_sec` | 1.0 | If no leader pose received for this long, hold last setpoint. |

## Yaw Matching

| Parameter | Default | Description |
|-----------|---------|-------------|
| `match_leader_yaw` | `true` | If true, followers copy the leader's heading. If false, followers face forward (yaw = 0). |

## Example Configurations

### Tight V-Formation (competition style)
```
formation_angle_deg: 30.0
formation_distance: 3.0
altitude_offset: -1.0 / +1.0
```

### Wide V-Formation (safe for field testing)
```
formation_angle_deg: 45.0
formation_distance: 6.0
altitude_offset: -2.0 / +2.0
```

### Echelon (line offset)
```
use_angle_config: false
distance_behind: 5.0
side_offset: 3.0 / -3.0
altitude_offset: 0.0
```

### Trail Formation (follow the leader)
```
use_angle_config: false
distance_behind: 5.0
side_offset: 0.0
altitude_offset: -1.0 / -2.0
```

## Modifying Parameters at Runtime

You can change ROS 2 parameters at runtime (note: the current nodes need a restart to pick up new values, unless you add a parameter callback):

```bash
ros2 param set /follower_l_node formation_angle_deg 30.0
```

## Safety Considerations

1. **Start with wide spacing** (6+ meters) and reduce gradually
2. **Always maintain altitude separation** — it's your best collision avoidance
3. **Test in SITL first** before changing parameters on real hardware
4. **Monitor leader pose age** — the node logs warnings when the leader link is stale

