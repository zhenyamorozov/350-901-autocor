resource "iosxe_interface_ethernet" "gig1_R1" {
  provider                                   = iosxe.R1
  ipv4_address                               = "10.0.0.103"
  ipv4_address_mask                          = "255.255.255.0"
  name                                       = "1"
  shutdown                                   = false
  type                                       = "GigabitEthernet"
}
resource "iosxe_interface_ethernet" "gig1_R3" {
  provider                                   = iosxe.R3
  ipv4_address                               = "10.0.0.105"
  ipv4_address_mask                          = "255.255.255.0"
  name                                       = "1"
  shutdown                                   = false
  type                                       = "GigabitEthernet"
}

resource "iosxe_interface_ethernet" "gig1_R2" {
  provider                                   = iosxe.R2
  ipv4_address                               = "10.0.0.104"
  ipv4_address_mask                          = "255.255.255.0"
  name                                       = "1"
  shutdown                                   = true
  type                                       = "GigabitEthernet"
}
