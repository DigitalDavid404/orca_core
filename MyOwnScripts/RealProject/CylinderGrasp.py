"""Touch each fingertip with the thumb, curling until it feels 0.2 N."""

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

REPLAY_FILE = r"C:\Users\dculp\OneDrive\Documents\GitHub\orca_core\replay_sequences\Cylinder3_replay_sequence_20261207_113042.yaml"

TARGET_FORCE = 2.2  # Newtons, per fingertip — back to the original value
CURL_STEP = 1.0      # degrees per curl step
STEP_TIME = 0.02     
MAX_CURL = 30.0      # stop curling after this many extra degrees, even if no force yet
OVERSHOOT_DEG = 10.0  # extra curl after force first hits, to cover motor lag


# (waypoint number, finger to curl, or None for neutral with no force check)
SEQUENCE = [
    (1, None),      # Avoiding Block
    (2, None),   # Avoiding Block
    (3, None),  # Avoiding Block
    (4, "index"),    # Ring
    (5, "middle"),   # Pinky
]


def read_force(hand, finger):
    """Return the fingertip's fz force in Newtons, or 0.0 if not touching."""
    reading = hand.get_tactile_forces()
    if reading and finger in reading.fingers:
        return reading[finger][2]
    return 0.0


def move_to(hand, waypoints, number):
    pose = np.asarray(waypoints[number - 1], dtype=float)
    hand.set_joint_positions(pose, num_steps=15, step_size=0.02)  # 0.3 s move, was 0.5 s
    deadline = time.monotonic() + 1.0
    while time.monotonic() < deadline:
        actual = hand.get_joint_position().as_list(hand.config.joint_ids)
        if max(abs(a - p) for a, p in zip(actual, pose)) < 5.0:
            return
        time.sleep(0.02)


def curl_until_force(hand, finger):
    """Curl this finger's MCP from where it actually is, until 0.2 N."""
    joint = f"{finger}_mcp"
    angle = hand.get_joint_position().as_dict().get(joint)
    if angle is None:
        print(f"{finger}: no joint read-back, skipping")
        return
    start_angle = angle

    while read_force(hand, finger) < TARGET_FORCE:
        if angle - start_angle >= MAX_CURL:
            print(f"{finger}: stopped after {MAX_CURL:.0f} deg, force never reached {TARGET_FORCE} N")
            return
        angle += CURL_STEP
        hand.set_joint_positions({joint: angle}, num_steps=1, step_size=STEP_TIME)
        time.sleep(STEP_TIME)

    # Anticipate lag: when force first hits 0.2 N, the actual finger
    # is still a few degrees behind the commanded angle, so stopping
    # there ends up short. Push OVERSHOOT_DEG further and let it settle.
    angle += OVERSHOOT_DEG
    hand.set_joint_positions({joint: angle}, num_steps=1, step_size=STEP_TIME)
    time.sleep(0.2)

    print(f"{finger}: {read_force(hand, finger):.2f} N at {angle:.1f} deg")


def main() -> int:
    parser = argparse.ArgumentParser(description="Touch each fingertip until it feels 0.2 N.")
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
        hand.start_tactile_stream(resultant=True, taxels=False)

        for number, finger in SEQUENCE:
            move_to(hand, waypoints, number)
            if finger is not None:
                curl_until_force(hand, finger)

        print("Done — back at neutral.")
        return 0
    finally:
        print("curling extra")
        curl_until_force(hand, 'thumb')
        curl_until_force(hand, 'index')
        # input("Press Enter to continue...")
        # hand.stop_tactile_stream()
        # hand.disconnect()
        # shutdown_hand(hand)


if __name__ == "__main__":
    raise SystemExit(main())
