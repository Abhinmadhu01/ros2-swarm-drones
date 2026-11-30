# SITL Multi-Drone Simulation Guide

Comprehensive step-by-step guide for setting up, configuring, and executing the 3-drone autonomous swarm inside ArduPilot Software-In-The-Loop (SITL) simulation across distributed companion computers (Raspberry Pi 5 / Pi 4) or a single developer workstation.

> [!IMPORTANT]
> **Simulation-First Rule**: Always conduct complete end-to-end multi-vehicle SITL simulation and verify topic publish frequencies before staging or powering physical quadcopters in the field.

---

## 1. Simulation Architectures

The swarm simulation can be deployed in two operational topologies:

### Topology A: Distributed Multi-Pi SITL (Recommended)
Each of the 3 aircraft is represented by a physical Raspberry Pi 5 (or Pi 4) companion computer connected to a common 5 GHz wireless router. Each Pi runs its own containerized ArduCopter SITL instance and MAVROS node:

```text
                       5GHz Wireless Router (192.168.0.1)
                                      |
         +----------------------------+----------------------------+
         |                            |                            |
   Leader Pi 5 / 4             Follower L Pi 5 / 4          Follower R Pi 5 / 4
   192.168.0.50                 192.168.0.52                 192.168.0.51
   - ArduCopter SITL (Inst 0)   - ArduCopter SITL (Inst 1)   - ArduCopter SITL (Inst 2)
   - SysID: 1                   - SysID: 2                   - SysID: 3
   - FastDDS Server (:11811)    - FastDDS Super-Client       - FastDDS Super-Client
   - MAVROS (/leader)           - MAVROS (/followerL)        - MAVROS (/followerR)
         |                            |                            |
         +----------------------------+----------------------------+
                                      |
                           Single Common GCS Laptop
                          192.168.0.107 (UDP: 14550)
                          (Multi-Vehicle QGroundControl)
```

### Topology B: Single Workstation Multi-Instance SITL
All three instances run concurrently on one Linux workstation using Docker containers in `network_mode: "host"` with separated port mappings:

| Vehicle | Instance | System ID | FCU Port (TCP) | GCS MAVLink Port | Compose Directory |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Leader** | 0 | 1 | `5760` | `udp:14550` | `Leader_drone/compose_swarm_sitl/` |
| **Follower L** | 1 | 2 | `5770` | `udp:14550` | `Follower_L/compose_swarm_sitl/` |
| **Follower R** | 2 | 3 | `5780` | `udp:14550` | `Follower_r/compose_swarm_sitl/` |

---

## 2. Base OS, Image & Package Prerequisites

### Raspberry Pi 5
Install and load the `ros2-imx500-rpi5` Docker image (tagged `ros2-imx500-rpi5:swarm` or `ros2-imx500-rpi5:base`) on all 3 Pi 5 companion computers:
- Refer to [docs/docker-image.md](docker-image.md) for build, compression (`docker save`), and transfer (`docker load`) commands.

### Raspberry Pi 4 or Bare-Metal Workstation
If using Raspberry Pi 4 or setting up a native Linux environment without pre-baked images:
- Refer to **[docs/package-installation.md](package-installation.md)** for detailed installation and verification commands for ROS 2 Humble, MAVROS, GeographicLib datasets, FastDDS tools, and ArduPilot SITL.
- If customizing your own Docker image, instructions for embedding these layers into the Dockerfile are also provided in that guide.

---

## 3. Install & Verify ArduPilot SITL

ArduPilot SITL must be compiled and verified before launching multi-drone orchestration.

1. **Install Prerequisites**:
   Follow official ArduPilot documentation to clone and build:
   ```bash
   git clone --recurse-submodules https://github.com/ArduPilot/ardupilot.git
   cd ardupilot
   Tools/environment_install/install-prereqs-ubuntu.sh -y
   source ~/.profile && source ~/.bashrc
   ./waf configure --board sitl
   ./waf copter
   ```

2. **Verify SITL Standalone Operation**:
   Test that SITL launches cleanly:
   ```bash
   Tools/autotest/sim_vehicle.py -v ArduCopter -f quad --console --map
   ```
   *Verification Check*: Verify the console boots without errors, EKF initializes, and the vehicle reaches `Arm: Ready to Arm`.

---

## 4. Install & Verify MAVROS

Ensure MAVROS and GeographicLib datasets are installed on host or container:
```bash
sudo apt install -y ros-humble-mavros ros-humble-mavros-extras
sudo /opt/ros/humble/lib/mavros/install_geographiclib_datasets.sh
ros2 pkg list | grep mavros
```

---

## 5. Docker Compose & Path Configuration

Review and adjust the SITL Compose files in each vehicle directory:
- `Leader_drone/compose_swarm_sitl/docker-compose.yaml`
- `Follower_L/compose_swarm_sitl/docker-compose.yaml`
- `Follower_r/compose_swarm_sitl/docker-compose.yaml`

