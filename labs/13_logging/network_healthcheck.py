import logging

from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoTimeoutException
from netmiko.exceptions import NetmikoAuthenticationException 

LOG = logging.getLogger('healthcheck')

DEVICES = [
    {
        "device_type": "cisco_ios",
        "host": "10.0.0.103",  # R1
        "username": "cisco",
        "password": "cisco",
    },
    {
        "device_type": "cisco_ios",
        "host": "10.0.0.104",  # R2
        "username": "cisco",
        "password": "cisco",
    },
    {
        "device_type": "cisco_ios",
        "host": "10.0.0.105",  # R3
        "username": "cisco",
        "password": "cisco",
    },
]

def configure_logging():
    LOG.setLevel(logging.DEBUG)
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    file_handler = logging.FileHandler('healthcheck.log')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    
    stream_handler = logging.StreamHandler()
    stream_handler.setLevel(logging.INFO)
    stream_handler.setFormatter(formatter)

    LOG.addHandler(file_handler)
    LOG.addHandler(stream_handler)

def check_device(device):
    try:
        LOG.debug(f'Connecting to {device.get("host")}')
        conn = ConnectHandler(**device)
        output = conn.send_command('show ip interface brief')
        LOG.debug(f'Response from {device.get("host")}:\n{output}')
        conn.disconnect()

        return output
    except NetmikoTimeoutException as ex:
        LOG.error(f'Connection timeout: {ex}')
    except NetmikoAuthenticationException as ex:
        LOG.error(f'Authentication error: {ex}')
    except Exception as ex:
        LOG.error(f'Unexpected error: {ex}')

def main() -> None:
    configure_logging()
    for device in DEVICES:
        resp = check_device(device)
        if 'Interface' not in resp:
            LOG.warning(f'Device {device.get("host")} returned odd output')

    LOG.info("Health check complete")

if __name__ == "__main__":
    main()