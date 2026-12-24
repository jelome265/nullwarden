//! Integration smoke tests for the Nullwarden CLI.

#![forbid(unsafe_code)]

use std::io;
use std::process::Command;

fn binary_path() -> Result<std::ffi::OsString, io::Error> {
    std::env::var_os("CARGO_BIN_EXE_nullwarden").ok_or_else(|| {
        io::Error::new(
            io::ErrorKind::NotFound,
            "Cargo did not provide the compiled Nullwarden CLI path",
        )
    })
}

#[test]
fn help_is_available_without_a_vault() -> Result<(), io::Error> {
    let output = Command::new(binary_path()?).arg("--help").output()?;

    assert!(output.status.success());
    assert!(String::from_utf8_lossy(&output.stdout).contains("Usage: nullwarden"));
    assert!(output.stderr.is_empty());

    Ok(())
}

#[test]
fn unsupported_arguments_are_rejected_without_echoing_them() -> Result<(), io::Error> {
    let canary = "synthetic-secret-not-for-output";
    let output = Command::new(binary_path()?).arg(canary).output()?;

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
fn version_is_reported_without_sensitive_arguments() -> Result<(), io::Error> {
    let output = Command::new(binary_path()?).arg("--version").output()?;

    assert!(output.status.success());
    assert!(String::from_utf8_lossy(&output.stdout).starts_with("nullwarden 0.1.0"));

    Ok(())
}
