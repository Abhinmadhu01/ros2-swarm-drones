# Software Setup & Execution

Guide for deploying the containerized ROS 2 Humble autonomous swarm stack on Raspberry Pi 5 companion computers.

---

## Architecture Overview

The system uses containerized deployments on each Raspberry Pi 5 to ensure consistent execution environments across all aircraft:

```text
Raspberry Pi 5 (Host OS: 64-bit Ubuntu 22.04 / Raspberry Pi OS)
  └── Docker Engine & Compose v2
        └── Container: ros2-imx500-rpi5:swarm (from Abhinmadhu01/ros2-imx500-rpi5)
              ├── ROS 2 Humble Base
              ├── FastDDS Discovery Server (Leader) / Super-Client (Followers)
              ├── MAVROS (/dev/ttyACM0 @ 921600 baud)
              └── Formation Controller Node (drone_formation)
```

The base image `ros2-imx500-rpi5:swarm` (or `:base`) is built locally using the repository:
**[https://github.com/Abhinmadhu01/ros2-imx500-rpi5](https://github.com/Abhinmadhu01/ros2-imx500-rpi5)**

---

## Workspace Layout

Each companion computer hosts its vehicle-specific workspace inside `~/alien_ws/drone_swarm`:

- **`Leader_drone/`**: Houses MAVROS launch configs for the Leader (`leader_apm.launch`) and FastDDS discovery server service.
- **`Follower_L/`**: Houses MAVROS launch configs (`followerL_apm.launch`) and the Left Wing formation tracking nodes.
- **`Follower_r/`**: Houses MAVROS launch configs (`followerR_apm.launch`), Right Wing formation tracking nodes, and optional vision tagging pipelines.

---

## 1. Configure Workspace Volume Mounts

In each vehicle's `docker-compose.yaml`, the volume mount points to the host workspace path:

```yaml
volumes:
  - /home/rpios5/alien_ws/drone_swarm:/home/ros/drone_swarm/:rw
```

If your local username or folder path differs, adjust this path to match your environment (e.g. `/home/<your-user>/drone_swarm`) prior to starting containers.

---

## 2. Launching the Swarm Stack

### Step 1: Start Leader Vehicle Stack
On the Leader Raspberry Pi (`192.168.0.50`):

```bash
cd ~/alien_ws/Leader_drone/compose_swarm/
docker compose up -d
```

This launches:
1. `discovery_server`: FastDDS discovery server listening on port `11811`.
2. `mavros_leader`: MAVROS node connected to `/dev/ttyACM0` publishing to namespace `/leader`.

### Step 2: Start Follower L Vehicle Stack
On the Follower L Raspberry Pi:

```bash
cd ~/alien_ws/Follower_L/compose_swarm/
docker compose up -d
```

This launches:
1. `mavros_followerL`: MAVROS node connected to `/dev/ttyACM0` publishing to namespace `/followerL`.
2. `script_followerL`: Formation node executing `followerL_script_v.py` streaming setpoints at 20 Hz.

### Step 3: Start Follower R Vehicle Stack
On the Follower R Raspberry Pi:

```bash
cd ~/alien_ws/Follower_r/compose_swarm/
docker compose up -d
```

This launches:
1. `mavros_followerR`: MAVROS node connected to `/dev/ttyACM0` publishing to namespace `/followerR`.
2. `script_followerR`: Formation node executing `followerR_script_v.py` streaming setpoints at 20 Hz.

---

## 3. Verifying Communication

From any machine connected to the swarm network with `super_client.xml`:

```bash
export FASTRTPS_DEFAULT_PROFILES_FILE=/path/to/super_client.xml
ros2 topic list
```

Verify that topics from all three namespaces appear:
```text
/leader/state
/leader/local_position/pose
/followerL/state
/followerL/setpoint_position/local
/followerR/state
/followerR/setpoint_position/local
```

---

<div align="center">

| [Previous: **02 - Hardware Setup**](../hardware/README.md) | [**Documentation Roadmap**](../../README.md#documentation-roadmap) | [Next: **04 - ROS 2 Nodes**](nodes.md) |
| :--- | :---: | ---: |

</div>

