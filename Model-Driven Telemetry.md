* Collection model: push-based streaming
* Data definition: precisely defined through YANG models
* Data delivery: continuous, automatic updates
* Scalability: Highly scalable, low overhead
* Data freshness: near real-time
* Visibility: detailed operational data
* Fault analysis: faster fault isolation and forensics
* Security: modern, secure transports
* Subscription: applications subscribe to needed data (push model vs SNMP pull)
* Modern suitability: designed for modern networks
* Resource: far less toll on devices CPU (offloads processing from control plane)

Management and configuration protocols:
* NETCONF
* RESTCONF
* gNMI (gRPC Network Management Interface)

Transport protocols:
* SSH - used by NETCONF
* HTTP/2 - used by gNMI/gRPC for fast bidirectional streaming
* gRPC - used by gNMI

Data formats:
* XML - used by NETCONF and RESTCONF. Flexible but wordy.
* JSON - human-readable, used by RESTCONF. Rarely used for streaming.
* Google Protocol Buffer (GPB) - compiled `.proto` files. Two options:
	* Compact - binary format, non-self-descriptive, one `proto` file per telemetry path
	* Self-describing - data streamed in text format, plus one single `telemetry.proto` file.

Apache Kafka:
* publish and subscribe to streams of records
* store streams reliably
* process streams of records as they occur

Roles:
* Publisher - network element that hosts YANG-modeled data and streams
* Receiver (Collector) - receives and stored the data
* Controller (Management agent) - defines what should be collected, how often, and where; does not receive the data itself
* Subscriber - creates telemetry subscriptions. May be same as receiver or different device.

Publication types:
* Periodic
* On-Change

Subscription types:
* Dynamic (dial-in)
* Configured (dial-out)

# Dynamic (dial-in) subscriptions
* Created by subscribers who connect to a publisher (device)
* Request subscription creation using RPC and `<establish-subscription>` element in the request body.
* Subscriber and receiver are the same entity
* Subscription created dynamically over an active session
* Lifetime of the  subscription is tied to lifetime of the session
* Data is only streamed to the subscriber (subscriber\==receiver)
* Subscription does not persist if either sub or receiver is rebooted

Parameters when creating a dynamic subscription:
* telemetry stream
* XPath filter that specifies exact data or notifications of interest
* Period for periodic telemetry

Lifecycle and behavior:
* Cannot be modified after it has been created
* Can be terminated anytime by closing the session
* Automatically terminates if the session ends
* Terminates if High-Availability control-plane failover happens
* Subscription ID is dynamically generated
# Configured (dial-out) subscriptions
* Initiated by publisher (device) 
* Explicitly configured on the publisher, typically by a controller
* Receiver != subscriber
* One subscription can go to multiple receivers, but only the first valid is used
* If active receiver is removed from the configuration, device connects to next available receiver
* Persists across device reboots and transport session interruptions
* Subscription ID is fixed and configured on the device

# Telemetry transport protocols

First step - check which streams device supports.
Use NETCONF call to retrieve supported streams (3 streams):
```
<get>
	<filter>
		<mdt-oper-data xmlns="http://cisco.com/ns/yang/Cisco-IOS-XE-mdt-oper-v2">
			<mdt-streams />
		</mdt-oper-data>
	</filter>
</get>

Response:
<?xml version="1.0" encoding="UTF-8"?>
<rpc-reply xmlns="urn:ietf:params:xml:ns:netconf:base:1.0" message-id="2">
	<data>
		<mdt-oper-data xmlns="http://cisco.com/ns/yang/Cisco-IOS-XE-mdt-oper-v2">
			<mdt-streams>
				<stream>native</stream>
				<stream>yang-notif-native</stream>
				<stream>yang-push</stream>
			</mdt-streams>
		</mdt-oper-data>
	</data>
</rpc-reply>
```

* `native` - not available for general use, can be ignored
* `yang-push` - automatic, continuous streaming of updates. Data from configuration or operational databases. Supports `xpath-filter`.
* `yang-notif-native` - notifications, where underlying source is IOS XE technology. Also supports `xpath-filter`. Only supports on-change subscriptions.


Summary of below:
* Dynamic - Dial-in:
	* NETCONF ➡️ XML (over SSH)
	* gNMI ➡️ JSON or Proto (over gRPC over HTTP/2)
* Configured - Dial-out:
	* CLI/RESTCONF/NETCONF ➡️ gRPC ➡️ kvGPB (key-value Google Protocol Buffer)
## Transport protocols for dynamic subscriptions

* NETCONF
	* uses XML
	* uses `yang-push` and `yang-notif-native` streams
	* Three update notification formats:
		* Periodic `yang-push` or initial sync - contain **full state** of the requested data
		* On-change `yang-push` - only contains **the delta**, without sending the full configuration again
		* `yang-notif-native` - uses native NETCONF notification format (standard XML notifications)
