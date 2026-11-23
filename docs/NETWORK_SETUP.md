# Network Setup and Lessons Learned

Detailed configuration for the WiFi network, FastDDS Discovery Server, and multi-vehicle MAVLink routing.

---

## Network Architecture

```
                    5GHz WiFi Router (e.g., TP-Link)
                              192.168.0.1
                                   |
         +-------------------------+-------------------------+
         |                         |                         |
   Leader Pi 5               Follower L Pi 5           Follower R Pi 5
   192.168.0.50              192.168.0.xx              192.168.0.xx
   FastDDS Server (11811)    FastDDS Super-Client      FastDDS Super-Client
   MAVROS (sysid=50)         MAVROS (sysid=52)         MAVROS (sysid=51)
         |                         |                         |
         +-------------------------+-------------------------+
                                   |
                             GCS Laptop
                           192.168.0.107
                           UDP Port 14550
                           (QGroundControl)
```

---

## Critical Field Lesson: Why FastDDS Discovery Server is Required

In standard ROS 2 configurations, DDS node discovery relies on **UDP multicast** (such as 239.255.0.1).

### The Real-World Failure Mode:
During initial field experiments with commercial 5GHz access points (tested with TP-Link 5GHz routers), standard ROS 2 multicast discovery caused severe issues:
1. **Multicast Packet Flooding**: Consumer router firmware often handles wireless multicast inefficiently (converting multicast frames to multiple unicast transmissions or throttling them).
2. **Router Instability & Restarts**: Continuous multi-node discovery packet bursts overloaded the access point, causing connection dropouts, high latency spikes, and in several instances, forced the TP-Link router to restart mid-operation.

### The Solution: FastDDS Discovery Server
Switching to the **FastDDS Discovery Server** resolved this issue completely:
- Communication shifts to point-to-point **UDP unicast** directed specifically to the Leader Pi (`192.168.0.50:11811`).
- Eliminates wireless multicast packets entirely.
- Ensures zero router reboots and reliable, low-latency topic streaming across the swarm.

---

## Server Configuration (Leader Drone)

The discovery server runs as a background service inside Docker on the Leader Pi:

```yaml
discovery_server:
  image: alien_image:swarm
  container_name: discovery_server
  network_mode: "host"
  environment:
    - ROS_DOMAIN_ID=42
  command: fastdds discovery -i 0 -p 11811
```

- Listening Port: `11811` (UDP)
- Domain ID: `42`

---

## Client Configuration (Follower Drones & GCS)

Each follower container points to the leader discovery server via the environment variable:

```yaml
environment:
  - ROS_DOMAIN_ID=42
  - ROS_DISCOVERY_SERVER=192.168.0.50:11811
```

### Super-Client Profile (`super_client.xml`)
For introspective tools like `ros2 topic list` or `ros2 topic echo` to discover all swarm endpoints, FastDDS requires super-client participant configuration:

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

To use it on any client machine:
```bash
export FASTRTPS_DEFAULT_PROFILES_FILE=/path/to/super_client.xml
ros2 topic list
```

---

## Multi-Vehicle GCS Setup (QGroundControl)

All three MAVROS nodes forward telemetry to the GCS station laptop via UDP:
- **Leader**: `gcs_url:="udp://@192.168.0.107:14550"` with target system ID `50`
- **Follower L**: `gcs_url:="udp://@192.168.0.107:14550"` with target system ID `52`
- **Follower R**: `gcs_url:="udp://@192.168.0.107:14550"` with target system ID `51`

Because each vehicle has a unique `SYSID_THISMAV` (50, 51, 52), QGroundControl automatically detects and displays all three aircraft simultaneously. Operators can switch between vehicles using the top-left dropdown in QGroundControl.

---

## Adapting to Your Own IP Subnet

If your access point uses a different subnet (e.g., `192.168.1.x`):
1. Update `192.168.0.50` to your leader IP in:
   - `super_client.xml` in each drone's `drone_swarm/` directory.
   - All `docker-compose.yaml` files (`ROS_DISCOVERY_SERVER`).
2. Update `192.168.0.107` to your GCS laptop IP in:
   - Launch files in `mav_com/launch/*_apm.launch` (`gcs_url` argument).
