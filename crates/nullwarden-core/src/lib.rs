#![forbid(unsafe_code)]

//! Nullwarden Core.
//!
//! This crate is intentionally a foundation-only skeleton in Phase 01.
//! Vault domain behavior, cryptography, serialization, and persistence are
//! introduced only by their respective later phases.

/// Canonical product name shared by Nullwarden components.
pub const PRODUCT_NAME: &str = "Nullwarden";
