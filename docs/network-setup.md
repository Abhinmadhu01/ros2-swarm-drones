# Network Architecture & FastDDS Discovery

Detailed guide to the multi-vehicle wireless network topology, FastDDS Discovery Server configuration, and MAVLink telemetry routing.

---

## Network Architecture

<p align="center">
  <img src="images/hardware/swarm_field_test_with_router_roter_placed_center.png" width="750" alt="Field Swarm Network Setup with Elevated Central Router" />
  <br>
  <em>Field wireless network deployment: The TP-Link 5 GHz access point is mounted on a central tripod stand to provide direct Line-of-Sight (LoS) RF propagation and eliminate ground reflection loss across the swarm flight area.</em>
</p>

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

## Critical Field Lesson: Multicast vs FastDDS Discovery

### The Multicast Failure Mode
Standard ROS 2 installations utilize multicast UDP discovery (such as 239.255.0.1) to locate peers automatically on local subnets. 

During initial field trials using a commercial TP-Link 5 GHz access point, this default configuration produced critical network instability:
1. **Multicast Packet Flooding**: Consumer router firmware does not handle high-rate wireless multicast efficiently, converting multicast packets to repeated unicast re-transmissions.
2. **Buffer Overflows & Router Restarts**: Continuous multi-node discovery bursts overloaded the TP-Link router's packet buffers, resulting in severe packet drops and triggering spontaneous router reboots during tests.

### The Engineering Solution
Migrating to the **FastDDS Discovery Server** resolved all wireless stability issues:
- Replaces broadcast/multicast discovery with directed **UDP unicast** point-to-point packets to the Leader Pi (`192.168.0.50:11811`).
- Completely eliminates router buffer exhaustion and restarts.
- Provides predictable, low-jitter topic communication across the swarm.

---

## Discovery Server Configuration

The discovery server is launched as a dedicated service in the Leader's `docker-compose.yaml`:

```yaml
discovery_server:
  image: ros2-imx500-rpi5:swarm
  container_name: discovery_server
  network_mode: "host"
  environment:
    - ROS_DOMAIN_ID=42
  command: fastdds discovery -i 0 -p 11811
```

Follower containers link to this server via their environment:

```yaml
environment:
  - ROS_DOMAIN_ID=42
  - ROS_DISCOVERY_SERVER=192.168.0.50:11811
```

---

## Multi-Vehicle Ground Control Station Setup

All MAVROS instances forward MAVLink telemetry streams to the ground station laptop over UDP port `14550`:
- **Leader**: `gcs_url:="udp://@192.168.0.107:14550"` (SysID 50)
- **Follower L**: `gcs_url:="udp://@192.168.0.107:14550"` (SysID 52)
- **Follower R**: `gcs_url:="udp://@192.168.0.107:14550"` (SysID 51)

Because each aircraft broadcasts a distinct system identifier, QGroundControl detects all three vehicles on a single UDP port. Operators can monitor telemetry and switch active control using the vehicle selector dropdown in QGroundControl.

---

<div align="center">

| [Previous: **06 - Formation Algorithm**](formation-algorithm.md) | [**Documentation Roadmap**](../README.md#documentation-roadmap) | [Next: **08 - SITL Simulation**](simulation.md) |
| :--- | :---: | ---: |

</div>

