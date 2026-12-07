import time

from orca_core import load_hand

POSE = {"index_abd": 0.0, "index_mcp": 45.0, "index_pip": 60.0}
MOVE_TIME = 0.5 

_STEP_SIZE = 0.02
NUM_STEPS = round(MOVE_TIME / _STEP_SIZE)  # 25 steps at 0.02 s = 0.5 s

hand = load_hand(config_path="orca_core/models/v2/orcahand-touch-right/config.yaml")
hand.connect()
hand.init_joints()  # enables torque, calibrates if needed

hand.set_joint_positions(POSE, num_steps=NUM_STEPS, step_size=_STEP_SIZE)

# set_joint_positions only sends the command, so wait for the move
time.sleep(MOVE_TIME + 0.5)

hand.disconnect()