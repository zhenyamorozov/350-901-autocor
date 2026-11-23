import json
from netmiko import ConnectHandler

routers = [

    {
        'device_type': 'cisco_ios',
        'host': '10.0.0.103',
        'username': 'cisco',
        'password': 'cisco',
        'secret': 'cisco',
    },
    {
        'device_type': 'cisco_ios',
        'host': '10.0.0.104',
        'username': 'cisco',
        'password': 'cisco',
        'secret': 'cisco',
    },
    {
        'device_type': 'cisco_ios',
        'host': '10.0.0.105',
        'username': 'cisco',
        'password': 'cisco',
        'secret': 'cisco',
    },

]

for r in routers:
    handler = ConnectHandler(**r)

    show_version = handler.send_command('show version', use_textfsm=True)
    # print(json.dumps(version, indent=4))
    print(show_version[0].get('version'))  # TextFSM always returns a list (can be 0, 1, or many items)
