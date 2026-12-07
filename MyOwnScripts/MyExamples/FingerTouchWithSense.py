
import argparse
import time

from orca_core.utils.cli import (
    add_hand_arguments,
    create_hand_from_args,
    connect_hand,
    shutdown_hand,
)


# ==========================================
# SETUP
# ==========================================

parser = argparse.ArgumentParser()
add_hand_arguments(parser)
args = parser.parse_args()
hand = create_hand_from_args(args)


# ==========================================
# MAIN PROGRAM
# ==========================================

try:
    # Connect to hand
    connect_hand(hand)

    # Initialize joints
    hand.init_joints()

    # Connect touch sensors
    hand.connect_sensors_only()

    # Start touch data stream
    hand.start_tactile_stream(
        resultant=True,
        taxels=True,
        min_sensors=1
    )

    print("Hand and touch sensors are ready!")

    # ======================================
    # PROJECT CODE GOES HERE
    # ======================================
    def fingersTouchingCheck(hand, whichFingerSensor, threshold_n=1.0):

    # Read the latest touch sensor data
        forces = hand.get_tactile_forces()

    # Check that sensor data is available
        if forces is None:
            return False

    # Check that the requested finger exists in the data
        if whichFingerSensor not in forces:
            return False

    # Get the force reading for the selected finger
        finger_force = abs(forces[whichFingerSensor][2])

    # Check whether the force reaches the threshold
        if finger_force >= threshold_n:
            return True

        return False

    # def goToPose():
    #     finger pose go to predefined pose,
    #     if fingersTouchingCheck == false 
    #     then pull one of the values higher until it is true
    #     then stop moving that value
    


    while True:

        # Read touch sensor data
        forces = hand.get_tactile_forces()

        # Read individual taxels
        taxels = hand.get_tactile_taxels()

        # YOUR PROJECT LOGIC GOES HERE (no it doesnt have to)
            
        time.sleep(0.02)


finally:
    # Stop touch sensors and disconnect safely
    hand.stop_tactile_stream()
    hand.disconnect()
    shutdown_hand(hand)
