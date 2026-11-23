# ArduPilot Drone Swarm - 3-Drone V-Formation System

[![ROS2 Humble](https://img.shields.io/badge/ROS2-Humble-blue.svg)](https://docs.ros.org/en/humble/)
[![ArduPilot](https://img.shields.io/badge/ArduPilot-Copter_4.x-green.svg)](https://ardupilot.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED.svg)](https://docs.docker.com/compose/)
[![Base Image](https://img.shields.io/badge/Companion_Image-ros2--imx500--rpi5-blueviolet.svg)](https://github.com/Abhinmadhu01/ros2-imx500-rpi5)
[![License](https://img.shields.io/badge/License-Apache_2.0-orange.svg)](LICENSE)
[![Field Tested](https://img.shields.io/badge/Status-Field_Tested-brightgreen.svg)]()

A leader-follower drone swarm system for 3 ArduPilot copters flying in V-formation. Each drone runs on its own companion computer (Raspberry Pi 5) inside Docker containers, communicating over ROS 2 Humble with FastDDS Discovery Server.

> **Status**: SITL-validated -> Field-tested -> Operational

---

## Table of Contents

- [Overview](#overview)
- [Companion Computer Base Image](#companion-computer-base-image)
- [Architecture](#architecture)
- [Hardware Requirements](#hardware-requirements)
- [Software Prerequisites](#software-prerequisites)
- [Repository Structure](#repository-structure)
- [Quick Start - SITL Simulation](#quick-start---sitl-simulation)
- [Quick Start - Field Deployment](#quick-start---field-deployment)
- [Formation Parameters](#formation-parameters)
- [Network Configuration](#network-configuration)
- [ROS 2 Topics and Namespacing](#ros-2-topics-and-namespacing)
- [Customization](#customization)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)
- [Acknowledgements](#acknowledgements)

---

## Overview

This system implements a **decentralised leader-follower formation** where:

| Role | Description |
|------|-------------|
| **Leader** | Flies a mission or is manually piloted. Publishes its local pose over ROS 2. |
| **Follower L** (Left wing) | Subscribes to the leader's pose and tracks a designated offset to the **left-rear**. |
| **Follower R** (Right wing) | Subscribes to the leader's pose and tracks a designated offset to the **right-rear**. |

The followers compute body-frame-relative setpoints at 20 Hz, rotating the offset vector by the leader's yaw heading so the V-shape is maintained regardless of flight direction.

### Key Features

- **V-Formation geometry**: Configurable via sweep angle and slant distance, or explicit X/Y Cartesian offsets.
- **Altitude separation**: Configurable vertical staggering to avoid prop-wash downwash and reduce collision risk.
- **Stale-pose holdover**: If the leader telemetry stream drops, followers hold their last known setpoint instead of drifting.
- **FCU connection gating**: Setpoints are only published once MAVROS confirms that both leader and follower flight controllers are connected.
- **Dockerized deployment**: Each drone runs its complete companion stack (MAVROS, formation nodes, discovery client) inside Docker Compose.
- **FastDDS Discovery Server**: Eliminates multicast discovery dependency over wireless ad-hoc and AP links.
- **SITL and Field configurations**: Dedicated compose setups to test in simulation and deploy directly to hardware.

---

## Companion Computer Base Image

All three drones utilize a custom Docker container image developed for Raspberry Pi 5 companion computers, hosted in:

**[Abhinmadhu01/ros2-imx500-rpi5](https://github.com/Abhinmadhu01/ros2-imx500-rpi5)**

This base image provides:
- **Ubuntu 22.04 LTS (Jammy ARM64)** optimized for Raspberry Pi 5.
- **ROS 2 Humble** with colcon and developer tooling.
- **MAVROS & GeographicLib** datasets pre-configured.
- **Sony IMX500 AI Camera** runtime and driver dependencies for optional onboard computer vision, object detection, and tagging. *(Note: The core swarm formation system is position-based and operates independently of the camera. The camera stack is an optional payload capability).*
- **FastDDS** client/server CLI tooling.

In the compose configurations, this image is tagged locally as `alien_image:swarm`. Because this image is not hosted on Docker Hub, users must clone [ros2-imx500-rpi5](https://github.com/Abhinmadhu01/ros2-imx500-rpi5) and build it locally. Refer to [docs/docker-image.md](docs/docker-image.md) for step-by-step build and transfer instructions.

---

## Architecture

```
+------------------------------------------------------------------+
|                        WiFi Network (192.168.0.x)                |
|                                                                  |
|   +-------------+    +-------------+    +-------------+          |
|   |  Leader Pi   |    | FollowerL Pi |    | FollowerR Pi |         |
|   | 192.168.0.50 |    | 192.168.0.x  |    | 192.168.0.x  |        |
|   |              |    |              |    |              |         |
|   | +----------+ |    | +----------+ |    | +----------+ |        |
|   | | FastDDS  | |    | | MAVROS   | |    | | MAVROS   | |        |
|   | |Discovery | |    | |followerL | |    | |followerR | |        |
|   | | Server   | |    | |          | |    | |          | |        |
|   | +----------+ |    | +----------+ |    | +----------+ |        |
|   | +----------+ |    | +----------+ |    | +----------+ |        |
|   | | MAVROS   | |    | |Formation | |    | |Formation | |        |
|   | | leader   | |    | | Node L   | |    | | Node R   | |        |
|   | |          |--+   | |          | |    | |          | |        |
|   | +----------+  |   | +----------+ |    | +----------+ |        |
|   |      |        |          ^                ^                  |
|   |      |        +----------+----------------+                  |
|   |   /dev/ttyACM0      /dev/ttyACM0     /dev/ttyACM0            |
|   |      |                   |                |                  |
|   |   +--+--+             +--+--+          +--+--+               |
|   |   | FCU |             | FCU |          | FCU |               |
|   |   |ID=50|             |ID=52|          |ID=51|               |
|   |   +-----+             +-----+          +-----+               |
|   +-------------+    +-------------+    +-------------+          |
+------------------------------------------------------------------+
```

---

## Hardware Requirements (Tested Specification)

| Item | Quantity | Tested Specification |
|------|----------|----------------------|
| Airframe | 3 | Holybro S500 Quadcopter frames |
| Autopilot | 3 | Cube series running ArduPilot Copter 4.x |
| Radio & RC | 3 | Herelink system (3 separate transmitters; 1 safety pilot / controller per drone) |
| Companion Computer | 3 | Raspberry Pi 5 (8GB) |
| Companion Power | 3 | 5V 5A BEC (dedicated step-down buck converter from main flight pack) |
| Flight Battery | 3 | 4S Pro Range LiPo battery |
| Telemetry Link / USB | 3 | USB data cable (`/dev/ttyACM0` at 921600 baud) |
| Wireless Network | 1 | TP-Link 5GHz WiFi Router (FastDDS Discovery Server on 192.168.0.50) |
| AI Camera (Optional) | 1-3 | Raspberry Pi AI Camera (Sony IMX500) |
| GCS Laptop | 1 | Running QGroundControl (MAVLink UDP 14550) |

---

## Software Prerequisites

| Component | Specification |
|-----------|---------------|
| Operating System | Ubuntu 22.04 LTS (64-bit ARM for Pi 5) |
| Container Runtime | Docker Engine 24.x+ and Docker Compose v2 |
| Base Image | `alien_image:swarm` from [ros2-imx500-rpi5](https://github.com/Abhinmadhu01/ros2-imx500-rpi5) |
| Middleware | eProsima FastDDS Discovery Server |
| Autopilot Firmware | ArduPilot Copter 4.3+ |

---

## Repository Structure

```
.
|-- README.md                          # Main project documentation
|-- LICENSE                            # Apache 2.0 license
|-- .gitignore                         # Build and temporary files exclusion
|-- .env.example                       # Network and device environment template
|-- docs/
|   |-- SITL_GUIDE.md                  # Simulation setup and verification
|   |-- FIELD_DEPLOYMENT.md            # Hardware deployment and pre-flight checklist
|   |-- NETWORK_SETUP.md               # FastDDS discovery server and network topology
|   |-- FORMATION_TUNING.md            # Formation geometry and parameter adjustments
|   `-- docker-image.md                # Base Docker image build and transfer guide
|
|-- Leader_drone/
|   |-- compose_swarm/                 # Field deployment compose
|   |-- compose_swarm_sitl/            # SITL simulation compose
|   `-- drone_swarm/                   # ROS 2 workspace (mav_com package)
|
|-- Follower_L/
|   |-- compose_swarm/                 # Field deployment compose
|   |-- compose_swarm_sitl/            # SITL simulation compose
|   `-- drone_swarm/                   # ROS 2 workspace (drone_formation, mav_com)
|
`-- Follower_r/
    |-- compose_swarm/                 # Field deployment compose
    |-- compose_swarm_sitl/            # SITL simulation compose
    |-- compose_taging/                # Camera capture and tagging pipeline
    `-- drone_swarm/                   # ROS 2 workspace (drone_formation, mav_com)
```

---

## Quick Start - SITL Simulation

Run a complete 3-drone swarm simulation on a local workstation:

### 1. Start Leader
```bash
cd Leader_drone/compose_swarm_sitl/
docker compose up
```

### 2. Start Follower L
```bash
cd Follower_L/compose_swarm_sitl/
docker compose up
```

### 3. Start Follower R
```bash
cd Follower_r/compose_swarm_sitl/
docker compose up
```

See [docs/SITL_GUIDE.md](docs/SITL_GUIDE.md) for detailed commands, MAVProxy takeoff instructions, and port mappings.

---

## Quick Start - Field Deployment

### Pre-Flight Parameter Verification
Ensure flight controllers have unique system IDs and matching baud rates:
- **Leader**: `SYSID_THISMAV = 50`, `SERIAL0_BAUD = 921600`
- **Follower L**: `SYSID_THISMAV = 52`, `SERIAL0_BAUD = 921600`
- **Follower R**: `SYSID_THISMAV = 51`, `SERIAL0_BAUD = 921600`

### Launch Swarm on Drones
On each companion computer, launch the container stack (ensure the volume mount path in `docker-compose.yaml` matches your local workspace directory):

```bash
# On Leader Pi (192.168.0.50)
cd ~/alien_ws/Leader_drone/compose_swarm/ && docker compose up -d

# On Follower L Pi
cd ~/alien_ws/Follower_L/compose_swarm/ && docker compose up -d

# On Follower R Pi
cd ~/alien_ws/Follower_r/compose_swarm/ && docker compose up -d
```

### Operational Flight Sequence
1. Take off the Leader drone to a stable hover at approximately 10 m altitude.
2. Take off both Follower drones simultaneously to hover altitude.
3. Switch both followers to GUIDED mode — they automatically ingress into their left and right V-formation slots.
4. Pilot the leader; followers maintain V-formation dynamically.

Refer to [docs/FIELD_DEPLOYMENT.md](docs/FIELD_DEPLOYMENT.md) for the complete field operating procedure.

---

## Formation Parameters

The formation geometry is dynamically configurable via ROS 2 parameters:

| Parameter | Type | Default (L / R) | Unit | Description |
|-----------|------|-----------------|------|-------------|
| `use_angle_config` | bool | `true` | - | Use angle and slant distance mode |
| `formation_angle_deg` | double | `45.0` | deg | Angle from leader longitudinal axis |
| `formation_distance` | double | `4.5` | m | Slant distance to follower wing |
| `formation_side` | string | `left` / `right` | - | Wing assignment |
| `altitude_offset` | double | `-2.0` / `+2.0` | m | Vertical offset from leader (negative = below) |
| `publish_rate_hz` | double | `20.0` | Hz | Local setpoint publish rate |
| `leader_timeout_sec` | double | `1.0` | s | Timeout threshold before holding position |
| `match_leader_yaw` | bool | `true` | - | Synchronize follower heading with leader |

Refer to [docs/FORMATION_TUNING.md](docs/FORMATION_TUNING.md) for tuning formulas and safety spacing considerations.

---

## Network Configuration

The system uses **FastDDS Discovery Server** over unicast UDP on port `11811` hosted on the Leader Pi (`192.168.0.50`).

```
ROS_DOMAIN_ID=42
ROS_DISCOVERY_SERVER=192.168.0.50:11811
```

> **Why FastDDS Discovery Server?**
> In standard ROS 2 setups, default DDS discovery uses UDP multicast. During field trials with consumer 5GHz access points (tested with TP-Link 5GHz routers), multicast packet bursts caused severe router buffer overflows, leading to connection dropouts and forcing the WiFi router to restart. Switching to FastDDS Discovery Server (unicast UDP) completely solved this, providing rock-solid wireless stability without multicast overhead.

For full routing instructions, client XML files, and custom subnet setup, see [docs/NETWORK_SETUP.md](docs/NETWORK_SETUP.md).

---

## ROS 2 Topics and Namespacing

| Topic | Type | Source | Target |
|-------|------|--------|--------|
| `/leader/state` | `mavros_msgs/State` | Leader MAVROS | Follower Nodes |
| `/leader/local_position/pose` | `geometry_msgs/PoseStamped` | Leader MAVROS | Follower Nodes |
| `/followerL/state` | `mavros_msgs/State` | Follower L MAVROS | Follower L Node |
| `/followerL/setpoint_position/local` | `geometry_msgs/PoseStamped` | Follower L Node | Follower L MAVROS |
| `/followerR/state` | `mavros_msgs/State` | Follower R MAVROS | Follower R Node |
| `/followerR/setpoint_position/local` | `geometry_msgs/PoseStamped` | Follower R Node | Follower R MAVROS |

---

## Extended Payload and Vision Capabilities

While the core swarm formation system operates purely on local EKF position states, each companion computer can simultaneously run advanced onboard vision and AI workloads enabled by the base image repository:

**[https://github.com/Abhinmadhu01/ros2-imx500-rpi5](https://github.com/Abhinmadhu01/ros2-imx500-rpi5)**

Working service definitions are provided in [Follower_r/compose_taging/docker-compose.yaml](Follower_r/compose_taging/docker-compose.yaml):

1. **Onboard AI Vision (Sony IMX500)**:
   - Run neural network inference directly on the sensor without loading the Raspberry Pi CPU (`camera_ros_publisher.py`).
2. **AprilTag Visual Localization**:
   - Run `apriltag_ros` to detect 16h5 AprilTag ground targets for high-precision visual landing and relative positioning.
3. **Live Low-Latency Video Streaming**:
   - Stream compressed H.264 video pipelines over UDP to ground stations via GStreamer (`gstream_pi_container`).
4. **Aerial Geo-Tagging and Capture**:
   - Trigger synchronous photo capture with MAVLink GPS/attitude EXIF embedding for mapping and survey applications.

---

## Flight Demonstration Media

<!-- Drop your field photos and GIFs into docs/media/ and link them here -->

- **Ground Staging**: [docs/media/ground_staging.jpg](docs/media/) — All 3 S500 drones staged 3m apart in V-formation before takeoff.
- **Flight Formation**: [docs/media/flight_formation.gif](docs/media/) — 3-drone V-formation tracking in the field.
- **QGroundControl Telemetry**: [docs/media/qgc_swarm_telemetry.png](docs/media/) — Simultaneous 3-drone telemetry map view.

---

## ArduPilot Parameter Backups

Pre-configured flight controller parameters for the Holybro S500 platform are located in:
**[config/ardupilot_params/](config/ardupilot_params/)**

---

## Customization

- **Scaling to N Drones**: Duplicate follower configurations, assign distinct `tgt_system` IDs in launch files, and configure offset angles accordingly.
- **Alternative Formations**: Set `use_angle_config=false` to configure custom line-abreast, trail, or echelon formations using Cartesian offsets.

---

## Troubleshooting

Refer to the troubleshooting tables in [docs/SITL_GUIDE.md](docs/SITL_GUIDE.md) and [docs/FIELD_DEPLOYMENT.md](docs/FIELD_DEPLOYMENT.md) for solutions to common issues including MAVROS heartbeat timeouts, FastDDS discovery failures, and GUIDED mode arming gating.

---

## Contributing

Pull requests are welcome. For major architectural changes or parameter additions, please open an issue first to discuss design.

---

## License

This project is licensed under the Apache License 2.0. See the [LICENSE](LICENSE) file for details.

---

## Acknowledgements

- Base Docker companion image: [Abhinmadhu01/ros2-imx500-rpi5](https://github.com/Abhinmadhu01/ros2-imx500-rpi5)
- [ArduPilot Project](https://ardupilot.org/)
- [MAVROS](https://github.com/mavlink/mavros)
- [eProsima FastDDS](https://www.eprosima.com/)
