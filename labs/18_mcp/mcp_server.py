import json
from pathlib import Path
from fastmcp import FastMCP
from genie.testbed import load

testbed = load(str(Path(__file__).parent / 'testbed.yml'))

mcp = FastMCP(
    name='Network MCP Server',
    instructions=(
        'You are a network automation assistane.'
        'Use your tools to answer questions about network devices R1, R2, and R3.'
    )
)

def run_command(device_name: str, command: str) -> str:
    '''Helper that executes an arbitrary command on a device.'''
    if device_name not in testbed.devices:
        raise ValueError('Requested device not found in the inventory.')
    device = testbed.devices[device_name]
    device.connect(via='cli', log_stdout=False)
    output = device.execute(command)
    device.disconnect()
    return output

@mcp.tool
def get_version(device: str) -> str:
    '''
    Get the software version and uptime of a device.
    Use this when the user asks about a device's version, uptime, or general info.
    '''
    return run_command(device, 'show version')

@mcp.tool
def get_interfaces(device: str) -> dict:
    '''
    Get the status of all interfaces on a device.
    Use this when the user asks about interfaces, IPs, or link status.
    '''
    if device not in testbed.devices:
        raise ValueError('Requested device not found in the inventory.')
    device_obj = testbed.devices[device]
    device_obj.connect(via='cli', log_stdout=False)
    parsed = device_obj.parse('show ip interface brief')
    device_obj.disconnect()

    interfaces = []
    for name, data in parsed.get('interface', {}).items():
        interfaces.append({
            'name': name,
            'ip': data.get('ip_address', 'unassigned'),
            'status': data.get('status', 'unknown'),
            'protocol': data.get('protocol', 'unknown')
        })
    return {'device': device, 'interfaces': interfaces}

@mcp.tool
def run_show_command(device: str, command: str) -> str:
    '''
    Run any 'show' comman on a device and return the output.
    Use this when the user asks a question not coevered by other tools.
    Only use for `show` commands (read-only). Never use for configuration commands.
    '''
    if not command.strip().startswith('show'):
        raise ValueError('Error: Only `show` command are allowed.')
    return run_command(device, command)

@mcp.resource('lab://inventory')
def inventory() -> str:
    data = {
        'testbed': testbed.name,
        'devices': {
            n: {'os': d.os, 'type': d.type}
            for n, d in testbed.devices.items()
        }
    }
    return json.dumps(data, indent=2)


if __name__ == '__main__':
    mcp.run(transport='streamable-http', host='0.0.0.0', port=8000)