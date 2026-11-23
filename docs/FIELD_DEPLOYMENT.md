# Field Deployment Guide

Step-by-step guide for deploying the 3-drone swarm on real hardware.

> ⚠️ **SAFETY WARNING**: Always have a safety pilot with RC override for each drone. Test in an open area away from people. Follow all local drone regulations.

## Hardware Setup

### Per-Drone Assembly

Each drone requires:
1. **Flight Controller** (ArduPilot Copter) with unique sysid configured
2. **Companion Computer** (Raspberry Pi 4/5) running Ubuntu 22.04
3. **USB connection** between FC and Pi (`/dev/ttyACM0`)
4. **WiFi** connection to the swarm network

### ArduPilot Configuration

Set these parameters on each flight controller:

| Parameter | Leader | Follower L | Follower R |
|-----------|--------|------------|------------|
| `SYSID_THISMAV` | 50 | 52 | 51 |
| `SERIAL0_BAUD` | 921600 | 921600 | 921600 |
| `SR0_POSITION` | 10 | 10 | 10 |
| `SR0_EXTRA1` | 10 | 10 | 10 |

### Network Setup

1. Configure a WiFi router/access point
2. Assign static IPs to each Pi:
   - Leader: `192.168.0.50`
   - Follower L: pick a static IP
   - Follower R: pick a static IP
3. Verify all Pis can ping each other

## Deployment Steps

### 1. SSH into Leader Pi and Start

```bash
ssh rpios5@192.168.0.50
cd ~/alien_ws/Leader_drone/compose_swarm/
docker compose up -d
```

### 2. SSH into Follower L Pi and Start

```bash
ssh rpios5@<followerL-ip>
cd ~/alien_ws/Follower_L/compose_swarm/
docker compose up -d
```

### 3. SSH into Follower R Pi and Start

```bash
ssh rpios5@<followerR-ip>
cd ~/alien_ws/Follower_r/compose_swarm/
docker compose up -d
```

### 4. Verify MAVROS Connections

```bash
docker logs mavros_leader 2>&1 | grep "CON:"
docker logs mavros_followerL 2>&1 | grep "CON:"
docker logs mavros_followerR 2>&1 | grep "CON:"
```

All should show `CON: Got HEARTBEAT`.

### 5. Set Stream Rates (if needed)

```bash
ros2 service call /mavros/set_stream_rate mavros_msgs/srv/StreamRate \
  "{stream_id: 0, message_rate: 10, on_off: true}"
```

### 6. Pre-flight Checks

- [ ] All MAVROS nodes connected
- [ ] Leader publishing `/leader/local_position/pose`
- [ ] Follower nodes printing `[followerL] started...` / `[followerR] started...`
- [ ] GPS fix on all drones
- [ ] Battery voltage adequate
- [ ] RC transmitter bound and failsafe configured

### 7. Fly

1. Arm the leader via GCS or RC
2. Take off the leader to desired altitude
3. The formation nodes will begin streaming setpoints once both leader and follower MAVROS connections are confirmed
4. Switch follower FCUs to **GUIDED** mode — they will follow the setpoints
5. Fly the leader — followers maintain V-formation

### 8. Landing

1. Command leader to land (RTL or LAND mode)
2. Once leader is on ground, switch followers to LAND or RTL

## Stopping the System

```bash
# On each Pi
docker compose down
```

