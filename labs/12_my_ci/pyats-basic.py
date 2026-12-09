from pyats.topology import loader

testbed = loader.load('testbed.yaml')
print(testbed.devices)

for r in testbed.devices.values():
    r.connect()
    _ = r.execute('show ip int br')
    _ = r.parse('show ip int brief')
    _ = r.configure(
        [
            'interface Loopback22',
            'description Configured via pyATS'
        ]
    )
    pass
