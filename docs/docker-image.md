# Docker Image Build Guide

The swarm system runs inside a Docker image called `alien_image:swarm`. This document explains how to build it.

## Base Requirements

The image must contain:

- **Ubuntu 22.04** (Jammy)
- **ROS 2 Humble** (full desktop or `ros-humble-ros-base`)
- **MAVROS** (`ros-humble-mavros` and `ros-humble-mavros-extras`)
- **ArduPilot SITL** dependencies (for simulation only)
- **Python 3** with `rclpy`
- A non-root user `ros` with sudo access
- **colcon** build tools
- **FastDDS** tools (`fastdds` CLI)

## Dockerfile

```dockerfile
FROM ros:humble-ros-base-jammy

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ros-humble-mavros \
    ros-humble-mavros-extras \
    python3-pip \
    python3-colcon-common-extensions \
    git \
    wget \
    sudo \
    && rm -rf /var/lib/apt/lists/*

# Install MAVROS geographiclib datasets
RUN wget https://raw.githubusercontent.com/mavlink/mavros/master/mavros/scripts/install_geographiclib_datasets.sh \
    && bash install_geographiclib_datasets.sh \
    && rm install_geographiclib_datasets.sh

# Create non-root user
RUN useradd -m -s /bin/bash ros && \
    echo "ros ALL=(ALL) NOPASSWD: ALL" >> /etc/sudoers

# For SITL: install ArduPilot dependencies (optional — omit for field-only image)
# RUN apt-get update && apt-get install -y \
#     python3-pexpect python3-future python3-lxml \
#     && rm -rf /var/lib/apt/lists/*

USER ros
WORKDIR /home/ros

# Source ROS on login
RUN echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc

CMD ["bash"]
```

## Build the Image

```bash
docker build -t alien_image:swarm .
```

## Transfer to Raspberry Pis

```bash
# Save on build machine
docker save alien_image:swarm | gzip > alien_image_swarm.tar.gz

# Transfer to each Pi
scp alien_image_swarm.tar.gz rpios5@<pi-ip>:~/

# Load on each Pi
ssh rpios5@<pi-ip> "docker load < ~/alien_image_swarm.tar.gz"
```

## ARM64 Cross-Build (for Raspberry Pi)

If building on an x86 machine for ARM64 Pis:

```bash
docker buildx build --platform linux/arm64 -t alien_image:swarm --load .
```

