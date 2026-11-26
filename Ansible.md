Collections:
* `cisco.nxos` - Nexus switches
* `cisco.fmcansible` - Firewall Management Center
* `cisco.aci`
* `cisco.catalystcenter`
* `ansible.netcommon` - generic network tasks
* `cisco.ios` - IOS, IOS XE

Modules in the `cisco.ios` collection (over 60):
* `ios_vlans`
* `ios_insterfaces`
* `ios_bgp`
* `ios_ospf`
* `ios_acls`

Install collection:
``` bash
ansible-galaxy collection install cisco.nxos
```
downloads and installs collection and all dependencies.

Documentation about a module (or online):
``` bash
ansible-doc cisco.ios.ios_bgp_global
```
* description
* config options and suboptions
* examples

# Inventory
* YAML or INI - different formats and syntaxes
* Nested groups
* `core-router-1 ansible_host=10.1.1.1`

# Variables
Variables are defined in:
* **Playbook files** - directly in the playbook:
``` yaml
  vars:
    bgp_as: 65000
    bgp_networks:
      - 10.0.0.0/24
      - 10.0.1.0/24
```
* **Inventory** - can be applied to different groups
* **Separate files** - defined and reused:
``` yaml
  vars_files:
    - vars/bgp_settings.yml
```
* **Group and host files** - files in designated directories `group_vars/` and `host_vars/`, automatically applied to groups or specific hosts
* **Runtime variables** - passed to Ansible with the `-e` option or set as the environment variables.

Variable precedence - more specific variables override general ones:
1. Command-line values (for example, `-u my_user` are not variables)
2. Role defaults (as defined in the Role directory)
3. Inventory file or script group vars
4. Inventory group_vars/all
5. Playbook group_vars/all
6. Inventory group_vars/*
7. Playbook group_vars/*
8. Inventory file or script host vars
9. Inventory host_vars/*
10. Playbook host_vars/*
11. Host facts and cached set_facts
12. Play vars
13. Play vars_prompt
14. Play vars_files
15. Role vars (as defined in the Role directory structure)
16. Block vars (for tasks in block only)
17. Task vars (for the task only)
18. include_vars
19. Registered vars and set_facts
20. Role (and include_role) params
21. include params
22. Extra vars (for example, `-e "user=my_user"`, `--extra-vars`) always win precedence 
Use variable precedence to treat "snowflake" devices that require special care.

# Configuration
* Default inventory location ( no need to type `-i inventory)
* SSH behavior (disable host key checking)
* Connection timeouts for slower devices
* Fact gathering preferences

``` ini
[defaults]
inventory = inventories/production.yml
host_key_checking = False
timeout = 30
gathering = explicit

[persistent_connection]
command_timeout = 30

[ssh_connection]
ssh_args = -o StrictHostKeyChecking=accept-new
```

# Roles
A specialized, reusable playbook component. Similar to Python modules that are imported and reused.

Role includes:
* Tasks - actual automation steps
* Variables
* Templates - jinja2 for generating configurations
* Files - static files to copy to devices
* Handlers - tasks that run when notified of changes

Standard structure with specific directories and files. Can be created manually or with:
``` sh
ansible-galaxy init roles/backup
```
* `tasks/` - contains main automation tasks
* `handlers/` - only run when notified
* `templates/` - Jinja2
* `files/`
* `vars:` - variables with high precedence
* `defaults/` - variables with low precedence
* `meta/` - role metadata including dependencies on other roles
* `tests/` - test inventory and playbooks
Each directory contains the `main.yaml` that Ansible loads automatically.

Using roles:
``` yaml
---
- name: Configure BGP with backup
  hosts: routers
  gather_facts: no
  
  roles:
	- backup  # name of the imported role
	  
  tasks:
    - ....
```
By default, the role runs before the playbook tasks.
`pre-tasks:` run before roles.

Passing variables to roles:
* Define in playbook:
``` yaml
  roles:
	- role: backup
	  vars:
	    backup_dir: /backups/bgp_changes
```
* Pass via the inventory:
``` yaml
routers:
  vars:
    backup_dir: /backup/production/routers
```

Use roles to define and reuse common configuration tasks applied to devices. This way, the playbooks are easy to understand:
``` yaml
---
- name: Basic router config
  hosts: site5_routers

  roles:
    - banner
    - ntp
    - snmp
    - ssh-acl
```

Roles can be shared in Git or in the Ansible community.

# 🧪Ansible

`04_ansible/`

``` sh
ansible-galaxy collection list
```

The playbook has a minimal task that references a role. The role includes two idempotent tasks.