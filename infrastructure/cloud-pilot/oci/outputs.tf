output "instance_id" {
  description = "OCI instance OCID."
  value       = oci_core_instance.pilot.id
}

output "instance_public_ip" {
  description = "Ephemeral public IPv4 address. Inbound access remains blocked unless an ingress rule is explicitly enabled."
  value       = oci_core_instance.pilot.public_ip
}

output "instance_private_ip" {
  description = "Private IPv4 address inside the pilot VCN."
  value       = oci_core_instance.pilot.private_ip
}

output "availability_domain" {
  description = "Availability domain selected for the pilot VM."
  value       = local.availability_domain
}

output "home_region" {
  description = "OCI region configured for the pilot. Must match the tenancy home region for Always Free resources."
  value       = var.region
}

output "resource_envelope" {
  description = "Requested A1 resource allocation."
  value = {
    shape          = "VM.Standard.A1.Flex"
    ocpus          = var.ocpus
    memory_gbs     = var.memory_gbs
    boot_volume_gb = var.boot_volume_size_gb
  }
}
