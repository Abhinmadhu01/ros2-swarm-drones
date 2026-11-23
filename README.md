# 🛸 ArduPilot Drone Swarm — 3-Drone V-Formation System

[![ROS2 Humble](https://img.shields.io/badge/ROS2-Humble-blue.svg)](https://docs.ros.org/en/humble/)
[![ArduPilot](https://img.shields.io/badge/ArduPilot-Copter_4.x-green.svg)](https://ardupilot.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED.svg)](https://docs.docker.com/compose/)
[![License](https://img.shields.io/badge/License-Apache_2.0-orange.svg)](LICENSE)
[![Field Tested](https://img.shields.io/badge/Status-Field_Tested_✓-brightgreen.svg)]()

A **production-tested** leader–follower drone swarm system for 3 ArduPilot copters flying in V-formation. Each drone runs on its own companion computer (Raspberry Pi) inside Docker containers, communicating over ROS 2 Humble with FastDDS Discovery Server.

> **Status**: SITL-validated ✅ → Field-tested ✅ → Working in production ✅

---

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Hardware Requirements](#hardware-requirements)
- [Software Prerequisites](#software-prerequisites)
- [Repository Structure](#repository-structure)
- [Quick Start — SITL Simulation](#quick-start--sitl-simulation)
- [Quick Start — Field Deployment](#quick-start--field-deployment)
- [Formation Parameters](#formation-parameters)
- [Network Configuration](#network-configuration)
- [ROS 2 Topics & Namespacing](#ros-2-topics--namespacing)
- [Customization](#customization)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)
- [Acknowledgements](#acknowledgements)

---

## Overview

This system implements a **decentralised leader–follower formation** where:

| Role | Description |
|------|-------------|
| **Leader** | Flies a mission or is manually piloted. Publishes its pose over ROS 2. |
| **Follower L** (Left wing) | Subscribes to the leader's pose and maintains a configurable offset to the **left-rear**. |
| **Follower R** (Right wing) | Subscribes to the leader's pose and maintains a configurable offset to the **right-rear**. |

The followers compute body-frame-relative setpoints at 20 Hz, rotating the offset vector by the leader's yaw so the V-shape is preserved regardless of heading.

### Key Features

- **V-Formation geometry** — configurable via sweep angle + slant distance, or manual X/Y offsets
- **Altitude separation** — staggered heights to avoid prop-wash and reduce collision risk
- **Stale-pose holdover** — if the leader link drops, followers hold their last setpoint instead of drifting
- **FCU connection gating** — setpoints are only published once MAVROS confirms both leader and follower FCUs are connected
- **Fully Dockerised** — each drone's stack (MAVROS + formation node) runs inside `docker compose`
- **FastDDS Discovery Server** — eliminates multicast dependency; works over point-to-point WiFi
- **Separate SITL and field configs** — switch between simulation and real hardware with one compose file

---

## Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                        WiFi Network (192.168.0.x)                │
│                                                                  │
│   ┌─────────────┐    ┌─────────────┐    ┌─────────────┐         │
│   │  Leader Pi   │    │ FollowerL Pi │    │ FollowerR Pi │        │
│   │ 192.168.0.50 │    │ 192.168.0.x  │    │ 192.168.0.x  │       │
│   │              │    │              │    │              │        │
│   │ ┌──────────┐ │    │ ┌──────────┐ │    │ ┌──────────┐ │       │
│   │ │ FastDDS  │ │    │ │ MAVROS   │ │    │ │ MAVROS   │ │       │
│   │ │Discovery │ │    │ │followerL │ │    │ │followerR │ │       │
│   │ │ Server   │ │    │ │          │ │    │ │          │ │       │
│   │ └──────────┘ │    │ └──────────┘ │    │ └──────────┘ │       │
│   │ ┌──────────┐ │    │ ┌──────────┐ │    │ ┌──────────┐ │       │
│   │ │ MAVROS   │ │    │ │Formation │ │    │ │Formation │ │       │
│   │ │ leader   │─┼────┼▶│ Node L   │ │    │ │ Node R   │ │       │
│   │ │          │─┼────┼─┼──────────┼─┼────┼▶│          │ │       │
│   │ └──────────┘ │    │ └──────────┘ │    │ └──────────┘ │       │
│   │      │       │    │      │       │    │      │       │        │
│   │   /dev/ttyACM0   │   /dev/ttyACM0   │   /dev/ttyACM0        │
│   │      │       │    │      │       │    │      │       │        │
│   │   ┌──┴──┐    │    │   ┌──┴──┐    │    │   ┌──┴──┐    │       │
│   │   │ FCU │    │    │   │ FCU │    │    │   │ FCU │    │       │
│   │   │ID=50│    │    │   │ID=52│    │    │   │ID=51│    │       │
│   │   └─────┘    │    │   └─────┘    │    │   └─────┘    │       │
│   └─────────────┘    └─────────────┘    └─────────────┘         │
└──────────────────────────────────────────────────────────────────┘
```

**Data flow**: Leader MAVROS publishes `/leader/local_position/pose` → Follower nodes subscribe, compute offset setpoints → publish to `/followerX/setpoint_position/local` → MAVROS forwards to follower FCU as GUIDED-mode position targets.

---

## Hardware Requirements

| Item | Quantity | Notes |
|------|----------|-------|
| ArduPilot-compatible copter frame | 3 | Tested with quad-X frames |
| Flight controller (ArduPilot Copter) | 3 | Pixhawk / Cube series recommended |
| Companion computer (Raspberry Pi 4/5) | 3 | Running Ubuntu 22.04 (64-bit) |
| USB cable (FC ↔ companion) | 3 | Connects as `/dev/ttyACM0` |
| WiFi router / access point | 1 | All Pis on same subnet (192.168.0.x) |
| GCS laptop with QGroundControl | 1 | Optional, for monitoring |

---

## Software Prerequisites

| Software | Version | Purpose |
|----------|---------|---------|
| Docker + Docker Compose | 20.x+ | Container runtime |
| Docker image: `alien_image:swarm` | — | Pre-built image with ROS 2 Humble, MAVROS, ArduPilot SITL |
| ArduPilot firmware | Copter 4.x | Flashed on each FCU |
| QGroundControl | Latest | GCS (optional) |

> [!IMPORTANT]
> The Docker image `alien_image:swarm` must be built or pulled separately. It contains ROS 2 Humble, MAVROS, `mavros_msgs`, and Python 3 with `rclpy`. See [docs/docker-image.md](docs/docker-image.md) for build instructions.

---

## Repository Structure

```
.
├── README.md                          # ← You are here
├── LICENSE
├── .gitignore
├── docs/
│   ├── SITL_GUIDE.md                  # Detailed SITL simulation walkthrough
│   ├── FIELD_DEPLOYMENT.md            # Step-by-step field deployment guide
│   ├── NETWORK_SETUP.md               # WiFi and FastDDS configuration
│   ├── FORMATION_TUNING.md            # Formation parameter reference
│   └── docker-image.md               # How to build the Docker image
│
├── Leader_drone/                      # === LEADER COMPANION COMPUTER ===
│   ├── compose_swarm/
│   │   └── docker-compose.yaml        # Field deployment compose (real FCU)
│   ├── compose_swarm_sitl/
│   │   └── docker-compose.yaml        # SITL simulation compose
│   └── drone_swarm/                   # ROS 2 workspace
│       ├── super_client.xml           # FastDDS Discovery super-client config
│       └── src/
│           ├── mav_com/               # MAVROS launch & config package
│           │   ├── launch/
│           │   │   ├── leader_apm.launch        # Field launch
│           │   │   └── leader_apm_sitl.launch   # SITL launch
│           │   └── ...
│           └── drone_formation/       # (empty for leader — it doesn't follow)
│
├── Follower_L/                        # === LEFT FOLLOWER COMPANION ===
│   ├── compose_swarm/
│   │   └── docker-compose.yaml        # Field deployment compose
│   ├── compose_swarm_sitl/
│   │   └── docker-compose.yaml        # SITL simulation compose
│   └── drone_swarm/                   # ROS 2 workspace
│       ├── super_client.xml
│       └── src/
│           ├── mav_com/               # MAVROS launch & config
│           └── drone_formation/       # Formation control package
│               └── src/
│                   ├── followerL_script_v.py        # V-formation node
│                   └── followerL_altitude_sep.py    # Altitude-separated variant
│
└── Follower_r/                        # === RIGHT FOLLOWER COMPANION ===
    ├── compose_swarm_sitl/
    │   └── docker-compose.yaml        # SITL simulation compose
    ├── compose_taging/
    │   └── docker-compose.yaml        # Camera / geotagging compose (optional)
    └── drone_swarm/                   # ROS 2 workspace
        ├── super_client.xml
        └── src/
            ├── mav_com/               # MAVROS launch & config
            └── drone_formation/       # Formation control package
                └── src/
                    ├── followerR_script_v.py        # V-formation node
                    └── followerR_altitude_sep.py    # Altitude-separated variant
```

---

## Quick Start — SITL Simulation

Run the full 3-drone swarm in simulation on a single machine (or 3 separate machines).

### 1. Start the Leader (Terminal 1)

```bash
cd Leader_drone/compose_swarm_sitl/
docker compose up
```

This starts:
- **ArduPilot SITL** (sysid=1, instance 0, port 5760)
- **FastDDS Discovery Server** (192.168.0.50:11811)
- **MAVROS** (namespace: `/leader`)

### 2. Start Follower L (Terminal 2)

```bash
cd Follower_L/compose_swarm_sitl/
docker compose up
```

This starts:
- **ArduPilot SITL** (sysid=2, instance 1, port 5770)
- **MAVROS** (namespace: `/followerL`)

### 3. Start Follower R (Terminal 3)

```bash
cd Follower_r/compose_swarm_sitl/
docker compose up
```

This starts:
- **ArduPilot SITL** (sysid=3, instance 2, port 5780)
- **MAVROS** (namespace: `/followerR`)

### 4. Run Formation Scripts

In separate terminals for each follower:

```bash
# Follower L formation node
docker exec -it script_followerL bash -c \
  "source /opt/ros/humble/setup.bash && \
   cd /home/ros/drone_swarm && source install/setup.bash && \
   ros2 run drone_formation followerL_script_v.py"

# Follower R formation node
docker exec -it script_followerR bash -c \
  "source /opt/ros/humble/setup.bash && \
   cd /home/ros/drone_swarm && source install/setup.bash && \
   ros2 run drone_formation followerR_script_v.py"
```

### 5. Arm and Fly the Leader

Use QGroundControl or MAVProxy to arm the leader, switch to GUIDED mode, and issue waypoints. The followers will track automatically.

---

## Quick Start — Field Deployment

### Pre-flight Checklist

- [ ] All 3 Pis connected to same WiFi network
- [ ] FCUs connected via USB (`/dev/ttyACM0`) on each Pi
- [ ] ArduPilot sysids set correctly (Leader=50, FollowerL=52, FollowerR=51)
- [ ] `alien_image:swarm` Docker image present on all Pis
- [ ] GCS laptop on same network (optional)

### 1. Start Leader

```bash
ssh rpios5@<leader-ip>
cd ~/alien_ws/Leader_drone/compose_swarm/
docker compose up -d
```

### 2. Start Followers

```bash
# Follower L
ssh rpios5@<followerL-ip>
cd ~/alien_ws/Follower_L/compose_swarm/
docker compose up -d

# Follower R — use the SITL compose as template for field compose
ssh rpios5@<followerR-ip>
cd ~/alien_ws/Follower_r/compose_swarm/
docker compose up -d
```

### 3. Verify Connections

```bash
# On any machine with ROS 2 and the super_client.xml:
export FASTRTPS_DEFAULT_PROFILES_FILE=super_client.xml
ros2 topic list | grep -E "leader|follower"
```

You should see topics under `/leader/`, `/followerL/`, and `/followerR/` namespaces.

---

## Formation Parameters

The formation geometry is controlled by ROS 2 parameters on each follower node:

| Parameter | Default (L / R) | Description |
|-----------|-----------------|-------------|
| `formation_angle_deg` | 45.0 | Sweep angle off leader's centerline (degrees) |
| `formation_distance` | 4.5 m | Slant distance from leader to wing position |
| `formation_side` | `left` / `right` | Which wing this follower occupies |
| `altitude_offset` | -2.0 / +2.0 m | Vertical offset from leader (negative = below) |
| `publish_rate_hz` | 20.0 | Setpoint publish rate |
| `leader_timeout_sec` | 1.0 | Seconds before leader pose is considered stale |
| `match_leader_yaw` | `true` | Whether follower copies leader's heading |

**V-Formation diagram** (top-down view):

```
         Leader
          (•)
         / | \
       /   |   \
     45°   |   45°
    /      |      \
  (•)      |      (•)
 Foll-L    |    Foll-R
         4.5m
```

---

## Network Configuration

### IP Addressing (default)

| Device | IP | Role |
|--------|----|------|
| Leader Pi | 192.168.0.50 | Discovery server host |
| GCS Laptop | 192.168.0.107 (field) / 192.168.0.104 (SITL) | QGroundControl |

### FastDDS Discovery Server

All nodes connect to a centralised discovery server on the leader Pi. The connection is configured in `super_client.xml` and the `ROS_DISCOVERY_SERVER` environment variable.

```
ROS_DISCOVERY_SERVER=192.168.0.50:11811
ROS_DOMAIN_ID=42
```

> [!TIP]
> To change the discovery server IP, update **three** places:
> 1. `super_client.xml` → `<address>` field (in each drone's workspace)
> 2. `docker-compose.yaml` → `ROS_DISCOVERY_SERVER` env var
> 3. The discovery server container's host IP

---

## ROS 2 Topics & Namespacing

| Topic | Type | Publisher | Subscribers |
|-------|------|-----------|-------------|
| `/leader/state` | `mavros_msgs/State` | Leader MAVROS | FollowerL, FollowerR |
| `/leader/local_position/pose` | `geometry_msgs/PoseStamped` | Leader MAVROS | FollowerL, FollowerR |
| `/followerL/state` | `mavros_msgs/State` | FollowerL MAVROS | FollowerL node |
| `/followerL/setpoint_position/local` | `geometry_msgs/PoseStamped` | FollowerL node | FollowerL MAVROS |
| `/followerR/state` | `mavros_msgs/State` | FollowerR MAVROS | FollowerR node |
| `/followerR/setpoint_position/local` | `geometry_msgs/PoseStamped` | FollowerR node | FollowerR MAVROS |

---

## Customization

### Changing the Number of Drones

To add more followers:

1. Copy `Follower_L/` or `Follower_r/` as a template
2. Assign a unique sysid in the launch file (`tgt_system`)
3. Adjust formation parameters (`formation_side`, `formation_angle_deg`)
4. Create a new `docker-compose.yaml` with the correct namespace

### Changing Formation Shape

Switch from V-formation to line, diamond, etc. by setting `use_angle_config=False` and providing explicit `distance_behind` and `side_offset` values.

---

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| "Waiting for mavros connection" | FCU not connected or wrong `fcu_url` | Check USB cable, verify `/dev/ttyACM0` exists |
| "Leader pose stale" | Discovery server unreachable or leader not running | Check WiFi, verify discovery server is up |
| Followers don't move | FCU not in GUIDED mode | Switch follower FCUs to GUIDED mode |
| Topics not visible across drones | `super_client.xml` IP mismatch | Ensure all `super_client.xml` files point to leader IP |
| Setpoint stream rate too low | Default MAVROS stream rate | Run: `ros2 service call /mavros/set_stream_rate mavros_msgs/srv/StreamRate "{stream_id: 0, message_rate: 10, on_off: true}"` |

---

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-change`)
3. Commit with meaningful messages
4. Open a pull request

---

## License

This project is licensed under the **Apache License 2.0**. See [LICENSE](LICENSE) for details.

---

## Acknowledgements

- [ArduPilot](https://ardupilot.org/) — Open-source autopilot
- [MAVROS](https://github.com/mavlink/mavros) — MAVLink-to-ROS 2 bridge
- [ROS 2 Humble](https://docs.ros.org/en/humble/) — Robot Operating System
- [eProsima FastDDS](https://www.eprosima.com/index.php/products-all/eprosima-fast-dds) — DDS middleware with Discovery Server

