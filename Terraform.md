Declarative.

* State - the tool's record of what exists right now.
* Drift - when the reality no longer matches the declared config/state.

HashiCorp terraform changed license in August 2023:
* from MPL-2.0 (Mozilla Public license) - allows commercial use, inclusion of Terraform into commercial products;
* to BSL (Business Source License) - own use is free, cannot use it to build "competing commercial product" - must buy license.
**OpenTofu** is a Linux Foundation-hosted fork that remains MPL.

# Features
* Create, manage, update cloud resources
* Utilizes HCL declarative language which defines the desired state
* Human-friendly configuration language
* Stores current state in `terraform.tfstate`
* Git-friendly

**Providers** are modules that communicate with target systems.
# Workflow 
Three stages:
* **Write** - define resources spanning multiple cloud providers and services.
* **Plan** - presents detailed overview of the impending changes, what is being added, removed, altered.
* **Apply** - implement the plan in correct order, including all dependencies.

# Configuration Management vs Orchestration:
Ansible - configuration management:
* **Configure what is already running**
* Used to manage resources itself
* Actions: install software, provide configurations, manage services
Terraform - orchestration:
* **Bootstrap and initialize resources**
* Provision resources
* Actions: create a new VM
* Terraform

# Providers

Plug-in that knows how to talk with a specific platform API. Translates HCL into API calls against real infrastructure. 
Expose two kinds of building blocks:
* Resources - things you can create, update, delete.
* Data sources - lookups that read information from a system.

Terraform steps:
1. `terraform init` - downloads and installs provider plugins.
2. `terraform plan` - talks to providers to refresh state and calculate changes.
3. `terraform apply` - uses providers to create, update, delete resources via API calls.

