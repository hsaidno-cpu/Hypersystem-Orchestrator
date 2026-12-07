//! Integration tests that guard the R0 non-authority boundary.

use hso_rust_foundation::{
    execution_enabled, has_authorization_authority, status_line, FOUNDATION_STAGE,
};

#[test]
fn public_foundation_contract_is_non_authoritative() {
    assert_eq!(FOUNDATION_STAGE, "R0");
    assert!(!has_authorization_authority());
    assert!(!execution_enabled());
    assert!(status_line().contains("authority=none"));
    assert!(status_line().contains("execution=disabled"));
}
