from netmiko import ConnectHandler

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
        "host": "10.0.0.106",  # R3
        "username": "cisco",
        "password": "cisco",
    },
]

def main() -> None:
    for device in DEVICES:
        print("Connecting to", device["host"])
        conn = ConnectHandler(**device)
        output = conn.send_command("show ip interfaces brief")
        print(output)
        conn.disconnect()

    print("Health check complete")

if __name__ == "__main__":
    main()