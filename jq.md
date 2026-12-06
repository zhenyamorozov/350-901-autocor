JSON Processor

# Basic Access
* `.`: The root element (the entire document).
* `.key`: Access a specific key (e.g., `.hostname`).
* `.key.subkey`: Access nested keys (e.g., `.interfaces.GigabitEthernet1`).
* `.[]`: Iterate over an array (flatten the list).

# Filtering & Selecting
* `.[] | select(.status == "up")`: Filter items where status is 'up'.
* `.[] | select(.vlan_id == 10)`: Filter for a specific value.

# Mapping & Transformation
* `.[] | .name`: Extract only the 'name' field from every object in a list.
* `.[] | {id: .name, ip: .address}`: Create a new, simplified object (Projecting).

# Useful Flags
* `-r` (Raw output): Removes quotes from strings (essential for shell scripts/variables).
* `-c` (Compact): Outputs each JSON object on a single line.

# Common Network Pattern: "Get all IPs from a list"
`cat response.json | jq -r '.ietf-interfaces:interfaces[].ipv4.address[0].ip'`