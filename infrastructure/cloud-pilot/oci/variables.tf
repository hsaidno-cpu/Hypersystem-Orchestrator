variable "tenancy_ocid" {
  description = "OCI tenancy OCID. Obtain it from the authenticated OCI Console."
  type        = string
  sensitive   = true
}

variable "user_ocid" {
  description = "OCI API user OCID created for controlled infrastructure administration."
  type        = string
  sensitive   = true
}

variable "fingerprint" {
  description = "Fingerprint of the API signing public key uploaded to OCI."
  type        = string
  sensitive   = true
}

variable "private_key_path" {
  description = "Local path to the OCI API signing private key. Never commit the key."
  type        = string
  sensitive   = true
}

variable "region" {
  description = "The tenancy home region identifier. Recommended first candidate: ap-batam-1. Immutable after account creation."
  type        = string
  default     = "ap-batam-1"
}

variable "compartment_ocid" {
  description = "Optional dedicated pilot compartment OCID. Empty uses the tenancy root compartment."
  type        = string
  default     = ""
}

variable "availability_domain" {
  description = "Optional exact availability domain. Empty selects the first AD returned for the tenancy."
  type        = string
  default     = ""
}

variable "image_ocid" {
  description = "OCID of an Always Free-eligible ARM64 Ubuntu image selected in the tenancy home region."
  type        = string
  sensitive   = true
}

variable "ssh_public_key" {
  description = "OpenSSH public key for the default Ubuntu user. Public key only; never provide a private key."
  type        = string
}

variable "admin_ipv4_cidr" {
  description = "Optional operator SSH source CIDR. Must be a single /32. Empty disables public SSH ingress."
  type        = string
  default     = ""

  validation {
    condition     = var.admin_ipv4_cidr == "" || (can(cidrhost(var.admin_ipv4_cidr, 0)) && can(regex("/32$", var.admin_ipv4_cidr)))
    error_message = "admin_ipv4_cidr must be empty or a single IPv4 /32 CIDR."
  }
}

variable "public_web_enabled" {
  description = "Enable public TCP 80/443 ingress. Keep false until DNS/TLS and a separate GOV-01 authorization are ready."
  type        = bool
  default     = false
}

variable "ocpus" {
  description = "A1 OCPU allocation. Pilot hard limit is 2 OCPUs total across the tenancy."
  type        = number
  default     = 2

  validation {
    condition     = var.ocpus >= 1 && var.ocpus <= 2
    error_message = "This pilot is restricted to 1–2 OCPUs; do not exceed the Always Free tenancy envelope."
  }
}

variable "memory_gbs" {
  description = "A1 RAM allocation in GB. Pilot hard limit is 12 GB total across the tenancy."
  type        = number
  default     = 12

  validation {
    condition     = var.memory_gbs >= 6 && var.memory_gbs <= 12
    error_message = "This pilot is restricted to 6–12 GB RAM; do not exceed the Always Free tenancy envelope."
  }
}

variable "boot_volume_size_gb" {
  description = "Boot volume size. Keep at the 50 GB default until total tenancy block-volume usage is verified."
  type        = number
  default     = 50

  validation {
    condition     = var.boot_volume_size_gb == 50
    error_message = "The first pilot is fixed at a 50 GB boot volume to preserve the Always Free storage envelope."
  }
}

variable "vcn_cidr" {
  description = "Private CIDR for the pilot VCN."
  type        = string
  default     = "10.40.0.0/16"

  validation {
    condition     = can(cidrhost(var.vcn_cidr, 0))
    error_message = "vcn_cidr must be a valid IPv4 CIDR."
  }
}

variable "public_subnet_cidr" {
  description = "Public subnet CIDR. Public IP assignment is separate from ingress policy."
  type        = string
  default     = "10.40.10.0/24"

  validation {
    condition     = can(cidrhost(var.public_subnet_cidr, 0))
    error_message = "public_subnet_cidr must be a valid IPv4 CIDR."
  }
}

variable "display_name" {
  description = "Non-sensitive resource label."
  type        = string
  default     = "hso-hacp-pilot"
}

variable "hostname_label" {
  description = "DNS hostname label inside the VCN."
  type        = string
  default     = "hsopilot"
}
