//! Unit tests for `config`.

use std::path::PathBuf;

use gaia_logging::{FileConfig, LogConfig, Rotation};

use crate::config::render_config;

#[test]
fn the_default_configuration_has_no_file_sink() {
    assert_eq!(
        render_config(&LogConfig::default()),
        "level: info\ndirectives: \nformat: Human\nconsole: true\nfile: none\n"
    );
}

#[test]
fn a_file_sink_lists_its_directory_prefix_rotation_and_count() {
    let config = LogConfig {
        file: Some(FileConfig {
            directory: PathBuf::from("logs"),
            prefix: "app".into(),
            rotation: Rotation::Daily,
            keep: 7,
        }),
        ..LogConfig::default()
    };
    let text = render_config(&config);
    assert!(text.contains("file.directory: logs\n"));
    assert!(text.contains("file.prefix: app\n"));
    assert!(text.contains("file.rotation: Daily\n"));
    assert!(text.contains("file.keep: 7\n"));
    assert!(!text.contains("file: none"));
}

#[test]
fn directives_are_written_as_given() {
    let config = LogConfig {
        directives: "info,app::parser=debug".into(),
        ..LogConfig::default()
    };
    assert!(render_config(&config).contains("directives: info,app::parser=debug\n"));
}
