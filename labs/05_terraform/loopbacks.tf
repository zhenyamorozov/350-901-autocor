# Loopback interfaces

resource "iosxe_interface_loopback" "R1_loopback" {
    provider = iosxe.R1
    name = 1
    description = "Configured by TF"
    ipv4_address = "10.1.1.1"
    ipv4_address_mask = "255.255.255.0"
    shutdown = false
}

resource "iosxe_interface_loopback" "R2_loopback" {
    provider = iosxe.R2
    name = 1
    description = "Configured by TF"
    ipv4_address = "10.2.2.2"
    ipv4_address_mask = "255.255.255.0"
    shutdown = false
}

resource "iosxe_interface_loopback" "R3_loopback" {
    provider = iosxe.R3
    name = 1
    description = "Configured by TF"
    ipv4_address = "10.33.33.33"
    ipv4_address_mask = "255.255.255.0"
    shutdown = false
}

