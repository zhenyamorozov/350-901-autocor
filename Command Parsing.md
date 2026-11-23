# Keyword search

Good for:
* check for specific errors and trigger alerts
* verify configuration standards by looking for required commands
* monitor for unusual patterns
* quickly validate device states
* spot configuration drift
* identify trending issues

`in` operator:
``` python
if "line protocol is up" in interface_output:
    print("Store uplink is operational")
else:
    print("ALERT: Store uplink is down!")
```

Count occurrences in a log output: 
``` python
flap_count = log_output.count('changed state to down')
print(f"Alert: {flap_count} interface down events detected!")

if flap_count > 2:
    print("WARNING: Excessive interface flapping detected")
    print("This indicates unstable connections that need immediate attention")
```

# Regex

Good for:
* find patterns in text, not just exact matches
* extract specific values
* corner cases where no parser exists
* gives complete control on extraction

Extract version number from `show version` output:
``` python
import re

pattern = r"Version\s+([\d\.]+\w*)"
match = re.search(pattern, version_output)

if match:
    ios_version = match.group(1)
    print(f"IOS Version: {ios_version}")
```

# Parsers

Two major libraries:
* TextFSM
* pyATS/Genie

Good for:
* production automation
* easiest to use
* returns structured data immediately, no need for extra steps to parse

## pyATS/Genie

``` python
device.parse('show vlan')
{
    'vlans': {
        '100': {
            'vlan_id': '100',
            'name': 'POS_TERMINALS',
            'status': 'active',
            'interfaces': ['GigabitEthernet1/0/40', 'GigabitEthernet1/0/41'],
            'type': 'enet',
            'mtu': 1500
        }
    }
}

interfaces = device.parse('show interfaces')
routing = device.parse('show ip route')
neighbors = device.parse('show cdp neighbors detail')
```

* `device` is an object that stores metadata, including platform and OS version
* Genie has a massive parser library for all commands on all platforms
* If it does not know the command, an exception is raised

## TextFSM

Built into NetMiko:

``` python
interfaces = net_connect.send_command('show ip interface brief', use_textfsm=True)
```
instead of raw text, it returns objects:
``` python
[
    {'interface': 'Vlan10', 'ip_address': '10.100.1.1', 'status': 'up', 'protocol': 'up'},
    {'interface': 'Vlan20', 'ip_address': '10.100.2.1', 'status': 'up', 'protocol': 'up'},
    {'interface': 'GigabitEthernet0/1', 'ip_address': '10.1.1.2', 'status': 'up', 'protocol': 'up'}
]
```

Community-maintained through the *Network to Code* project.