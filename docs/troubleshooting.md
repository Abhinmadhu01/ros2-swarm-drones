# Troubleshooting & Diagnostic Guide

Diagnostic matrix and debugging procedures for resolving common hardware, network, and flight software issues.

---

## Diagnostic Matrix

| Issue Symptom | Root Cause | Resolution Procedure |
| :--- | :--- | :--- |
| **"Waiting for mavros connection" logged continuously** | Serial port mismatch or permissions issue on `/dev/ttyACM0` | 1. Check if `/dev/ttyACM0` exists on host: `ls -l /dev/ttyACM*`.<br>2. Ensure user is in `dialout` group: `sudo usermod -a -G dialout $USER`.<br>3. Verify baud rate matches ArduCopter `SERIAL0_BAUD=921600`. |
| **"Leader pose stale" warning in follower logs** | FastDDS Discovery Server unreachable or leader node offline | 1. Ping Leader Pi: `ping 192.168.0.50`.<br>2. Check if discovery container is running on Leader: `docker ps`.<br>3. Verify `ROS_DISCOVERY_SERVER=192.168.0.50:11811` in `.env` / compose. |
| **Followers do not track leader maneuvers** | Follower flight controller not in GUIDED mode | Follower node only streams setpoints; ArduCopter requires vehicle flight mode to be switched to **GUIDED** via RC transmitter or QGroundControl to accept local setpoints. |
| **Topics not visible across multiple machines** | Client participant running in simple discovery mode | FastDDS requires participant profile configuration. Ensure environment variable is exported: `export FASTRTPS_DEFAULT_PROFILES_FILE=/path/to/super_client.xml`. |
| **Wi-Fi router crashes / reboots during operation** | Multicast packet flooding from default DDS discovery | Ensure FastDDS Discovery Server is active on all nodes. Unicast UDP eliminates router multicast overload. |
| **Position setpoint stream rate too low (<5 Hz or 0 Hz)** | MAVLink data stream rate unconfigured or suppressed in ArduCopter firmware / QGC | 1. **Permanent fix (Advisable)**: In ArduCopter Full Parameter List, set `SR0_POSITION=10`, `SR0_EXTRA1=10` with QGC "Controlled By vehicle" enabled.<br>2. **QGC control**: In QGC Telemetry settings, disable "Controlled By vehicle" and set Position and Extra 1 dropdowns to $\ge 10\text{ Hz}$.<br>3. **Service call**: `ros2 service call /leader/mavros/set_stream_rate mavros_msgs/srv/StreamRate "{stream_id: 0, message_rate: 10, on_off: true}"`. |
| **Mid-air drift or ingress crossing on takeoff** | Drones staged in reverse wing positions on ground | Ground staging violation. Verify Follower L is physically placed on Left Wing and Follower R on Right Wing prior to takeoff. |

---

## Diagnostic Commands

### 1. Verify MAVROS FCU Connection
```bash
docker logs mavros_leader 2>&1 | grep "CON:"
```
Expected output: `CON: Got HEARTBEAT`.

### 2. Verify Cross-Machine Topic Streaming
```bash
export FASTRTPS_DEFAULT_PROFILES_FILE=super_client.xml
ros2 topic hz /leader/local_position/pose
```
Expected output: `average rate: 10.0Hz` to `20.0Hz`.

### 3. Check Serial Device Permissions
```bash
ls -la /dev/ttyACM0
```

---

<div align="center">

| [Previous: **08 - SITL Simulation**](simulation.md) | [**Documentation Roadmap**](../README.md#documentation-roadmap) | [Next: **10 - Base Docker Image**](docker-image.md) |
| :--- | :---: | ---: |

</div>

