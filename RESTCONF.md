Transport: HTTP(S)
Methods: GET, POST, PUT, PATCH, DELETE
Encoding: XML (default) or JSON (with `Accept: application/yang-data+json` header)
Data Structure: YANG
Access: Configuration and operational data

Base URI: `https://<device-ip>/restconf/data/<path-in-yang>`
* `/restconf/data` - configuration
* `/restconf/operations` - call RPCs/actions defined in YANG
* `/restconf/streams` - consume event notifications via SSE (Server-Sent Events)

The RESTCONF root path discovery:
``` http
GET /.well-known/host-meta HTTP/1.1
Host: <device_ip_or_hostname>
Accept: application/xrd+xml
```
Response:
``` xml
<XRD xmlns="http://docs.oasis-open.org/ns/xri/xrd-1.0">
    <Link rel="restconf" href="/restconf"/>
</XRD>
```

# Capabilities

> Unlike NETCONF, there is no "capabilities" call in RESTCONF. RESTCONF is stateless and does not "negotiate" what it can do before the request is made.

Query `/restconf/data/ietf-yang-library:modules-state` to see exactly which models are available on the device:
``` bash
curl -k -u username:password -H "Accept: application/yang-data+json" https://<device-ip>/restconf/data/ietf-yang-library:modules-state
{
  "ietf-yang-library:module": [
    {
      "name": "ietf-interfaces",
      "revision": "2014-05-08",
      "schema": "https://device-ip/restconf/tailf/modules/ietf-interfaces/2014-05-08",
      "namespace": "urn:ietf:params:xml:ns:yang:ietf-interfaces"
    },
    {
      "name": "Cisco-IOS-XE-native",
      "revision": "2020-07-04",
      "schema": "https://device-ip/restconf/tailf/modules/Cisco-IOS-XE-native/2020-07-04",
      "namespace": "http://cisco.com/ns/yang/Cisco-IOS-XE-native"

     # <... output omitted ...>
   }
```

Pull YANG models from the device using the *YANG schema* URL:
``` bash
curl -k -u username:password -H "Accept: application/yang-data+json" \
  https://<device-ip>/restconf/tailf/modules/Cisco-IOS-XE-native/2020-07-04 \
  -o cisco-iosxe-native.yang
```

Prefer to use standard models, fallback to native models for specific capabilities.

# Requests
URI pattern:
``` http
/restconf/data/<module>:<container>/<list>=<key>/<child> 
```
Colon `:` after module name, then levels divided by `/`

Interfaces: 
``` http
/restconf/data/ietf-interfaces:interfaces
```
Specific interface:
``` http
/restconf/data/ietf-interfaces:interfaces/interface=GigabitEthernet1
```
Address of interface:
``` http
/restconf/data/ietf-interfaces:interfaces/interface=GigabitEthernet1/ipv4/address
```
Response matches the YANG model:
![RESTCONF Response Model Mirroring](images/RESTCONF_Response_Model_Mirroring.png)

Request payload must match the model.
Can send multiple payloads in one request.
Two approaches:
* "Surgical": most specific URI, minimal payload: `/restconf/data/ietf-interfaces:interfaces/interface=Gi1/config/mtu`
* "Bulk": general URI, payload includes full data structure : `/restconf/data`

Usage pattern: retrieve, modify payload, apply changes.

# 🧪 RESTCONF in Bruno
Bruno collection: `AUTOCOR/labs/03_restconf/RESTCONF`

* Discover authentication (`WWW-Authenticate` response header)
* Get interfaces  - `/restconf/data/ietf-interfaces:interfaces`
* Get YANG models  - `/restconf/data/ietf-yang-library:modules-state`
* Get operational data - `/restconf/data/ietf-interfaces:interfaces-state`
* Configure interface and ACL - `PATCH` with payload
* Delete a leaf - `DELETE` with full leaf URI
* Discover RPCs - `/restconf/operations`
* RPC calls: save config and reload - always use `POST`, `/restconf/operations/cisco-ia:save-config`, `/restconf/operations/Cisco-IOS-XE-rpc:reload`

# 🧪 RESTCONF in Python
Script:  `AUTOCOR/labs/03_restconf/restconf-automation.py`

* Function to configure a subinterface with IP address and mask - `PATCH /restconf/data/Cisco-IOS-XE-native:native/interface/GigabitEthernet`
* Function to enable an interface - `DELETE /restconf/data/Cisco-IOS-XE-native:native/interface/GigabitEthernet={if_id}/shutdown`. The absence of the `shutdown` leaf indicates that the interface is enabled (YANG  `type empty;`). This is an awkward design but it is what it is.
