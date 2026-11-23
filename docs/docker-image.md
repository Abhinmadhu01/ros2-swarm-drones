# Docker Image Specification and Build Guide

The swarm system runs inside containerized environments built for the Raspberry Pi 5 companion computers.

## Base Image Repository

The Docker image used across all three drones is developed and maintained in:

**[https://github.com/Abhinmadhu01/ros2-imx500-rpi5](https://github.com/Abhinmadhu01/ros2-imx500-rpi5)**

This image integrates:
- Ubuntu 22.04 LTS (Jammy ARM64)
- ROS 2 Humble Desktop / Base
- MAVROS and GeographicLib datasets
- Sony IMX500 AI Camera drivers, libcamera, and Picamera2
- FastDDS discovery server and client tools

In this swarm repository, the image is tagged locally as `alien_image:swarm` (and `alien_image:testing` for the vision/tagging container).

---

## Building the Image

Follow the instructions in the [ros2-imx500-rpi5](https://github.com/Abhinmadhu01/ros2-imx500-rpi5) repository to build the image directly on the Raspberry Pi 5 or via Docker Buildx.

### Direct Build on Raspberry Pi 5

```bash
git clone https://github.com/Abhinmadhu01/ros2-imx500-rpi5.git
cd ros2-imx500-rpi5
docker build -t alien_image:swarm .
```

### Cross-Compilation for ARM64 (from x86_64 host)

```bash
docker buildx build --platform linux/arm64 -t alien_image:swarm --load .
```

---

## Distributing to the Swarm Drones

Once built on your development station or on the leader drone, export the image archive to transfer it to the follower drones:

```bash
# Export the image
docker save alien_image:swarm | gzip > alien_image_swarm.tar.gz

# Copy to follower drones via scp
scp alien_image_swarm.tar.gz rpios5@<follower-ip>:~/

# Load the image on each drone
ssh rpios5@<follower-ip> "docker load < ~/alien_image_swarm.tar.gz"
```

---

## Verifying the Image

Verify that the image is available locally on each companion computer:

```bash
docker images | grep alien_image
```

Expected output:
```
alien_image    swarm    ...    ...    ...
```
