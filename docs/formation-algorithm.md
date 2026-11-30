# Formation Control Algorithm & Kinematics

Mathematical formulation, coordinate transformations, and tracking kinematics governing the leader-follower V-formation stack.

---

## Coordinate Transformations

Formation setpoints are computed in the Leader's body frame and dynamically rotated into the local Cartesian navigation frame (`map` / `odom`).

```text
                    Leader Heading (Yaw = psi)
                               ^
                               |
                              (o) Leader [lx, ly, lz]
                             /   \
                            /     \
                           /       \
                          /  angle  \
                         /           \
                        /             \
                 (o) Follower L     (o) Follower R
                 (Left Wing)        (Right Wing)
```

### 1. Quaternion to Euler Heading
The leader orientation quaternion $(q_x, q_y, q_z, q_w)$ is converted to yaw angle $\psi$:

$$\psi = \text{atan2}\left(2(q_w q_z + q_x q_y), 1 - 2(q_y^2 + q_z^2)\right)$$

### 2. Body-Frame Offset Parameterization
Under angle-sweep configuration (`use_angle_config = true`):
- $\theta = \text{formation\_angle\_deg} \times \frac{\pi}{180}$ (Default: $45^\circ$)
- $d = \text{formation\_distance}$ (Default: $4.5\text{ m}$)
- $\text{sign} = +1.0$ for Left Wing, $-1.0$ for Right Wing

The body-relative offsets are:

$$d_{\text{behind}} = d \cdot \cos(\theta)$$

$$d_{\text{side}} = \text{sign} \cdot d \cdot \sin(\theta)$$

### 3. Local Cartesian Setpoint Generation
Rotating the offset vector by leader yaw $\psi$ and translating by leader position $(l_x, l_y, l_z)$:

$$x_{\text{setpoint}} = l_x - d_{\text{behind}} \cdot \cos(\psi) - d_{\text{side}} \cdot \sin(\psi)$$

$$y_{\text{setpoint}} = l_y - d_{\text{behind}} \cdot \sin(\psi) + d_{\text{side}} \cdot \cos(\psi)$$

$$z_{\text{setpoint}} = l_z + d_{\text{altitude\_offset}}$$

Where $d_{\text{altitude\_offset}}$ is configured as $-2.0\text{ m}$ for Follower L and $+2.0\text{ m}$ for Follower R.

<p align="center">
  <img src="media/3_drone_with_movements.gif" width="360" alt="Autonomous 3-Drone Formation Flight" />
  <br>
  <em>Field validation of dynamic V-formation kinematics: Follower L and Follower R continuously computing and tracking body-relative setpoints relative to the moving Leader.</em>
</p>

---

## Tracking Lag Analysis

During high-speed translation, a visible tracking lag exists between the leader aircraft and follower response.

### Root Cause: Pure Position-Driven Control
The current implementation streams target coordinates via `/followerX/setpoint_position/local`. In ArduCopter's position controller, position error $e_p$ is converted to a target velocity demand $v_{cmd}$ via proportional gain $P_{\text{pos}}$:

$$v_{cmd} = P_{\text{pos}} \cdot (x_{\text{setpoint}} - x_{\text{actual}})$$

When the leader translates at continuous velocity $v_{\text{leader}}$, a steady-state position tracking error $\Delta x$ is mathematically required to generate the velocity needed to match the leader:

$$\Delta x = \frac{v_{\text{leader}}}{P_{\text{pos}}}$$

### Optimization Roadmap: Velocity Feedforward
To eliminate tracking lag in future revisions:
1. Subscribe to leader velocity vector $(\dot{l}_x, \dot{l}_y, \dot{l}_z)$ via `/leader/local_position/velocity_local`.
2. Publish both target position and velocity feedforward directly into `/followerX/setpoint_raw/local` using MAVROS `PositionTarget` messages.
3. ArduCopter immediately tracks the leader velocity feedforward, reducing steady-state position error close to zero during constant velocity flight.

---

<div align="center">

| [Previous: **05 - Configuration Reference**](software/config.md) | [**Documentation Roadmap**](../README.md#documentation-roadmap) | [Next: **07 - Network & FastDDS**](network-setup.md) |
| :--- | :---: | ---: |

</div>

