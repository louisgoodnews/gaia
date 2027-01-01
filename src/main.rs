//! The binary entry point. It passes the process arguments to the library and exits with the code it returns.

/// Runs the command-line interface with this process's arguments and exits with its code.
fn main() {
    std::process::exit(gaia::run(std::env::args()));
}
