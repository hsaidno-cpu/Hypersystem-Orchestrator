//! Minimal, non-authoritative Rust foundation for HSO.
//!
//! R0 establishes the toolchain and supply-chain controls only. It deliberately
//! does not validate contracts, authorize actions, access credentials, or
//! execute workflows.

/// The implementation phase represented by this foundation crate.
pub const FOUNDATION_STAGE: &str = "R0";

/// Whether this crate has authority to approve or authorize an action.
pub const HAS_AUTHORIZATION_AUTHORITY: bool = false;

/// Whether this crate can initiate or supervise an execution.
pub const EXECUTION_ENABLED: bool = false;

/// Returns a stable status line suitable for CI smoke checks.
pub const fn status_line() -> &'static str {
    "hso-rust-foundation stage=R0 authority=none execution=disabled"
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn identifies_the_r0_foundation_stage() {
        assert_eq!(FOUNDATION_STAGE, "R0");
    }

    #[test]
    fn cannot_claim_authorization_authority() {
        assert!(!HAS_AUTHORIZATION_AUTHORITY);
    }

    #[test]
    fn execution_is_disabled() {
        assert!(!EXECUTION_ENABLED);
    }

    #[test]
    fn emits_a_non_authoritative_status() {
        assert_eq!(
            status_line(),
            "hso-rust-foundation stage=R0 authority=none execution=disabled"
        );
    }
}
