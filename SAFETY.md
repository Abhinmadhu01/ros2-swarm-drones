# Safety Guide & Pre-Flight Checklists

Operating an autonomous multi-drone swarm involves simultaneous proximity flight and coordinated control across multiple aircraft. Strict safety practices and disciplined pre-flight procedures are mandatory.

---

## Primary Flight Rules

1. **Strict Ground Staging Geometry (Never Swap Wings)**:
   * Stage the three drones in an approximate V-formation spaced at least **3.0 meters apart** prior to arming.
   * **CRITICAL RULE**: Follower L **must** be placed on the left wing and Follower R **must** be placed on the right wing relative to the forward launch heading.
   * **Never swap drone positions**: If Follower L is placed on the right and Follower R on the left, their flight paths will cross upon engaging GUIDED mode, leading to an imminent mid-air collision during ingress.

   <p align="center">
     <img src="docs/images/hardware/field_swarm_setup.jpeg" width="600" alt="Field Ground Staging Layout" />
     <br>
     <em>Visual field staging confirmation: Follower L on Left, Leader in center/front, Follower R on Right.</em>
   </p>

2. **Dedicated Manual RC Override for Every Drone**:
   * **Maintain 3 active, independent RC transmitters** (Herelink / standard RC), with one designated safety operator per vehicle.
   * Keep hands on the transmitter gimbals at all times during autonomous flight.
   * Assign a high-visibility, single-action flight mode switch to instantly flip mode from **GUIDED** back to **Loiter** or **AltHold**. Manual RC mode switch takes immediate precedence over MAVROS setpoint streaming.

3. **Propellers Off on Bench**:
   * **Always remove all propellers** when configuring FastDDS discovery, testing MAVROS communication, verifying stream rates, or debugging formation ROS 2 nodes on the bench.

4. **Altitude Separation Buffer**:
   * Maintain a minimum vertical separation offset (e.g., -2.0 m for Follower L, +2.0 m for Follower R) during dynamic formation flight. Staggered altitude prevents prop-wash downwash turbulence and provides a vertical collision cushion if lateral tracking bandwidth is temporarily exceeded.

5. **Sequential Takeoff Protocol**:
   * Never take off all three drones simultaneously into autonomous mode.
   * **Take off the Leader drone first** to a stable hover at approximately 10 meters AGL in Loiter mode.
   * **Take off both Follower drones sequentially or simultaneously** to hover altitude in Loiter mode.
   * Confirm steady hover and GPS lock across all three vehicles before engaging GUIDED formation tracking.

6. **Loss-of-Link Failsafe Behavior**:
   * If the leader telemetry stream (`/leader/local_position/pose`) drops or is interrupted for longer than `leader_timeout_sec` (1.0 s), the follower formation nodes automatically freeze and hold their last known valid setpoint.
   * Ensure ArduCopter parameter `FS_GCS_ENABLE` and RC failsafe parameters (`FS_THR_ENABLE`) are configured to trigger **RTL** or **LAND** in case of total radio loss.

---

## Pre-Flight Checklist

Complete this checklist sequentially prior to every flight:

- [ ] All 1045 propellers inspected for micro-cracks, securely torqued on S500 motor shafts
- [ ] 5V / 5A BEC output verified with multimeter ($5.05\text{ V} - 5.20\text{ V}$) under Raspberry Pi 5 load
- [ ] USB telemetry cables (`/dev/ttyACM0`) firmly seated between Cube flight controllers and Pi 5 USB 3.0 ports
- [ ] TP-Link 5 GHz wireless access point online with zero interference on the selected channel
- [ ] FastDDS Discovery Server active on Leader Pi (`192.168.0.50:11811`)
- [ ] FastDDS super-client communication verified (`ros2 topic list` displays `/leader/state`, `/followerL/state`, `/followerR/state`)
- [ ] ArduCopter MAVLink stream rates verified at 10 Hz (`ros2 topic hz /leader/local_position/pose`)
- [ ] 3D GPS lock acquired outdoors with $> 14$ satellites and HDOP $< 1.0$ on all three aircraft
- [ ] Ground staging verified: Follower L positioned on Left wing, Follower R on Right wing, 3m spacing
- [ ] Three dedicated Herelink / RC transmitters powered on, bound, and tested for instant manual mode override
- [ ] QGroundControl GCS laptop online with UDP port 14550 displaying all 3 vehicle IDs (50, 52, 51)
- [ ] Flight area cleared of unauthorized personnel with a minimum 20-meter safety perimeter

---

<div align="center">

| [Previous: **Project Overview (Home)**](README.md) | [**Documentation Roadmap**](README.md#documentation-roadmap) | [Next: **02 - Hardware Setup**](docs/hardware/README.md) |
| :--- | :---: | ---: |

</div>