### Key Configuration Fields:
1. **Host Volume Mount Paths**:
   Update volume mounts to point to your local host paths:
   ```yaml
   volumes:
     - /home/<user>/alien_ws/ardupilot:/home/ros/ardupilot:rw
     - /home/<user>/alien_ws/drone_swarm:/home/ros/drone_swarm/:rw
   ```
2. **ArduPilot SITL Command & System IDs**:
   Ensure each instance uses distinct IDs:
   - **Leader**: `Tools/autotest/sim_vehicle.py -v ArduCopter -f quad --sysid=1 --instance 0 --no-mavproxy`
   - **Follower L**: `Tools/autotest/sim_vehicle.py -v ArduCopter -f quad --sysid=2 --instance 1 --no-mavproxy`
   - **Follower R**: `Tools/autotest/sim_vehicle.py -v ArduCopter -f quad --sysid=3 --instance 2 --no-mavproxy`

---

## 6. Single Common GCS / Laptop IP Configuration

All three aircraft are configured to stream their MAVLink telemetry to a **single common laptop IP address** on UDP port `14550`.

In launch files (`src/mav_com/launch/leader_apm_sitl.launch`, `followerL_apm_sitl.launch`, `followerR_apm_sitl.launch`):
```xml
<arg name="gcs_url" default="udp://@192.168.0.107:14550" />
```

### Why a Single GCS Laptop?
- **Unified Swarm Telemetry**: QGroundControl detects unique vehicle system IDs (`1`, `2`, `3` in SITL; `50`, `52`, `51` in hardware) on a single UDP socket, presenting all three drones simultaneously on one map.
- **Zero Field Transport Overhead**: Operators can test and validate full flight paths, ingress trajectories, and dynamic V-formation tracking from a single workstation without powering or transporting physical aircraft.

---

## 7. Step-by-Step Execution

Launch the containers on each Pi (or separate workstation terminals):

### Step 1: Start Leader Stack
```bash
cd Leader_drone/compose_swarm_sitl/
docker compose up -d
```
Spins up ArduCopter SITL (instance 0), FastDDS Discovery Server (`:11811`), and Leader MAVROS node (`/leader`).

### Step 2: Start Follower L Stack
```bash
cd Follower_L/compose_swarm_sitl/
docker compose up -d
```
Spins up ArduCopter SITL (instance 1) and Follower L MAVROS node (`/followerL`).

### Step 3: Start Follower R Stack
```bash
cd Follower_r/compose_swarm_sitl/
docker compose up -d
```
Spins up ArduCopter SITL (instance 2) and Follower R MAVROS node (`/followerR`).

### Step 4: Start Formation Tracking Controller Nodes
In a terminal on Follower L:
```bash
docker exec -it script_followerL bash -c \
  "source /opt/ros/humble/setup.bash && \
   cd /home/ros/drone_swarm && source install/setup.bash && \
   ros2 run drone_formation followerL_script_v.py"
```

In a terminal on Follower R:
```bash
docker exec -it script_followerR bash -c \
  "source /opt/ros/humble/setup.bash && \
   cd /home/ros/drone_swarm && source install/setup.bash && \
   ros2 run drone_formation followerR_script_v.py"
```

---

## 8. Swarm Topic & Rate Verification

From any machine on the network configured with `super_client.xml`:

1. **Verify Topic Discovery**:
   ```bash
   export FASTRTPS_DEFAULT_PROFILES_FILE=/path/to/super_client.xml
   ros2 topic list
   ```
   Confirm all topics exist across `/leader`, `/followerL`, and `/followerR`.

2. **Verify Publish Rates (Usable Hz)**:
   ```bash
   ros2 topic hz /leader/local_position/pose
   ros2 topic hz /followerL/setpoint_position/local
   ros2 topic hz /followerR/setpoint_position/local
   ```
   *Expected Frequency*:
   - `/leader/local_position/pose`: **10.0 Hz to 20.0 Hz**
   - Follower setpoints: **20.0 Hz**

---

## 9. Troubleshooting Low Hz (Stream Rate Parameters & QGC Setup)

If `ros2 topic hz` reports $\le 1\text{ Hz}$ or `0 Hz`, ArduPilot MAVLink telemetry stream rates are either set to zero or unconfigured.

### Root Cause & QGC Stream Rate Mechanics
In QGroundControl (**Application Settings $\to$ Telemetry $\to$ Stream Rates (ArduPilot Only)**), the **"Controlled By vehicle"** setting determines whether the autopilot firmware or QGC dictates telemetry rates:

