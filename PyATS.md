* Pull configuration **and operational data** from devices as structured data
	* Configuration state - running config
	* Operational state - interface status, neighbor adjacencies, routing table, etc
* Structured approach to manage large networks

Layered architecture (bottom-up):
* pyATS Core Test Infrastructure - foundational framework (testbed definition, test execution, result collection, reporting)
* Genie Library Framework - vendor-agnostic automation foundation for building reusable libraries and feature models.
* Genie Libraries - reusable parsers, protocol and feature models, triggers, verifications.
* Integration and Business Logic - higher-level tooling and integration (XPRESSO, CI/CD pipelines)

Three big ideas:
1. Structured network validation
2. Reusable, test-driven workflows
3. Automated comparisons and drift detection

Testing features:
* Pre-change snapshots - capture baseline state
* Post-change validation - prove stability after deploy
* Comparisons and diffs
* Structured test cases and test suites
* Clear pass or fail results

Install:
``` bash
pip install "pyats[full]"
```

# pyATS commands

Typical workflow:
* Preparation - testbed setup from NetBox, Excel, Catalyst Center or `interactive`.
   `pyats create testbed <source> --output testbed.yaml`
   `pyats validate testbed testbed.yaml` - validate syntax
* Exploration and ad-hoc parsing
  `pyats parse "show ip route" --testbed-file testbed.yaml --devices <name>`
  Quickly connect to device, runs command, prints structured JSON-like (python dictionary) output.
  `--format json` tells pyATS to output valid JSON instead of Python literal.
  `--output ip_route_directory` prints output directly or into two files in the specified directory:
    * `*_console.txt` - raw output
    * `*_parsed.txt` - python-structured data (not strictly JSON)
* State capture (snapshots)
  `pyats learn <feature> --testbed-file testbed.yaml --output pre_change`
  Capture complete operational state of a feature across all devices and save a snapshot (directory with files). Snapshot is a folder with text files. Can list multiple features at once. Features: `config` - running-config, `interfaces`, `vlans`, `spanning-tree`, `lacp`, `ip_route`, `ospf`, `bgp`, `arp`, `version`, `cpu`, `memory`, `hostname`.
* Verification (diffs)
  `pyats diff pre_change post_change -- output archive_diff`
  Compares two snapshots (folders or specific files) and highlights exactly what was changed.
* Automation execution (jobs)
  `pyats run job <job_file.py> --testbed-file testbed.yaml`
  Triggers a full automated test suite (AEtest). Handles device connectivity, executes test logic, aggregates results.
* Analysis and debugging
  `pyats logs view`
  Launches local web server and opens pyATS Health Dashboard with detailed interactive logs.
  `pyats shell --testbed-file testbed.yaml`
  Launches interactive Python shell with the testbed already loaded and devices ready for manual testing with `device.connect()` and `device.parse()`.

# Testbed file
Inventory, stores device connection information. Can group devices.
``` yaml
testbed:
  name: RetailStoreNetwork
  # Global creds, can override per device
  credentials:
    default:
	  username: admin
	  password: "%ENV{DEVICE_PASSWORD}"  # get value from env var
    enable:
	  password: StoreNet2024

devices:
  Store001-Router:
    type: iosxe
    os: iosxe
    credentials:
      default:
        username: admin
        password: StoreNet2024
      enable:
        password: StoreNet2024
    connections:
      cli:
        protocol: ssh
        ip: 10.1.1.1
        
  Store002-Router:
    type: iosxe
    os: iosxe
    credentials:
      default:
        username: admin
        password: StoreNet2024
      enable:
        password: StoreNet2024
    connections:
      cli:
        protocol: ssh
        ip: 10.1.2.1
```

# Configuration snapshot
> [!spoiler]- Click to reveal 
> ``` json
>   "hostname R1": {},
>	  "interface GigabitEthernet1": {
>	    "ip address 10.156.10.10 255.255.255.0": {},
>	    "negotiation auto": {},
>	    "no mop enabled": {},
>	    "no mop sysid": {}
>	  },
>	  "interface GigabitEthernet2": {
>	    "negotiation auto": {},
>	    "no ip address": {},
>	    "no mop enabled": {},
>	    "no mop sysid": {},
>	    "shutdown": {}
>	  },
>	  "ip http server": {},
>	  "ip route 0.0.0.0 0.0.0.0 10.156.10.254": {}
>	  "line vty 0 4": {
>	    "exec-timeout 0 0": {},
>	    "transport input ssh": {}
>	  },
> ```

