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

### 7. Flight Operation
1. Arm and take off the Leader drone in LOITER or AUTO mode to the desired altitude.
2. Ensure both followers have acquired their local position origin.
3. Switch follower flight controllers to GUIDED mode.
4. As the leader maneuvers, follower nodes will stream local position setpoints at 20 Hz to maintain the V-formation.

### 8. Landing Procedure
1. Command the Leader drone to land (LAND or RTL mode).
2. Command the follower drones to LAND or RTL mode.

---

## Shutdown

```bash
# Run on each drone
docker compose down
```
