//! Reads the last lines of a file by scanning backwards, so memory does not grow with the file size.

use std::io::{self, Read, Seek, SeekFrom};

/// How many bytes are read from the source at a time while scanning backwards.
pub(super) const CHUNK_SIZE: usize = 8 * 1024;

/// Returns the last `count` lines of `source`, in their original order, or all of them when there are fewer.
///
/// The source is read backwards in chunks of [`CHUNK_SIZE`] bytes, and the scan stops as soon as
/// `count` lines are found. Memory therefore grows with `count` and the longest of those lines, not
/// with the size of the source. A final newline ends the last line and does not start an empty one.
/// A `\r` before a line's newline is removed. Bytes that are not valid UTF-8 become U+FFFD, so one
/// bad byte does not fail the whole read.
///
/// # Errors
///
/// Returns an [`io::Error`] when the source cannot be positioned or read.
pub(super) fn read_last_lines<R: Read + Seek>(
    source: &mut R,
    count: usize,
) -> io::Result<Vec<String>> {
    let length = source.seek(SeekFrom::End(0))?;
    if count == 0 || length == 0 {
        return Ok(Vec::new());
    }
    // A final newline terminates the last line, so it is left out of the scan.
    let mut end = if read_range(source, length - 1, length)?[0] == b'\n' {
        length - 1
    } else {
        length
    };

    // Lines are collected newest first, and reversed at the end.
    let mut newest_first: Vec<Vec<u8>> = Vec::new();
    // The part of the line that starts before the chunk being read and continues after it.
    let mut open_line: Vec<u8> = Vec::new();
    while end > 0 && newest_first.len() < count {
        let start = end.saturating_sub(CHUNK_SIZE as u64);
        let chunk = read_range(source, start, end)?;
        let mut line_end = chunk.len();
        for (index, byte) in chunk.iter().enumerate().rev() {
            if *byte == b'\n' {
                let mut line = chunk[index + 1..line_end].to_vec();
                line.append(&mut open_line);
                newest_first.push(line);
                if newest_first.len() == count {
                    break;
                }
                line_end = index;
            }
        }
        if newest_first.len() == count {
            break;
        }
        let mut carried = chunk[..line_end].to_vec();
        carried.append(&mut open_line);
        open_line = carried;
        end = start;
    }
    // Reaching the start of the source means the open part is the first line.
    if end == 0 && newest_first.len() < count {
        newest_first.push(open_line);
    }

    Ok(newest_first.into_iter().rev().map(to_line).collect())
}

/// Reads the bytes from `start` up to, but not including, `end`.
///
/// Callers pass a range of at most [`CHUNK_SIZE`] bytes, or a single byte at the end of the source.
fn read_range<R: Read + Seek>(source: &mut R, start: u64, end: u64) -> io::Result<Vec<u8>> {
    // The range is at most CHUNK_SIZE bytes, so the cast cannot truncate.
    let mut bytes = vec![0; (end - start) as usize];
    source.seek(SeekFrom::Start(start))?;
    source.read_exact(&mut bytes)?;
    Ok(bytes)
}

/// Turns the bytes of one line into text: removes a trailing `\r` and replaces invalid UTF-8 with U+FFFD.
fn to_line(mut bytes: Vec<u8>) -> String {
    if bytes.last() == Some(&b'\r') {
        bytes.pop();
    }
    String::from_utf8_lossy(&bytes).into_owned()
}
