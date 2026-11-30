# Package Installation & Dockerfile Customization Guide

Comprehensive guide for installing, configuring, and verifying all required software packages natively (for Raspberry Pi 4, Pi 5, or Ubuntu workstations) and instructions for embedding them into the base Docker image (`ros2-imx500-rpi5`).

---

## Overview

The autonomous drone swarm stack relies on three core software layers:
1. **ROS 2 Humble & FastDDS**: Core middleware and Unicast Discovery Server.
2. **MAVROS & GeographicLib**: Bridge between ROS 2 topics and ArduPilot MAVLink telemetry.
3. **ArduPilot SITL**: Software-In-The-Loop flight simulator executing ArduCopter firmware.

> [!TIP]
> If using **Raspberry Pi 5**, you can directly pull/build the base image `ros2-imx500-rpi5:swarm` (or `:base`) from [ros2-imx500-rpi5](https://github.com/Abhinmadhu01/ros2-imx500-rpi5) as documented in [docs/docker-image.md](docker-image.md).
> If using **Raspberry Pi 4**, running a native bare-metal setup, or customizing your own container, follow the package installation and verification steps below.

---

## 1. ROS 2 Humble Installation & Verification

### Installation (Ubuntu 22.04 LTS / 64-bit OS)
Set up the official ROS 2 apt repository:

```bash
# 1. Ensure UTF-8 locale
sudo apt update && sudo apt install -y locales
sudo locale-gen en_US en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
export LANG=en_US.UTF-8

# 2. Enable universe repository and install curl
sudo apt install -y software-properties-common curl gnupg lsb-release
sudo add-apt-repository universe -y

# 3. Add ROS 2 GPG key
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg

# 4. Add repository to source list
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(source /etc/os-release && echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null

# 5. Install ROS 2 Humble Base and development tools
sudo apt update
sudo apt install -y ros-humble-ros-base python3-colcon-common-extensions python3-rosdep python3-pip
```

### Verification
Verify that the ROS 2 environment sources and reports healthy status:

```bash
source /opt/ros/humble/setup.bash
ros2 doctor
```
*Expected Output*: System check returns `All 4 checks passed` or basic environment info without critical errors.

---

## 2. MAVROS Installation & Verification

MAVROS translates ROS 2 messages into MAVLink packets for the ArduPilot autopilot. It requires geographic conversion datasets provided by GeographicLib.

### Installation
```bash
# 1. Install MAVROS and extra message packages
sudo apt install -y ros-humble-mavros ros-humble-mavros-extras ros-humble-mavros-msgs

# 2. Install required GeographicLib datasets (Geoid separation, magnetic declination)
sudo /opt/ros/humble/lib/mavros/install_geographiclib_datasets.sh
```

### Verification
Confirm MAVROS node executables and dataset files exist:

```bash
# Verify packages are registered in ROS 2
ros2 pkg list | grep mavros

# Verify GeographicLib datasets installed
ls -la /usr/share/GeographicLib/geoids/
```
*Expected Output*:
```text
mavros
mavros_extras
mavros_msgs
```
And `/usr/share/GeographicLib/geoids/` contains `egm96-5.pgm`.

---

## 3. ArduPilot SITL Installation (Official Docs Method) & Verification

ArduPilot SITL simulates the autopilot firmware on your companion computer or workstation without physical flight hardware.

### Installation
Follow the official ArduPilot development environment setup:

```bash
# 1. Clone ArduPilot with all submodules
git clone --recurse-submodules https://github.com/ArduPilot/ardupilot.git
cd ardupilot

# 2. Run official automated prerequisites installer
Tools/environment_install/install-prereqs-ubuntu.sh -y

# 3. Reload environment variables and PATH
source ~/.profile
source ~/.bashrc

# 4. Configure build system for SITL and compile ArduCopter
./waf configure --board sitl
./waf copter
```

### Verification
Run a standalone ArduCopter SITL test instance to ensure the binary builds and boots:

```bash
# Test run ArduCopter SITL on instance 0
Tools/autotest/sim_vehicle.py -v ArduCopter -f quad --console --map
```
*Expected Output*:
- MAVProxy console opens.
- ArduCopter firmware initializes: `EKF3 IMU0 initialised`, `GPS 1: detected`, and arrives at `Arm: Ready to Arm`.
- Exit with `Ctrl+C`.

---

## 4. FastDDS Discovery Server Tools Installation & Verification

To eliminate router multicast crashes, eProsima FastDDS Discovery Server tools must be available.

### Installation
```bash
sudo apt install -y fastdds-tools libfastrtps-dev
```

### Verification
```bash
fastdds discovery --help
```
*Expected Output*: Displays command usage for `fastdds discovery -i <id> -p <port>`.

---

## 5. Adding Required Packages Inside `ros2-imx500-rpi5` Dockerfile

If you are modifying the base [ros2-imx500-rpi5](https://github.com/Abhinmadhu01/ros2-imx500-rpi5) repository to build your own custom `ros2-imx500-rpi5:swarm`, add the following layers to the Dockerfile:

```dockerfile
# -------------------------------------------------------------------
# Swarm & SITL Additions: MAVROS, GeographicLib, and FastDDS
# -------------------------------------------------------------------
USER root

# Install MAVROS and networking tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    ros-humble-mavros \
    ros-humble-mavros-extras \
    ros-humble-mavros-msgs \
    fastdds-tools \
    python3-pip \
    iputils-ping \
    net-tools \
    && rm -rf /var/lib/apt/lists/*

# Install GeographicLib datasets
RUN /opt/ros/humble/lib/mavros/install_geographiclib_datasets.sh

# Ensure python symlink exists for ArduPilot SITL scripts
RUN ln -sf /usr/bin/python3 /usr/bin/python

# Switch back to non-root container user
USER ros
WORKDIR /home/ros
```

### Build & Tag Image
```bash
docker build -t ros2-imx500-rpi5:swarm .
```

---

<div align="center">

| [Previous: **10 - Base Docker Image**](docker-image.md) | [**Documentation Roadmap**](../README.md#documentation-roadmap) | [Next: **08 - SITL Simulation**](simulation.md) |
| :--- | :---: | ---: |

</div>
