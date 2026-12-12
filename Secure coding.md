Risks:
* Credential leaks
* Configuration corruption
* Critical operation failures
* Exposure in logs and debugging outputs

Coding principles:
* Least privilege
* Never hardcode secrets
* Validate every input
* Sanitize logs
* Secure defaults and fail-safes

# Input validation

## Python input validation

Built-in **ipaddress** module:
``` python
import ipaddress

def is_valid_ip(ip):
	try:
		ipaddress.ip_address(ip)
		return True
	except ValueError:
		return False
```

Regex to validate DNS name:
``` python
import re

def is_valid_hostname(hostname):
	pattern = r'^(?!-)[A-Za-z0-9-]{1,63}(?<!-)$'
	return re.match(pattern, hostname) is not None
```

Selection of choices:
``` python
valid_inetrfaces = ['GigabitEthernet0/1', 'Loopback0']
user_input = 'GigabitEthernet0/2'
if user_input not in valid_interfaces:
	raise ValueError('Invalid interface: not in approved list')
```

Numeric value - validate type and range:
``` python
try:
	vlan = int(input('VLAN ID: '))
	if not 1 < vlan < 4096:
		raise ValueError('Vlan ID must be between 1 and 4096')
except ValueError as ex:
	print(f'Invalid VLAN: {ex}')
```

Pydantic:
``` python
from pydantic import BaseModel, IPvAnyAddress, validator

class Device(BaseModel):
	hostname: str
	ip: IPvAnyAddress
	
	@ validator('hostname')
	def check_hostname(cls, v):
		if not re.match(r'^[a-zA-Z0-9-]{1,64}$', v):
			raise ValueError('Invalid hostname format')
		return v

d = Device(hostname='router-1', ip='10.1.1.1')
```
## Ansible input validation

Using **assert** module:
``` yaml
- name: Ensure IP address is valied
  assert:
    that:
      - inventory_hostname | ipaddr
	fail_msg: "Invalid IP address: {{ inventory_hostname }}"
```

**assert** with regex:
``` yaml
- name: Validate hostname pattern:
  assert:
    that:
      - hostname is match("^[a-zA-Z0-9-]{1,64}$")
```

Some modules support **validate** parameter that runs an external script or tool:
``` yaml
- name: Apply configuration with validation script
  template:
    src: ntp_config.j2
    dest: /tmp/ntp.cfg
    validate: "/usr/local/bin/check_ntp_config %s"
```

## YANG-based validation

**pyang**:
``` sh
pyang --lint --format yang module.yang
```

**yanglint**:
``` sh
yanglint -p /models -m module.yang config.xml
```

# Secure authentication

## Env

Env vars:
``` python
DEVICE_PASSWORD = os.getenv('DEVICE_PASSWORD')
```

.env files:
``` python
from dotenv import load_dotenv
load_dotenv()
```

## Ansible Vault

Create Ansible Vault:
``` sh
ansible-vault create group_vars/all/vault.yml
```

define variables:
```
ansible_user: admin
ansible_password: P@ssword
snmp_community: SECURE_COMMUNITY
```

add a single value:
``` sh
ansible-vault encrypt_string 'SuperSecret' --name 'ansible_password'
```

reference in playbooks:
``` yaml
vars:
  - ansible_user: {{ ansible_user }}
```

## Hashicorp Vault

Python - use **hvac** module to read values:
``` python
import os
import hvac

VAULT_ADDR = os.getenv('VAULT_ADDR')
VAULT_TOKEN = os.getenv('VAULT_TOKEN')

if not VAULT_TOKEN:
	raise RuntimeError('VAULT_TOKEN not set')

vault_client = hvac.Client(url=VAULT_ADDR, token=VAULT_TOKEN)
secret = vault_client.secrets.kv.read_secret_version(path='network/edge-routers')
DEVICE_USER = secret['data']['data']['username']
DEVICE_PASS = secret['data']['data']['password']
```

Ansible - use plugin:
``` yaml
- name: Get creds from Vault
  set_fact:
    ansible_user: "{{ lookup('community.hashi_vault.hashi_vault', 'secret=network/edge-routers field=username') }}"
```

# Log sanitization
Not only about secrets but other sensitive information.

Custom filters for logging library:
``` python
# Define custom filter class
class SecretFilter(logging.Filter):
    SECRET_PATTERNS = [
        re.compile(r'(password=)[\S]+', re.IGNORECASE),
        re.compile(r'(token=)[\S]+', re.IGNORECASE),
        re.compile(r'(secret=)[\S]+', re.IGNORECASE),
    ]
    # redefine filter() to check patters and substitute secrets
    # returns True for the log message to be displayed
    def filter(self, record: logging.LogRecord) -> bool:
        msg = record.getMessage()
        for pattern in self.SECRET_PATTERNS:
            msg = pattern.sub(r'\1=***', msg)
        record.msg = msg
        return True
  
logging.getLogger().addFilter(SecretFilter())
  
logging.info('Exposing the secret: password=topsecret but the token=&^myapisr2yhshdfg')

# INFO:root:Exposing the secret: password==*** but the token==***
```

Avoid logging whole objects:
``` python
# BAD practice:
logger.debug(f'Device: {device}')
```
Can use a similar log filter to remove sensitive keys from the object being printed.

Only show full exceptions and tracebacks when not in production environment.

Log retention and access:
* Keep logs as long as necessary, but longer retention means more exposure.
* Apply least privilege principle
* Sample log files periodically to check for leaked secrets
* Treat leaked secrets as a security incident:
	* Limit access to affected logs
	* Remove or securely destroy exposed log files when possible
	* Rotate leaked credentials