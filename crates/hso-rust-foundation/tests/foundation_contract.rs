use hso_rust_foundation::{
    status_line, EXECUTION_ENABLED, FOUNDATION_STAGE, HAS_AUTHORIZATION_AUTHORITY,
};

#[test]
fn public_foundation_contract_is_non_authoritative() {
    assert_eq!(FOUNDATION_STAGE, "R0");
    assert!(!HAS_AUTHORIZATION_AUTHORITY);
    assert!(!EXECUTION_ENABLED);
    assert!(status_line().contains("authority=none"));
    assert!(status_line().contains("execution=disabled"));
}
