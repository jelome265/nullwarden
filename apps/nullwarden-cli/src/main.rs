//! Nullwarden CLI entry point.\n\n#![forbid(unsafe_code)]

use std::env;
use std::ffi::OsStr;
use std::io::{self, Write};
use std::process::ExitCode;

const HELP: &str = concat!(
    " — local-only secrets manager\n",
    "\n",
    "Usage: nullwarden [--help | --version]\n",
    "\n",
    "Options:\n",
    "  -h, --help     Show this help\n",
    "      --version  Show the CLI version\n",
);

fn main() -> ExitCode {
    match run() {
        Ok(()) => ExitCode::SUCCESS,
        Err(error) => {
            let stderr = io::stderr();
            let mut output = stderr.lock();
            match writeln!(output, "nullwarden: {error}") {
                Ok(()) => ExitCode::from(2),
                Err(_) => ExitCode::FAILURE,
            }
        }
    }
}

fn run() -> io::Result<()> {
    let mut arguments = env::args_os().skip(1);

    match arguments.next() {
        None => write_help(),
        Some(argument) if argument == OsStr::new("--help") || argument == OsStr::new("-h") => {
            reject_extra_arguments(&mut arguments)?;
            write_help()
        }
        Some(argument) if argument == OsStr::new("--version") => {
            reject_extra_arguments(&mut arguments)?;
            writeln!(
                io::stdout().lock(),
                "nullwarden {}",
                env!("CARGO_PKG_VERSION")
            )
        }
        Some(_) => Err(io::Error::new(
            io::ErrorKind::InvalidInput,
            "unsupported command; run nullwarden --help",
        )),
    }
}

fn reject_extra_arguments(
    arguments: &mut impl Iterator<Item = std::ffi::OsString>,
) -> io::Result<()> {
    if arguments.next().is_some() {
        return Err(io::Error::new(
            io::ErrorKind::InvalidInput,
            "unexpected additional argument",
        ));
    }

    Ok(())
}

fn write_help() -> io::Result<()> {
    let mut output = io::stdout().lock();
    write!(output, "{}", nullwarden_core::PRODUCT_NAME)?;
    output.write_all(HELP.as_bytes())
}
