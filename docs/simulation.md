# SITL Multi-Drone Simulation

Step-by-step guide for running the complete 3-drone autonomous swarm inside ArduPilot Software-In-The-Loop (SITL) simulation.

---

## Simulation Architecture

When executed on a single developer workstation, all three instances run inside Docker containers using `network_mode: "host"`, mapping distinct TCP/UDP communication ports:

| Vehicle | Instance | System ID | FCU Port (TCP) | GCS MAVLink Port | Compose Directory |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Leader** | 0 | 1 | `5760` | `udp:14550` | `Leader_drone/compose_swarm_sitl/` |
| **Follower L** | 1 | 2 | `5770` | `udp:14550` | `Follower_L/compose_swarm_sitl/` |
| **Follower R** | 2 | 3 | `5780` | `udp:14550` | `Follower_r/compose_swarm_sitl/` |

---

## Step-by-Step Execution

### Step 1: Start Leader Stack (Terminal 1)
```bash
cd Leader_drone/compose_swarm_sitl/
docker compose up
```
Spins up ArduCopter SITL (instance 0), FastDDS Discovery Server (:11811), and Leader MAVROS node.

### Step 2: Start Follower L Stack (Terminal 2)
```bash
cd Follower_L/compose_swarm_sitl/
docker compose up
```
Spins up ArduCopter SITL (instance 1) and Follower L MAVROS node.

### Step 3: Start Follower R Stack (Terminal 3)
```bash
cd Follower_r/compose_swarm_sitl/
docker compose up
```
Spins up ArduCopter SITL (instance 2) and Follower R MAVROS node.

### Step 4: Run Formation Controller Nodes

In a separate terminal for Follower L:
```bash
docker exec -it script_followerL bash -c \
  "source /opt/ros/humble/setup.bash && \
   cd /home/ros/drone_swarm && source install/setup.bash && \
   ros2 run drone_formation followerL_script_v.py"
```

In a separate terminal for Follower R:
```bash
docker exec -it script_followerR bash -c \
  "source /opt/ros/humble/setup.bash && \
   cd /home/ros/drone_swarm && source install/setup.bash && \
   ros2 run drone_formation followerR_script_v.py"
```

---

## Flight Verification

<p align="center">
  <img src="images/simulation/swarm_sitl_formation_flight.png" width="850" alt="3-Drone SITL Swarm Simulation in V-Formation" />
  <br>
  <em>Multi-vehicle SITL simulation: Leader and two followers holding dynamic 45° V-formation across ArduCopter instances in QGroundControl.</em>
</p>

### Simulation Media Recordings
Recordings demonstrating the 3-drone swarm takeoff and formation tracking in SITL simulation:
- **Hero Flight Animation**: [docs/media/swarm_sitl_formation_hero.gif](media/swarm_sitl_formation_hero.gif) (4.5 MB, looping animated GIF)
- **Full Video Screencast**: [docs/media/swarm_sitl_formation_flight.webm](media/swarm_sitl_formation_flight.webm) (27 MB, WebM format)

### Operating Procedure
Connect QGroundControl to UDP port 14550:
1. Arm and take off the Leader drone to 10m altitude in GUIDED mode.
2. Arm Follower L and Follower R and switch them to GUIDED mode.
3. Command waypoints for the Leader; the followers will track in real-time, holding the 45-degree V-formation geometry with altitude separation.

---

<div align="center">

| [Previous: **07 - Network & FastDDS**](network-setup.md) | [**Documentation Roadmap**](../README.md#documentation-roadmap) | [Next: **09 - Troubleshooting Guide**](troubleshooting.md) |
| :--- | :---: | ---: |

</div>