# Genie - parsing in Python
``` python
from genie import testbed

# load a single divice from testbed
tb = testbed.load('devices.yaml')
device = tb.devices['R1']
device.connect(log_stdout=False)

# collect interface information
interfaces = device.parse('show ip interface brief')
gi1 = interfaces['interface'].get('GigabitEthernet1', {})
status = gi1.get('status')
protocol = gi1.get('protocol')

if status == 'up' and protocol == 'up':
	print('PASS, GigabitEthernet1 is up')
else:
	print('FAIL, GigabitEthernet1 is down or unstable')
	
device.disconnect()
```

# Parsing in shell
Check if the ACL "BLOCKBAD" is present.
With **grep**:
``` sh
pyats parse "show ip access-lists" --testbed-file devices.yaml \
  | grep -q "BLOCK_BAD" \
  && echo "PASS, ACL BLOCK_BAD is present" \
  || echo "FAIL, ACL BLOCK_BAD is missing"
```

With **jq**:
``` sh
pyats parse "show ip access-lists" --testbed-file devices.yaml \
  | jq -e '.acls.BLOCK_BAD' >/dev/null 2>&1 \
  && echo "PASS, ACL BLOCK_BAD is present" \
  || echo "FAIL, ACL BLOCK_BAD is missing"
```

`>/dev/null` - points stdout to null
`2>&1` - points stderr (2) into where stdout is currently pointed (&1) - null
The order of redirects is important.

# Test jobs in Python - AEtest
* Organizes validation logic
* Python script
* Does not contain the tests, but simply defines how the test should start, what files executed, which testbed applies
* `AEtest` provides simple structure for setup, test cases, and cleanup.
![PyATS Testing Framework Architecture](images/PyATS_Testing_Framework_Architecture.png)

Run:
``` sh
pyats run job change_validation_job.py --testbed-file devices.yaml
```
Job file must define `main(runtime)` that calls AEtest runner with one or more test scripts:
``` python
from pyats.easypy import run

def main(runtime):
	run(
		testscript='change_checks.py',  # AEtest test definition
		testbed=runtime.testbed  # testbed loaded from --testbed-file parameter
	)
```

AEtest framework consists of 3 sections, each implemented as a Python class:
* `CommonSetup`: load testbed data, connect to devices, setup shared variables.
  Can be broken down into **subsections** 
  ``` python
  from pyats import aetest
  
  class CommonSetup(aetest.CommonSetup):
	  @aetest.subsection
	  def connect_to_device(self, testbed):
		  self.device = testbed.devices['R1']
		  self.device.connect()
  ```

* `Testcase`: actual test logic. Each test is defined with `@aetest.test` decorator.
  ``` python
  from pyats import aetest
  
  class VerifyRoutingTable(aetest.Testcase):
	  @aetest.test
	  def check_route(self):
	   output = self.parent.device.parse('show ip route')
		  if '0.0.0.0/0' in output:
			  self.passed('Default route is present')
		  else:
			  self.failed('Default route missing')	
  ```

* `CommonCleanup`: runs after all tests are complete. Disconnect from devices, reset environment variables, log final results. Can contain subsections `@aetest.subsection`
  ``` python
  from pyats import aetest
  
  class CommonCleanup(aetest.CommonCleanup):
      @aetest.subsection
      def disconnect(self):
          self.parent.device.disconnect()
  ```

Benefits of using AEtest:
* Predictable setup and teardown method
* Clean separation of setup vs validation logic - the validation code becomes tiny and focused
* Run many tests in one run
* Built-in reporting and consistent results
* CI/CD ready by design - exit code 0 on success, non-0 on failure
* Scales as your automation grows

**Genie is for parsing, AEtest is for validating**


# pyATS extras

``` python
from pyats.topology import loader

testbed = loader.load('testbed.yaml')
device = testbed.devices['Store001-Router']
device.connect()
print("Connected to Store001-Router")

# `execute()` - non-config commands, returns raw text 
output = device.execute('show ip interface brief')
print(output)
routing_table = device.execute('show ip route')
print(routing_table)

# `parse()` - executes command and returns structured output
structured_routes = device.parse('show ip route')

# `configure()` - configure, takes list of commands
config_commands = [
    'interface GigabitEthernet0/1',
    'description Updated by Python',
    'no shutdown'
]
device.configure(config_commands)
device.disconnect()
```

Configuration objects:
``` python
from genie.conf.base import Interface

loopback0 = Interface(device=device, name='Loopback0')
loopback0.description = "Configured by pyATS"
loopback0.ipv4 = "10.10.10.10/32"
cfg = loopback0.build_config(apply=True)
```