* gNMI
	* binary encoding, uses GPB
	* uses HTTP/2, supports bidirectional streaming
	* Three subscription modes:
		* `SAMPLE` (periodic) - at a specific interval
		* `ON_CHANGE` (event-driven) 
		* `STREAM` (continuous) - device sends data as fast as it is produced, rare
	* First, device sends **Synchronize** response that provides **current state** of all requested paths
	* Uses **paths** to identify data, instead of log XMLs: `/interface/interface[name=GigabitEthernet1]/state/oper-status`

NETCONF establish periodic subscription:
``` xml
<rpc message-id="101" xmlns="urn:ietf:params:xml:ns:netconf:base:1.0">
  <establish-subscription
    xmlns="urn:ietf:params:xml:ns:yang:ietf-event-notifications"
    xmlns:yp="urn:ietf:params:xml:ns:yang:ietf-yang-push">
    <stream>yp:yang-push</stream>
    <yp:xpath-filter>/mdt-oper:mdt-oper-data/mdt-subscriptions</yp:xpath-filter>
    <yp:period>1000</yp:period>
  </establish-subscription>
</rpc>
```
* presence of `period` parameter means it is a periodic subscription
* `period` value is in *centiseconds* (1/100 second)

NETCONF establish on-change subscription:
``` xml
<establish-subscription
    xmlns="urn:ietf:params:xml:ns:yang:ietf-event-notifications"
    xmlns:yp="urn:ietf:params:xml:ns:yang:ietf-yang-push">
    <stream>yp:yang-push</stream>
    <yp:xpath-filter>/cdp-ios-xe-oper:cdp-neighbor-details/cdp-neighbor-detail</yp:xpath-filter>
    <yp:dampening-period>0</yp:dampening-period>
</establish-subscription>
```
* no `period` parameter ➡️ on-change subscription

Response:
``` xml
<rpc-reply message-id="101" xmlns="urn:ietf:params:xml:ns:netconf:base:1.0">
  <establish-subscription-reply 
     xmlns="urn:ietf:params:xml:ns:yang:ietf-event-notifications">
     <subscription-id>2147483650</subscription-id> 
  </establish-subscription-reply>
</rpc-reply>
```

NETCONF delete dynamic subscription (only owner can delete subscription):
``` xml
<rpc message-id="101" xmlns="urn:ietf:params:xml:ns:netconf:base:1.0">
    <delete-subscription
        xmlns="urn:ietf:params:xml:ns:yang:ietf-event-notifications"
        xmlns:netconf="urn:ietf:params:xml:ns:netconf:base:1.0">
        <subscription-id>2147483650</subscription-id>
    </delete-subscription>
</rpc>
```

Also, `<kill-subscription>` can be used by admin to stop a stream created by someone else.

CLI commands:
* `show telemetry ieft subscription all`
* `clear telemetry subscription dynamic <subscription-id>`

## Transport protocols for configured subscriptions

kvGPB used for dial-out because the receiver needs to be able to identify the data without a pre-existing session (unlike dial-in where the session context is known).

Before using, subscription must be configured on the device:
* CLI
``` ios
telemetry ietf subscription 101
 encoding encode-kvgpb
 filter xpath /memory-ios-xe-oper:memory-statistics/memory-statistic
 stream yang-push
 update-policy periodic 6000
 source-vrf Mgmt-intf
 receiver ip address 10.28.35.45 57555 protocol grpc-tcp
```
Remove:
``` ios
no telemetry ietf subscription
```
	
* NETCONF/RESTCONF:

Periodic
``` xml
<rpc message-id="101" xmlns="urn:ietf:params:xml:ns:netconf:base:1.0">
    <edit-config>
        <target>
            <running />
        </target>
        <config xmlns:xc="urn:ietf:params:xml:ns:netconf:base:1.0">
            <mdt-config-data xmlns="http://cisco.com/ns/yang/Cisco-IOS-XE-mdt-cfg">
                <mdt-subscription>
                    <subscription-id>200</subscription-id>
                    <base>
                        <stream>yang-push</stream>
                        <encoding>encode-kvgpb</encoding>
                        <period>6000</period>
                        <xpath>/memory-ios-xe-oper:memory-statistics/memory-statistic</xpath>
                    </base>
                    <mdt-receivers>
                        <address>10.22.23.48</address>
                        <port>57555</port>
                        <protocol>grpc-tcp</protocol>
                    </mdt-receivers>
                </mdt-subscription>
            </mdt-config-data>
        </config>
    </edit-config>
</rpc>
```

