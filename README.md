# Decentralized Autonomous Drone Swarm System (ROS 2 & ArduPilot)

Leader-follower formation flight, dynamic V-formation tracking, and FastDDS discovery for 3 ArduCopter quadcopters, built on ROS 2 Humble and MAVROS. The system runs on Raspberry Pi 5 companion computers equipped with Cube flight controllers, Herelink telemetry, and 5 GHz wireless networking.

> **Read [SAFETY.md](SAFETY.md) before you power the drones.** During autonomous operation, switching follower flight controllers to **GUIDED** mode engages automatic trajectory ingress to track the Leader. Always observe strict 3-meter ground staging rules (Left Wing on Left, Right Wing on Right) to prevent collision trajectories upon takeoff.

Developed by Abhin M for ICFOSS. Released under the MIT license.

<p align="center">
  <img src="docs/media/3_drone_with_movements.gif" height="420" alt="Autonomous 3-Drone Swarm Flying in Field Formation" />
  &nbsp;&nbsp;&nbsp;&nbsp;
  <img src="docs/images/overview/swarm_sitl_formation_hero.gif" height="420" alt="3-Drone Swarm SITL Simulation in V-Formation" />
  <br>
  <em>Left: Real-world outdoor 3-drone autonomous swarm flight demonstration executing dynamic V-formation tracking. Right: Multi-vehicle SITL simulation validating coordinate ingress and yaw-aligned trajectory tracking.</em>
</p>

---

## What It Does

1. **Decentralized Leader-Follower Swarm**: The Leader aircraft operates under manual or autonomous waypoint flight, streaming its high-rate local Cartesian pose over ROS 2. Follower aircraft track the Leader independently without central coordination.
2. **Body-Frame V-Formation Geometry**: Followers compute dynamic target positions relative to the Leader's body frame at **20 Hz**, rotating the 45-degree V-offset vector by the Leader's yaw heading so the formation rotates smoothly through turns.
3. **Staggered Altitude Safety Cushion**: Follower L flies 2.0 meters below the Leader while Follower R flies 2.0 meters above. Staggered vertical separation eliminates propeller-wash downwash turbulence and guarantees an anti-collision safety layer during aggressive maneuvers.
4. **FastDDS Unicast Network Stability**: Replaces unstable wireless UDP multicast with a centralized FastDDS Discovery Server on the Leader Pi (`192.168.0.50:11811`), preventing router buffer flooding and eliminating spontaneous access point reboots.
5. **Loss-of-Link Position Hold Failsafe**: If the Leader telemetry stream drops for $> 1.0\text{ s}$, followers automatically freeze and hold their last known valid setpoint rather than drifting.
6. **Multi-Vehicle Telemetry in QGroundControl**: All three aircraft simultaneously stream MAVLink telemetry to a single GCS station laptop over UDP port 14550 with unique system IDs (`50`, `52`, `51`).

```mermaid
flowchart LR
    subgraph Takeoff["1. Takeoff & Ingress"]
        A["Leader 10m Hover"] --> B["Followers Hover"] --> C["Followers GUIDED"]
    end

    subgraph Loop["2. V-Formation Loop (20 Hz)"]
        D["Leader Pose\n(MAVROS)"] --> E["Body 45° Offset\n+ Stagger (±2m)"] --> F["Setpoint Stream\n(MAVROS)"]
    end

    subgraph Safety["3. Failsafe"]
        G["Loss > 1.0s:\nHold Position"]
    end

    C --> D
    F -. Dynamic Loop .-> D
    D -. Timeout .-> G
    G -. Restored .-> D

    style Takeoff fill:#f8fafc,stroke:#94a3b8,stroke-width:1px
    style Loop fill:#eff6ff,stroke:#3b82f6,stroke-width:1.5px
    style Safety fill:#fef2f2,stroke:#ef4444,stroke-width:1px
```

---

## Results & Swarm Benchmarks