Where to find providers? - Terraform Registry (https://registry.terraform.io). Check:
* Maintainer: HashiCorp?, vendor?, community?
* Update activity: actively maintained?
* Documentation quality: clear?, examples?

**CiscoDevNet/iosxe** provider uses RESTCONF.

Declare and configure required providers:
``` hcl
terraform {
  required_providers {
    iosxe = {
      source = "CiscoDevNet/iosxe"
      version = "~> 0.9"
    }
  }
}

provider "iosxe" {
  host     = var.device_host
  username = var.username
  password = var.password
}
```
* **Declare** provider in the configuration under the `terraform > required_providers` block
* **Initialize** with `terraform init`
* **Configure** in the `provider` block

Define resource using the provider:
``` hcl
resource "iosxe_vlan" "devices" {
  vlan_id = 30
  name = "DEVICES"
  shutdown = false
}
```

Credentials can be supplied to provider:
* in block arguments:
  ``` hcl
  provider "iosxe" {
    host     = "10.10.20.48"
    username = "admin"
    password = "C1sco123"
  }
  ```
  * in environment variables:
``` sh
  export IOSXE_HOST=10.10.20.48
  export IOSXE_USERNAME=admin
  export IOSXE_PASSWORD=C1sco123
```
* in Terraform variable files:
``` hcl
# terraform.tfvars
device_host     = 10.10.20.48
device_username = admin
device_password = C1sco123
```

# Configuration Definition

`main.tf`

Building blocks:
1. Terraform block - required providers and TF version:
   ``` hcl
   terraform {
     required_providers {
       iosxe = {
         source = "CiscoDevNet/iosxe"
         version = "~> 0.9"  # "pessimistic" version constraint - increase minor version but within the same major version
       }
       aci = {
         source = "CiscoDevNet/aci"
         version = "> 2.17.0"
       }
     }
     required_version = ">= 1.10.0"
   }
   ```

2. Provider block - how to connect to the target system.  Providers auto-download. Can configure multiple instances with aliases. To learn provider schema: `terraform providers schema -json`
  ``` hcl
provider "iosxe" {
  url = var.device_url
  username = var.device_user
  password = var.device_pass
}

# Provride aliases - different target routers -> different aliases
provider "iosxe" {
  alias = "branch1"
  url = "https://10.10.10.1"
  ...
}
provider "iosxe" {
  alias = "branch2"
  url = "https://10.10.20.1"
  ...
}

# Resources are created **on a specific router**
resource "iosxe_vlan" "branch1_vlan" {
  provider = iosxe.branch1
  vlan_id = 100
  name = "Branch 1 VLAN"
}
...

  ```

3. Resource block - the actual infra to create or configure. Each resource has a type (`iosxe_vlan`) and name (`office_vlan`). Use `for_each` to create multiple similar resources.
```
resource "iosxe_vlan" "office_vlan" {
  vlan_id = 123
  name = "BranchOffice"
  shutdown = false
}

# Create multiple similar resources
variable "buckets" {
  default = {
    bucket1 = "my-first-bucket"
    bucket2 = "my-second-bucket"
  }
}
resource "aws_s3_bucket" "my_buckets" {
  for_each = var.buckets
  bucket = each.value
  acl = "private"
}
```

4. Data Source block - fetch something to use in resources:
``` hcl
# Fetch details about an existing interface
data "iosxe_interface_ethernet" "uplink" {
  name = "GigabitEthernet1"
}

# Use details in a resource
resource "iosxe_static_route" "default_gateway" {
  prefix = "0.0.0.0"
  mask = "0.0.0.0"
  next_hop = data.iosxe_inetrface_ethernet.uplink.ip_address
}
```

5. Variables and Output blocks:
```
variable "device_url" {
  description = "The IOS XE device to configure"
}
variable "vlan_id" {
  description = "Branch VLAN ID"
  default = 123
}

output "configured_vlan" {
  value = iosxe_vlan.office_vlan.van_id
}
```

6. Import block - import existing configuration into TF and manage it moving forward:
``` hcl
resource "aci_tenant" "demo_tenant" {
  name = "DemoTenant"
  description = "Tenant imported to terraform"
}

import {
  to = aci_tenant.demo_tenant
  id = "uni/tn-Demotenant"
}
```

# Variables
Define in `terraform.tfvars`:
``` hcl
variable "vlan_id" {
  description = "VLAN ID for branch office"
  type = number
  validation {
    condition = var.vlan_id >= 1 && var.vlan_id<=4094
    error_message = "VLAN ID must be between 1 and 4094"
  }
}

variable "vlan_name" {
  description = "VLAN name"
  type = string
  default = "Branch_VLAN"
  validation {
    condition = length(var.vlan_name)<=32 && can(regex("^[A-Za-z][A-Za-z0-9_-]*$", var.vlan_name))
    error_message = "Name ≤32 chars, start with a letter, use letters/numbers/-/_ only."
  }
}

variable "environment" {
  type = string
  validation {
    condition = contains(["dev", "stage", "prod"], var.environment)
  }
}
```

Assign values to variables:
* Default value - defined in `variables.tf`
* `terraform.tfvars` - loaded automatically
* Any file ending with `.auto.tfvars` - loaded automatically
* Explicitly passed variable file: `terraform apply -var-file="branch1.tfvars"`
* Quick command line overrides: `terraform apply -var="vlan_id=200" -var="vlan_name=HR"`
* Environment variables with the prefix `TF_VAR_`

Use:
```
resource "iosxe_vlan" "branch_vlan" {
  vlan_id = var.vlan_id
  name = var.vlan_name
  shutdown = false
}
```

Maps (~Python dicts)
Define:
``` hcl
variable "branch_vlans" {
  type = map(object({
    vlan_id = number
    vlan_name = string
  }))
}
```

Assign values:
``` hcl
branch_vlans = {
  site1 = {vlan_id = 100, vlan_name = "Finance"}
  site2 = {vlan_id = 200, vlan_name = "HR"}
}
```

Read values:
``` hcl
resource "iosxe_vlan" "ofice_vlan" {
  for_each = var.branch_vlans
  vlan_id = each.value.vlan_id
  name = each.value.vlan_name
  shutdown=false
}
```

# Commands
Utility:
* `terraform fmt` - correct indentation and formatting
* `terraform show` - display the state
* `terraform state list` - list resources being tracked

Workflow:
* `terraform init` - initialize working directory and download providers
* `terraform validate` - ensure configuration is syntactically correct and all references are valid
* `terraform plan` - plan and show actions that will be taken. Refreshes state information by comparng:
  * desired configuration
  * current recorded state
  * actual resources in the infrastructure
  When using `-detailed-exitcode`, exit code 0 = no changes, 1 = error, 2 = changes present.
  With `-out` flag - save plan to a binary file, then `terraform apply <file>` guarantees exactly this plan is executed.
* `terraform apply` - update the infrastructure
* `terraform apply -refresh-only` - update the state file to match the actual current state of the infrastructure without making any changes
* `terraform destroy` - remove infrastructure previously created

# State
By default, stored locally in the file `terraform.tfstate`.

Not just a "cache" but a **mapping of dependencies**. Provides:
* Mapping logical names to physical IDs: "`web_server` is actually an EC2 instance `i-0abc123def456`"
* Detecting deleted resources: "`web-server` is removed from the configuration but is still present in the state file => delete the EC2 instance"
* Dependency graphing: to ensure correct order of operations.

Remote storage is recommended:
* team collaboration
* enhance security through encryption and access control
* locking
* versioning and auditing
* easier disaster recovery

Store state file in an S3 bucket:
```
terraform {
  backend "s3" {
    bucket = "my-terraform-state"
    key = "network/terraform.tfstate"  # path within the bucket
    region = "us-east-1"
    encrypt = true
    dynamodb_table = "terraform-locks" # (optional) for state locking
  }
}
```

State locking:
* Prevents two people from running `terraform apply` at the same time.
* Prevents "Concurrent writes"
* Implementation depends on the backend where the state file is stored:
  * S3 (stores state file) + DynamoDB (stores lock)
  * Terraform Cloud / Enterprise - HashiCorp manages locking
  * Gitlab / Github - via platform internal API
  * Azure blob storage - uses "blob lease"
  * Local file - no state locking

Manipulate objects in state file. After making changes (if needed) in the `.tf` files:
* Rename a resource in state file without destroying and recreating the actual hardware:
  ``` sh
  terraform state mv iosxe_vlan.old_name iosxe_vlan.new_name
  ```
* Forget a resource (remove from the state file but keep the hardware):
  ``` sh
    terraform state rm iosxe_vlan.resource_to_remove
  ```

# 🧪 Terraform

# 🧪Lab: Pure Routing Dependency Chain (R1, R2, R3)

Extra lab - chain of dependent resources: `bgp_hub_and_spoke.tf`

## Scenario
Implement a Hub-and-Spoke routing architecture where R1 acts as the Hub and R2/R3 act as Spokes. The goal is to enforce a strict order of operations using Terraform dependencies.

## Topology
- **R1 (Hub):** IP `10.0.0.103`
- **R2 (Spoke):** IP `10.0.0.104`
- **R3 (Spoke):** IP `10.0.0.105`

## Technical Requirements

### Phase 1: Identity (Loopbacks)
Create a Loopback 0 interface on all three routers.
- **R1:** `1.1.1.1/32`
- **R2:** `2.2.2.2/32`
- **R3:** `3.3.3.3/32`
- **Constraint:** These must be created first as they serve as the BGP Router-IDs.

### Phase 2: Security (ACL)
On **R1**, create a Standard ACL named `SPOKE_ALLOW`.
- **Rule 1:** Permit `2.2.2.2` (R2 Loopback)
- **Rule 2:** Permit `3.3.3.3` (R3 Loopback)
- **Dependency:** This ACL must exist before any BGP sessions are established.

### Phase 3: Routing (BGP)
On **R1**, configure BGP peering with R2 and R3.
- **Neighbor R2:** `2.2.2.2`
- **Neighbor R3:** `3.3.3.3`
- **Dependency:** The BGP resources must `depend_on` the `SPOKE_ALLOW` ACL.
- **Reference:** Use the Loopback resource attributes from R2 and R3 as the neighbor IPs.

### Phase 4: Access Control (VTY)
Secure the management plane on all routers.
- **Target:** `line vty 0 15`
- **Commands:** 
    - `access-class SPOKE_ALLOW in` (on R1)
    - `transport input ssh`
- **Dependency:** The VTY configuration must depend on the ACL creation.

---

## Success Criteria
1. **No Manual Steps:** All configuration is pushed via `terraform apply`.
2. **Dependency Graph:** Running `terraform graph` shows the correct flow: `Loopbacks` $\rightarrow$ `ACL` $\rightarrow$ `BGP`.
3. **Verification:** 
    - `show ip bgp summary` on R1 shows neighbors as `Established`.
    - `show run | section line vty` shows the `access-class` is applied.