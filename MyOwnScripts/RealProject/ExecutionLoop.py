import BlockPinch
import CylinderGrasp
import KalamandSequenceDavid
import neutral

while True:
    command = input("\nEnter a command (touches, pinch, grasp, release, reset, quit): ").strip().lower()

    match command:
        case "touches":
            print("Touching the fingers 5 times...")
            for n in range(3):
                KalamandSequenceDavid.main()
                print(n)
        case "pinch":
            print("Pinching the block...")
            BlockPinch.main()
        case "grasp":
            print("Grasping the cylinder...")
            CylinderGrasp.main()
        case "release":
            print("Releasing the object...")
            neutral.main()
        case "reset":
            print("Returning to start position...")
            neutral.main()
        case "quit" | "exit":
            print("Exiting program.")

            break
        case _:
            print(f"Unknown command: '{command}'.")