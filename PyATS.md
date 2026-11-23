* Testbed file - inventory, stores device connection information. Can group devices.
* Can convert output to structured data
* Structured approach to manage large networks

``` bash
pip install "pyats[full]"
```


``` yaml
testbed:
  name: RetailStoreNetwork
  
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

``` python
from pyats.topology import loader

testbed = loader.load('testbed.yaml')
device = testbed.devices['Store001-Router']
device.connect()
print("Connected to Store001-Router")
```

Methods:
* `execute()` - non-config commands, returns raw text 
* `parse()` - executes command and returns structured output
* `configure()` - configure, takes list of commands

``` python
output = device.execute('show ip interface brief')
print(output)

routing_table = device.execute('show ip route')
print(routing_table)

structured_routes = device.parse('show ip route')

config_commands = [
    'interface GigabitEthernet0/1',
    'description Updated by Python',
    'no shutdown'
]
device.configure(config_commands)
```

Configuration objects:
``` python
from genie.conf.base import Interface

loopback0 = Interface(device=device, name='Loopback0')
loopback0.description = "Configured by pyATS"
loopback0.ipv4 = "10.10.10.10/32"
cfg = loopback0.build_config(apply=True)
```