| Metric / Parameter | Configured / Field Value | Operational Significance |
| :--- | :---: | :--- |
| **Formation Geometry** | 45.0° V-Sweep Angle | Symmetrical aerodynamic drag distribution |
| **Slant Distance to Wing** | 4.5 meters | Generous collision clearance for outdoor GPS tracking |
| **Vertical Altitude Stagger** | -2.0 m (Left) / +2.0 m (Right) | Downwash avoidance and vertical collision buffer |
| **Setpoint Publish Rate** | 20.0 Hz | Low-latency trajectory tracking via MAVROS |
| **Telemetry Stream Rate** | 10.0 Hz | ArduCopter position and attitude MAVLink stream rate |
| **Link Loss Timeout** | 1.0 second | Automatic position hold failsafe threshold |
| **Companion Computer Load** | $< 15\%$ CPU on Pi 5 | Extremely lightweight containerized execution |
| **Network Protocol** | FastDDS Discovery (UDP Unicast) | Zero packet flooding on TP-Link 5GHz access point |

---

## Interconnect & Network Architecture

```text
                    5GHz TP-Link Wireless Access Point
                                192.168.0.1
                                     |
         +---------------------------+---------------------------+
         |                           |                           |
   Leader Pi 5                 Follower L Pi 5             Follower R Pi 5
   192.168.0.50                192.168.0.xx                192.168.0.xx
   FastDDS Server (:11811)     FastDDS Super-Client        FastDDS Super-Client
   MAVROS (SysID 50)           MAVROS (SysID 52)           MAVROS (SysID 51)
         |                           |                           |
         +---------------------------+---------------------------+
                                     |
                               GCS Laptop
                             192.168.0.107
                             UDP Port 14550
                             (QGroundControl)
```

---

## Hardware Summary

<p align="center">
  <img src="docs/images/hardware/all_three_swarm_drone_fully_hardware_assembly_setup_front_angled_view.png" width="48%" alt="Complete 3-Drone Swarm Bench Hardware Setup" />
  &nbsp;
  <img src="docs/images/hardware/follower_drone_complete_hardware_setup_45degree_side_angel_shot.png" width="48%" alt="Follower Drone Close-up Setup" />
  <br>
  <em>Left: All 3 Holybro S500 quadcopters assembled on the lab bench with Cube Orange+ autopilots and Raspberry Pi 5 companion computers. Right: Follower drone avionics close-up showing vibration isolation, power wiring, and GPS mast.</em>
</p>

