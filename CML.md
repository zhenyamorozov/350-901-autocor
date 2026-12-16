Ways to build topologies in CML:
* Web UI
* REST
* `virl2-client` - Python library
* `cmlutils` - command line utility

Typical pipeline with CML:
1. Build stage
2. Pre-validation stage - check syntax and semantics
3. Deploy stage - push to CML with Ansible, Terraform, python
4. Post-validation stage - test with pings, inspecting routing tables, traffic paths
5. Production stage - push to live network

REST API swagger documentation in CML: Tools > API Documentation

REST API Authentication:
* Authentication request:
  `POST https://<CML_HOST>/api/v0/authenticate`
  Body: `{"username": "admin", "password": "secret"}`
  Returns JWT token
* Subsequent requests:
  `Authorization: Bearer <token>`
# Python library

``` sh
pip install virl2-client
```

Build a lab:
``` python
# Connect:
from virl2_client import ClientLibrary
client = ClientLibrary("https://10.1.1.20", "student", "1234QWer", ssl_verify=False)

# Create lab:
lab = client.create_lab(title="Routers test")

# Add nodes:
r1 = lab.create_node("R1", "cat8000v", 250, 100)
r2 = lab.create_node("R2", "cat8000v", 500, 100)

# Create interfaces:
r1_i1 = r1.create_interface()
r2_i1 = r2.create_interface(slot=2)
# Link interfaces:
link = lab.create_link(r1_i1, r2_i1)

# Alternatively, use the convenience function:
lab.connect_two_nodes(r1, r2)

# Send config (sus!):
r1.config = "hostname R1"
r2.config = "hostname R2"

# Start the lab:
lab.start(wait=True)
```

Import saved topology from YAML:
``` python
lab = client.import_lab_from_path("production-replica.yaml", title="Clone")
```

Stop and destroy lab:
``` python
lab.stop()
lab.wipe()
lab.remove()
```

# External connector
* NAT mode
	* Performs PAT
	* Conceals all lab devices behind one IP address of the CML host
	* **Inside address:**  subnet 192.168.255.0/24 - can be changed in Cockpit > Networking > Bridge `virbr0` (edit) 
	* **Outside address:** actual IP address of CML host
	* Acts as DHCP server, provides default gateway IP
* Bridge mode
	* L2 bridge
	* Lab nodes are part of the external network
	* Lab nodes have IP addresses from the external network
	* Lab nodes use DHCP from the external networks
	* Can reach lab nodes from the outside
	* `bridge0` interface on CML host

# Breakout tool
Gives local machine a "tap" into consoles and desktops of lab nodes.
* runs as a single binary on the local machine
* opens HTTPS connection to CML controller
* can configure username and password
* exposes all consoles (telnet) and GUIs (VNC) to the localhost (127.0.0.1)

Download the **Breakout Tool** from the CML server and run the binary.
Click links for individual devices in CML UI.
Telnet ports: 127.0.0.1:9000, 9001, 9002,..
VNC ports: 127.0.0.1: 5950, 5951,..
The CML Web GUI itself uses these connections.

# PATty
Provides connections to nodes with any protocols: console, VNC, SSH, HTTP,..
Runs directly on CML host
No need to install anything
Uses **tags** on nodes. Tags tell PATty what to expose on what port.
Tag examples:
* `serial:<port>` - expose serial console on the CML's selected TCP port
* `vnc:<port>` - expose node's VNC server on selected TCP port
* `pat:<outside_port>:<inside_port>` - expose TCP service
PATty simply forwards the traffic.
Each port must be unique across nodes and topologies.

Simpler and safer than using bridge mode. More capable than Breakout tool.

