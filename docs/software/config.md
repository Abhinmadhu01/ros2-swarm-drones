# Configuration Reference

Comprehensive guide to configuration parameters across Docker Compose, ROS 2 launch files, FastDDS XML profiles, and ArduCopter firmware.

---

## 1. Environment Configuration (`.env`)

Template file `.env.example` is located at repository root. Copy to `.env` to customize runtime values:

```ini
# FastDDS Discovery Server IP (Default: Leader Pi)
DISCOVERY_SERVER_IP=192.168.0.50
DISCOVERY_SERVER_PORT=11811

# Ground Control Station (QGroundControl) IP
GCS_IP=192.168.0.107

# ROS 2 Domain ID (must match across all swarm agents)
ROS_DOMAIN_ID=42

# Serial Device path for Flight Controller (Cube)
FCU_DEVICE=/dev/ttyACM0
FCU_BAUD=921600

# Base Docker Image (ros2-imx500-rpi5:swarm or ros2-imx500-rpi5:base)
SWARM_DOCKER_IMAGE=ros2-imx500-rpi5:swarm
```

---

## 2. FastDDS Super-Client XML Profile (`super_client.xml`)

Located in each vehicle's `drone_swarm/` directory:

```xml
<?xml version="1.0" encoding="utf-8"?>
<profiles xmlns="http://eprosima.com/XMLSchemas/fastRTPS_Profiles">
    <participant profile_name="super_client_profile" is_default_profile="true">
        <rtps>
            <builtin>
                <discovery_config>
                    <discoveryProtocol>SUPER_CLIENT</discoveryProtocol>
                    <discoveryServersList>
                        <RemoteServer prefix="44.53.00.5f.45.50.52.4f.53.49.4d.41">
                            <metatrafficUnicastLocatorList>
                                <locator>
                                    <udpv4>
                                        <address>192.168.0.50</address>
                                        <port>11811</port>
                                    </udpv4>
                                </locator>
                            </metatrafficUnicastLocatorList>
                        </RemoteServer>
                    </discoveryServersList>
                </discovery_config>
            </builtin>
        </rtps>
    </participant>
</profiles>
```

---

## 3. MAVROS Launch File Configurations

Launch files are located in `src/mav_com/launch/`:

| Launch File | Target System ID | Default FCU URL | Default GCS URL | Namespace |
| :--- | :---: | :--- | :--- | :--- |
| `leader_apm.launch` | 50 | `/dev/ttyACM0:921600` | `udp://@192.168.0.107:14550` | `leader` |
| `followerL_apm.launch` | 52 | `/dev/ttyACM0:921600` | `udp://@192.168.0.107:14550` | `followerL` |
| `followerR_apm.launch` | 51 | `/dev/ttyACM0:921600` | `udp://@192.168.0.107:14550` | `followerR` |
| `leader_apm_sitl.launch` | 1 | `tcp://127.0.0.1:5760` | `udp://@192.168.0.104:14550` | `leader` |
| `followerL_apm_sitl.launch` | 2 | `tcp://127.0.0.1:5770` | `udp://@192.168.0.104:14550` | `followerL` |
| `followerR_apm_sitl.launch` | 3 | `tcp://127.0.0.1:5780` | `udp://@192.168.0.104:14550` | `followerR` |

---

## 4. ArduCopter Autopilot Parameters & Telemetry Stream Rates

Configure these parameters via Mission Planner or QGroundControl on each Cube flight controller:

| Parameter | Recommended Value | Purpose |
| :--- | :---: | :--- |
| `SYSID_THISMAV` | 50 (Leader) / 52 (Follower L) / 51 (Follower R) | Distinguishes vehicles on MAVLink network |
| `SERIAL0_BAUD` | `921600` | High-speed USB communication baud rate |
| `SR0_POSITION` | `10` | Streams local/global position telemetry at 10 Hz |
| `SR0_EXTRA1` | `10` | Streams vehicle attitude quaternion at 10 Hz |
| `SR0_RAW_SENS` | `2` | Streams IMU / sensor telemetry at 2 Hz |
| `SR0_EXT_STAT` | `2` | Streams extended status telemetry at 2 Hz |
| `FRAME_CLASS` | `1` | Quadcopter configuration |
| `FRAME_TYPE` | `1` | X-frame motor configuration |
| `FS_GCS_ENABLE` | `1` | Failsafe on GCS connection timeout |
| `FS_THR_ENABLE` | `1` | Failsafe on RC signal loss |

### QGroundControl Stream Rate Configuration

In QGroundControl (**Application Settings $\to$ Telemetry $\to$ Stream Rates (ArduPilot Only)**), you have two operational modes:

<p align="center">
  <img src="../images/overview/qgc_stream_rate_controlled_by_vehicle_enabled.png" width="48%" alt="QGC Controlled By Vehicle Enabled" />
  &nbsp;
  <img src="../images/overview/qgc_stream_rate_controlled_by_vehicle.png" width="48%" alt="QGC Controlled By Vehicle Disabled - Controllable Parameters" />
  <br>
  <em>Left: "Controlled By vehicle" enabled (advisable: permanently set SR0 parameters in Full Parameter List to ≥10 Hz). Right: "Controlled By vehicle" disabled (manually set QGC stream rate dropdowns to ≥10 Hz).</em>
</p>

1. **Controlled By Vehicle (Advisable)**:
   - Toggle **"Controlled By vehicle" to ENABLED** (left image).
   - Because default firmware states may initialize streams to 0 Hz, permanently configure the stream rate parameters in the **Full Parameter List** (`SR0_POSITION=10`, `SR0_EXTRA1=10`).
   - *Why advisable*: The flight controller independently streams at high frequency on boot without relying on QGroundControl to command or maintain the rates.
2. **Controlled Over QGC**:
   - Toggle **"Controlled By vehicle" to DISABLED** (right image).
   - Manually set the unlocked stream rate dropdowns: **Position $\ge 10\text{ Hz}$** and **Extra 1 $\ge 10\text{ Hz}$**.

---

<div align="center">

| [Previous: **04 - ROS 2 Nodes**](nodes.md) | [**Documentation Roadmap**](../../README.md#documentation-roadmap) | [Next: **06 - Formation Algorithm**](../formation-algorithm.md) |
| :--- | :---: | ---: |

</div>

