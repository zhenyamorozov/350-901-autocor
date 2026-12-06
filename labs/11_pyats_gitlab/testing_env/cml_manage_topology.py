from virl2_client import ClientLibrary
import sys
import os
import time

CML_SERVER = "https://10.1.1.20"
CML_USER = "student"
CML_PASS = "1234QWer"
LAB_NAME = "CML Testing Topology"
LAB_FILE = "cml_test_topology.yaml"

client = ClientLibrary(CML_SERVER, CML_USER, CML_PASS, ssl_verify=False)


def start_network():
    try:
        if not os.path.exists(LAB_FILE):
            raise FileNotFoundError(f"Lab file not found: {LAB_FILE}")

        print(f"Reading lab file: {LAB_FILE}...")
        with open(LAB_FILE, "r") as f:
            lab_definition = f.read()

        print("Importing lab into CML...")
        lab = client.import_lab(lab_definition)
        print("Lab created successfully!")

        print("Starting nodes...")
        lab.start()
        time.sleep(90)
        print("Lab started successfully!")
        print("Lab ID:", lab.id)

    except Exception as e:
        print("An error occurred in start_network():", str(e))


def remove_network():
    try:
        print(f"Checking if '{LAB_NAME}' exists for removal...")
        labs = client.find_labs_by_title(LAB_NAME)

        if not labs:
            print(f"No lab found with title '{LAB_NAME}'.")
            return

        for lab in labs:
            print(f"Removing lab: {lab}")
            try:
                lab.stop()
            except Exception as e:
                print("Warning: error while stopping lab:", e)

            try:
                lab.wipe()
            except Exception as e:
                print("Warning: error while wiping lab:", e)

            lab.remove()
            print("Lab removed successfully!")

    except Exception as e:
        print("An error occurred in remove_network():", str(e))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python import.py [up/down]")
        sys.exit(1)

    action = sys.argv[1].lower()
    if action == "up":
        remove_network()
        start_network()
    elif action == "down":
        remove_network()
    else:
        print("Invalid argument. Use 'up' to start the network or 'down' to remove it.")
        sys.exit(1)
