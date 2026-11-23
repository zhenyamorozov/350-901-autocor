from pyats.topology import loader

testbed = loader.load('testbed.yaml')

device_list = testbed.devices.values()

for n, device in enumerate(device_list, start=1):
    loopback_config = [
        'interface Loopback1',
        'description My Loopback Interface',
        f'ip address 10.{n}.{n}.{n} 255.255.255.0',
        'no shu'
    ]
    device.connect(log_stdout=False)
    res = device.configure(loopback_config)
    print(res)
    device.disconnect()


for device in device_list:
    device.connect(log_stdout=False)
    res = device.execute('sho ip int br')
    print(res)

    res = device.parse('sho ip int brief')
    print(res.get('interface').get('Loopback1'))

    device.disconnect()
