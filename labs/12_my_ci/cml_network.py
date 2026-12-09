import sys
import os
import time
from dotenv import load_dotenv

from virl2_client import ClientLibrary

load_dotenv(override=True)

CML_URL = os.getenv('CML_URL')
CML_USER = os.getenv('CML_USER')
CML_PASS = os.getenv('CML_PASS')
CML_LAB_FILE = os.getenv('CML_LAB_FILE')
CML_LAB_NAME = os.getenv('CML_LAB_NAME', CML_LAB_FILE)

client = ClientLibrary(CML_URL, CML_USER, CML_PASS, ssl_verify=False)

def build_lab():
    try:
        if not os.path.exists(CML_LAB_FILE):
            raise FileNotFoundError(f"Lab file not found: {CML_LAB_FILE}")

        print(f"Reading lab file: {CML_LAB_FILE}...")
        with open(CML_LAB_FILE, "r") as f:
            lab_definition = f.read()

        print("Importing lab into CML...")
        lab = client.import_lab(lab_definition)
        print("Lab created successfully!")
    except Exception as e:
        print("An error occurred while creating the lab:", str(e))

    try:
        print("Starting nodes...")
        lab.start()
        time.sleep(90)
        print("Lab started successfully!")
        print("Lab ID:", lab.id)
    except Exception as e:
        print("An error occurred while starting the lab:", str(e))



def destroy_lab():
    try:
        print(f"Checking if '{CML_LAB_NAME}' exists for removal...")
        labs = client.find_labs_by_title(CML_LAB_NAME)

        if not labs:
            print(f"No lab found with title '{CML_LAB_NAME}'.")
            return

        for lab in labs:
            print(f"Destroying lab: {lab}")
            try:
                lab.stop()
            except Exception as e:
                print("Warning: error while stopping lab:", e)

            try:
                lab.wipe()
            except Exception as e:
                print("Warning: error while wiping lab:", e)

            lab.remove()
            print("Lab destroyed successfully!")

    except Exception as e:
        print("An error occurred while destroying the lab:", str(e))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python cml_network.py [up/down]")
        print("Env vars: CML_URL, CML_USER, CML_PASS, CML_LAB_FILE, CML_LAB_NAME")
        sys.exit(1)

    action = sys.argv[1].lower()
    if action == "up":
        destroy_lab()
        build_lab()
    elif action == "down":
        destroy_lab()
    else:
        print("Invalid argument. Use 'up' to build the lab or 'down' to remove it.")
        sys.exit(1)
