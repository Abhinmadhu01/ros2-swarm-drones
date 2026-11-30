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

### Key Hardware Components

| Cube Orange+ Autopilot | RadioMaster TX16S Transmitter | 5V / 5A Buck BEC Regulator |
| :---: | :---: | :---: |
| <img src="../images/hardware/hardware_cubepilot_orange_plus_packaging_box_v2.jpg" width="220" alt="Cube Orange+ Autopilot" /> | <img src="../images/hardware/hardware_radiomaster_tx16s_rc_transmitter_gimbal_switches_v1.jpg" width="220" alt="RadioMaster TX16S Transmitter" /> | <img src="../images/hardware/hardware_bec_voltage_regulator_usb_c_module_v2.jpg" width="220" alt="5V / 5A Buck BEC" /> |
| *Triple-redundant IMU flight controller running ArduCopter* | *Dedicated manual RC transmitter with single-action mode switch* | *High-efficiency switching buck regulator providing isolated 5.1V* |

---

## Interconnect Architecture

Each of the three aircraft utilizes an identical companion computer avionics layout:

<p align="center">
  <img src="../images/hardware/companion_computer_connection_diagram.png" width="750" alt="Companion Computer Avionics Connection Diagram" />
  <br>
  <em>Companion computer and flight controller avionics interconnect diagram showing power distribution, USB MAVLink data, and CSI interfaces.</em>
</p>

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

## Companion Computer Power Regulation

The Raspberry Pi 5 requires up to 5A at 5.0V under peak CPU / networking loads. Powering the Pi directly from the Cube flight controller's 5V rail will brown out the autopilot and cause an in-flight crash.

| 5V / 5A BEC Regulator Module | Multimeter Load Verification Test |
| :---: | :---: |
| <img src="../images/hardware/hardware_bec_voltage_regulator_usb_c_module_v2.jpg" width="320" alt="BEC voltage regulator" /> | <img src="../images/hardware/hardware_multimeter_5v_bec_voltage_test_v1.jpg" width="320" alt="Multimeter 5V test" /> |
| *High-amperage buck converter with clean regulated output* | *Always measure BEC output voltage under load (5.05V - 5.20V) before powering Pi 5* |

- A dedicated **5V / 5A switching buck converter (BEC)** must step down the 14.8V (4S) battery voltage directly to the Raspberry Pi 5.
- Measure the BEC output voltage under load with a calibrated multimeter before connecting to the Pi ($5.05\text{ V} - 5.20\text{ V}$ required).

---

## Follower Aircraft Hardware Assembly (Single Drone Architecture)

Each drone is assembled on the Holybro S500 frame with carefully organized avionics, vibration isolation, and isolated battery placement:

<p align="center">
  <img src="../images/hardware/follower_drone_complete_hardware_setup_45degree_side_angel_shot.png" width="48%" alt="Follower Drone 45-degree Angled View" />
  &nbsp;
  <img src="../images/hardware/follower_drone_complete_hardware_setup_side_shot.png" width="48%" alt="Follower Drone Side Profile View" />
  <br>
  <em>Left: 45° elevation showing Cube Orange+ autopilot, GPS mast with status LED, and companion wiring harness. Right: Side profile showing isolated 4S LiPo battery tray, landing gear, and ESC motor arm routing.</em>
</p>

---

## Complete 3-Drone Swarm Hardware Bench Assembly

Prior to outdoor field trials, all three aircraft are fully assembled and verified side-by-side on the test bench with propellers removed:

<p align="center">
  <img src="../images/hardware/all_three_swarm_drone_fully_hardware_assembly_setup_front_angled_view.png" width="48%" alt="All Three Swarm Drones Bench Front View" />
  &nbsp;
  <img src="../images/hardware/all_three_swarm_drone_fully_hardware_assembly_setup_side_angled_view.png" width="48%" alt="All Three Swarm Drones Bench Side View" />
  <br>
  <em>Complete 3-drone autonomous swarm fully assembled and bench-tested in the laboratory: Leader (SysID 50), Follower L (SysID 52), and Follower R (SysID 51).</em>
</p>

---

## Ground Staging & Collision Prevention

Proper pre-flight spatial arrangement on the ground is an absolute safety requirement:

<p align="center">
  <img src="../images/hardware/field_swarm_setup.jpeg" width="650" alt="Field Swarm Ground Staging Layout" />
  <br>
  <em>Field ground staging: Holybro S500 quadcopters arranged in an equilateral V-formation on landing pads with strict wing allocation (Follower L on Left, Follower R on Right).</em>
</p>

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

## Field Wireless Network Infrastructure & Router Placement

In outdoor multi-drone deployments, radio wave propagation at 5 GHz is sensitive to ground reflections and Fresnel zone obstruction. To guarantee uninterrupted high-throughput communication:

<p align="center">
  <img src="../images/hardware/swarm_field_test_with_router_roter_placed_center.png" width="48%" alt="Field Test with Center Tripod Router" />
  &nbsp;
  <img src="../images/hardware/swarm_field_test_all_three_drones_side_close_up_shot.png" width="48%" alt="All Three Drones Staged on Helipads" />
  <br>
  <em>Left: Field testing setup with TP-Link 5 GHz access point elevated on a central tripod for Line-of-Sight Wi-Fi propagation. Right: Staged swarm on orange landing pads prior to takeoff.</em>
</p>

- **Elevated Center Tripod**: Mount the TP-Link 5 GHz router on a tall tripod stand (approx. 2 meters high) positioned centrally relative to the flight staging zone.
- **Line-of-Sight (LoS)**: Elevation clears vegetation and ground absorption, providing unobstructed RF paths to all three aircraft companion computers and the GCS laptop.

---

## Field Operation & Ground Control Monitoring

<p align="center">
  <img src="../media/3_drone_with_movements.gif" width="340" alt="Autonomous 3-Drone Formation Flight" />
  &nbsp;&nbsp;&nbsp;&nbsp;
  <img src="../images/hardware/field_swarm_intial_test.jpeg" width="480" alt="Field Swarm Initial Test and GCS Telemetry" />
  <br>
  <em>Left: Live outdoor autonomous 3-drone swarm formation flight demonstrating dynamic leader-follower tracking. Right: Operator GCS laptop receiving real-time multi-vehicle GPS lock and telemetry with the staged swarm in the background.</em>
</p>

---

<div align="center">

| [Previous: **01 - Safety Guide (SAFETY.md)**](../../SAFETY.md) | [**Documentation Roadmap**](../../README.md#documentation-roadmap) | [Next: **03 - Software Architecture**](../software/README.md) |
| :--- | :---: | ---: |

</div>
