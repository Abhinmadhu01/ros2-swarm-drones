# Network Setup Guide

Detailed configuration for the WiFi network and FastDDS Discovery Server.

## Network Topology

```
                    WiFi Router / AP
                    192.168.0.1
                        │
        ┌───────────────┼───────────────┐
        │               │               │
   Leader Pi       FollowerL Pi    FollowerR Pi
  192.168.0.50     192.168.0.xx    192.168.0.xx
  (Discovery       (Super Client)  (Super Client)
   Server)
        │               │               │
   GCS Laptop ─────────────────────────────
  192.168.0.107
```

## Why FastDDS Discovery Server?

ROS 2 Humble uses DDS for communication. By default, DDS uses **multicast** for peer discovery — but multicast is unreliable on WiFi and often blocked. The **FastDDS Discovery Server** replaces multicast with a centralised UDP unicast server, making discovery reliable over WiFi.

## FastDDS Discovery Server Configuration

### Server Side (Leader Pi)

The discovery server runs as a Docker container:

```yaml
discovery_server:
  image: alien_image:swarm
  container_name: discovery_server
  network_mode: "host"
  environment:
    - ROS_DOMAIN_ID=42
  command: fastdds discovery -i 0 -p 11811
```

### Client Side (All Nodes)

Every ROS 2 node that needs cross-machine communication must set:

```bash
export ROS_DISCOVERY_SERVER=192.168.0.50:11811
```

This is set in the `environment` section of each `docker-compose.yaml`.

### Super Client Configuration

For tools like `ros2 topic list` to see all topics across the network, they must run as a **super client**. The `super_client.xml` file configures this:

```xml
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

**Usage:**
```bash
export FASTRTPS_DEFAULT_PROFILES_FILE=/path/to/super_client.xml
ros2 topic list
```

## Adapting to Your Network

### If your leader IP is different from 192.168.0.50

Update in **all** locations:

1. `super_client.xml` (in each drone's `drone_swarm/` directory):
   ```xml
   <address>YOUR_LEADER_IP</address>
   ```

2. Every `docker-compose.yaml`:
   ```yaml
   - ROS_DISCOVERY_SERVER=YOUR_LEADER_IP:11811
   ```

3. Launch files (`gcs_url` parameter — this is for GCS forwarding):
   ```xml
   <arg name="gcs_url" default="udp://@YOUR_GCS_IP:14550" />
   ```

## Firewall Rules

Ensure these ports are open:

| Port | Protocol | Purpose |
|------|----------|---------|
| 11811 | UDP | FastDDS Discovery Server |
| 14550 | UDP | QGroundControl MAVLink |
| 7400-7500 | UDP | DDS data ports (auto-assigned) |

