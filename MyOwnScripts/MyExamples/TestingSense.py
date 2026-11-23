import argparse
import time

from orca_core.utils.cli import add_hand_arguments, create_hand_from_args, connect_hand, shutdown_hand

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
        # Returns None until first frame arrives, then ResultantReading
        reading = hand.get_tactile_forces()
        if reading:
            # Iterate detected fingers, index by name
            for finger in reading.fingers:
                # reading[finger] is [fx, fy, fz] in Newtons
                print(f"{finger}: {reading[finger][2]:.2f} N")
        time.sleep(0.1)
finally:
    # Always stop stream before disconnect
    hand.stop_tactile_stream()
    hand.disconnect()
    shutdown_hand(hand)