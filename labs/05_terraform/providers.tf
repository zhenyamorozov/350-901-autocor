terraform {
  required_providers {
    iosxe = {
      source = "CiscoDevNet/iosxe"
      version = "0.8.1"
    }
    aci = {
      source = "CiscoDevNet/aci"
      version = ">2.17.0"
    }
  }
}

provider "iosxe" {
  alias = "R1"
  url = "https://10.0.0.103"
  username = "cisco"
  password = "cisco"
  insecure = true
}

provider "iosxe" {
  alias = "R2"
  url = "https://10.0.0.104"
  username = "cisco"
  password = "cisco"
  insecure = true
}

provider "iosxe" {
  alias = "R3"
  url = "https://10.0.0.105"
  username = "cisco"
  password = "cisco"
  insecure = true
}