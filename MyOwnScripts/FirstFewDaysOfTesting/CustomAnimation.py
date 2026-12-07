import argparse
import time

import numpy as np

from orca_core.utils import ease_in_out, linear_interp
from orca_core.utils.cli import (
    add_hand_arguments,
    check_recording_matches_hand,
    connect_hand,
    create_hand_from_args,
    load_recording,
    shutdown_hand,
)

# ----------------------------------------------------------------------
# EDIT THIS SECTION: the animation.
# ----------------------------------------------------------------------

# The recording that holds your 14 captured waypoints.
#REPLAY_FILE = r"C:\Users\dculp\OneDrive\Documents\GitHub\orca_core\replay_sequences\FirstTestRecordAngles_replay_sequence_20261122_103144.yaml"
#REPLAY_FILE = r"C:\Users\dculp\OneDrive\Documents\GitHub\orca_core\replay_sequences\CurlAnimation2_replay_sequence_20261122_110854.yaml"
REPLAY_FILE = r"C:\Users\dculp\OneDrive\Documents\GitHub\orca_core\replay_sequences\HighFive_replay_sequence_20261207_123157.yaml"
# One row per move, played in order. Each row means:
#   "move FROM wherever the hand is now TO this waypoint".
#   (waypoint number, seconds to get there, easing, seconds to hold after arriving)
# Waypoint numbers start at 1 (the first pose you captured).
# Easing is "ease_in_out" (soft start and stop) or "linear" (constant speed).
# You can repeat a waypoint, skip some, or play them in any order.
SEQUENCE = [
    (1, 2.0, "ease_in_out", 0.0),
    (2, 0.3, "ease_in_out", 0.01),
    # (3, 0.20, "linear", 0.0),
    # (4, 0.11, "ease_in_out", 0.0),
    # (5, 0.09, "ease_in_out", 0.2),
    # (6, 0.22, "linear", 0.0),
    #(7, 1.0, "ease_in_out", 0.0),
    #(8, 1.0, "ease_in_out", 0.0),
    #(9, 1.0, "ease_in_out", 0.0),
    #(10, 1.0, "ease_in_out", 0.0),
    #(11, 1.0, "ease_in_out", 0.0),
    #(12, 1.0, "ease_in_out", 0.0),
    #(13, 1.0, "ease_in_out", 0.0),
    #(14, 2.0, "ease_in_out", 1.0),
]

# How often a new command is sent to the hand while moving (seconds).
STEP_TIME = 0.02

# ----------------------------------------------------------------------

EASING = {"ease_in_out": ease_in_out, "linear": linear_interp}


def main() -> int:
    # Same setup as the other scripts: only the hand options (config path) come
    # from the command line. The recording and the timing are set above.
    parser = argparse.ArgumentParser(description="Play one hardcoded waypoint animation.")
    add_hand_arguments(parser)
    args = parser.parse_args()

    recording = load_recording(REPLAY_FILE)
    if recording is None:
        return 1
    replay_path, replay_data = recording

    waypoints = replay_data.get("waypoints", [])
    if not waypoints:
        print("No waypoints found in the replay file.")
        return 1

    # Catch typos before the hand moves: bad waypoint numbers or easing names.
    for number, _, easing, _ in SEQUENCE:
        if not 1 <= number <= len(waypoints):
            print(f"Waypoint {number} does not exist (the file has {len(waypoints)}).")
            return 1
        if easing not in EASING:
            print(f"Unknown easing '{easing}'. Use 'ease_in_out' or 'linear'.")
            return 1

    metadata = replay_data.get("metadata", {})
    hand = create_hand_from_args(args)
    try:
        connect_hand(hand)
        hand.init_joints()
        check_recording_matches_hand(metadata, hand)

        wrist_idx = hand.config.joint_ids.index("wrist")
        print(f"Playing {len(SEQUENCE)} moves from {replay_path}")

        # Start the first move from the hand's current pose so it eases
        # in instead of jumping straight to the first waypoint.
        current = list(hand.get_joint_position().as_list(hand.config.joint_ids))

        for number, move_time, easing, hold_time in SEQUENCE:
            target = waypoints[number - 1]
            interp_func = EASING[easing]
            n_steps = max(1, int(move_time / STEP_TIME))
            start_time = time.time()

            for step in range(n_steps + 1):
                alpha = interp_func(step / n_steps)
                pose = [(1 - alpha) * s + alpha * e for s, e in zip(current, target)]
                pose[wrist_idx] = 0.0  # keeps the wrist at 0, same as the stock replay
                hand.set_joint_positions(np.asarray(pose, dtype=np.float64))

                # Wait so each step lands on schedule.
                remaining = start_time + step * STEP_TIME - time.time()
                if remaining > 0:
                    time.sleep(remaining)

            # The next move starts from this waypoint.
            current = list(target)
            if hold_time > 0:
                time.sleep(hold_time)

        return 0
    except KeyboardInterrupt:
        print("\nAnimation interrupted.")
        return 0
    finally:
        shutdown_hand(hand)


if __name__ == "__main__":
    raise SystemExit(main())