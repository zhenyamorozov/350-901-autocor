from virl2_client import ClientLibrary
from jinja2 import Environment, FileSystemLoader
import sys
import os

CML_SERVER = "https://10.1.1.20"
CML_USER = "student"
CML_PASS = "1234QWer"
LAB_NAME = "Simple Topology"

# Template + rendered lab output
LAB_TEMPLATE_FILE = "Simple_Topology.yaml.j2"
LAB_RENDERED_FILE = "Simple_Topology.yaml"

# List of devices + their config files + template keys
DEVICES = [
    {"name": "R1", "config_file": "r1.txt", "template_key": "R1CONFIG"},
    {"name": "R2", "config_file": "r2.txt", "template_key": "R2CONFIG"},
    {"name": "R3", "config_file": "r3.txt", "template_key": "R3CONFIG"},
]

client = ClientLibrary(CML_SERVER, CML_USER, CML_PASS, ssl_verify=False)

# Jinja2 environment (looks for templates in current directory)
env = Environment(
    loader=FileSystemLoader("."),
    autoescape=False,
    keep_trailing_newline=True,
)

def render_lab_from_template() -> str:
    template = env.get_template(LAB_TEMPLATE_FILE)

    context = {}
    for dev in DEVICES:
        cfg_path = dev["config_file"]
        if not os.path.exists(cfg_path):
            raise FileNotFoundError(f"Config file not found: {cfg_path}")

        with open(cfg_path, "r") as f:
            raw = f.read()

        # squash newlines (CML-friendly one-line string)
        squashed = raw.replace("\\", "\\\\").replace("\n", "\\n")

        context[dev["template_key"]] = squashed

    rendered = template.render(**context)

    with open(LAB_RENDERED_FILE, "w") as out:
        out.write(rendered)

    return rendered


def start_network():
    try:
        print("Rendering lab template with device configs...")
        lab_definition = render_lab_from_template()

        print("Importing lab into CML...")
        lab = client.import_lab(lab_definition)
        print("Lab created successfully!")

        print("Starting nodes...")
        lab.start()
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
