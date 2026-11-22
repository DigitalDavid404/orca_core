# ======================================================================
# IMPORTS: bring in code written elsewhere so we can use it here.
# ======================================================================

# argparse reads what you type after the script name on the command line
# (for example, the path to the hand's config.yaml).
import argparse

# time lets us pause the script (time.sleep) so moves happen at the right speed.
import time


import numpy as np

from orca_core.utils import ease_in_out, linear_interp

# Helper functions from orca_core that handle the usual setup and cleanup:
#   add_hand_arguments    -> registers the hand options (like the config path) on the parser
#   connect_hand          -> opens the connection to the hand
#   create_hand_from_args  -> builds the hand object from those options
#   load_recording        -> reads a recording yaml file from disk
#   shutdown_hand         -> safely shuts the hand down and disconnects
from orca_core.utils.cli import (
    add_hand_arguments,
    connect_hand,
    create_hand_from_args,
    load_recording,
    shutdown_hand,
)

# ======================================================================
# SETTINGS: the parts you edit to change the animation.
# ======================================================================

# The recording file that holds the captured poses (waypoints).
# The r before the quotes means "raw string": backslashes in a Windows path
# are treated as normal characters instead of special codes.
FILE = r"C:\Users\dculp\OneDrive\Documents\GitHub\orca_core\replay_sequences\CurlAnimation2_replay_sequence_20261122_110854.yaml"

# The animation: one row per move, played top to bottom.
# Each row is (waypoint number, seconds to get there, seconds to hold, easing):
#   waypoint number   -> which captured pose to move to (1 = the first one you captured)
#   seconds to get there -> how long the move takes
#   seconds to hold   -> how long to wait at the pose before starting the next move
#   easing            -> ease_in_out (soft start/stop) or linear_interp (constant speed)
MOVES = [
    (1, 2.0, 1.0, ease_in_out),   # slow 2 s move to pose 1, then hold for 1 s
    (2, 0.3, 0.01, ease_in_out),  # quick move to pose 2, tiny hold
    (3, 0.20, 0.0, linear_interp),  # fast, constant-speed move to pose 3
    (4, 0.11, 0.0, ease_in_out),
    (5, 0.09, 0.2, ease_in_out),  # very fast move, then hold for 0.2 s
    (6, 0.22, 0.0, linear_interp),
]

# ======================================================================
# SETUP: build the hand and load the recording (nothing moves yet).
# ======================================================================

# Create the command-line parser (the thing that reads what you typed).
parser = argparse.ArgumentParser()

# Let orca_core add the hand options (config path etc.) to the parser.
add_hand_arguments(parser)

# Read what you typed and keep it as an object.
# (An object is like a Godot node: it holds data like .position or .velocity.)
args = parser.parse_args()

# Build the hand object from those arguments.
# The hand is NOT connected to the real hardware yet.
hand = create_hand_from_args(args)

# load_recording returns a pair: (file path, file contents).
recording = load_recording(FILE)

# Take the second item of the pair, the contents (counting starts at 0).
contents = recording[1]

# From the contents, take the list of captured poses.
# Each waypoint is a list of joint angles, one number per joint.
waypoints = contents["waypoints"]

# ======================================================================
# RUN: connect, play the animation, always shut down.
# ======================================================================

# try/finally guarantees the "finally" part runs even if something crashes
# or you press Ctrl+C, so the hand always gets shut down safely.
try:
    # Open the connection to the hand.
    connect_hand(hand)

    # Get the joints ready to be commanded. Without this the hand may not move.
    hand.init_joints()

    # The names of all the joints, in the same order as the numbers in a waypoint.
    ids = hand.config.joint_ids

    # Which position in the joint list is the wrist (looked up once, used every step).
    wrist_index = ids.index("wrist")

    # Read where the hand is right now (a joint-position object).
    position = hand.get_joint_position()

    # Turn that reading into a numpy array of numbers in joint order, so we can
    # do math on all joints at once. "current" is the starting pose for the
    # first move, and after each move it becomes the pose we just arrived at.
    current = np.array(position.as_list(ids))

    # Loop over every row in MOVES. Each time around, the four values in the
    # row are put into the four names: number, seconds, hold, easing.
    for number, seconds, hold, easing in MOVES:

        # Python counts lists from 0, so waypoint 1 is at position 0 (hence number - 1).
        target = np.array(waypoints[number - 1])

        # How many small steps to break this move into. Each step lasts 0.02 s
        # (50 commands per second). int() drops decimals; max(1, ...) makes
        # sure there is always at least 1 step, even for a very short move.
        steps = max(1, int(seconds / 0.02))

        # Walk through the move one small step at a time (0, 1, 2 ... steps).
        for i in range(steps + 1):

            # i / steps is how far through the move we are: 0.0 at the start,
            # 1.0 at the end. The easing function reshapes that number so the
            # speed changes smoothly (or stays constant for linear_interp).
            a = easing(i / steps)

            # Blend between the start pose and the target pose.
            # When a = 0 the result is exactly "current"; when a = 1 it is exactly
            # "target". numpy does this for all joints at once.
            pose = (1 - a) * current + a * target

            # Force the wrist to 0 (the stock replay does this too).
            pose[wrist_index] = 0.0

            # Send this pose to the hand.
            hand.set_joint_positions(pose)

            # Wait 0.02 s so the steps are spread out over the move's time.
            time.sleep(0.02)

        # The move is done. Remember where we ended up so the next move
        # starts from here instead of from the original starting pose.
        current = target

        # Hold still at this pose for the hold time (can be 0.0).
        time.sleep(hold)

finally:
    # Always runs, no matter what: safely shut down and disconnect the hand.
    shutdown_hand(hand)