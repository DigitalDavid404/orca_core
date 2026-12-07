import argparse
import time

import numpy as np

from orca_core.utils.cli import (
    add_hand_arguments,
    check_recording_matches_hand,
    connect_hand,
    create_hand_from_args,
    load_recording,
    shutdown_hand,
)

REPLAY_FILE = r"C:\Users\dculp\OneDrive\Documents\GitHub\orca_core\replay_sequences\KalamandiSequenceDavid_replay_sequence_20261124_112732.yaml"

EXTRA_MCP_DEG = 10.0  # extra curl past the waypoint, to make it touch

# (waypoint number, finger to add extra curl to, or None for neutral)
SEQUENCE = [
    (1, None),      # Neutral
    (2, "index"),   # Index to Thumb
    (3, "middle"),  # Middle
    (4, "ring"),    # Ring
    (5, "pinky"),   # Pinky
    (1, None),      # Back to Neutral
]


def main() -> int:
    parser = argparse.ArgumentParser(description="Command the poses, with extra MCP curl to touch.")
    add_hand_arguments(parser)
    args = parser.parse_args()

    recording = load_recording(REPLAY_FILE)
    if recording is None:
        return 1
    _, replay_data = recording

    waypoints = replay_data.get("waypoints", [])
    for number, _ in SEQUENCE:
        if not 1 <= number <= len(waypoints):
            print(f"Waypoint {number} does not exist (the file has {len(waypoints)}).")
            return 1

    hand = create_hand_from_args(args)
    try:
        connect_hand(hand)
        hand.init_joints()
        check_recording_matches_hand(replay_data.get("metadata", {}), hand)

        for number, finger in SEQUENCE:
            pose = np.array(waypoints[number - 1], dtype=float)
            if finger is not None:
                pose[hand.config.joint_ids.index(f"{finger}_mcp")] += EXTRA_MCP_DEG
            hand.set_joint_positions(pose, num_steps=15, step_size=0.02)
            time.sleep(1.0)

        print("Done — back at neutral.")
        return 0
    finally:
        hand.disconnect()
        shutdown_hand(hand)


if __name__ == "__main__":
    raise SystemExit(main())
