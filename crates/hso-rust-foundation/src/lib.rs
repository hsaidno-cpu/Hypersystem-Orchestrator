//! Minimal, non-authoritative Rust foundation for HSO.
//!
//! R0 establishes the toolchain and supply-chain controls only. It deliberately
//! does not validate contracts, authorize actions, access credentials, or
//! execute workflows.

/// The implementation phase represented by this foundation crate.
pub const FOUNDATION_STAGE: &str = "R0";

/// Reports whether this crate has authority to approve or authorize an action.
pub fn has_authorization_authority() -> bool {
    false
}

/// Reports whether this crate can initiate or supervise an execution.
pub fn execution_enabled() -> bool {
    false
}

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
        assert!(!has_authorization_authority());
    }

    #[test]
    fn execution_is_disabled() {
        assert!(!execution_enabled());
    }

    #[test]
    fn emits_a_non_authoritative_status() {
        assert_eq!(
            status_line(),
            "hso-rust-foundation stage=R0 authority=none execution=disabled"
        );
    }
}
