# Decentralized Autonomous Drone Swarm System (ROS 2 & ArduPilot)

Leader-follower formation flight, dynamic V-formation tracking, and FastDDS discovery for 3 ArduCopter quadcopters, built on ROS 2 Humble and MAVROS. The system runs on Raspberry Pi 5 companion computers equipped with Cube flight controllers, Herelink telemetry, and 5 GHz wireless networking.

> **Read [SAFETY.md](SAFETY.md) before you power the drones.** During autonomous operation, switching follower flight controllers to **GUIDED** mode engages automatic trajectory ingress to track the Leader. Always observe strict 3-meter ground staging rules (Left Wing on Left, Right Wing on Right) to prevent collision trajectories upon takeoff.

Developed by Abhin M for ICFOSS. Released under the MIT license.

<p align="center">
  <img src="docs/images/overview/swarm_sitl_formation_hero.gif" width="720" alt="3-Drone Autonomous Swarm Flying in V-Formation" />
  <br>
  <em>Autonomous 3-drone swarm: Software-In-The-Loop (SITL) simulation validating dynamic 45° V-formation tracking across three ArduCopter instances and MAVROS.</em>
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

## Quick Start

1. Read **[SAFETY.md](SAFETY.md)** before powering motors.
2. Build the base Docker image `alien_image:swarm` on Raspberry Pi 5: [docs/docker-image.md](docs/docker-image.md).
3. Connect the Cube flight controller via USB to `/dev/ttyACM0` on each Pi 5.
4. Verify the volume mount path in `docker-compose.yaml` matches your local workspace directory.
5. Launch the containers on each aircraft:
   ```bash
   # On Leader Pi (192.168.0.50)
   cd ~/alien_ws/Leader_drone/compose_swarm/ && docker compose up -d

   # On Follower L Pi
   cd ~/alien_ws/Follower_L/compose_swarm/ && docker compose up -d

   # On Follower R Pi
   cd ~/alien_ws/Follower_r/compose_swarm/ && docker compose up -d
   ```
6. Stage the drones on the ground 3.0 meters apart in a V-formation (**Follower L on Left, Follower R on Right**).
7. Execute the 4-phase flight sequence:
   * **Phase 1**: Take off Leader to 10m hover in Loiter mode.
   * **Phase 2**: Take off both Followers simultaneously to hover altitude in Loiter mode.
   * **Phase 3**: Switch both Followers to **GUIDED** mode. Followers automatically ingress to their assigned wing positions.
   * **Phase 4**: Pilot the Leader; followers maintain dynamic V-formation.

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
| **10** | [docs/docker-image.md](docs/docker-image.md) | **Base Docker Image**: Build and transfer instructions for `alien_image:swarm` from `ros2-imx500-rpi5` |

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
│   ├── docker-image.md                       alien_image:swarm build and transfer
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
