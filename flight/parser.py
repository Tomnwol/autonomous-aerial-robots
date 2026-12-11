"""Arguments du vol.

  python3 /ws/flight/flight.py -n square -m sim
  python3 /ws/flight/flight.py --name square --mode real

Les options sont retirées de sys.argv avant que Crazyswarm ne démarre ROS.
En mode sim, les attentes suivent /clock. En mode real, l'heure de la machine.
"""

import argparse
import sys


def parse():
    parser = argparse.ArgumentParser()
    parser.add_argument("-n", "--name", required=True)
    parser.add_argument("-m", "--mode", required=True, choices=["sim", "real"])
    args, remaining = parser.parse_known_args()
    sys.argv = [sys.argv[0], *remaining]
    if args.mode == "sim" and "use_sim_time:=true" not in sys.argv:
        sys.argv.extend(["--ros-args", "-p", "use_sim_time:=true"])
    return args
