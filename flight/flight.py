"""Premier vol : décollage, cercle, atterrissage.

Le simulateur doit déjà tourner dans un autre shell du conteneur :
  ros2 launch crazyflie launch.py backend:=sim mocap:=false rviz:=True teleop:=false crazyflies_yaml_file:=/ws/config/crazyflies.yaml

Puis, depuis un second shell (docker exec) :
  python3 /ws/flight/flight.py -n basic -m sim
"""

import math

import numpy as np
from crazyflie_py import Crazyswarm
from parser import parse
from path import square

args = parse()

TAKEOFF_HEIGHT = 0.8
TAKEOFF_DURATION = 2.5
SEGMENT_DURATION = 1.5
SEGMENT_DISTANCE = 0.3
LAND_HEIGHT = 0.04
LAND_DURATION = 2.5


def main(name):
    match name:
      case "basic": # Vol simple : se lève, puis se repose
          points = []
      case "square": # Vol en carré : se lève, puis vole en formant un carré, puis se repose
          points = square(TAKEOFF_HEIGHT, SEGMENT_DISTANCE)
      case _:
          raise SystemExit(f"Le trajet \"{name}\" n'existe pas.\n\nNoms possibles : \"basic\", \"square\"")

    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper
    cf = swarm.allcfs.crazyflies[0]
    # Takeoff
    cf.takeoff(targetHeight=TAKEOFF_HEIGHT, duration=TAKEOFF_DURATION)
    timeHelper.sleep(TAKEOFF_DURATION)

    for point3D in points:
        cf.goTo(point3D, 0.0, SEGMENT_DURATION)
        timeHelper.sleep(SEGMENT_DURATION)
    

    timeHelper.sleep(2)

    cf.land(targetHeight=LAND_HEIGHT, duration=LAND_DURATION)
    timeHelper.sleep(LAND_DURATION)


if __name__ == "__main__":
    main(args.name)