| Component | Selected Specification |
| :--- | :--- |
| **Airframe** | 3x Holybro S500 Quadcopter frames with 1045 propellers |
| **Flight Controller** | 3x Cube series (Black / Orange) running ArduCopter firmware |
| **Companion Computer** | 3x Raspberry Pi 5 (8 GB) running Docker & ROS 2 Humble |
| **Companion Power** | 3x Dedicated 5V / 5A Buck BEC step-down regulators (isolated from flight packs) |
| **Flight Battery** | 3x 4S Pro Range LiPo battery packs (14.8V) |
| **Radio Control** | 3x Herelink 3+ / RadioMaster transmitters (dedicated controller per aircraft) |
| **Primary Telemetry** | High-speed USB MAVLink (`/dev/ttyACM0` @ 921600 baud) |
| **Wireless Router** | TP-Link 5 GHz High-Power Wireless Access Point |
| **Vision Sensor (Optional)** | Sony IMX500 AI Camera (from [ros2-imx500-rpi5](https://github.com/Abhinmadhu01/ros2-imx500-rpi5)) |

Details, wiring schematics, and bench setup: [docs/hardware/README.md](docs/hardware/README.md).

---

## Quick Start Guides

Choose the appropriate workflow below. **Always perform thorough SITL simulation and multi-agent testing before deploying physical flight hardware.**

```mermaid
flowchart LR
    A["1. SITL Simulation\n(Multi-Pi or Workstation)"] --> B["2. Hardware Benchtop\n(Avionics & Telemetry)"] --> C["3. Field Deployment\n(Ground Staging & Flight)"]
    style A fill:#eff6ff,stroke:#3b82f6,stroke-width:1.5px
    style B fill:#fefce8,stroke:#eab308,stroke-width:1.5px
    style C fill:#f0fdf4,stroke:#22c55e,stroke-width:1.5px
```

---

### Option 1: SITL Simulation Quick Start (Pre-Flight Testing & Verification)

This workflow verifies the complete 3-drone swarm stack across three Raspberry Pis (or a multi-instance developer workstation) without risking physical airframes.

1. **Install Base Image & Environment**:
   - **Raspberry Pi 5**: Flash / load the `ros2-imx500-rpi5` Docker image (tagged `ros2-imx500-rpi5:swarm` or `ros2-imx500-rpi5:base`) on all 3 Pi 5 companion computers (see [docs/docker-image.md](docs/docker-image.md)).
   - **Raspberry Pi 4 / Custom Bare-Metal**: If using Pi 4 or installing without Docker, refer to **[docs/package-installation.md](docs/package-installation.md)** for exact package installation commands and verification steps (ROS 2 Humble, MAVROS, GeographicLib datasets, and FastDDS tools), or follow the Dockerfile instructions to bake these packages into your image.
2. **Install & Verify ArduPilot SITL**:
   - Install ArduPilot SITL using the [official ArduPilot documentation](https://ardupilot.org/dev/docs/setting-up-sitl-on-linux.html) (`Tools/environment_install/install-prereqs-ubuntu.sh -y`, `./waf configure --board sitl`, `./waf copter`).
   - Verify SITL runs standalone before continuing:
     ```bash
     Tools/autotest/sim_vehicle.py -v ArduCopter -f quad --console
     ```
3. **Install & Verify MAVROS**:
   - Install `ros-humble-mavros`, `ros-humble-mavros-extras`, and run `sudo /opt/ros/humble/lib/mavros/install_geographiclib_datasets.sh`.
   - Verify with `ros2 pkg list | grep mavros`.
4. **Configure Docker Compose & Paths**:
   - Review `docker-compose.yaml` inside each vehicle's SITL directory (`Leader_drone/compose_swarm_sitl/`, `Follower_L/compose_swarm_sitl/`, `Follower_r/compose_swarm_sitl/`).
   - Verify host volume mount paths match your local username and directory (e.g. `/home/<user>/alien_ws/ardupilot` and `/home/<user>/alien_ws/drone_swarm`).
   - Confirm correct ArduPilot instance IDs and system IDs:
     - **Leader**: `--instance 0 --sysid=1` (TCP port 5760)
     - **Follower L**: `--instance 1 --sysid=2` (TCP port 5770)
     - **Follower R**: `--instance 2 --sysid=3` (TCP port 5780)
5. **Configure Single Common Laptop / GCS IP**:
   - In all SITL launch files (`leader_apm_sitl.launch`, `followerL_apm_sitl.launch`, `followerR_apm_sitl.launch`), set `gcs_url` to your single monitoring laptop's IP address (e.g. `udp://@192.168.0.107:14550` or `udp://@192.168.0.104:14550`).
   - All three drones' telemetry data will stream to that single laptop simultaneously, enabling full visualization of flight paths, modes, and parameters in QGroundControl without needing to transport or manage three physical drones.
6. **Launch & Verify Across All 3 Companion Computers**:
   - Launch SITL compose on each Raspberry Pi (or separate workstation terminals):
     ```bash
     # Leader Pi
     cd Leader_drone/compose_swarm_sitl/ && docker compose up -d

     # Follower L Pi
     cd Follower_L/compose_swarm_sitl/ && docker compose up -d

     # Follower R Pi
     cd Follower_r/compose_swarm_sitl/ && docker compose up -d
     ```
   - Check that all topics are received across the network:
     ```bash
     export FASTRTPS_DEFAULT_PROFILES_FILE=super_client.xml
     ros2 topic list
     ```
   - **Verify Topic Rates**: Ensure poses and setpoints publish at a usable rate ($10\text{ Hz} - 20\text{ Hz}$):
     ```bash
     ros2 topic hz /leader/local_position/pose
     ```
7. **Troubleshooting Low Hz (Telemetry Stream Rates & QGC Configuration)**:
   - If receiving low Hz (e.g. $\le 1\text{ Hz}$ or 0 Hz), ArduPilot telemetry stream rate parameters are unconfigured or set to `0`.
   - In QGroundControl (**Application Settings $\to$ Telemetry $\to$ Stream Rates (ArduPilot Only)**), the **"Controlled By vehicle"** setting determines whether the autopilot firmware or QGC dictates stream rates:
     
     <p align="center">
       <img src="docs/images/overview/qgc_stream_rate_controlled_by_vehicle_enabled.png" width="48%" alt="QGC Controlled By Vehicle Enabled" />
       &nbsp;
       <img src="docs/images/overview/qgc_stream_rate_controlled_by_vehicle.png" width="48%" alt="QGC Controlled By Vehicle Disabled - Controllable Parameters" />
       <br>
       <em>Left: "Controlled By vehicle" enabled (advisable: permanently set SR0 parameters in Full Parameter List to ≥10 Hz). Right: "Controlled By vehicle" disabled (manually set QGC stream rate dropdowns to ≥10 Hz).</em>
     </p>

   - **Advisable / Recommended Method (Vehicle Controlled via Full Parameter List)**:
     With **"Controlled By vehicle" ENABLED** (left image), configure the stream rates permanently in ArduPilot's Full Parameter List via QGC or Mission Planner:
     - `SR0_POSITION` $\ge 10$ (10 Hz position stream)
     - `SR0_EXTRA1` $\ge 10$ (10 Hz attitude quaternion stream)
     - `SR0_RAW_SENS` $\ge 2$
     - `SR0_EXT_STAT` $\ge 2$
     *(Note: `SR0` controls the USB MAVLink telemetry port. If using TELEM1/TELEM2 ports, configure the corresponding `SR1_...` or `SR2_...` parameters).* Setting this permanently in the vehicle parameters is strongly advisable because it persists across boots and operates independently of whether QGC is connected.
   - **Alternative Method (Direct QGC Stream Rate Control)**:
     If you prefer controlling rates through QGC, **DISABLE** the **"Controlled By vehicle"** toggle (right image). This unlocks the manual stream rate dropdowns: **you must set Position and Extra 1 to $\ge 10\text{ Hz}$** (do not leave them at default 2–3 Hz or 0 Hz).
   - **MAVROS Service Trigger**:
     You can also invoke the MAVROS stream rate service on-the-fly:
     ```bash
     ros2 service call /leader/mavros/set_stream_rate mavros_msgs/srv/StreamRate "{stream_id: 0, message_rate: 10, on_off: true}"
     ```
8. **Network Warning: Router Crashes & Connection Drops (Multicast vs FastDDS Unicast)**:
   - > [!CAUTION]
     > During multi-vehicle SITL or multi-Pi testing, if your Wi-Fi router reboots, freezes, or disconnects, **ROS 2 default multicast discovery is flooding the router's packet buffer**.
     > Modifying router admin panel settings (such as IGMP snooping) **does not fix this**.
     > You must use the official ROS 2 / FastDDS **Unicast Discovery Server** (`fastdds discovery -i 0 -p 11811` on the Leader Pi, with Super-Client XML profiles configured on followers). See [docs/network-setup.md](docs/network-setup.md).

---

### Option 2: Hardware & Benchtop Setup Quick Start (Avionics & Telemetry)

1. **Avionics Wiring & Power**:
   - Mount Cube flight controller and connect to Raspberry Pi 5 via USB (`/dev/ttyACM0`).
   - Power Raspberry Pi 5 using a dedicated 5V / 5A Buck BEC step-down regulator (isolated from flight packs).
   - Ensure user is in `dialout` group: `sudo usermod -a -G dialout $USER`.
2. **Firmware Parameters**:
   - Verify Cube baud rate matches: `SERIAL0_BAUD = 921600`.
   - Set unique MAVLink system IDs: `SYSID_THISMAV = 50` (Leader), `52` (Follower L), `51` (Follower R).
   - Set stream rates: `SR0_POSITION = 10` and `SR0_EXTRA1 = 10`.
3. **Benchtop Verification (Props REMOVED)**:
   - Connect all Pis and GCS laptop to the 5 GHz TP-Link wireless router.
   - Start MAVROS and verify connection in QGroundControl: `docker logs mavros_leader 2>&1 | grep "CON: Got HEARTBEAT"`.

---

### Option 3: Field Deployment Quick Start (Autonomous Flight)

1. **Pre-Flight Safety**:
   - Read **[SAFETY.md](SAFETY.md)**. Confirm pre-arm checks and ensure dedicated manual RC transmitters are assigned to each drone.
2. **Ground Staging Geometry**:
   - Stage the drones 3.0 meters apart in a forward-facing V-formation.
   - **CRITICAL WINGS RULE**: Place **Follower L strictly on the Left Wing** and **Follower R strictly on the Right Wing**. Inverting positions creates an intersecting collision trajectory upon engaging GUIDED mode.

   <p align="center">
     <img src="docs/images/hardware/swarm_field_test_all_three_drones_side_close_up_shot.png" width="650" alt="Field Swarm Staged on Helipads" />
     <br>
     <em>Field flight test: S500 quadcopters staged on launch pads ready for autonomous formation flight.</em>
   </p>
3. **Launch Production Containers**:
   ```bash
   # On Leader Pi (192.168.0.50)
   cd ~/alien_ws/Leader_drone/compose_swarm/ && docker compose up -d

   # On Follower L Pi
   cd ~/alien_ws/Follower_L/compose_swarm/ && docker compose up -d

   # On Follower R Pi
   cd ~/alien_ws/Follower_r/compose_swarm/ && docker compose up -d
   ```
4. **Execute 4-Phase Flight Sequence**:
   - **Phase 1**: Take off Leader to 10m hover in Loiter mode.
   - **Phase 2**: Take off both Followers simultaneously to hover altitude in Loiter mode.
   - **Phase 3**: Switch both Followers to **GUIDED** mode. Followers automatically ingress to their assigned wing positions (-2m altitude for Follower L, +2m for Follower R).
   - **Phase 4**: Pilot the Leader; followers maintain dynamic 45° V-formation tracking.

---

## Documentation Roadmap

Read the documentation sequentially following this guided workflow:

| Step | Document | Contents |
| :---: | :--- | :--- |
| **01** | [SAFETY.md](SAFETY.md) | **Safety First**: Ground staging geometry, wings placement rule, pre-arm checklist, and RC override |
| **02** | [docs/hardware/README.md](docs/hardware/README.md) | **Hardware Setup**: S500 BOM, Cube avionics, 5V/5A BEC wiring, Herelink transmitters, staging layout |
| **03** | [docs/software/README.md](docs/software/README.md) | **Software Stack**: Hybrid container architecture, workspace build, Docker Compose deployment |
| **04** | [docs/software/nodes.md](docs/software/nodes.md) | **ROS 2 Nodes**: Formation follower nodes (`script_v.py`, `altitude_sep.py`), topic interfaces, safety gating |
| **05** | [docs/software/config.md](docs/software/config.md) | **Configuration**: Parameter references for `.env`, `super_client.xml`, MAVROS launch files, and ArduCopter |
| **06** | [docs/formation-algorithm.md](docs/formation-algorithm.md) | **Formation Kinematics**: Euler yaw derivation, body-relative rotation, altitude buffer, tracking lag analysis |
| **07** | [docs/network-setup.md](docs/network-setup.md) | **Network & FastDDS**: TP-Link multicast crash lesson, unicast discovery server, QGC multi-vehicle telemetry |
| **08** | [docs/simulation.md](docs/simulation.md) | **SITL Simulation**: Multi-instance ArduCopter SITL, port mappings, and local workstation verification |
| **09** | [docs/troubleshooting.md](docs/troubleshooting.md) | **Troubleshooting**: Diagnostic matrix for MAVROS heartbeats, stale poses, router lag, and setpoint gating |
| **10** | [docs/docker-image.md](docs/docker-image.md) | **Base Docker Image**: Build and transfer instructions for `ros2-imx500-rpi5:swarm` (or `:base`) |
| **11** | [docs/package-installation.md](docs/package-installation.md) | **Package Installation & Dockerfile**: Standalone package commands (Pi 4/workstation) and custom Dockerfile layers |

---

## Extended Payload and Vision Capabilities

While the core swarm formation system operates purely on local EKF position states, each companion computer can simultaneously run advanced onboard vision and AI workloads enabled by the base image repository:

**[https://github.com/Abhinmadhu01/ros2-imx500-rpi5](https://github.com/Abhinmadhu01/ros2-imx500-rpi5)**

Working service definitions are provided in [Follower_r/compose_taging/docker-compose.yaml](Follower_r/compose_taging/docker-compose.yaml):
- **On-Sensor AI Inference**: Sony IMX500 onboard neural network execution without host CPU load (`camera_ros_publisher.py`).
- **AprilTag Visual Docking**: `apriltag_ros` target localization for precision landing and relative visual alignment.
- **Low-Latency Video Streaming**: Live H.264 UDP streaming to QGroundControl via GStreamer pipelines.
- **Aerial Geo-Tagging**: Synchronous photo capture with MAVLink GPS/attitude EXIF embedding.

---

## Repository Layout

```text
Drone_swarm_setup_files/
├── README.md                                 Master documentation and landing page
├── SAFETY.md                                 Primary safety rules and pre-flight checklists
├── LICENSE                                   Apache 2.0 open-source license
├── .env.example                              Network and device environment template
├── .gitignore                                Excludes build artifacts and core dumps
├── config/
│   └── ardupilot_params/                     ArduCopter parameter backups (.param)
├── docs/
│   ├── hardware/README.md                    Hardware BOM, wiring, and ground staging
│   ├── software/README.md                    Container architecture and deployment
│   ├── software/nodes.md                     Node interfaces, parameters, and gating
│   ├── software/config.md                    Configuration references and launch files
│   ├── formation-algorithm.md                V-formation kinematics and lag analysis
│   ├── network-setup.md                      FastDDS Discovery Server and WiFi topology
│   ├── simulation.md                         3-vehicle ArduCopter SITL guide
│   ├── troubleshooting.md                    Diagnostic matrix and debugging commands
│   ├── docker-image.md                       ros2-imx500-rpi5:swarm build and transfer
│   └── media/                                Demonstration photos, GIFs, and videos
├── Leader_drone/
│   ├── compose_swarm/docker-compose.yaml     Field deployment compose (FCU + Discovery Server)
│   ├── compose_swarm_sitl/                   SITL simulation compose
│   └── drone_swarm/ (mav_com)                Leader MAVROS launch configs and FastDDS client
├── Follower_L/
│   ├── compose_swarm/docker-compose.yaml     Field deployment compose (Left Wing Follower)
│   ├── compose_swarm_sitl/                   SITL simulation compose
│   └── drone_swarm/                          Left wing formation nodes (script_v, altitude_sep)
└── Follower_r/
    ├── compose_swarm/docker-compose.yaml     Field deployment compose (Right Wing Follower)
    ├── compose_swarm_sitl/                   SITL simulation compose
    ├── compose_taging/                       Optional AI camera and AprilTag pipelines
    └── drone_swarm/                          Right wing formation nodes (script_v, altitude_sep)
```

---

## License

MIT, see [LICENSE](LICENSE).

---

<div align="center">

| 📖 Documentation Guide | ➡️ [**Start Step 01: Safety Guide (SAFETY.md)**](SAFETY.md) |
| :---: | :---: |

</div>
