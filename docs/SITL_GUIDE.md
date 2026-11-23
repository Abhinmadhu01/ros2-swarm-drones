# SITL Simulation Guide

Step-by-step walkthrough for running the 3-drone V-formation swarm in ArduPilot SITL.

## Prerequisites

- Docker & Docker Compose installed
- `alien_image:swarm` Docker image available
- All compose files from this repository

## Network for SITL

When running all three drones on a **single machine**, `network_mode: host` means all containers share the host's network stack. The FastDDS Discovery Server at `192.168.0.50:11811` must resolve to your machine — either set your host's IP to `192.168.0.50` or update the discovery server address in all config files.

### Changing the Discovery Server IP

1. Edit every `super_client.xml`:
   ```xml
   <address>YOUR_IP_HERE</address>
   ```

2. Edit every `docker-compose.yaml`:
   ```yaml
   - ROS_DISCOVERY_SERVER=YOUR_IP_HERE:11811
   ```

## Step-by-Step

### Step 1: Start the Leader Stack

```bash
cd Leader_drone/compose_swarm_sitl/
docker compose up
```

**What starts:**
| Container | Purpose |
|-----------|---------|
| `ardupilot_sitl` | ArduCopter SITL, sysid=1, instance 0, TCP 5760 |
| `discovery_server` | FastDDS Discovery Server on port 11811 |
| `mavros_leader` | MAVROS node, namespace `/leader` |

Wait until you see MAVROS log: `CON: Got HEARTBEAT`.

### Step 2: Start Follower L Stack

```bash
cd Follower_L/compose_swarm_sitl/
docker compose up
```

**What starts:**
| Container | Purpose |
|-----------|---------|
| `ardupilot_sitl` | ArduCopter SITL, sysid=2, instance 1, TCP 5770 |
| `mavros_followerL` | MAVROS node, namespace `/followerL` |
| `script_followerL` | Formation node (`followerL_script_v.py`) |

### Step 3: Start Follower R Stack

```bash
cd Follower_r/compose_swarm_sitl/
docker compose up
```

**What starts:**
| Container | Purpose |
|-----------|---------|
| `ardupilot_sitl` | ArduCopter SITL, sysid=3, instance 2, TCP 5780 |
| `mavros_followerR` | MAVROS node, namespace `/followerR` |

### Step 4: Verify Everything is Running

```bash
# Check all containers
docker ps

# Check ROS 2 topics (from any container or host with ROS 2)
export FASTRTPS_DEFAULT_PROFILES_FILE=/path/to/super_client.xml
ros2 topic list
```

Expected topics include:
```
/leader/state
/leader/local_position/pose
/followerL/state
/followerL/setpoint_position/local
/followerR/state
/followerR/setpoint_position/local
```

### Step 5: Fly the Leader

Using MAVProxy or QGroundControl connected to `udp:192.168.0.104:14550`:

```
# In MAVProxy
mode guided
arm throttle
takeoff 10
# Navigate to waypoints — followers will track
```

## SITL Port Mapping

| Drone | SITL Instance | FCU Port (TCP) | MAVLink sysid |
|-------|---------------|----------------|---------------|
| Leader | 0 | 5760 | 1 |
| Follower L | 1 | 5770 | 2 |
| Follower R | 2 | 5780 | 3 |

## Troubleshooting

### SITL won't start
- Check that the `ardupilot` volume mount path exists
- Ensure no other SITL instances are using the same ports

### MAVROS can't connect to SITL
- SITL starts on `tcp://127.0.0.1:XXXX` — verify the port in the launch file matches
- Wait for SITL to fully boot before MAVROS starts (the compose files include `sleep 10`)

### Topics not visible across containers
- Verify `ROS_DISCOVERY_SERVER` is set identically in all containers
- Verify `ROS_DOMAIN_ID=42` is set in all containers
- Check that `super_client.xml` has the correct discovery server IP

