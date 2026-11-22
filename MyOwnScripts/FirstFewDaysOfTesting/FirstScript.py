import argparse

from orca_core.utils.cli import add_hand_arguments, connect_hand, create_hand_from_args, shutdown_hand
from examples.demo_runner import run_demo


def main() -> int:
    parser = argparse.ArgumentParser(description="Play the packaged demo sequence.")
    add_hand_arguments(parser)
    args = parser.parse_args()

    hand = create_hand_from_args(args)
    try:
        connect_hand(hand)
        hand.init_joints()
        played = run_demo(hand, demo_name="main", cycles=4)
        print("Played poses:", played)
        return 0
    finally:
        shutdown_hand(hand)


if __name__ == "__main__":
    raise SystemExit(main())