# Drone Swarm Workspace

A clean, modular ROS2 workspace for multi-drone swarm simulation and control with ArduPilot SITL and MAVROS.

## Workspace Structure

```
/home/open_drone/drone_swarm/
├── src/
│   ├── drone_configs/          # MAVROS configuration files for all drones
│   │   ├── config/
│   │   │   ├── leader_mavros.yaml      # Leader (sysid=1, port 5760)
│   │   │   ├── ditto1_mavros.yaml      # Follower 1 (sysid=2, port 5770)
│   │   │   └── ditto2_mavros.yaml      # Follower 2 (sysid=3, port 5780)
│   │   ├── CMakeLists.txt
│   │   └── package.xml
│   │
│   ├── drone_bringup/          # Launch files and world configurations
│   │   ├── launch/
│   │   │   ├── swarm_multi_drone.launch.py   # Main multi-drone launcher
│   │   │   ├── leader.launch.py              # Leader launcher (with Gazebo)
│   │   │   ├── ditto1.launch.py              # Ditto1 launcher
│   │   │   └── ditto2.launch.py              # Ditto2 launcher
│   │   ├── worlds/                           # (Optional) custom world files
│   │   ├── config/                           # (Optional) bridge configs
│   │   ├── CMakeLists.txt
│   │   └── package.xml
│   │
│   └── drone_description/      # Models, URDFs, and world files
│       ├── worlds/
│       │   └── runway.sdf      # Gazebo runway world
│       ├── models/             # (Optional) custom model files
│       ├── CMakeLists.txt
│       └── package.xml
```

## Setup & Build

### 1. Create workspace (if not already done)
```bash
mkdir -p ~/drone_swarm/src
cd ~/drone_swarm
```

### 2. Build the packages
```bash
cd ~/drone_swarm
colcon build --packages-select drone_configs drone_bringup drone_description
source install/setup.bash
```

### 3. Verify packages are installed
```bash
ros2 pkg list | grep drone
```

Expected output:
```
drone_bringup
drone_configs
drone_description
```

## Running Multi-Drone Swarm

### Option 1: Launch all three drones
```bash
source ~/drone_swarm/install/setup.bash
ros2 launch drone_bringup swarm_multi_drone.launch.py
```

### Option 2: Launch specific drones
```bash
# Launch only Leader and Ditto1
ros2 launch drone_bringup swarm_multi_drone.launch.py launch_leader:=true launch_ditto1:=true launch_ditto2:=false
```

### Option 3: Launch individual drones (manual)
```bash
# Terminal 1: Leader (includes Gazebo)
ros2 launch drone_bringup leader.launch.py

# Terminal 2: Ditto1
ros2 launch drone_bringup ditto1.launch.py

# Terminal 3: Ditto2
ros2 launch drone_bringup ditto2.launch.py
```

## Verifying Drones Are Running

### Check MAVROS connections
```bash
# Leader
ros2 topic echo /Leader/mavros/state

# Ditto1
ros2 topic echo /Ditto1/mavros/state

# Ditto2
ros2 topic echo /Ditto2/mavros/state
```

### List all ROS2 nodes
```bash
ros2 node list
```

Expected output:
```
/Leader/mavros_node
/Ditto1/mavros_node
/Ditto2/mavros_node
```

### Check SITL connections
```bash
# Each SITL instance should be listening on its SITL port
netstat -tuln | grep 550
```

Expected output:
```
127.0.0.1:5501  (Leader)
127.0.0.1:5511  (Ditto1)
127.0.0.1:5521  (Ditto2)
```

## Drone Configuration Summary

| Drone    | System ID | SITL Port | FCU Port | SITL Listen | FDM Port | Namespace |
|----------|-----------|-----------|----------|-------------|----------|-----------|
| Leader   | 1         | 5760      | 9002     | 5501        | 9002     | Leader    |
| Ditto1   | 2         | 5770      | 9012     | 5511        | 9012     | Ditto1    |
| Ditto2   | 3         | 5780      | 9022     | 5521        | 9022     | Ditto2    |

**GCS Port (QGroundControl)**: UDP 14550 (shared by all drones)

## Modifying MAVROS Configuration

All MAVROS configs are in `drone_configs/config/`. To modify:

```bash
cd ~/drone_swarm/src/drone_configs/config
nano leader_mavros.yaml    # Edit Leader config
nano ditto1_mavros.yaml    # Edit Ditto1 config
nano ditto2_mavros.yaml    # Edit Ditto2 config
```

After editing, rebuild and source:
```bash
cd ~/drone_swarm
colcon build --packages-select drone_configs
source install/setup.bash
```

## Adding Custom Worlds

1. Copy your SDF world file to `drone_description/worlds/`
2. Update the launch files to use your world name
3. Rebuild and re-source

## Next Steps

- Add **follower control scripts** (formation flying logic)
- Add **URDF/SDF models** to `drone_description/models/`
- Add **RViz configurations** for visualization
- Add **custom bridge configurations** in `drone_bringup/config/`

## Troubleshooting

### MAVROS won't connect
- Check that SITL instances are running: `netstat -tuln | grep 550`
- Verify fcu_url in MAVROS YAML matches SITL port
- Check log: `ros2 run mavros mavros_node --help`

### Gazebo won't start
- Ensure Gazebo is installed: `which gz`
- Check runway.sdf exists: `ls ~/drone_swarm/install/drone_description/share/drone_description/worlds/`

### Drones interfere with each other
- Verify each SITL has unique port
- Verify FDM ports don't overlap (9002, 9012, 9022)
- Check Gazebo physics settings in runway.sdf

## License

Apache 2.0
