use std::process::Command;

#[test]
fn help_is_available_without_a_vault() -> Result<(), std::io::Error> {
    let output = Command::new(env!("CARGO_BIN_EXE_nullwarden"))
        .arg("--help")
        .output()?;

    assert!(output.status.success());
    assert!(String::from_utf8_lossy(&output.stdout).contains("Usage: nullwarden"));
    assert!(output.stderr.is_empty());

    Ok(())
}

#[test]
fn unsupported_arguments_are_rejected_without_echoing_them() -> Result<(), std::io::Error> {
    let canary = "synthetic-secret-not-for-output";
    let output = Command::new(env!("CARGO_BIN_EXE_nullwarden"))
        .arg(canary)
        .output()?;

    assert_eq!(output.status.code(), Some(2));

    let combined_output = format!(
        "{}{}",
        String::from_utf8_lossy(&output.stdout),
        String::from_utf8_lossy(&output.stderr)
    );
    assert!(!combined_output.contains(canary));

    Ok(())
}

#[test]
fn version_is_reported_without_sensitive_arguments() -> Result<(), std::io::Error> {
    let output = Command::new(env!("CARGO_BIN_EXE_nullwarden"))
        .arg("--version")
        .output()?;

    assert!(output.status.success());
    assert!(String::from_utf8_lossy(&output.stdout).starts_with("nullwarden 0.1.0"));

    Ok(())
}
