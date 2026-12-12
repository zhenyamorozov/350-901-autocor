import sys
import os
import logging
import re
import ipaddress
import dotenv
from netmiko import ConnectHandler

# logging.basicConfig(level=logging.DEBUG)
logging.basicConfig(level=logging.INFO)

dotenv.load_dotenv(dotenv_path='.env.sample', override=True)

def validate_ip_address(ip: str) -> str:
    try:
        ipaddress.ip_address(ip)
        return ip
    except ValueError:
        raise ValueError(f'Invalid IP address: {ip}')

def validate_subnet_mask(mask: str) -> str:
    try:
        if '.' not in mask:
            raise ValueError('Not a valid dotted-decimal IPv4 subnet mask')
        _ = ipaddress.IPv4Network(f'0.0.0.0/{mask}')
        return mask
    except ValueError:
        raise ValueError(f'Invalid subnet mask: {mask}')

def validate_interface(interface: str) -> str:
    IF_PATTERN = re.compile(r'^[A-Za-z]+[\d/]+$')
    if not IF_PATTERN.match(interface):
        raise ValueError(f'Invalid interface name: {interface}')
    return interface


try:
    # Read user input (no validation)
    device_ip = validate_ip_address(sys.argv[1])
    interface = validate_interface(sys.argv[2])
    interface_ip = validate_ip_address(sys.argv[3])
    subnet_mask = validate_subnet_mask(sys.argv[4])
except IndexError:
    logging.error('Usage: python configure-interface.py <device_ip> <interface> <interface_ip> <subnet_mask>')
    raise SystemExit(2)
except ValueError as ex:
    logging.error(f'Input validation failed: {ex}')
    raise SystemExit(2)

# FIXED: Hardcoded credentials (insecure)
USERNAME = os.getenv('NET_USERNAME')
PASSWORD = os.getenv('NET_PASSWORD')

for var in (USERNAME, PASSWORD):
    if not var:
        logging.error('Missing reuired environment variable')
        raise SystemExit(1)

device = {
    "device_type": "cisco_ios",
    "host": device_ip,
    "username": USERNAME,
    "password": PASSWORD,
}

# FIXED: Leaks credentials into logs
logging.info(f"Connecting to device: {device_ip}")

try:
    connection = ConnectHandler(**device)

    commands = [
        f"interface {interface}",
        f"ip address {interface_ip} {subnet_mask}",
        "no shutdown",
    ]

    output = connection.send_config_set(commands)
    # logging.info(f"Device response:\n{output}")
    logging.info(f'Applied IP address {interface_ip} {subnet_mask} to device {device_ip}, interface {interface}')

    connection.disconnect()

except Exception as ex:
    # FIXED: Raw exception logging
    logging.error(f"Failed to configure device {device_ip}. Check parameters and creds.")
