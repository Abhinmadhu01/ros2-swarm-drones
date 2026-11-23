# Hardware Setup & Swarm Architecture

Comprehensive guide for constructing, powering, wiring, and ground-staging the 3-drone autonomous swarm system.

---

## Bill of Materials

| Component | Part Name / Specification | Quantity | Purpose |
| :--- | :--- | :---: | :--- |
| **Airframe** | Holybro S500 Glass Fiber Quadcopter Frame | 3 | Durable 500mm wheelbase quad-X frame |
| **Flight Controller** | CubePilot Cube (Black / Orange) running ArduCopter | 3 | Primary autopilot executing EKF3, GUIDED control, and motor mixing |
| **Companion Computer** | Raspberry Pi 5 (8 GB) | 3 | Executes Docker containers, ROS 2 Humble, FastDDS, and formation nodes |
| **Companion Power** | 5V / 5A High-Efficiency Buck BEC Regulator | 3 | Supplies isolated, regulated 5.1V power to Raspberry Pi 5 from 4S pack |
| **Flight Battery** | 4S Pro Range LiPo Battery Pack | 3 | Primary vehicle propulsion and avionics power source |
| **Propulsion** | 2216 / 920KV Brushless Motors + 1045 Propellers | 12 | Quadcopter thrust generation |
| **Radio Control** | Herelink 3+ / RadioMaster RC System | 3 | Dedicated manual transmitter per vehicle for instant failsafe override |
| **Telemetry Link** | USB 2.0 / 3.0 Data Cable (`/dev/ttyACM0`) | 3 | High-speed MAVLink connection at 921600 baud between Cube and Pi 5 |
| **Wireless Network** | TP-Link 5 GHz High-Power Wireless Router | 1 | Low-latency local network infrastructure for FastDDS UDP unicast traffic |
| **Ground Station** | Laptop running QGroundControl | 1 | Multi-vehicle mission monitoring and telemetry over UDP 14550 |
| **Vision Sensor (Optional)** | Sony IMX500 AI Camera (Raspberry Pi AI Camera) | 1-3 | Optional payload for onboard neural network inference and tagging |

---

## Interconnect Architecture

Each of the three aircraft utilizes an identical companion computer avionics layout:

```text
                  4S Pro Range LiPo Battery (14.8V)
                 +----------------+----------------+
                 |                                 |
         Cube Power Module               5V / 5A Buck Converter (BEC)
                 |                                 | (GPIO / Type-C 5.1V)
                 v                                 v
            Cube Autopilot <====USB (921600)====> Raspberry Pi 5 (8GB)
                 |                                 |
           Motor ESCs (1-4)                  TP-Link 5GHz Wi-Fi Link
                 |                                 |
         Propulsion Motors                  FastDDS Discovery / MAVROS
```

---

## Ground Staging & Collision Prevention

Proper pre-flight spatial arrangement on the ground is an absolute safety requirement:

```text
                      Flight Forward Heading (North / Reference)
                                         ^
                                         |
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

### Staging Rules
1. **Physical Placement**: Place the three aircraft on level ground in an equilateral V-formation with approximately **3.0 meters of spacing** between each vehicle.
2. **Wing Assignment Integrity**:
   - Follower L (System ID 52) must be positioned strictly on the **Left Wing**.
   - Follower R (System ID 51) must be positioned strictly on the **Right Wing**.
   - **Never swap physical positions**: If Follower L is placed on the right side, its ingress trajectory to the left-wing setpoint will intersect with Follower R's path, creating a direct mid-air collision trajectory upon engaging GUIDED mode.
3. **EKF Coordinate Origins**:
   - Each aircraft initializes its own local EKF origin independently upon acquiring GPS 3D fix on the ground.
   - Pre-staging in the geometric V-formation ensures that when GUIDED mode is engaged, the required translation error vector is minimal and divergence paths are non-conflicting.

---

## Companion Computer Power Regulation

The Raspberry Pi 5 requires up to 5A at 5.0V under peak CPU / networking loads. Powering the Pi directly from the Cube flight controller's 5V rail will brown out the autopilot and cause an in-flight crash.

- A dedicated **5V / 5A switching buck converter (BEC)** must step down the 14.8V (4S) battery voltage directly to the Raspberry Pi 5.
- Measure the BEC output voltage under load with a calibrated multimeter before connecting to the Pi ($5.05\text{ V} - 5.20\text{ V}$ required).

---

<div align="center">

| [Previous: **01 - Safety Guide (SAFETY.md)**](../../SAFETY.md) | [**Documentation Roadmap**](../../README.md#documentation-roadmap) | [Next: **03 - Software Architecture**](../software/README.md) |
| :--- | :---: | ---: |

</div>

