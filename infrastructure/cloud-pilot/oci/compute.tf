resource "oci_core_instance" "pilot" {
  compartment_id      = local.compartment_id
  availability_domain = local.availability_domain
  display_name        = var.display_name
  shape               = "VM.Standard.A1.Flex"

  shape_config {
    ocpus         = var.ocpus
    memory_in_gbs = var.memory_gbs
  }

  source_details {
    source_type             = "image"
    source_id               = var.image_ocid
    boot_volume_size_in_gbs = var.boot_volume_size_gb
  }

  create_vnic_details {
    subnet_id        = oci_core_subnet.pilot_public.id
    assign_public_ip = true
    hostname_label   = var.hostname_label
  }

  metadata = {
    ssh_authorized_keys = var.ssh_public_key
    user_data           = filebase64("${path.module}/cloud-init.yaml")
  }

  freeform_tags = {
    system      = "HSO"
    subsystem   = "HAO-HACP"
    environment = "pilot"
    provider    = "OCI"
    cost_tier   = "always-free-target"
  }
}
