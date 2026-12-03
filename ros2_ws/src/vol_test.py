"""Premier vol : décollage, cercle, atterrissage.

Le simulateur doit déjà tourner dans un autre shell du conteneur :
  ros2 launch crazyflie launch.py backend:=sim rviz:=True teleop:=false

Puis, depuis un second shell (docker exec) :
  python3 /ws/ros2_ws/src/vol_test.py
"""

import math
import sys

import numpy as np
from crazyflie_py import Crazyswarm

# Le simulateur publie l'heure sur /clock. Sans ce paramètre, les
# attentes du script compteraient le temps réel de la machine.
if "use_sim_time:=true" not in sys.argv:
    sys.argv.extend(["--ros-args", "-p", "use_sim_time:=true"])

TAKEOFF_HEIGHT = 1.0
TAKEOFF_DURATION = 2.5
HOVER_DURATION = 2.0
SEGMENT_DURATION = 1.5
SEGMENT_DISTANCE = 0.3
LAND_HEIGHT = 0.04
LAND_DURATION = 2.5


def main():
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper
    cf = swarm.allcfs.crazyflies[0]
    # Takeoff
    cf.takeoff(targetHeight=TAKEOFF_HEIGHT, duration=TAKEOFF_DURATION)
    timeHelper.sleep(TAKEOFF_DURATION + HOVER_DURATION)
    
    # Go to center
    cf.goTo(np.array([0.0, 0.0, TAKEOFF_HEIGHT]), 0.0, SEGMENT_DURATION)
    timeHelper.sleep(SEGMENT_DURATION)

    ## Draw a square
    # Go to a corner
    cf.goTo(np.array([SEGMENT_DISTANCE, SEGMENT_DISTANCE, TAKEOFF_HEIGHT]), 0.0, SEGMENT_DURATION)
    timeHelper.sleep(SEGMENT_DURATION)

    # Go to the another corner
    cf.goTo(np.array([SEGMENT_DISTANCE, -SEGMENT_DISTANCE, TAKEOFF_HEIGHT]), 0.0, SEGMENT_DURATION)
    timeHelper.sleep(SEGMENT_DURATION)

    cf.goTo(np.array([-SEGMENT_DISTANCE, -SEGMENT_DISTANCE, TAKEOFF_HEIGHT]), 0.0, SEGMENT_DURATION)
    timeHelper.sleep(SEGMENT_DURATION)

    cf.goTo(np.array([-SEGMENT_DISTANCE, SEGMENT_DISTANCE, TAKEOFF_HEIGHT]), 0.0, SEGMENT_DURATION)
    timeHelper.sleep(SEGMENT_DURATION)

    # Return to center, then land
    cf.goTo(np.array([0.0, 0.0, TAKEOFF_HEIGHT]), 0.0, SEGMENT_DURATION)
    timeHelper.sleep(SEGMENT_DURATION)

    cf.land(targetHeight=LAND_HEIGHT, duration=LAND_DURATION)
    timeHelper.sleep(LAND_DURATION)


if __name__ == "__main__":
    main()
