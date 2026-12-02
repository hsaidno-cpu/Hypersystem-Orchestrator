data "oci_identity_availability_domains" "home" {
  compartment_id = var.tenancy_ocid
}

locals {
  compartment_id      = var.compartment_ocid != "" ? var.compartment_ocid : var.tenancy_ocid
  availability_domain = var.availability_domain != "" ? var.availability_domain : data.oci_identity_availability_domains.home.availability_domains[0].name
  public_web_ports    = var.public_web_enabled ? toset([80, 443]) : toset([])
  admin_ssh_cidrs     = var.admin_ipv4_cidr == "" ? toset([]) : toset([var.admin_ipv4_cidr])
}

resource "oci_core_virtual_network" "pilot" {
  compartment_id = local.compartment_id
  display_name   = "hso-cloud-pilot-vcn"
  cidr_block     = var.vcn_cidr
  dns_label      = "hsopilot"
}

resource "oci_core_internet_gateway" "pilot" {
  compartment_id = local.compartment_id
  vcn_id         = oci_core_virtual_network.pilot.id
  display_name   = "hso-cloud-pilot-igw"
  enabled        = true
}

resource "oci_core_route_table" "pilot" {
  compartment_id = local.compartment_id
  vcn_id         = oci_core_virtual_network.pilot.id
  display_name   = "hso-cloud-pilot-public-route"

  route_rules {
    destination       = "0.0.0.0/0"
    destination_type  = "CIDR_BLOCK"
    network_entity_id = oci_core_internet_gateway.pilot.id
  }
}

resource "oci_core_security_list" "pilot" {
  compartment_id = local.compartment_id
  vcn_id         = oci_core_virtual_network.pilot.id
  display_name   = "hso-cloud-pilot-minimal-security"

  dynamic "ingress_security_rules" {
    for_each = local.public_web_ports
    content {
      protocol    = "6"
      source      = "0.0.0.0/0"
      source_type = "CIDR_BLOCK"

      tcp_options {
        min = ingress_security_rules.value
        max = ingress_security_rules.value
      }
    }
  }

  dynamic "ingress_security_rules" {
    for_each = local.admin_ssh_cidrs
    content {
      protocol    = "6"
      source      = ingress_security_rules.value
      source_type = "CIDR_BLOCK"

      tcp_options {
        min = 22
        max = 22
      }
    }
  }

  # Outbound access is limited to package repositories, HTTPS APIs, DNS and NTP.
  egress_security_rules {
    protocol         = "6"
    destination      = "0.0.0.0/0"
    destination_type = "CIDR_BLOCK"

    tcp_options {
      min = 443
      max = 443
    }
  }

  egress_security_rules {
    protocol         = "6"
    destination      = "0.0.0.0/0"
    destination_type = "CIDR_BLOCK"

    tcp_options {
      min = 80
      max = 80
    }
  }

  egress_security_rules {
    protocol         = "6"
    destination      = "0.0.0.0/0"
    destination_type = "CIDR_BLOCK"

    tcp_options {
      min = 53
      max = 53
    }
  }

  egress_security_rules {
    protocol         = "17"
    destination      = "0.0.0.0/0"
    destination_type = "CIDR_BLOCK"

    udp_options {
      min = 53
      max = 53
    }
  }

  egress_security_rules {
    protocol         = "17"
    destination      = "0.0.0.0/0"
    destination_type = "CIDR_BLOCK"

    udp_options {
      min = 123
      max = 123
    }
  }
}

resource "oci_core_subnet" "pilot_public" {
  compartment_id             = local.compartment_id
  vcn_id                     = oci_core_virtual_network.pilot.id
  display_name               = "hso-cloud-pilot-subnet"
  cidr_block                 = var.public_subnet_cidr
  dns_label                  = "pilot"
  route_table_id             = oci_core_route_table.pilot.id
  security_list_ids          = [oci_core_security_list.pilot.id]
  prohibit_public_ip_on_vnic = false
}
