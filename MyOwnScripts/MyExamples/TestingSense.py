import argparse
import time

from orca_core.utils.cli import add_hand_arguments, create_hand_from_args, connect_hand, shutdown_hand

FINGER = "index"  # "thumb", "index", "middle", "ring", or "pinky"


# Standard CLI setup - handles config path, motor family, port overrides
parser = argparse.ArgumentParser()
add_hand_arguments(parser)
args = parser.parse_args()
hand = create_hand_from_args(args)

try:
    # Opens motors and sensors in one call
    connect_hand(hand)
    hand.init_joints()

    # resultant=True gives per-finger force vectors; taxels=False skips raw taxel data
    hand.start_tactile_stream(resultant=True, taxels=False)

    while True:
        reading = hand.get_tactile_forces()
    
        if reading and FINGER in reading.fingers:
            fx, fy, fz = reading[FINGER]

            print(f"{FINGER}: {fz:.2f} N")
        else:
            print(f"{FINGER}: 0.00 N (no contact)")

        time.sleep(0.1)
finally:
    # Always stop stream before disconnect
    hand.stop_tactile_stream()
    hand.disconnect()
    shutdown_hand(hand)
