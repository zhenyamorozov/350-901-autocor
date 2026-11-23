import os
import json
import requests
import urllib3


devices = [
    {'name': 'R1', 'ip': '10.0.0.103', 'subif_ip': '10.1.1.1'},
    {'name': 'R1', 'ip': '10.0.0.104', 'subif_ip': '10.2.2.2'},
    {'name': 'R1', 'ip': '10.0.0.105', 'subif_ip': '10.3.3.3'},
]
username = os.getenv('LAB_USERNAME', 'cisco')
password = os.getenv('LAB_PASSWORD', 'cisco')

auth = requests.auth.HTTPBasicAuth(username, password)
headers = {
    'Content-Type': 'application/yang-data+json',
    'Accept': 'application/yang-data+json',
}

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def get_hostname(ip):
    base_url = f'https://{ip}/restconf/data/Cisco-IOS-XE-native:native/hostname'
    try:
        resp = requests.get(
            base_url,
            headers=headers,
            auth=auth,
            verify=False
        )
        resp.raise_for_status()
        return resp.json().get('Cisco-IOS-XE-native:hostname', 'Unknown')

    except requests.exceptions.RequestException as ex:
        raise RuntimeError(f'Could not get the device hostname ({ip})') from ex

def configure_subif(device_ip, if_id, vlan_id, subif_ip, subif_netmask):
    base_url = f'https://{device_ip}/restconf/data/Cisco-IOS-XE-native:native/interface/GigabitEthernet'
    
    payload = {
        "Cisco-IOS-XE-native:GigabitEthernet": [
            {
                "name": f'{if_id}.{vlan_id}',
                "description": "Configured by RESTCONF",
                "encapsulation": {"dot1Q": {"vlan-id": vlan_id}},
                "ip": {
                    "address": {
                        "primary": {"address": subif_ip,
                        "mask": subif_netmask}
                    }
                }
            }
        ]
    }
    try:
        resp = requests.patch(
            base_url,
            headers=headers,
            auth=auth,
            json=payload,
            verify=False
        )
        resp.raise_for_status()
    except requests.exceptions.RequestException as ex:
        raise RuntimeError(f'Could not configure subinterface on device {device_ip}') from ex

def enable_interface(device_ip, if_id):
    base_url = f'https://{device_ip}/restconf/data/Cisco-IOS-XE-native:native/interface/GigabitEthernet={if_id}/shutdown'
    try:
        resp = requests.delete(
            base_url,
            headers=headers,
            auth=auth,
            verify=False
        )
        resp.raise_for_status()
    except requests.exceptions.RequestException as ex:
        print(f'Could not enable interface {if_id} on device {device_ip}. Is it already up?')
    

if __name__ == '__main__':
    for d in devices:
        print(get_hostname(d.get('ip')))

    vlan_id = 50
    if_id = 2

    for d in devices:
        # Configure subinterface
        configure_subif(
            device_ip=d.get('ip'),
            if_id=if_id,
            vlan_id=vlan_id,
            subif_ip=d.get('subif_ip'),
            subif_netmask='255.255.255.0'
        )
        # Enable subinterface
        enable_interface(
            device_ip=d.get('ip'),
            if_id=f'{if_id}.{vlan_id}',
        )
        # Enable physical interface
        enable_interface(
            device_ip=d.get('ip'),
            if_id=if_id,
        )        