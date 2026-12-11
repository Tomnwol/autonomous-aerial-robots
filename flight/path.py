import numpy as np

def square(height, distance):
    return [
        np.array([0.0, 0.0, height]),
        np.array([distance, distance, height]),
        np.array([distance, -distance, height]),
        np.array([-distance, -distance, height]),
        np.array([-distance, distance, height]),
        np.array([0.0, 0.0, height]),
    ]

# La fonction 'square' sert à stocker les coordonnées pour ensuite faire l'équivalent des commandes ci-dessous
"""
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
"""
