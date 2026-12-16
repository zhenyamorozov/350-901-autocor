# Netmiko
``` python
from netmiko import ConnectHandler
conn = ConnectHandler(
	device_type='cisco_ios',
	host='10.1.1.1',
	username='admin',
	password='password',
	secret='secret'
	)
resp = conn.send_command('...', use_textfsm=True)
resp = conn.send_config_set('...')
```

# RESTCONF
``` python
import requests
resp = requests.get(
	f'https://{host}/restconf/data/Cisco-IOS-XE-native:native/hostname',
	headers={
		'Content-Type': 'application/yang-data+json',
		'Accept': 'application/yang-data+json'
	},
	auth=requests.auth.HTTPBasicAuth(username, password),
	timeout=(5, 15), # connect timeout, read timeout
	verify=False
)
resp.raise_for_status()
print(resp.json().get('Cisco-IOS-XE-native:hostname'))
```

# Ansible
``` sh
ansible-galaxy collection install cisco.ios
```

``` yaml
# 1. Gather device facts (no required parameters.)
cisco.ios.ios_facts:
# Provides variables: ansible_net_model, ansible_net_version, ansible_net_serial,
#   ansible_net_hostname, ansible_net_interfaces, ansible_net_ospf,..

# 2. Generic Config
# Use this for anything that doesn't have a specific resource module.
cisco.ios.ios_config:
  lines: "list of commands to push"
  parents: "the parent node (e.g., interface GigabitEthernet1)"
  match: "string to check before applying (for idempotency)"

# 3. Interface Management (L2/L3)
cisco.ios.ios_interfaces:
  config:
    - name: "GigabitEthernet1"
      description: "Management Link"
      enabled: true # 'true' = no shutdown, 'false' = shutdown

cisco.ios.ios_l3_interfaces:
  config:
    - name: "GigabitEthernet1"
      ipv4: 
        - address: "10.1.1.1"
          mask: "255.255.255.0"

# 4. Layer 2 / VLANs
cisco.ios.ios_vlans:
  config:
    - name: "GUEST_VLAN"
      vlan_id: 100
      state: present # 'present' to create, 'absent' to delete

# 5. Routing (BGP/OSPF)
cisco.ios.ios_bgp:
  config:
    as_number: 65001
    neighbors:
      - neighbor_address: "10.1.1.2"
        remote_as: 65002

cisco.ios.ios_ospf:
  config:
    process_id: 1
    areas:
      - process_id: 1
        area: 0
        interfaces:
          - name: "GigabitEthernet1"

# 6. Security (ACLs)
cisco.ios.ios_acls:
  config:
    - afi: ipv4
      acls:
        - name: "MGMT_ACL"
          acl_type: standard
          aces:
            - sequence: 10
              grant: permit
              source: { address: "10.0.0.1" }

# 7. System & Maintenance
cisco.ios.ios_command:
  commands: "show ip int brief" # Runs a command and returns output

cisco.ios.ios_save_config:
  save: true # Performs 'write memory'
```

# Terraform
``` hcl
# Define provider
terraform {
  required_providers {
    iosxe = {
      source  = "CiscoDevNet/iosxe"
      version = "~> 0.9"
    }
  }
}
provider "iosxe" {
  host     = var.device_ip
  username = var.user
  password = var.pass
  insecure = true # Disables SSL check
}

# Define resources
resource "iosxe_vlan" "vlan10" {
  vlan_id = 10
  name    = "Management"
}
resource "iosxe_interface_ethernet" "gi1" {
  name       = "GigabitEthernet1"
  description = "Uplink to Core"
  enabled    = true
  ipv4_address = "10.1.1.1/24"
}
resource "iosxe_acl" "mgmt_acl" {
  name = "MGMT_ACL"
  type = "standard"
  rule {
    sequence = 10
    grant    = "permit"
    source   = "10.0.0.102"
  }
}

# Define data sources
data "iosxe_interface_ethernet" "check_gi1" {
  name = "GigabitEthernet1"
}
# Reference it later as: data.iosxe_interface_ethernet.check_gi1.ip_address

# Variables and outputs
variable "device_ip" {
  type    = string
  default = "10.0.0.1"
}
output "vlan_id_created" {
  value = iosxe_vlan.vlan10.vlan_id
}
```

# CML
``` python
from virl2_client import ClientLibrary
client = ClientLibrary(
	'https://10.1.1.20',
	'student',
	'password',
	ssl_verify=False
)
lab = client.create_lab(title='My Lab')
lab = client_import_lab_from_path('my-lab.yaml')
r1 = lab.create_node('R1', 'cat8000v', 250, 100)
r1_i1 = r1.create_interface(slot=2)
link = lab.create_link(r1_i1, r2_i1)
lab.start()
lab.stop()
lab.wipe()
lab.remove()
```

# PyATS
``` sh
pyats create testbed <source>
pyats parse "show ip route" --testbed-file testbed.yml
pyats learn <feature> --testbed-file testbed.yml
pyats diff pre_change post_change
pyats run job job_file.py
```

``` python
# genie - parsing
from genie import testbed
tb = testbed.load('testbed.yml')
device = tb.devices['R1']
device.connect()
interfaces = device.parse('show ip interface brief')
device.disconnect()

# AETest
from pyats import aetest
class CommonSetup(aetest.CommonSetup):
	@aetest.subsection
	def connect_to_device(self, testbed):
		for device in testbed:
			device.connect()
class test_device(aetest.Testcase):
	@aetest.test
	def test_interfaces(self, testbed):
		...
class CommonCleanUp(aetest.CommonCleanup):
	@aetest.subsection
	def disconnect_from_devices(self, testbed):
		for device in testbed:
			device.disconnect()
```

# FastMCP
``` python
from fastmcp import FastMCP
mcp = FastMCP(name='My MCP Server')
@mcp.tool
def show_version(device: str) -> dict:
	'''Retrieves and parses `show version`'''
	dev = get_device(device)
	out = dev.parse('show version')
	dev.disconnect()
	return out
@mcp.resource('lab://inventory')
def inventory() -> str:
	...
@mcp.prompt
def show_version_recipe() -> str:
	...
mcp.run(transport='streamable-http', host='0.0.0.0', port=8000)
```