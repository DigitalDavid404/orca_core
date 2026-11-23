"""ORCA hand example: move the index finger to a fixed pose, then wait only
as long as the motion actually takes (no fixed sleep).

Run from the orca_core repo root:
  uv run python orca-index-finger-example.py

Angles are in degrees. Only the joints you name move; the rest hold still.
"""
import time

from orca_core import load_hand

# The pose — edit these three numbers to change the curl.
INDEX_FINGER_POSE = {"index_abd": 0.0, "index_mcp": 45.0, "index_pip": 60.0}


def wait_until_reached(hand, target, tol_deg=2.0, timeout=5.0, poll=0.05):
    """Wait until the hand has actually arrived at `target`, then return True.
    If it never gets there, give up after `timeout` seconds and return False.

    Why this exists: set_joint_positions() only SENDS the target angles to
    the motors — it returns immediately, before the finger has moved. The
    motors then move on their own, at their own speed. So after commanding
    a pose you have to wait for the motion to finish, or a disconnect right
    after the command cuts torque while the finger is still travelling.

    Why poll instead of time.sleep(2): a fixed sleep is a guess. Too short
    and you cut torque mid-motion; too long and every move wastes time.
    Polling waits exactly as long as the motion takes — no more, no less.

    How it works, step by step:
      * `deadline` is the latest time we are willing to wait. It is the
        timeout's backstop: if a joint is blocked (tendon jammed, finger
        against an object) the loop can never hang forever — it exits
        after `timeout` seconds and reports False.
      * Each pass through the loop reads the hand's ACTUAL joint angles
        with get_joint_position(). Those are estimates from the motor
        encoders via the calibration, not direct joint sensors — which is
        why we allow a tolerance instead of demanding an exact match.
      * `actual.get(joint) is not None` guards against uncalibrated
        joints, which read back as None and carry no position information.
      * `abs(actual[joint] - value) <= tol_deg` checks one joint: is it
        within `tol_deg` of where we told it to go? Your test runs landed
        within ~1.7 deg of commanded, so tol_deg=2.0 means "close enough
        to count as arrived" without waiting on tendon slack forever.
      * `all(...)` requires EVERY joint in the target to pass at the same
        time. One joint arriving early doesn't end the wait — the slowest
        joint decides.
      * If not all joints are there yet, `time.sleep(poll)` pauses for
        50 ms (0.05 s) before checking again. That pause is what makes
        this "polling": ask, wait a beat, ask again. Without it the loop
        would hammer the USB bus thousands of times a second; with it,
        the check is cheap and the worst case delay after arrival is one
        50 ms beat.
      * The moment all joints are within tolerance, return True.
    """
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        actual = hand.get_joint_position().as_dict()
        if all(
            actual.get(joint) is not None
            and abs(actual[joint] - value) <= tol_deg
            for joint, value in target.items()
        ):
            return True
        time.sleep(poll)
    return False


hand = load_hand(config_path="orca_core/models/v2/orcahand-touch-right/config.yaml")
hand.connect()
hand.init_joints()  # enables torque, calibrates if needed

# Command the pose. num_steps=25 with step_size=0.02 interpolates the move
# over ~0.5 s (25 x 0.02 s) instead of jumping straight to the target.
hand.set_joint_positions(INDEX_FINGER_POSE, num_steps=25, step_size=0.02)

# Don't disconnect yet — wait until the finger has actually arrived.
# This returns as soon as the joints are within 2 deg, or False after 5 s.
reached = wait_until_reached(hand, INDEX_FINGER_POSE)
print("reached pose:", reached)

hand.disconnect()
