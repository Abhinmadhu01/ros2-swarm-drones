# Docker Image Specification & Build Guide

The swarm system runs inside containerized environments built for Raspberry Pi 5 companion computers using the base image `ros2-imx500-rpi5:swarm` (or `ros2-imx500-rpi5:base`).

---

## Base Image Repository

> [!IMPORTANT]
> The Docker image `ros2-imx500-rpi5:swarm` (or `:base`) is **not hosted on Docker Hub**. It is built from the source repository:
>
> **[https://github.com/Abhinmadhu01/ros2-imx500-rpi5](https://github.com/Abhinmadhu01/ros2-imx500-rpi5)**

This repository provides the complete Dockerfile, build scripts, and configuration optimized for Raspberry Pi 5. It includes:
- Ubuntu 22.04 LTS (Jammy ARM64)
- ROS 2 Humble Base / Desktop
- MAVROS and GeographicLib datasets
- Sony IMX500 AI Camera drivers (Picamera2, libcamera) for optional vision payload workloads
- FastDDS discovery server and client CLI tools

---

## Building and Tagging the Image

### Step 1: Clone the Image Repository
On your Raspberry Pi 5 or an ARM64-capable build machine:

```bash
git clone https://github.com/Abhinmadhu01/ros2-imx500-rpi5.git
cd ros2-imx500-rpi5
```

### Step 2: Build the Container Image
Build and tag it with the exact name referenced by the swarm compose files:

```bash
docker build -t ros2-imx500-rpi5:swarm .
```

If you need the base image without swarm additions:
```bash
docker build -t ros2-imx500-rpi5:base .
```

If you are cross-building on an x86_64 workstation for Raspberry Pi 5:
```bash
docker buildx build --platform linux/arm64 -t ros2-imx500-rpi5:swarm --load .
```

---

## Distributing the Image Across Swarm Drones

To avoid building the Docker image on all three Raspberry Pis, build it once and transfer the saved image archive:

```bash
# 1. Save and compress the image
docker save ros2-imx500-rpi5:swarm | gzip > ros2_imx500_rpi5_swarm.tar.gz

# 2. Transfer archive to Follower L and Follower R over WiFi or SCP
scp ros2_imx500_rpi5_swarm.tar.gz rpios5@<follower-ip>:~/

# 3. Load the image on each follower Pi
ssh rpios5@<follower-ip> "docker load < ~/ros2_imx500_rpi5_swarm.tar.gz"
```

---

## Verification

Run this check on each drone to verify image availability:

```bash
docker images | grep ros2-imx500-rpi5
```

Expected output:
```
ros2-imx500-rpi5    swarm    ...    ...    ...
```

Once verified, the swarm compose files (`docker-compose.yaml`) will run out-of-the-box without pulling from external registries.

---

<div align="center">

| [Previous: **09 - Troubleshooting Guide**](troubleshooting.md) | [**Documentation Roadmap**](../README.md#documentation-roadmap) | [Next: **01 - Safety Guide (SAFETY.md)**](../SAFETY.md) |
| :--- | :---: | ---: |

</div>