NETCONF/RESTCONF on-change:
``` xml
<rpc message-id="101" xmlns="urn:ietf:params:xml:ns:netconf:base:1.0">
    <edit-config>
        <target>
            <running />
        </target>
        <config xmlns:xc="urn:ietf:params:xml:ns:netconf:base:1.0">
            <mdt-config-data xmlns="http://cisco.com/ns/yang/Cisco-IOS-XE-mdt-cfg">
                <mdt-subscription>
                    <subscription-id>200</subscription-id>
                    <base>
                        <stream>yang-push</stream>
                        <encoding>encode-kvgpb</encoding>
                        <on-change>
                            <dampening-period>0</dampening-period>
                         </on-change>
                        <no-synch-on-start-v2>false</no-synch-on-start-v2>
                        <xpath>/cdp-ios-xe-oper:cdp-neighbor-details/cdp-neighbor-detail</xpath>
                    </base>
                    <mdt-receivers>
                        <address>10.22.23.48</address>
                        <port>57555</port>
                        <protocol>grpc-tcp</protocol>
                    </mdt-receivers>
                </mdt-subscription>
            </mdt-config-data>
        </config>
    </edit-config>
</rpc>
```

Delete:
``` xml
<edit-config>
    <target>
        <running />
    </target>
    <config>
        <mdt-config-data xmlns="http://cisco.com/ns/yang/Cisco-IOS-XE-mdt-cfg">
            <mdt-subscription operation="delete">
                <subscription-id>102</subscription-id>
            </mdt-subscription>
        </mdt-config-data>
    </config>
</edit-config>
```

Cannot delete configured subscription with `<delete-subscription>` or `<kill-subscription>` calls.

# Telemetry collectors

* TIG stack: Telegraf-InfluxDB-Grafana
* ELK stack: Elasticsearch-Logstash-Kibana
* Buffers: Apache Kafka, RabbitMQ
* Cisco DNAC

**Telegraf** - "generalist":
* Agent-based, lightweight, modular.
* Inputs: massive variety of plugins
* Outputs: almost any DB, including InfluxDB, Prometheus, Elasticsearch, Kafka.

**Pipeline** - "network specialist":
* Designed for high-scale network telemetry.
* Inputs: gRPC, gNMI, and other streaming telemetry from devices
* Outputs: TSDBs such as InfluxDB or Prometheus

**Prometheus** - "pull-based standard":
* Uses "pull" model (scrapes data from targets).
* Has its own internal storage and powerful query language PronQL.
* Inputs: scrapes `/metrics` endpoints and can use "exporters" to pull data.
* Outputs: act as both collector and database. Can be integrated with Grafana.

**Logstash** - "log processor":
* Part of ELK stack, focused on *logs* (non-structured data), not metrics (structured data).
* Inputs: Beats (Filebeat, Metricbeat), Syslog, sockets, HTTP.
* Outputs: Elasticsearch, S3, other databases.

**Fluentd / Fluent Bit** - "log forwarder":
* Often used as a "sidecar" in containers
* Ships logs to a central location
* Inputs: logs, sockets, integrates with Kubernetes
* Outputs: Elasticsearch, Splunk, Kafka, S3.

# 🧪 Set up MDT in YANG Suite

Configure publisher (WLC):
```
conf t
! Enable Model-Driven Telemetry
netconf-yang

! Enable RESTCONF
ip http sevure-server
restconf

! Enable gNMI
gnxi
gnxi server
gnxi port 50052
```

Create subscription using gNMI (YANG Suite - installed locally):
* Protocols > **gNMI**
* YANG Set: wlc-default-yangset
    curated subset of YANG modules pulled from a larger YANG repository
	configured under Setup > **YANG Module Sets**
* Module(s): openconfig-interfaces
	 what we are interested about, module defines interface data structures
* **Load Module(s)**
* Device > WLC
  devices are configured under Setup > **Device profiles**
* gNMI Operation: **Subscribe**
* Subscription mode: **STREAM**
* Subscription type: **SAMPLE**
* Sample interval: 5 - WLC will push data every 5 seconds
* Filter subscription, in **Module Tree**: 
	* select openconfig-interfaces > interfaces > interface > name = `GigabitEthernet1`
	* interface > state > counters > in-unicast-pkts (select)
* **Build RPC**. Generates the RPC:
``` json
{ 
  "subscribe": {
    "subscription": [
      {
        "path": {
          "origin": "openconfig",
          "elem": [
            {
              "name": "interfaces"
            },
            {
              "name": "interface",
              "key": {
                "name": "GigabitEthernet1"
              }
            },
            {
              "name": "state"
            },
            {
              "name": "counters"
            },
            {
              "name": "in-unicast-pkts"
            }
          ]
        },
        "mode": "SAMPLE",
        "sampleInterval": "5000000000"
      }
    ],
    "encoding": "JSON_IETF"
  }
}
```
`sampleInterval` is defined in NANOSECONDS.
* **Run RPC(s)**

![YANG Suite gNMI Interface](images/YANG_Suite_gNMI_Interface.png)

![gNMI Subscription Result JSON](images/gNMI_Subscription_Result_JSON.png)