# SITL Simulation Guide

Step-by-step instructions for running the 3-drone V-formation swarm inside ArduPilot Software-In-The-Loop (SITL) simulation.

---

## Prerequisites

- Docker Engine and Docker Compose v2.
- Companion base image `alien_image:swarm` available locally (from [ros2-imx500-rpi5](https://github.com/Abhinmadhu01/ros2-imx500-rpi5)).
- ArduPilot simulation tools.

---

## Simulation Architecture

When running SITL on a single development workstation, `network_mode: host` allows all containers to communicate on localhost:
- **Leader**: SITL instance 0, sysid=1, TCP 5760.
- **Follower L**: SITL instance 1, sysid=2, TCP 5770.
- **Follower R**: SITL instance 2, sysid=3, TCP 5780.
- **FastDDS Discovery Server**: Port 11811.

---

## Execution Steps

### Step 1: Start Leader Stack (Terminal 1)

```bash
cd Leader_drone/compose_swarm_sitl/
docker compose up
```

Containers launched:
- `ardupilot_sitl`: ArduCopter instance 0 (sysid=1)
- `discovery_server`: FastDDS discovery server on 11811
- `mavros_leader`: MAVROS instance under namespace `/leader`

### Step 2: Start Follower L Stack (Terminal 2)

```bash
cd Follower_L/compose_swarm_sitl/
docker compose up
```

Containers launched:
- `ardupilot_sitl`: ArduCopter instance 1 (sysid=2)
- `mavros_followerL`: MAVROS instance under namespace `/followerL`

### Step 3: Start Follower R Stack (Terminal 3)

```bash
cd Follower_r/compose_swarm_sitl/
docker compose up
```

Containers launched:
- `ardupilot_sitl`: ArduCopter instance 2 (sysid=3)
- `mavros_followerR`: MAVROS instance under namespace `/followerR`

### Step 4: Run Formation Controllers

On Follower L:
```bash
docker exec -it script_followerL bash -c \
  "source /opt/ros/humble/setup.bash && \
   cd /home/ros/drone_swarm && source install/setup.bash && \
   ros2 run drone_formation followerL_script_v.py"
```

On Follower R:
```bash
docker exec -it script_followerR bash -c \
  "source /opt/ros/humble/setup.bash && \
   cd /home/ros/drone_swarm && source install/setup.bash && \
   ros2 run drone_formation followerR_script_v.py"
```

### Step 5: Mission Execution

Connect QGroundControl to UDP port 14550:
1. Arm and take off the Leader drone to 10m in GUIDED mode.
2. Arm and switch Follower L and Follower R to GUIDED mode.
3. Command the Leader to translate across waypoints; the followers will adjust their setpoints to hold the 45-degree V-formation with vertical offset.

---

## SITL Port Map

| Vehicle | SITL Instance | System ID | FCU Port (TCP) | MAVLink GCS Port |
|---------|---------------|-----------|----------------|------------------|
| Leader | 0 | 1 | 5760 | UDP 14550 |
| Follower L | 1 | 2 | 5770 | UDP 14550 |
| Follower R | 2 | 3 | 5780 | UDP 14550 |
