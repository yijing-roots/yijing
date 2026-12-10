use std::cell::RefCell;
use std::fmt::Formatter;
use std::ops::Range;

thread_local! {
    pub static TEST_BUFFER: RefCell<Vec<u8>> = RefCell::new(Vec::new());
    pub static TEST_ERROR_BUFFER: RefCell<Vec<u8>> = RefCell::new(Vec::new());
}

#[cfg(test)]
pub fn assert_no_error()
{
  TEST_BUFFER.with(|buf| {
    assert!(buf.borrow().is_empty());
  })
}

#[cfg(test)]
pub fn assert_errors()
{
  TEST_BUFFER.with(|buf| {
    assert!(!buf.borrow().is_empty());
    buf.borrow_mut().clear();
  })
}

/** a progress line, printed only with --verbose */
#[macro_export]
#[cfg(not(test))]
macro_rules! info {
    ($($arg:tt)*) => (if $crate::config::verbose() { println!($($arg)*) });
}

#[macro_export]
#[cfg(test)]
macro_rules! info {
    ($($arg:tt)*) => ({
        // In test mode, we write to a thread-local buffer
        crate::output::TEST_BUFFER.with(|buf| {
            use std::io::Write;
            writeln!(buf.borrow_mut(), $($arg)*).unwrap();
        });
    });
}

/** a problem that does not stop the build (kept for the summary of --check) */
#[macro_export]
#[cfg(not(test))]
macro_rules! warn {
    ($($arg:tt)*) => ($crate::report::warning(format!($($arg)*)));
}

#[macro_export]
#[cfg(test)]
macro_rules! warn {
    ($($arg:tt)*) => (crate::error!("warning: {}", format!($($arg)*)));
}

/** an error in the content (kept for the summary of --check, which then fails) */
#[macro_export]
#[cfg(not(test))]
macro_rules! error {
    ($($arg:tt)*) => ($crate::report::error(format!($($arg)*)));
}

#[macro_export]
#[cfg(test)]
macro_rules! error {
    ($($arg:tt)*) => ({
        // In test mode, we write to a thread-local buffer
        let str = format!($($arg)*);
        eprintln!("{}", str);
        crate::output::TEST_ERROR_BUFFER.with(|buf| {
            use std::io::Write;
            writeln!(buf.borrow_mut(), "{}", str).unwrap();
        });
    });
}

pub struct Pos<'a> {
  pub path: &'a str,
  pub start: (usize,usize),
  pub end: (usize,usize),
}

pub struct FilePositionData {
  lines: Vec<usize>,
}

impl FilePositionData {
  pub fn from_contents(contents: &str) -> FilePositionData
  {
    // We store the offsets in a Vec
    let mut lines = Vec::new();

    // Iterate through bytes with their index
    for (index, byte) in contents.bytes().enumerate() {
        if byte == b'\n' {
            lines.push(index);
        }
    }

    Self { lines }
  }

  pub fn query(&self, pos: usize) -> (usize, usize) {
    let line_idx = match self.lines.binary_search(&pos) {
        Ok(idx) => idx,   // The position is exactly a newline character
        Err(idx) => idx,  // The position is within this line index
    };

    let column = if line_idx == 0 {
        pos // On the first line
    } else {
        // Subtract the offset of the PREVIOUS newline
        pos - self.lines[line_idx - 1] - 1
    };

    (line_idx+1, column)
  }
}

impl<'a> Pos<'a> {
  pub fn from_range(path: &'a str, range: Range<usize>, lines: &FilePositionData) -> Self {
    Self { path, start: lines.query(range.start), end: lines.query(range.end) }
  }
}

impl<'a> std::fmt::Display for Pos<'a> {
  fn fmt(&self, fmt: &mut Formatter<'_>) -> Result<(), std::fmt::Error> {
    write!(fmt, "{} at ", self.path)?;
    if self.start.0 == self.end.0
    {
      write!(fmt, "line {} chars {}-{}", self.start.0, self.start.1, self.end.1)?;
    }
    else
    {
      write!(fmt, "lines {}-{}", self.start.0, self.end.0)?;
    }

    Ok(())
  }
}