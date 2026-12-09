import yaml
import json
from pyats import aetest
from unicon.core.errors import SubCommandFailure

class CommonSetup(aetest.CommonSetup):
    @aetest.subsection
    def load_stub_networks(self):
        filename = 'stub-networks.yaml'
        with open(filename) as f:
            stub_networks = yaml.safe_load(f)

        # print(stub_networks)
        stub_network_interfaces = {}
        for entry in stub_networks['stub_network_interfaces']:
            # print(entry)
            stub_network_interfaces.setdefault(entry['router'], []).append(entry)

        # print(stub_network_interfaces)
        self.parent.parameters['stub_network_interfaces'] = stub_network_interfaces
        # print(self.parent.parameters)

    @aetest.subsection
    def connect_to_devices(self, testbed):
        for device in testbed:
            device.connect()

class test_stub_networks(aetest.Testcase):
    @ aetest.test
    def test_interface_addresses(self, testbed, stub_network_interfaces, steps):
        for device in testbed:
            # print(device)
            # print(device.name)
            with steps.start(device.name, continue_=True) as device_step:
                expected_interfaces = stub_network_interfaces.get(device.name, [])
                actual_interfaces = device.parse('show ip interface brief')['interface']
                # print(expected_interfaces)
                # print(actual_interfaces)
                for expected_if in expected_interfaces:
                    e_if = expected_if['interface']
                    e_ip = expected_if['ip_address'].split('/')[0]
                    with device_step.start(e_if, continue_=True) as if_step:
                        a_ip = actual_interfaces.get(e_if, {}).get('ip_address') 
                        # print(e_if, e_ip, a_ip)
                        if a_ip != e_ip:
                            if_step.failed(f'Expected IP: {e_ip} Actual IP: {a_ip}')

    @aetest.test
    def test_connectivity(self, testbed, stub_network_interfaces, steps):
        for device in testbed:
            with steps.start(device.name, continue_=True) as device_step:
                # print(device, json.dumps(stub_network_interfaces, indent=4))
                # Loop over own stub networks
                for own_network in stub_network_interfaces.get(device.name):
                    source_ip = own_network.get('ip_address').split('/')[0]
                    with device_step.start(f'{source_ip} ->', continue_=True) as source_step:
                        for remote_network in [
                                entry
                                for router, interfaces in stub_network_interfaces.items()
                                if router != device.name
                                for entry in interfaces
                            ]:
                            dest_ip = remote_network.get('ip_address').split('/')[0]
                            # print(source_ip, ' >>> ', dest_ip)
                            with source_step.start(f'-> {dest_ip}', continue_=True) as dest_step:
                                try:
                                    ping_output = device.ping(source=source_ip, addr=dest_ip, count=3)
                                    assert "Success rate is 100 percent" in ping_output
                                    assert "% Invalid source" not in ping_output
                                except (SubCommandFailure, AssertionError):
                                    dest_step.failed(f'Ping failed: {source_ip} >>> {dest_ip}')
                            
class CommonCleanup(aetest.CommonCleanup):
    @aetest.subsection
    def disconnect_from_devices(self, testbed):
        for device in testbed:
            device.disconnect()
