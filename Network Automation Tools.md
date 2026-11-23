# Network Automation Tools
Automation approaches:
* Imperative - python script runs IOS commands or NETCONF 
* Declarative - describe the desired state in Ansible, idempotency
* Vendor-Built Platforms - vendor GUI turnkey

Automation tools:
* Python CLI scripts
  emergency troubleshooting, vendor-specific commands unavailable via API, quick data collection
* Python API-based scripts
  for organizations with modern devices supporting APIs, robust automation, structured data handling
* Configuration management tools
  maintaining consistency across device configurations, avoid writing custom code
* Network controller platforms
  for single-vendor ecosystems with budget for licensing and training

Factors to choose tools:
* Existing resources
* Device capabilities
* What team can effectively use

Takeaways:
* Begin with low-risk tasks
* Consider team skills
* Use what you have
* No universal solution

# Model-Driven APIs for Network Automation
Advantages:
* Structured data formats
* Standardized operations
* Atomic transactions
* Easier error handling

YANG models are written in YANG language, specialized syntax defined by IETF. Supports built-in features:
* Namespace management - prevent conflicts in large multi-vendor networks
* Augmentation - ability for one vendor to "add-on" model without modifying the original file
* RPC and notification definitions
YIN (YANG Independent Notation) - alternative representation of YANG models, XML-based.

YANG - schema, "blueprint" that defines the structure.
XML or JSON - the actual configuration and operational data that adhere to the YANG model.

# Ansible for Network Automation
* YAML syntax
* Idempotency
* Agentless, SSH connection
* Extensive module library

Modules are packaged in collections and distributed through Ansible Galaxy.
Some Cisco collections:
* cisco.ios - for Catalyst switches and routers
* cisco.nxos - for Nexus switches
* cisco.fmcansible - for firewalls
* cisco.aci

If module does not support a specific use case, find workarounds, wait for updates, abandon Ansible for that particular task, or write own Ansible module.

# Terraform for Network Automation
* Declarative configuration - define what infra should look like
* State management - track actual vs desired configuration
* Plan-Apply workflow - preview changes before execution
* Provide ecosystem - pre-built integrations with network platforms

Each provider is a plugin that knows how to communicate with specific platform API.

Ansible - while declarative, playbooks still define sequence of tasks.
Terraform - describe the desired state for the whole system. Terraform analyzes .tf files collectively and automatically determines dependencies.

**State file** - maintained by TF for persistent state tracking, records everything TF manages. TF compares definition files (* .tf) with the current state (terraform.tfstate) and calculates exactly what changes are required. The state file is preserved between executions.

Advantages:
* State tracking
* Declarative configuration
* Safe changes with preview
* Self-documenting

Limitation - you can only manage what providers support. Also completeness and quality of providers vary.

Terraform moved from open-source license to commercial. OpenTofu is an open-source fork and drop-in replacement, maintained by Linux Foundation.

# CLI Scripting with Python
Advantages:
* Direct execution - run any command without waiting for API support
* Simple implementation - basic script to get started in minutes
* Complete access - every command and debug feature available, including low-level tasks such as reboots and software upgrades
* Minimal overhead - no agents, no frameworks, just SSH and Python

Netmiko - connect SSH and execute commands
pyATS - testing framework, used for automation tasks

# Cisco Automation Platforms
Vendors observed customers building the same automation solutions over and over and decided to offer a solution themselves.

Northbound APIs enable even more automation possibilities.

Cisco controller platforms:
* Catalyst Center - enterprise networks
* Cisco Identity Services Engine (ISE) - access control and policy platform
* Cisco Meraki Dashboard - cloud managed IT platform
* Cisco ACI - data-center SDN

Considerations:
* Cost
* Capability gaps
* Learning curve