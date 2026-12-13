from pyats import aetest
from pyats.topology import loader
from pyats.easypy import run

class CommonSetup(aetest.CommonSetup):
    @aetest.subsection
    def connect_to_devices(self, testbed):
        for device in testbed.devices.values():
            device.connect(log_stdout=False)

class VerifyOSPFConfig(aetest.Testcase):
    @aetest.test
    def check_ospf_process(self, testbed):
        for name, device in testbed.devices.items():
            output = device.execute("show run | section ospf")
            assert "router ospf 1" in output, f"{name}: OSPF not configured"

class VerifyOSPFNeighbors(aetest.Testcase):
    @aetest.test
    def check_ospf_neighbors(self, testbed):
        for name, device in testbed.devices.items():
            ospf = device.learn("ospf")
            neighbors = ospf.info.get("vrf", {}).get("default", {}).get(
                "address_family", {}).get("ipv4", {}).get(
                "instance", {}).get("1", {}).get("areas", {}).get(
                "0.0.0.0", {}).get("interfaces", {})
            neighbor_count = sum(
                len(intf.get("neighbors", {})) 
                for intf in neighbors.values()
            )
            assert neighbor_count >= 1, f"{name}: No OSPF neighbors found"

class CommonCleanup(aetest.CommonCleanup):
    @aetest.subsection
    def disconnect_from_devices(self, testbed):
        for device in testbed.devices.values():
            device.disconnect()

def main(runtime):
    run(testscript=__file__, runtime=runtime, taskid="OSPF Validation")