<p align="center">
  <img src="images/overview/qgc_stream_rate_controlled_by_vehicle_enabled.png" width="48%" alt="QGC Controlled By Vehicle Enabled" />
  &nbsp;
  <img src="images/overview/qgc_stream_rate_controlled_by_vehicle.png" width="48%" alt="QGC Controlled By Vehicle Disabled - Controllable Parameters" />
  <br>
  <em>Left: "Controlled By vehicle" enabled (advisable: permanently set SR0 parameters in Full Parameter List to ≥10 Hz). Right: "Controlled By vehicle" disabled (manually set QGC stream rate dropdowns to ≥10 Hz).</em>
</p>

### Resolution Procedures

#### Method 1: Advisable & Recommended — Permanent Vehicle Full Parameter List (`SR0_...`)
With **"Controlled By vehicle" ENABLED** (left image above), the flight controller dictates its own stream rates. Because default firmware states or SITL instances may initialize these streams to `0`, configure them permanently via the Full Parameter List in QGroundControl or Mission Planner:
- `SR0_POSITION` = `10` (10 Hz position stream)
- `SR0_EXTRA1` = `10` (10 Hz attitude quaternion stream)
- `SR0_RAW_SENS` = `2`
- `SR0_EXT_STAT` = `2`

> [!TIP]
> Setting parameters permanently in the flight controller via `SR0_...` (or `SR1_...` if using TELEM1) is **strongly advisable**. It ensures that high-rate MAVLink streams are generated automatically upon boot, completely immune to QGC disconnections, restart loops, or UI parameter resets.

#### Method 2: QGC Stream Rate Control (Vehicle Control Disabled)
If you wish to control data rates directly via QGroundControl:
1. **Disable "Controlled By vehicle"** (toggle to OFF, right image above).
2. The manual stream rate dropdowns will become active.
3. **Set Position and Extra 1 to $\ge 10\text{ Hz}$** (avoid keeping them at default 2 Hz, 3 Hz, or 0 Hz).

#### Method 3: MAVROS Service Call
Alternatively, trigger the stream rate command on an active vehicle namespace:
```bash
ros2 service call /leader/mavros/set_stream_rate mavros_msgs/srv/StreamRate "{stream_id: 0, message_rate: 10, on_off: true}"
```

---

## 10. Critical Network Warning: Router Crashes (Multicast vs FastDDS Unicast)

> [!CAUTION]
> **Multicast Overload Phenomenon**: Default ROS 2 DDS configurations rely on UDP multicast discovery (`239.255.0.1`). On wireless access points (especially commercial routers like TP-Link), multi-node discovery traffic causes packet storms, rapid buffer depletion, and spontaneous router reboots or "Connection Lost" events.
>
> **Router Admin Settings Do NOT Solve This**: Tweaking IGMP snooping, multicast rate limiting, or wireless beacon intervals in the router admin dashboard does not resolve router processor saturation.
>
> **The Official Solution**: You must utilize the **FastDDS Unicast Discovery Server** method:
> - Centralized Discovery Server running on Leader Pi (`192.168.0.50:11811`).
> - All followers and GCS nodes configured as Super-Clients via `ROS_DISCOVERY_SERVER` and `super_client.xml`.
> - Point-to-point UDP unicast packets completely eliminate multicast broadcast overhead. See [docs/network-setup.md](network-setup.md).

---

## 11. Flight Verification & Visual Trajectory Testing

<p align="center">
  <img src="images/simulation/swarm_sitl_formation_flight.png" width="850" alt="3-Drone SITL Swarm Simulation in V-Formation" />
  <br>
  <em>Multi-vehicle SITL simulation: Leader and two followers holding dynamic 45° V-formation across ArduCopter instances in QGroundControl.</em>
</p>

### Simulation Media Recordings
Demonstrations of 3-drone swarm takeoff and formation tracking in SITL simulation:
- **Hero Flight Animation**: [images/overview/swarm_sitl_formation_hero.gif](images/overview/swarm_sitl_formation_hero.gif) (4.5 MB, looping animated GIF)
- **Full Video Screencast**: [media/swarm_sitl_formation_flight.webm](media/swarm_sitl_formation_flight.webm) (27 MB, WebM format)

### Operating Procedure in QGroundControl
Connect QGroundControl to UDP port `14550`:
1. Arm and take off the Leader drone to 10m altitude in **GUIDED** mode.
2. Arm Follower L and Follower R and switch them to **GUIDED** mode.
3. Command waypoints for the Leader; the followers track dynamically in real-time, holding the 45-degree V-formation geometry with vertical altitude buffering (-2m for Follower L, +2m for Follower R).

---

<div align="center">

| [Previous: **07 - Network & FastDDS**](network-setup.md) | [**Documentation Roadmap**](../README.md#documentation-roadmap) | [Next: **09 - Troubleshooting Guide**](troubleshooting.md) |
| :--- | :---: | ---: |

</div>
