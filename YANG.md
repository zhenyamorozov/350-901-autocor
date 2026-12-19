Defines how data is structured and accessed:
Designed for:
* Configuration data
* State data
* Operations
* Notifications

Sources:
* IETF
* OpenConfig
* Vendors

Building blocks:
* **module**: top-level definition
* **container**: grouping of related data, single object with set of attributes (=python dict)
* **list**: collection of repeated items with unique keys (=python list of dicts)
* **leaf**: single value (=python scalar/string/int)
* **leaf-list**: multiple values of the same type for a single node (=python list of scalars)
* **typedef**: custom data types

Leaf:
``` yang
leaf hostname {
    type string;  
    mandatory true;  
    config true;  
    description "Hostname for the network device";  
}
```

Leaf list:
``` yang
leaf-list vlans {
    type uint16 {  
        tailf:info "WORD;;VLAN IDs of the allowed VLANs when this port is in trunking mode";  
    }
}
```

List:
``` yang
list vlan {
   key "id";  
   leaf id {  
       type int;  
       range 1..4094;  
   }  
   leaf name {  
       type string;  
   }
   leaf-list member-ports {  
       type string;  
       description "Interfaces where this VLAN is active";  
   } 
}
```

Container:
```
container system {
    container services {  
        container snmp {  
            presence "Enables SNMP";  
            description "SNMP service specific configuration";  
            // more leafs, containers and module definitions here...  
        }  
    }  
}
```

![YANG Module Structure Part 1](images/YANG_Module_Structure_Part1.png)
![YANG Module Structure Part 2](images/YANG_Module_Structure_Part2.png)

Each module must have the following sections:
* Module name: must be the same as the module's filename.
* Header information:
	* Namespace (mandatory), for machines, ex. `urn:ietf:params:xml:ns:yang:ietf-interfaces`
	* Prefix (mandatory), for humans, ex. `ietf-int`
	* Organization, contact
	* Description
* Revision information: versioning of the module
* Imports (from *different module/namespace*) and includes (from different file *of the same module*)
* Type definitions - for scalar custom types (single value)
* Reusable node declarations - for objects; `grouping` to declare, `uses` to reference
* Configuration and operational data declaration - the main part. the actual data model
* RPC, action, and notification declarations

Data types:
* Built-in: ints, unsigned ints, decimals, string, boolean, binary BLOB, enumeration
* Derived - defined with `typedef`
* Common - provided via the commonly used IETF modules:
	* `ietf-yang-types` - fundamental module, defines types: `identity`
	* `ietf-inet-types` - "child" module, defines types: `ip-address`, `ipv4-address`, `ipv4-prefix`, `interface-ref`

De-facto common types, defined in OpenConfig or vendor modules:
* `mac-address`
* `interface-name`
* `vlan-id`

The data type lookup order:
1. Built-ins
2. IETF Common types: `ieft-yang-types`, `ietf-inet-types`
3. Ecosystem/vendor models: `Cisco-Common-Types`, `openconfig-types`
4. Create your own with `typedef`


