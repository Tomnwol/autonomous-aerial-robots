# Crazyswarm 2 + software-in-the-loop, on the ROS 2 Jazzy stack the
# project documents (Ubuntu 24.04, Python 3.12). The host can be Fedora
# or Ubuntu: only Docker is installed there.
#
# Pins follow https://imrclab.github.io/crazyswarm2/installation.html
#   crazyswarm2 1.0.7
#   crazyflie-firmware 2025.02  (Python bindings used by backend:=sim)

ARG ROS_DISTRO=jazzy
FROM ros:${ROS_DISTRO}-ros-base

# ARGs before FROM are not visible below. Redeclare them.
ARG ROS_DISTRO
ARG CRAZYSWARM_REF=1.0.7
ARG FIRMWARE_REF=2025.02

ENV DEBIAN_FRONTEND=noninteractive \
    ROS_DISTRO=${ROS_DISTRO} \
    CRAZYSWARM_WS=/opt/crazyswarm_ws \
    FIRMWARE_PATH=/opt/crazyflie-firmware \
    PYTHONUNBUFFERED=1 \
    PIP_BREAK_SYSTEM_PACKAGES=1 \
    ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST \
    ROS_DOMAIN_ID=42

RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
        git \
        libboost-program-options-dev \
        libgl1 \
        libglib2.0-0 \
        libusb-1.0-0-dev \
        libx11-6 \
        libxext6 \
        libxrender1 \
        pkg-config \
        python3-colcon-common-extensions \
        python3-dev \
        python3-numpy \
        python3-pip \
        python3-rosdep \
        python3-setuptools \
        python3-transforms3d \
        python3-wheel \
        ros-${ROS_DISTRO}-joy \
        ros-${ROS_DISTRO}-motion-capture-tracking \
        ros-${ROS_DISTRO}-rviz2 \
        ros-${ROS_DISTRO}-rviz-default-plugins \
        ros-${ROS_DISTRO}-tf-transformations \
        swig \
    && rm -rf /var/lib/apt/lists/*

# rowan: attitude math used by the stack.
# cflib: Crazyradio backend, for the later hardware flights.
# --ignore-installed: apt ships PyYAML and transforms3d without a pip
# RECORD, so pip refuses to replace them. cflib needs NumPy 2, and the
# Ubuntu transforms3d does not run on it. 0.4.2 does, and lands in
# /usr/local ahead of the apt copy.
RUN pip3 install --no-cache-dir --ignore-installed \
        'transforms3d==0.4.2' \
        rowan \
        cflib

RUN rosdep init || true \
    && rosdep update --rosdistro "${ROS_DISTRO}"

WORKDIR /opt
RUN git clone --branch "${CRAZYSWARM_REF}" --recursive \
        https://github.com/IMRCLab/crazyswarm2.git \
        "${CRAZYSWARM_WS}/src/crazyswarm2" \
    && rm -rf "${CRAZYSWARM_WS}/src/crazyswarm2/.git"

WORKDIR ${CRAZYSWARM_WS}
RUN . "/opt/ros/${ROS_DISTRO}/setup.sh" \
    && rosdep install --from-paths src --ignore-src -r -y --rosdistro "${ROS_DISTRO}" \
    && colcon build --cmake-args -DCMAKE_BUILD_TYPE=Release \
    && rm -rf build log

# Firmware bindings live outside the ROS workspace, as the docs require.
WORKDIR /opt
RUN git clone --branch "${FIRMWARE_REF}" --single-branch --recursive \
        https://github.com/bitcraze/crazyflie-firmware.git \
        "${FIRMWARE_PATH}" \
    && rm -rf "${FIRMWARE_PATH}/.git"

WORKDIR ${FIRMWARE_PATH}
RUN make cf2_defconfig \
    && make -j"$(nproc)" bindings_python \
    && python3 -m pip install --no-cache-dir --ignore-installed ./build

ENV PYTHONPATH=${FIRMWARE_PATH}/build

RUN printf '%s\n' \
        "unset ROS_LOCALHOST_ONLY" \
        "export ROS_AUTOMATIC_DISCOVERY_RANGE=\"\${ROS_AUTOMATIC_DISCOVERY_RANGE:-LOCALHOST}\"" \
        "source /opt/ros/${ROS_DISTRO}/setup.bash" \
        "source /opt/crazyswarm_ws/install/setup.bash" \
        "export PYTHONPATH=/opt/crazyflie-firmware/build:\${PYTHONPATH:-}" \
        "if [ -f /ws/ros2_ws/install/setup.bash ]; then source /ws/ros2_ws/install/setup.bash; fi" \
        >> /root/.bashrc

WORKDIR /ws
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]
CMD ["bash"]
