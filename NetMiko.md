* Device-specific handlers
* Handles command timing
* Manages SSH sessions

Methods:
* `send_command()` for show 
* `send_config_set()` for configuration

``` python
from netmiko import ConnectHandler

store_router = {
    'device_type': 'cisco_ios',
    'host': '10.1.1.1',
    'username': 'admin',
    'password': 'StoreNet2024',
    'secret': 'StoreNet2024',
}

connection = ConnectHandler(**store_router)
print("Connected to Store001-Router")

output = connection.send_command('show ip interface brief')
print(output)

routes = connection.send_command('show ip route')
print(routes)

config_commands = [
    'interface vlan 100',
    'description Guest_WiFi_Network',
    'ip address 192.168.100.1 255.255.255.0'
]
output = connection.send_config_set(config_commands)
print(output)
```
