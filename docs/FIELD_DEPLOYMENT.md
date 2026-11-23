# Field Deployment Guide

Step-by-step procedures for deploying the 3-drone swarm system on physical hardware.

> [!WARNING]
> SAFETY WARNING: Always maintain individual RC manual override for each drone with dedicated safety pilots. Conduct tests in an open, cleared area in compliance with local aviation regulations.

---

## Hardware Setup

### Per-Drone Assembly
Each drone requires:
1. Multirotor flight controller running ArduPilot Copter.
2. Companion computer (Raspberry Pi 5) running Ubuntu 22.04 with Docker installed.
3. USB data cable connecting the flight controller USB port to the Raspberry Pi 5 (`/dev/ttyACM0`).
4. High-gain WiFi antenna or onboard connection to the swarm access point.

### Autopilot Parameter Configuration
Configure the following parameters via Mission Planner or QGroundControl on each flight controller:

| Parameter | Leader | Follower L | Follower R | Notes |
|-----------|--------|------------|------------|-------|
| `SYSID_THISMAV` | 50 | 52 | 51 | Unique MAVLink system ID |
| `SERIAL0_BAUD` | 921600 | 921600 | 921600 | High baud rate for USB MAVLink |
| `SR0_POSITION` | 10 | 10 | 10 | 10 Hz position telemetry stream |
| `SR0_EXTRA1` | 10 | 10 | 10 | 10 Hz attitude telemetry stream |

### Network Setup
1. Deploy a 5GHz wireless access point.
2. Assign static IP addresses:
   - Leader Pi: `192.168.0.50`
   - Follower L Pi: `192.168.0.x`
   - Follower R Pi: `192.168.0.x`
   - GCS Computer: `192.168.0.107`
3. Verify ping reachability between all nodes.

### Ground Staging Layout and Collision Prevention

Proper staging on the ground prior to takeoff is critical:

1. **Pre-Staged V-Formation Layout**:
   - Place the three drones on the ground in an approximate V-formation spaced approximately **3 meters apart**.
   - **CRITICAL SAFETY RULE**: Follower L **must** be placed on the left wing, and Follower R **must** be placed on the right wing relative to the intended forward flight heading.
   - **DO NOT SWAP WINGS**: If Follower L is inadvertently placed on the right and Follower R on the left, their trajectories will cross when switched to GUIDED mode, causing an imminent mid-air collision during ingress!

```
                      Leader (SysID 50)
                             [ ]
                            /   \
                           /     \
                         3m       3m
                         /         \
                       [ ]         [ ]
                 Follower L       Follower R
                 (SysID 52)       (SysID 51)
```

2. **EKF Coordinate Origins**:
   - Each drone initializes its own local EKF origin independently upon acquiring GPS lock on the ground.
   - Pre-staging them ~3 meters apart in the correct relative geometry ensures that when GUIDED mode is engaged, the translation required for ingress is small, direct, and avoids path crossings.

3. **RC Transmitters (3 Dedicated Units)**:
   - Use **three separate RC transmitters** (e.g., Herelink units), one bound to each drone.
   - The pilot flies the Leader drone with RC Transmitter 1.
   - Dedicated safety operators hold Transmitters 2 and 3 for Follower L and Follower R. If any unexpected motion occurs, switching the flight mode switch to **LOITER** or **ALT_HOLD** instantly overrides MAVROS GUIDED control.

### 4. Adjust Workspace Volume Mounts (If Needed)
In the provided `docker-compose.yaml` files, the host path `/home/rpios5/alien_ws/drone_swarm` corresponds to the development setup on Raspberry Pi OS:
```yaml
volumes:
  - /home/rpios5/alien_ws/drone_swarm:/home/ros/drone_swarm/:rw
```
If your username or workspace directory is different on your Raspberry Pi, update this path to your local directory (e.g., `/home/<your-user>/<your-path>/drone_swarm`) or use relative paths before starting the containers.

---

## Deployment Steps

### 1. Launch Leader Stack
```bash
ssh rpios5@192.168.0.50
cd ~/alien_ws/Leader_drone/compose_swarm/
docker compose up -d
```

### 2. Launch Follower L Stack
```bash
ssh rpios5@<followerL-ip>
cd ~/alien_ws/Follower_L/compose_swarm/
docker compose up -d
```

### 3. Launch Follower R Stack
```bash
ssh rpios5@<followerR-ip>
cd ~/alien_ws/Follower_r/compose_swarm/
docker compose up -d
```

### 4. Verify MAVROS Telemetry Link
Verify that each MAVROS node has connected to its flight controller:

```bash
docker logs mavros_leader 2>&1 | grep "CON:"
docker logs mavros_followerL 2>&1 | grep "CON:"
docker logs mavros_followerR 2>&1 | grep "CON:"
```

Expected output: `CON: Got HEARTBEAT`.

### 5. Verify Stream Rate Configuration
If position streams are below 10 Hz, invoke the stream rate service:

```bash
ros2 service call /mavros/set_stream_rate mavros_msgs/srv/StreamRate \
  "{stream_id: 0, message_rate: 10, on_off: true}"
```

### 6. Pre-Flight Verification Checklist
- [ ] All 3 companion computers online and reachable via ping.
- [ ] MAVROS nodes showing active heartbeat.
- [ ] Leader pose topic active (`/leader/local_position/pose`).
- [ ] Both follower nodes logging startup parameters.
- [ ] 3D GPS lock acquired on all three flight controllers.
- [ ] RC link verified with instant manual mode override tested.

### 7. Flight Operation and Takeoff Sequence

Execute the following sequential flight procedure:

1. **Leader Takeoff (Phase 1)**:
   - Arm and take off the **Leader drone** in LOITER or ALT_HOLD mode.
   - Climb to an operational hover altitude of approximately **10 meters** and verify stable hover.
   - Confirm in QGroundControl that the leader local position telemetry (`/leader/local_position/pose`) is active and steady.

2. **Followers Takeoff (Phase 2)**:
   - Arm and take off both **Follower L and Follower R simultaneously** in LOITER or ALT_HOLD mode to hover altitude.
   - Allow both followers to establish steady hover and acquire their local EKF origin.

3. **Engage Autonomous Formation (Phase 3)**:
   - Switch both follower flight controllers into **GUIDED mode** via RC flight mode switches or QGroundControl.
   - Once GUIDED mode is active, the formation nodes automatically begin streaming local position setpoints at 20 Hz.
   - Both followers will automatically translate from their hover spots into their respective assigned positions (Follower L to the left-rear wing, Follower R to the right-rear wing).

4. **Swarm Manoeuvring (Phase 4)**:
   - Pilot or command the Leader drone along desired flight paths, waypoints, or manual maneuvers.
   - As the Leader translates and yaws, both followers will dynamically adjust their position setpoints in real-time to preserve the 45-degree V-formation geometry.

### 8. Landing Procedure
1. Disengage formation by switching both follower drones from GUIDED mode to **LOITER**, **LAND**, or **RTL**.
2. Command the Leader drone to land (LAND or RTL mode).
3. Land both followers safely. In emergency conditions, manual RC flight mode switch overrides GUIDED mode immediately.

---

## Shutdown

```bash
# Run on each drone
docker compose down
```
