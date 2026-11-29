# This demontsrates creating a a chain of interdependent resourceson a network infrastructure

# 1. The identity - create loopback interfaces on all routers

resource "iosxe_interface_loopback" "R1_loopback_100" {
  provider = iosxe.R1
  name = 100
  description = "Loopback interface for BGP peering"
  ipv4_address = "1.1.1.1"
  ipv4_address_mask = "255.255.255.255"
  shutdown = false
}

resource "iosxe_interface_loopback" "R2_loopback_100" {
  provider = iosxe.R2
  name = 100
  description = "Loopback interface for BGP peering"
  ipv4_address = "2.2.2.2"
  ipv4_address_mask = "255.255.255.255"
  shutdown = false
}

resource "iosxe_interface_loopback" "R3_loopback_100" {
  provider = iosxe.R3
  name = 100
  description = "Loopback interface for BGP peering"
  ipv4_address = "3.3.3.3"
  ipv4_address_mask = "255.255.255.255"
  shutdown = false
}

# 2. Security - ACL
resource "iosxe_access_list_standard" "R1_ACL_permit_peers" {
  provider = iosxe.R1
  name = "SPOKE_ALLOW"
  entries = [
    {
      sequence         = 10
      remark           = "Allow peer R2"
      permit_host      = iosxe_interface_loopback.R2_loopback_100.ipv4_address  # "2.2.2.2"
    },
    {
      sequence         = 20
      remark           = "Allow peer R3"
      permit_host      = iosxe_interface_loopback.R3_loopback_100.ipv4_address  # "3.3.3.3"
    }
  ]
}

# TODO: Add OSPF routing to establish connectivity between loopback addresses

# 3. BGP peering
resource "iosxe_bgp" "R1_BGP" {
  provider = iosxe.R1
  asn                  = "65000"
  router_id_loopback   = iosxe_interface_loopback.R1_loopback_100.name  # 100
}

resource "iosxe_bgp" "R2_BGP" {
  provider = iosxe.R2
  asn                  = "65001"
  router_id_loopback   = iosxe_interface_loopback.R2_loopback_100.name  # 100
}

resource "iosxe_bgp" "R3_BGP" {
  provider = iosxe.R3
  asn                  = "65002"
  router_id_loopback   = iosxe_interface_loopback.R3_loopback_100.name  # 100
}

resource "iosxe_bgp_neighbor" "R1_BGP_neighbor_R2" {
  provider = iosxe.R1
  asn = iosxe_bgp.R1_BGP.asn  # 65000
  remote_as = iosxe_bgp.R2_BGP.asn  # 65001
  ip = iosxe_interface_loopback.R2_loopback_100.ipv4_address
  description = "BGP neighbor for R2"
}

resource "iosxe_bgp_neighbor" "R1_BGP_neighbor_R3" {
  provider = iosxe.R1
  asn = iosxe_bgp.R1_BGP.asn  # 65000
  remote_as = iosxe_bgp.R3_BGP.asn  # 65002
  ip = iosxe_interface_loopback.R3_loopback_100.ipv4_address
  description = "BGP neighbor for R3"
}

resource "iosxe_bgp_neighbor" "R2_BGP_neighbor_R1" {
  provider = iosxe.R2
  asn = iosxe_bgp.R2_BGP.asn  # 65001
  remote_as = iosxe_bgp.R1_BGP.asn  # 65000
  ip = iosxe_interface_loopback.R1_loopback_100.ipv4_address
  description = "BGP neighbor for R1"
}

resource "iosxe_bgp_neighbor" "R3_BGP_neighbor_R1" {
  provider = iosxe.R3
  asn = iosxe_bgp.R3_BGP.asn  # 65002
  remote_as = iosxe_bgp.R1_BGP.asn  # 65000
  ip = iosxe_interface_loopback.R1_loopback_100.ipv4_address
  description = "BGP neighbor for R1"
}

# TODO: add BGP network announcements
