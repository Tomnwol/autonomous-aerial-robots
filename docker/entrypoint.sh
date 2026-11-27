#!/bin/bash
# Sources the ROS and Crazyswarm environments, then replaces this shell
# with the command (interactive bash, or ros2 launch ...).
set +u
# Older images set the deprecated ROS_LOCALHOST_ONLY. Discovery stays on
# this machine via ROS_AUTOMATIC_DISCOVERY_RANGE, set in the image and compose.
unset ROS_LOCALHOST_ONLY
export ROS_AUTOMATIC_DISCOVERY_RANGE="${ROS_AUTOMATIC_DISCOVERY_RANGE:-LOCALHOST}"
# shellcheck disable=SC1091
source "/opt/ros/${ROS_DISTRO}/setup.bash"
# shellcheck disable=SC1091
source /opt/crazyswarm_ws/install/setup.bash
export PYTHONPATH="/opt/crazyflie-firmware/build:${PYTHONPATH:-}"

if [[ -f /ws/ros2_ws/install/setup.bash ]]; then
    # shellcheck disable=SC1091
    source /ws/ros2_ws/install/setup.bash
fi

exec "$@"
